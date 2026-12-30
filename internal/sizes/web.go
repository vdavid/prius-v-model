// Package sizes collects published sizes of replacement parts, keeps who said what, and shows where they disagree.
package sizes

import (
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"syscall"
	"time"
)

const userAgent = "prius-v-model/1.0 (private hobby use, one slow request at a time)"

// ErrRefused means that a site doesn't want us. Skip the site: never try another way in.
var ErrRefused = errors.New("the site refuses automated reading")

// ErrBudget means that this run made as many requests as it may, or that its time is up. Run it again to go on.
var ErrBudget = errors.New("this run's requests are used up")

// ErrTrouble means that the site failed on this page. Others may work, and a later run asks again.
var ErrTrouble = errors.New("the site has trouble with this page")

// ErrMissing means that the site has no such page.
var ErrMissing = errors.New("no such page")

// Web reads pages through a cache on disk, slowly, and only where robots.txt lets us.
type Web struct {
	Dir     string // the cache
	Pause   time.Duration
	Budget  int       // requests left in this run; below zero means no limit
	Until   time.Time // no new request after this; zero means no limit
	Offline bool
	Client  *http.Client
	Log     func(string)

	sites map[string]*site
}

type site struct {
	rules []rule
	pause time.Duration
}

type rule struct {
	allow   bool
	pattern string
}

// Page is a page and the day it was read.
type Page struct {
	Body []byte
	Date string
}

func (w *Web) file(address string) string {
	u, err := url.Parse(address)
	host := "unknown"
	if err == nil {
		host = strings.ReplaceAll(u.Host, ":", "_")
	}
	return filepath.Join(w.Dir, host, fmt.Sprintf("%x", sha256.Sum256([]byte(address)))[:24])
}

// Get returns a page from the disk, or fetches it. A page that doesn't exist is remembered as well.
func (w *Web) Get(address string) (Page, error) {
	file := w.file(address)
	if info, err := os.Stat(file); err == nil {
		data, err := os.ReadFile(file)
		if err != nil {
			return Page{}, err
		}
		if len(data) == 0 {
			return Page{}, ErrMissing
		}
		return Page{data, info.ModTime().Format(time.DateOnly)}, nil
	}
	if w.Offline {
		return Page{}, ErrBudget
	}
	u, err := url.Parse(address)
	if err != nil {
		return Page{}, err
	}
	s, err := w.site(u)
	if err != nil {
		return Page{}, err
	}
	if !allowed(s.rules, u.RequestURI()) {
		return Page{}, fmt.Errorf("%w: robots.txt closes %s", ErrRefused, address)
	}
	if w.Budget == 0 || !w.Until.IsZero() && time.Now().After(w.Until) {
		return Page{}, ErrBudget
	}
	w.Budget--
	data, err := w.request(s, address)
	if err != nil && !errors.Is(err, ErrMissing) {
		return Page{}, err
	}
	if err := os.MkdirAll(filepath.Dir(file), 0o755); err != nil {
		return Page{}, err
	}
	// Written aside and renamed, so an interrupted run never leaves half a page behind.
	if err := os.WriteFile(file+".part", data, 0o644); err != nil {
		return Page{}, err
	}
	if err := os.Rename(file+".part", file); err != nil {
		return Page{}, err
	}
	if len(data) == 0 {
		return Page{}, ErrMissing
	}
	return Page{data, time.Now().Format(time.DateOnly)}, nil
}

// Fresh fetches a page that isn't worth keeping, such as a site's list of addresses.
func (w *Web) Fresh(address string) ([]byte, error) {
	u, err := url.Parse(address)
	if err != nil {
		return nil, err
	}
	s, err := w.site(u)
	if err != nil {
		return nil, err
	}
	if !allowed(s.rules, u.RequestURI()) {
		return nil, fmt.Errorf("%w: robots.txt closes %s", ErrRefused, address)
	}
	return w.request(s, address)
}

func (w *Web) site(u *url.URL) (*site, error) {
	if s := w.sites[u.Host]; s != nil {
		return s, nil
	}
	s := &site{pause: w.Pause}
	data, err := w.request(s, u.Scheme+"://"+u.Host+"/robots.txt")
	if err != nil && !errors.Is(err, ErrMissing) {
		return nil, err
	}
	rules, delay := parseRobots(string(data))
	s.rules, s.pause = rules, max(s.pause, delay)
	if w.sites == nil {
		w.sites = map[string]*site{}
	}
	w.sites[u.Host] = s
	return s, nil
}

// turn waits until it's our turn at the site. The lock is a file, so two runs at once still make one request at a time.
func (w *Web) turn(s *site, address string) (func(), error) {
	name := filepath.Dir(w.file(address)) + ".turn"
	if err := os.MkdirAll(filepath.Dir(name), 0o755); err != nil {
		return nil, err
	}
	f, err := os.OpenFile(name, os.O_CREATE|os.O_RDWR, 0o644)
	if err != nil {
		return nil, err
	}
	if err := syscall.Flock(int(f.Fd()), syscall.LOCK_EX); err != nil {
		f.Close()
		return nil, err
	}
	if last, err := io.ReadAll(f); err == nil {
		if t, err := time.Parse(time.RFC3339Nano, string(last)); err == nil {
			time.Sleep(time.Until(t.Add(s.pause)))
		}
	}
	return func() {
		f.Truncate(0)
		f.WriteAt([]byte(time.Now().Format(time.RFC3339Nano)), 0)
		f.Close()
	}, nil
}

func (w *Web) request(s *site, address string) ([]byte, error) {
	free, err := w.turn(s, address)
	if err != nil {
		return nil, err
	}
	defer free()
	// A refusal counts for later runs too, so a queue of them can't go on asking.
	no := filepath.Dir(w.file(address)) + ".refused"
	if why, err := os.ReadFile(no); err == nil {
		return nil, fmt.Errorf("%w: %s (remembered in %s)", ErrRefused, why, no)
	}
	req, err := http.NewRequest(http.MethodGet, address, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("User-Agent", userAgent)
	req.Header.Set("Locale", "en")
	if w.Log != nil {
		w.Log(address)
	}
	resp, err := w.Client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	switch resp.StatusCode {
	case http.StatusOK:
	case http.StatusNotFound, http.StatusGone:
		return nil, ErrMissing
	case http.StatusUnauthorized, http.StatusForbidden, http.StatusTooManyRequests, http.StatusServiceUnavailable:
		why := fmt.Sprintf("%s answered %d on %s", address, resp.StatusCode, time.Now().Format(time.DateOnly))
		if err := os.WriteFile(no, []byte(why), 0o644); err != nil {
			return nil, err
		}
		return nil, fmt.Errorf("%w: %s", ErrRefused, why)
	default:
		return nil, fmt.Errorf("%w: %s answered %d", ErrTrouble, address, resp.StatusCode)
	}
	return io.ReadAll(io.LimitReader(resp.Body, 64<<20))
}

// parseRobots returns the rules for everyone together with the ones for Claude, since that's who runs this, and the
// longest pause that either asks for. A content signal against AI input closes the site.
func parseRobots(text string) ([]rule, time.Duration) {
	var rules []rule
	var delay time.Duration
	if strings.HasPrefix(strings.TrimSpace(text), "<") {
		return nil, 0 // a web page in place of robots.txt
	}
	mine, inRules := false, false
	for line := range strings.Lines(text) {
		line, _, _ = strings.Cut(line, "#")
		key, value, ok := strings.Cut(line, ":")
		if !ok {
			continue
		}
		key, value = strings.ToLower(strings.TrimSpace(key)), strings.TrimSpace(value)
		if key == "user-agent" {
			if inRules {
				mine, inRules = false, false
			}
			agent := strings.ToLower(value)
			mine = mine || agent == "*" || strings.Contains(agent, "claude") || strings.Contains(agent, "anthropic")
			continue
		}
		if key == "sitemap" {
			continue
		}
		inRules = true
		if !mine {
			continue
		}
		switch key {
		case "disallow", "allow":
			if value != "" {
				rules = append(rules, rule{key == "allow", value})
			}
		case "crawl-delay":
			if n, err := strconv.ParseFloat(value, 64); err == nil {
				delay = max(delay, time.Duration(n*float64(time.Second)))
			}
		case "content-signal":
			if strings.Contains(strings.ReplaceAll(strings.ToLower(value), " ", ""), "ai-input=no") {
				rules = append(rules, rule{false, "/"})
			}
		}
	}
	return rules, delay
}

// allowed follows RFC 9309: the longest matching pattern wins. On a tie we stay out.
func allowed(rules []rule, path string) bool {
	best, ok := -1, true
	for _, r := range rules {
		if !matches(r.pattern, path) {
			continue
		}
		if len(r.pattern) > best || (len(r.pattern) == best && !r.allow) {
			best, ok = len(r.pattern), r.allow
		}
	}
	return ok
}

func matches(pattern, path string) bool {
	end := strings.HasSuffix(pattern, "$")
	parts := strings.Split(strings.TrimSuffix(pattern, "$"), "*")
	for i := range parts {
		parts[i] = regexp.QuoteMeta(parts[i])
	}
	expr := "^" + strings.Join(parts, ".*")
	if end {
		expr += "$"
	}
	return regexp.MustCompile(expr).MatchString(path)
}
