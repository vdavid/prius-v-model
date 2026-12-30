// Package catalog fetches the public pages of a parts catalog, slowly and once, and turns them into a private SQLite database.
package catalog

import (
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"time"
)

// MinPause is the shortest time between two requests. The site is a small one, and nothing here is in a hurry.
const MinPause = 2 * time.Second

// ErrBlocked means that the site refuses us. Stop there: never retry another way.
var ErrBlocked = errors.New("the site refuses automated reading, so stop here")

// Fetcher reads pages through a cache on disk, one request at a time.
type Fetcher struct {
	Base   string // scheme and host, without a slash at the end
	Dir    string // where the pages are kept
	Pause  time.Duration
	Budget int // how many requests this run may make; below zero means no limit
	Client *http.Client
	Log    func(string)

	last     time.Time
	robots   []string
	asked    bool
	Requests int
}

// ErrBudget means that this run made as many requests as it may. Run it again to go on.
var ErrBudget = errors.New("this run's requests are used up")

func (f *Fetcher) file(path string) string {
	name := strings.NewReplacer("/", "__", "?", "_", "&", "_").Replace(strings.Trim(path, "/"))
	if strings.HasSuffix(name, ".png") {
		name = name[strings.LastIndex(name, "__")+2:]
	}
	if !strings.Contains(name, ".") {
		name += ".html"
	}
	return filepath.Join(f.Dir, name)
}

// Cached says if the page is on disk.
func (f *Fetcher) Cached(path string) bool {
	_, err := os.Stat(f.file(path))
	return err == nil
}

// Get returns a page from the disk, or fetches it.
func (f *Fetcher) Get(path string) ([]byte, error) {
	if data, err := os.ReadFile(f.file(path)); err == nil {
		return data, nil
	}
	if !f.asked {
		if err := f.readRobots(); err != nil {
			return nil, err
		}
	}
	if disallowed(f.robots, path) {
		return nil, fmt.Errorf("%w: robots.txt disallows %s", ErrBlocked, path)
	}
	if f.Budget == 0 {
		return nil, ErrBudget
	}
	f.Budget--
	data, err := f.request(path)
	if err != nil {
		return nil, err
	}
	if err := os.MkdirAll(f.Dir, 0o755); err != nil {
		return nil, err
	}
	// Written aside and renamed, so an interrupted run never leaves half a page behind.
	tmp := f.file(path) + ".part"
	if err := os.WriteFile(tmp, data, 0o644); err != nil {
		return nil, err
	}
	return data, os.Rename(tmp, f.file(path))
}

func (f *Fetcher) readRobots() error {
	data, err := f.request("/robots.txt")
	var status statusError
	if errors.As(err, &status) && status == http.StatusNotFound {
		data, err = nil, nil
	}
	if err != nil {
		return err
	}
	f.robots, f.asked = robotsDisallow(string(data)), true
	return nil
}

type statusError int

func (s statusError) Error() string { return fmt.Sprintf("the site answered %d", int(s)) }

func (f *Fetcher) request(path string) ([]byte, error) {
	pause := max(f.Pause, MinPause)
	if strings.HasPrefix(f.Base, "http://127.0.0.1") {
		pause = f.Pause // tests
	}
	time.Sleep(time.Until(f.last.Add(pause)))
	defer func() { f.last = time.Now() }()
	req, err := http.NewRequest(http.MethodGet, f.Base+path, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("User-Agent", "parts-list-import/1.0 (private use, one slow request at a time)")
	f.Requests++
	if f.Log != nil {
		f.Log(path)
	}
	resp, err := f.Client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	switch resp.StatusCode {
	case http.StatusOK:
	case http.StatusUnauthorized, http.StatusForbidden, http.StatusTooManyRequests, http.StatusServiceUnavailable:
		return nil, fmt.Errorf("%w: %s answered %d", ErrBlocked, path, resp.StatusCode)
	default:
		return nil, fmt.Errorf("%s: %w", path, statusError(resp.StatusCode))
	}
	if resp.Request.URL.Host != mustHost(f.Base) {
		return nil, fmt.Errorf("%w: %s led to another site, %s", ErrBlocked, path, resp.Request.URL.Host)
	}
	return io.ReadAll(io.LimitReader(resp.Body, 32<<20))
}

func mustHost(base string) string {
	u, err := url.Parse(base)
	if err != nil {
		return ""
	}
	return u.Host
}

// robotsDisallow collects the paths that are closed to everyone. A content signal that says no to AI input closes the
// whole site: agents read what we import.
func robotsDisallow(text string) []string {
	var out []string
	mine, inRules := false, false
	for line := range strings.Lines(text) {
		line, _, _ = strings.Cut(line, "#")
		key, value, ok := strings.Cut(line, ":")
		if !ok {
			continue
		}
		key, value = strings.ToLower(strings.TrimSpace(key)), strings.TrimSpace(value)
		switch key {
		case "user-agent":
			if inRules {
				mine, inRules = false, false
			}
			mine = mine || value == "*"
		case "disallow":
			inRules = true
			if mine && value != "" {
				out = append(out, value)
			}
		case "content-signal":
			inRules = true
			if mine && strings.Contains(strings.ReplaceAll(strings.ToLower(value), " ", ""), "ai-input=no") {
				out = append(out, "/")
			}
		default:
			inRules = true
		}
	}
	return out
}

func disallowed(rules []string, path string) bool {
	for _, rule := range rules {
		// A pattern counts up to its first wildcard, which errs on the side of staying out.
		prefix, _, _ := strings.Cut(rule, "*")
		if strings.HasPrefix(path, strings.TrimSuffix(prefix, "$")) {
			return true
		}
	}
	return false
}
