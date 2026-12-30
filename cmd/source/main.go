// Command source keeps the technical documents behind docs/measurements/: it fetches one politely, and searches them all by page.
package main

import (
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"time"
)

const usage = `Usage, from the repo's root:
  go run ./cmd/source fetch <id> <url>       fetches a PDF or page once into private/sources/<id>/, if robots.txt allows it
  go run ./cmd/source find <regexp> [id]     every matching line, with the source and the PDF page (not the printed number)
  go run ./cmd/source text <id> <page>       one page's text
  go run ./cmd/source look <id> <page>       draws one page, for tables and figures that the text garbles
  go run ./cmd/source photo <assembly> <name> <image-url> [page-url]
                                             fetches a photo once into private/photos/<assembly>/, and notes where it's from
  go run ./cmd/source photos <assembly> <name> <page-url> <part of the pictures' addresses>
                                             fetches all big pictures of one thing for sale, as <name>-1, <name>-2, …
  go run ./cmd/source number <number or part id> …
                                             finds photos of used parts by Toyota number, into private/photos/by-number/<number>/
  go run ./cmd/source weights [-for 9m] [number or part id] …
                                             a dealer's weight for each number of this car, into private/sizes/weights/found.tsv
  go run ./cmd/source images <page-url>      lists a page's pictures, for photo
Needs pdftotext and pdftoppm (Homebrew's poppler).
`

const root = "private/sources"

var idShape = regexp.MustCompile(`^[a-z0-9-]+$`)

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, "source:", err)
		os.Exit(1)
	}
}

func run(args []string) error {
	if len(args) > 0 && args[0] == "weights" {
		return weights(args[1:])
	}
	if len(args) < 2 {
		return errors.New("\n" + usage)
	}
	switch {
	case args[0] == "number":
		return numbered(args[1:])
	case args[0] == "fetch" && len(args) == 3:
		return fetch(args[1], args[2])
	case args[0] == "photo" && (len(args) == 4 || len(args) == 5):
		return photo(args[1], args[2], args[3], strings.Join(args[4:], ""))
	case args[0] == "photos" && len(args) == 5:
		return photos(args[1], args[2], args[3], args[4])
	case args[0] == "images" && len(args) == 2:
		return images(args[1])
	case args[0] == "find":
		id := "*"
		if len(args) > 2 {
			id = args[2]
		}
		return find(args[1], id)
	case args[0] == "text" && len(args) == 3:
		pages, err := pagesOf(filepath.Join(root, args[1], "text.txt"))
		if err != nil {
			return err
		}
		n, err := strconv.Atoi(args[2])
		if err != nil || n < 1 || n > len(pages) {
			return fmt.Errorf("%s has pages 1 to %d", args[1], len(pages))
		}
		fmt.Println(pages[n-1])
		return nil
	case args[0] == "look" && len(args) == 3:
		pdf := filepath.Join(root, args[1], "document.pdf")
		out := filepath.Join(root, args[1], "page-"+args[2])
		if err := command("pdftoppm", "-f", args[2], "-l", args[2], "-r", "130", "-png", "-singlefile", pdf, out); err != nil {
			return err
		}
		fmt.Println(out + ".png")
		return nil
	}
	return errors.New("\n" + usage)
}

func fetch(id, address string) error {
	if !idShape.MatchString(id) {
		return errors.New("an id has lowercase letters, digits, and dashes")
	}
	u, err := url.Parse(address)
	if err != nil {
		return err
	}
	dir := filepath.Join(root, id)
	if _, err := os.Stat(filepath.Join(dir, "text.txt")); err == nil {
		fmt.Println(id, "is here already")
		return nil
	}
	data, err := permitted(u)
	if err != nil {
		return err
	}
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return err
	}
	name := "document.html"
	if strings.HasPrefix(string(data), "%PDF") {
		name = "document.pdf"
	}
	file, text := filepath.Join(dir, name), filepath.Join(dir, "text.txt")
	if err := os.WriteFile(file, data, 0o644); err != nil {
		return err
	}
	if err := os.WriteFile(filepath.Join(dir, "url.txt"), []byte(address+"\n"+time.Now().Format(time.DateOnly)+"\n"), 0o644); err != nil {
		return err
	}
	if name == "document.pdf" {
		err = command("pdftotext", "-layout", file, text)
	} else {
		err = os.WriteFile(text, []byte(plain(string(data))), 0o644)
	}
	if err != nil {
		return err
	}
	pages, err := pagesOf(text)
	if err != nil {
		return err
	}
	fmt.Printf("%s: %s, %d bytes, %d pages\n", id, name, len(data), len(pages))
	return nil
}

// permitted fetches one address if robots.txt allows it, and never tries another way when a site says no.
func permitted(u *url.URL) ([]byte, error) {
	robots, status, err := get(u.Scheme + "://" + u.Host + "/robots.txt")
	if err != nil {
		return nil, err
	}
	switch {
	case status == http.StatusOK:
	case status == http.StatusNotFound || status == http.StatusGone:
		robots = nil // no rules
	case status == http.StatusUnauthorized || status == http.StatusForbidden:
		return nil, fmt.Errorf("robots.txt answered %d, so stay out. RFC 9309 would allow it, and we don't: never try another way", status)
	default:
		return nil, fmt.Errorf("robots.txt answered %d, so try later", status)
	}
	if !allowed(string(robots), u.RequestURI()) {
		return nil, errors.New("robots.txt closes this address, so leave it")
	}
	time.Sleep(2 * time.Second)
	data, status, err := get(u.String())
	if err != nil {
		return nil, err
	}
	if status != http.StatusOK {
		return nil, fmt.Errorf("the site answered %d. If it's 401, 403, or 429, it doesn't want us: never try another way", status)
	}
	return data, nil
}

func get(address string) ([]byte, int, error) {
	req, err := http.NewRequest(http.MethodGet, address, nil)
	if err != nil {
		return nil, 0, err
	}
	req.Header.Set("User-Agent", "source-fetch/1.0 (private use, one document at a time)")
	// Toyota's techinfo sends about 10 KB a second.
	resp, err := (&http.Client{Timeout: 9 * time.Minute}).Do(req)
	if err != nil {
		return nil, 0, err
	}
	defer resp.Body.Close()
	data, err := io.ReadAll(io.LimitReader(resp.Body, 100<<20))
	return data, resp.StatusCode, err
}

var (
	unseen = regexp.MustCompile(`(?is)<(script|style)\b.*?</(script|style)>`)
	rowEnd = regexp.MustCompile(`(?i)</(tr|p|div|li|h\d)>|<br\s*/?>`)
	tag    = regexp.MustCompile(`(?s)<[^>]*>`)
	blank  = regexp.MustCompile(`[ \t\r]*\n\s*`)
)

// plain is only good enough to search in.
func plain(html string) string {
	html = strings.ReplaceAll(unseen.ReplaceAllString(html, ""), "\n", " ")
	html = tag.ReplaceAllString(rowEnd.ReplaceAllString(html, "\n"), " ")
	return blank.ReplaceAllString(strings.NewReplacer("&nbsp;", " ", "&amp;", "&").Replace(html), "\n")
}

func pagesOf(file string) ([]string, error) {
	data, err := os.ReadFile(file)
	if err != nil {
		return nil, err
	}
	return strings.Split(strings.TrimSuffix(string(data), "\f"), "\f"), nil
}

func find(pattern, id string) error {
	re, err := regexp.Compile("(?i)" + pattern)
	if err != nil {
		return err
	}
	files, err := filepath.Glob(filepath.Join(root, id, "text.txt"))
	if err != nil {
		return err
	}
	for _, file := range files {
		pages, err := pagesOf(file)
		if err != nil {
			return err
		}
		for i, page := range pages {
			for line := range strings.Lines(page) {
				if re.MatchString(line) {
					fmt.Printf("%s p%d: %s\n", filepath.Base(filepath.Dir(file)), i+1, strings.Join(strings.Fields(line), " "))
				}
			}
		}
	}
	return nil
}

func command(name string, args ...string) error {
	out, err := exec.Command(name, args...).CombinedOutput()
	if err != nil {
		return fmt.Errorf("%s: %w: %s", name, err, out)
	}
	return nil
}
