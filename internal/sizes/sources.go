package sizes

import (
	"encoding/json"
	"fmt"
	"net/url"
	"regexp"
	"strings"

	"golang.org/x/net/html"
)

// Item is one maker's part on one page.
type Item struct {
	Source string // the site
	URL    string
	Maker  string
	Number string
	Title  string
	Date   string
	Refs   []Ref // the numbers it replaces, or that replace it
	Props  []Prop
}

// Ref is another maker's number for the same part.
type Ref struct{ Maker, Number string }

const (
	febestAPI = "https://catalog.febest.eu/api/v3/articles/strict-search?value="
	shop      = "https://www.ws-autoteile.com"
	quaro     = "https://quaro.eu"
	brembo    = "https://www.bremboparts.com"
	// What Brembo lists for this very car.
	bremboCar = brembo + "/europe/en/catalogue/toyota-prius-plus-w4-1-8-hybrid-zvw40w-zvw41w/000010538-1"
)

// parseFebest reads the maker's own answer to a part number.
func parseFebest(data []byte, date string) ([]Item, error) {
	var found []struct {
		Name, Description string
		Analogues         []struct{ Name, Brand string }
		Attributes        []struct{ Name, Value string }
	}
	if err := json.Unmarshal(data, &found); err != nil {
		return nil, fmt.Errorf("febest: %w", err)
	}
	var out []Item
	for _, f := range found {
		it := Item{Source: "febest", URL: "https://catalog.febest.eu/en/articles/" + url.PathEscape(f.Name),
			Maker: "FEBEST", Number: f.Name, Title: f.Description, Date: date}
		for _, a := range f.Analogues {
			it.Refs = append(it.Refs, Ref{strings.ToUpper(a.Brand), a.Name})
		}
		for _, a := range f.Attributes {
			it.Props = append(it.Props, Normalize(a.Name, a.Value))
		}
		it.settle()
		out = append(out, it)
	}
	return out, nil
}

// settle renames sizes whose meaning depends on the source or the kind of part.
func (it *Item) settle() {
	disc := false
	for _, p := range it.Props {
		disc = disc || p.Name == "disc_thickness" || p.Name == "brake_disc_type"
	}
	for i, p := range it.Props {
		switch {
		case it.Source == "febest" && (p.Name == "width" || p.Name == "height" || p.Name == "depth"):
			// The box around the part, or around its packaging, so it can't be compared with others' sizes.
			it.Props[i].Name = "box_" + p.Name
		case disc && it.Source == "brembo" && p.Name == "thickness":
			it.Props[i].Name = "disc_thickness"
		case disc && p.Name == "thickness":
			it.Props[i].Name = "height" // febi's word for a brake disc's height
		case disc && (p.Name == "hub_diameter" || p.Name == "wheel_hub_diameter"):
			it.Props[i].Name = "center_bore"
		}
	}
}

func has(n *html.Node, key, word string) bool {
	for _, a := range n.Attr {
		if a.Key == key {
			for _, w := range strings.Fields(a.Val) {
				if w == word {
					return true
				}
			}
		}
	}
	return false
}

func attr(n *html.Node, key string) string {
	for _, a := range n.Attr {
		if a.Key == key {
			return a.Val
		}
	}
	return ""
}

func text(n *html.Node) string {
	var b strings.Builder
	for d := range n.Descendants() {
		if d.Type == html.TextNode {
			b.WriteString(d.Data + " ")
		}
	}
	return strings.Join(strings.Fields(b.String()), " ")
}

func nextElement(n *html.Node) *html.Node {
	for s := n.NextSibling; s != nil; s = s.NextSibling {
		if s.Type == html.ElementNode {
			return s
		}
	}
	return nil
}

// parseShop reads a page of ws-autoteile.com, which passes on what the makers publish.
func parseShop(data []byte, address, date string) (Item, error) {
	doc, err := html.Parse(strings.NewReader(string(data)))
	if err != nil {
		return Item{}, err
	}
	it := Item{Source: "ws-autoteile", URL: address, Date: date}
	for n := range doc.Descendants() {
		if n.Type != html.ElementNode {
			continue
		}
		switch {
		case n.Data == "meta" && attr(n, "itemprop") == "mpn" && it.Number == "":
			it.Number = attr(n, "content")
		case n.Data == "meta" && attr(n, "itemprop") == "brand" && it.Maker == "":
			it.Maker = strings.ToUpper(attr(n, "content"))
		case n.Data == "h1" && it.Title == "":
			it.Title = text(n)
		case has(n, "class", "name-col"):
			if v := nextElement(n); v != nil && has(v, "class", "value-col") {
				it.Props = append(it.Props, Normalize(text(n), text(v)))
			}
		case attr(n, "id") == "detail-reference-number":
			seen := map[string]bool{}
			for li := range n.Descendants() {
				if li.Data != "li" {
					continue
				}
				maker, numbers, ok := strings.Cut(text(li), " - ")
				first, _, _ := strings.Cut(numbers, " / ")
				if key := maker + Plain(first); ok && !seen[key] {
					seen[key] = true
					it.Refs = append(it.Refs, Ref{strings.ToUpper(maker), first})
				}
			}
		}
	}
	if it.Number == "" {
		return it, fmt.Errorf("%s: no part number on the page, so its layout changed", address)
	}
	it.settle()
	return it, nil
}

// parseQuaro reads a page of the maker quaro.eu: rows of two columns.
func parseQuaro(data []byte, address, date string) (Item, error) {
	doc, err := html.Parse(strings.NewReader(string(data)))
	if err != nil {
		return Item{}, err
	}
	it := Item{Source: "quaro", URL: address, Maker: "QUARO", Date: date}
	for n := range doc.Descendants() {
		if n.Type != html.ElementNode {
			continue
		}
		if n.Data == "h1" && it.Title == "" {
			it.Title = text(n)
		}
		if n.Data != "div" || !has(n, "class", "col-md-5") || !has(n, "class", "ps-8") {
			continue
		}
		v := nextElement(n)
		if v == nil {
			continue
		}
		name, value := text(n), text(v)
		switch name {
		case "Product Code", "Product Number":
			it.Number = value
		case "OE Numbers":
			for _, s := range strings.Split(value, ",") {
				it.Refs = append(it.Refs, Ref{"TOYOTA", strings.TrimSpace(s)})
			}
		case "Replacements", "EAN Code":
		default:
			it.Props = append(it.Props, Normalize(name, value))
		}
	}
	if it.Number == "" {
		return it, fmt.Errorf("%s: no part number on the page, so its layout changed", address)
	}
	it.settle()
	return it, nil
}

var bremboLink = regexp.MustCompile(`/europe/en/catalogue/([a-z]+/[A-Z0-9_-]+)"`)

// parseBremboCar lists the parts on Brembo's page for this car: the plain code to the page's address. The address is of
// the version that Brembo publishes for AI assistants.
func parseBremboCar(data []byte) map[string]string {
	out := map[string]string{}
	for _, m := range bremboLink.FindAllStringSubmatch(string(data), -1) {
		out[Plain(m[1][strings.Index(m[1], "/")+1:])] = brembo + "/europe/en/markdown/catalogue/" + m[1]
	}
	return out
}

// parseBrembo reads a part's page. It doesn't name Toyota's numbers.
func parseBrembo(data []byte, address, date string) (Item, error) {
	it := Item{Source: "brembo", URL: strings.Replace(address, "/markdown", "", 1), Maker: "BREMBO", Date: date}
	for line := range strings.Lines(string(data)) {
		line = strings.TrimSpace(line)
		if t, ok := strings.CutPrefix(line, "# "); ok && it.Title == "" {
			it.Title = strings.Join(strings.Fields(t), " ")
		}
		if v, ok := strings.CutPrefix(line, "- **Product code:** "); ok {
			it.Number = v
		}
		cells := strings.Split(strings.Trim(line, "|"), "|")
		if !strings.HasPrefix(line, "|") || len(cells) != 2 || strings.HasPrefix(cells[0], "---") {
			continue
		}
		name, value := strings.TrimSpace(cells[0]), strings.TrimSpace(cells[1])
		if v, ok := strings.CutSuffix(value, " mm"); ok {
			name, value = name+" [mm]", v
		}
		if name != "Feature" {
			it.Props = append(it.Props, Normalize(name, value))
		}
	}
	if it.Number == "" {
		return it, fmt.Errorf("%s: no part number on the page, so its layout changed", address)
	}
	it.settle()
	return it, nil
}

var shopItem = regexp.MustCompile(`https://www\.ws-autoteile\.com/en/i\d+/[a-z0-9-]+`)
