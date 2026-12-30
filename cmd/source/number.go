package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"time"

	_ "image/jpeg"

	"image"
)

const byNumber = "private/photos/by-number"

var (
	numberShape = regexp.MustCompile(`^[0-9A-Z]{5}-[0-9A-Z]{5}(-[0-9A-Z]{2})?$`)
	itemPicture = regexp.MustCompile(`/images/([A-Z]+)/(\d+)/(\d+)/`)
)

// numbered finds photos of used parts by Toyota number, and keeps them in private/photos/by-number/<number>/. It takes part ids too.
func numbered(wanted []string) error {
	ids, err := numbersOf("parts")
	if err != nil {
		return err
	}
	var bad error
	for _, one := range wanted {
		number := strings.ToUpper(one)
		if n, ok := ids[one]; ok {
			number = n
		}
		if !numberShape.MatchString(number) {
			return fmt.Errorf("%s is no part number, and no part in our list with one", one)
		}
		found, err := ofNumber(number)
		if err != nil {
			// A refusal counts for the whole site, so there's no point in going on.
			return errors.Join(bad, fmt.Errorf("%s: %w", number, err))
		}
		fmt.Printf("%s (%s): %d photos\n", number, one, found)
	}
	return bad
}

func ofNumber(number string) (int, error) {
	dir := filepath.Join(byNumber, number)
	if here, _ := filepath.Glob(filepath.Join(dir, "*.*")); len(here) > 0 {
		return len(slices.DeleteFunc(here, func(f string) bool { return strings.HasSuffix(f, ".txt") })), nil
	}
	page := "https://www.autoparts-24.com/oem/" + number + "/"
	u, err := url.Parse(page)
	if err != nil {
		return 0, err
	}
	data, err := permitted(u)
	if err != nil {
		return 0, err
	}
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return 0, err
	}
	items := itemsOf(pictures(string(data), u))
	count := 0
	// Three sellers are enough: the third one's photos seldom show another side.
	for i, item := range items[:min(3, len(items))] {
		shown := fmt.Sprintf("https://www.autoparts-24.com/item/%s/", strings.ReplaceAll(item, "/", "_"))
		one, err := url.Parse(shown)
		if err != nil {
			return count, err
		}
		html, err := permitted(one)
		if err != nil {
			return count, err
		}
		for k, link := range wantedPictures(pictures(string(html), one), item) {
			address, err := url.Parse(link)
			if err != nil {
				return count, err
			}
			data, err := permitted(address)
			if err != nil {
				return count, err
			}
			file := filepath.Join(dir, fmt.Sprintf("%c-%d.jpg", 'a'+i, k+1))
			if err := os.WriteFile(file, data, 0o644); err != nil {
				return count, err
			}
			if err := note(dir, filepath.Base(file), link, shown); err != nil {
				return count, err
			}
			if big(file) {
				count++
			} else if err := os.Remove(file); err != nil {
				return count, err
			}
		}
	}
	if count == 0 {
		// So that nobody asks again: nothing for sale today.
		return 0, note(dir, "none", page, "nothing for sale with a photo")
	}
	return count, nil
}

// wantedPictures are at most four big ones of an item.
func wantedPictures(links []string, item string) []string {
	out := wanted(links, "/"+item+"/")
	return out[:min(4, len(out))]
}

// itemsOf reads the things for sale off the pictures' addresses, each once: D/0041/1440403.
func itemsOf(links []string) []string {
	var out []string
	for _, link := range links {
		if m := itemPicture.FindStringSubmatch(link); m != nil {
			if id := strings.Join(m[1:], "/"); !slices.Contains(out, id) {
				out = append(out, id)
			}
		}
	}
	return out
}

func big(file string) bool {
	f, err := os.Open(file)
	if err != nil {
		return false
	}
	defer f.Close()
	c, _, err := image.DecodeConfig(f)
	return err == nil && max(c.Width, c.Height) >= 600
}

func note(dir, name, address, page string) error {
	f, err := os.OpenFile(filepath.Join(dir, "sources.txt"), os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o644)
	if err != nil {
		return err
	}
	defer f.Close()
	_, err = fmt.Fprintf(f, "%s\t%s\t%s\t%s\n", name, time.Now().Format(time.DateOnly), address, page)
	return err
}

// numbersOf reads each part's number from the list.
func numbersOf(dir string) (map[string]string, error) {
	files, _ := filepath.Glob(filepath.Join(dir, "*.json"))
	out := map[string]string{}
	for _, file := range files {
		data, err := os.ReadFile(file)
		if err != nil {
			return nil, err
		}
		var system struct {
			Assemblies []struct {
				Parts []struct {
					ID         string `json:"id"`
					PartNumber struct {
						Value string `json:"value"`
					} `json:"part_number"`
				} `json:"parts"`
			} `json:"assemblies"`
		}
		if json.Unmarshal(data, &system) != nil {
			continue // the couplings are a list
		}
		for _, a := range system.Assemblies {
			for _, p := range a.Parts {
				if p.PartNumber.Value != "" {
					out[p.ID] = p.PartNumber.Value
				}
			}
		}
	}
	return out, nil
}
