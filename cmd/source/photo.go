package main

import (
	"errors"
	"fmt"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

var kinds = map[string]string{"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}

// photo keeps someone's picture for looking and fitting. private/ is never in git, and only our numbers leave it.
func photo(assembly, name, address, page string) error {
	if !idShape.MatchString(assembly) || !idShape.MatchString(name) {
		return errors.New("an assembly and a name have lowercase letters, digits, and dashes")
	}
	u, err := url.Parse(address)
	if err != nil {
		return err
	}
	dir := filepath.Join("private/photos", assembly)
	if here, _ := filepath.Glob(filepath.Join(dir, name+".*")); len(here) > 0 {
		fmt.Println(here[0], "is here already")
		return nil
	}
	data, err := permitted(u)
	if err != nil {
		return err
	}
	ending, ok := kinds[http.DetectContentType(data)]
	if !ok {
		return fmt.Errorf("that's %s, not a photo", http.DetectContentType(data))
	}
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return err
	}
	file := filepath.Join(dir, name+ending)
	if err := os.WriteFile(file, data, 0o644); err != nil {
		return err
	}
	notes, err := os.OpenFile(filepath.Join(dir, "sources.txt"), os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o644)
	if err != nil {
		return err
	}
	defer notes.Close()
	if _, err := fmt.Fprintf(notes, "%s%s\t%s\t%s\t%s\n", name, ending, time.Now().Format(time.DateOnly), address, page); err != nil {
		return err
	}
	fmt.Println(file)
	return nil
}

var picture = regexp.MustCompile(`(?i)[^"'\s(,=]+\.(?:jpe?g|png|webp)`)

func images(page string) error {
	u, err := url.Parse(page)
	if err != nil {
		return err
	}
	data, err := permitted(u)
	if err != nil {
		return err
	}
	for _, link := range pictures(string(data), u) {
		fmt.Println(link)
	}
	return nil
}

// pictures are the addresses of a page's images, each once.
func pictures(html string, page *url.URL) []string {
	var out []string
	seen := map[string]bool{}
	for _, link := range picture.FindAllString(strings.ReplaceAll(html, `\/`, "/"), -1) {
		if u, err := page.Parse(link); err == nil && !seen[u.String()] {
			seen[u.String()] = true
			out = append(out, u.String())
		}
	}
	return out
}

// photos fetches all the pictures of one thing for sale, as <name>-1, <name>-2, and so on. `only` is what their addresses
// have in common, since a shop's page also shows other things. Small copies ("preview", "thumb") are left out.
func photos(assembly, name, page, only string) error {
	u, err := url.Parse(page)
	if err != nil {
		return err
	}
	if here, _ := filepath.Glob(filepath.Join("private/photos", assembly, name+"-1.*")); len(here) > 0 {
		fmt.Println(here[0], "is here already")
		return nil
	}
	data, err := permitted(u)
	if err != nil {
		return err
	}
	links := wanted(pictures(string(data), u), only)
	if len(links) == 0 {
		return fmt.Errorf("no picture with %q in its address on %s", only, page)
	}
	for i, link := range links {
		if err := photo(assembly, fmt.Sprintf("%s-%d", name, i+1), link, page); err != nil {
			return err
		}
	}
	return nil
}

func wanted(links []string, only string) []string {
	var out []string
	for _, link := range links {
		if strings.Contains(link, only) && !strings.Contains(link, "preview") && !strings.Contains(link, "thumb") {
			out = append(out, link)
		}
	}
	return out
}
