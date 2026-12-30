package sizes

import (
	"encoding/json"
	"fmt"
	"net/url"
	"regexp"
	"slices"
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
	carparts  = "https://carparts247.co.uk"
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
	disc, spring := false, strings.Contains(strings.ToLower(it.Title), "coil spring")
	for _, p := range it.Props {
		disc = disc || p.Name == "disc_thickness" || p.Name == "brake_disc_type"
	}
	for i, p := range it.Props {
		switch {
		case it.Source == "febest" && (p.Name == "width" || p.Name == "height" || p.Name == "depth"):
			// The box around the part, or around its packaging, so it can't be compared with others' sizes.
			it.Props[i].Name = "box_" + p.Name
		case spring && (strings.HasPrefix(p.Name, "thickness") || strings.HasPrefix(p.Name, "outer_diameter")) && len(p.Nums) == 1 && p.Nums[0] < 30:
			it.Props[i].Name = "wire_diameter" // some call it the thickness, some the second diameter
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

// linkedData returns the page's schema.org blocks, which shops publish for machines.
func linkedData(data []byte) ([]json.RawMessage, error) {
	doc, err := html.Parse(strings.NewReader(string(data)))
	if err != nil {
		return nil, err
	}
	var out []json.RawMessage
	for n := range doc.Descendants() {
		if n.Type == html.ElementNode && n.Data == "script" && attr(n, "type") == "application/ld+json" && n.FirstChild != nil {
			out = append(out, json.RawMessage(n.FirstChild.Data))
		}
	}
	return out, nil
}

// parseCarpartsList reads carparts247.co.uk's page for a Toyota number: the addresses of the parts that replace it.
func parseCarpartsList(data []byte) ([]string, error) {
	blocks, err := linkedData(data)
	if err != nil {
		return nil, err
	}
	var out []string
	known := false
	for _, b := range blocks {
		var page struct {
			Graph []struct {
				Type            any `json:"@type"`
				ItemListElement []struct{ Item struct{ URL string } }
			} `json:"@graph"`
		}
		if json.Unmarshal(b, &page) != nil {
			continue // a block about something else, in another shape
		}
		for _, g := range page.Graph {
			known = true
			if g.Type != "ItemList" {
				continue
			}
			for _, e := range g.ItemListElement {
				if strings.HasPrefix(e.Item.URL, carparts+"/") {
					out = append(out, e.Item.URL)
				}
			}
		}
	}
	if !known {
		return nil, fmt.Errorf("carparts247: no list on the page for a number, so its layout changed")
	}
	return out, nil
}

var carpartsProduct = regexp.MustCompile(`"url":"(https://carparts247\.co\.uk/[a-z0-9-]+-\d+\.html)"`)

var carpartsCard = regexp.MustCompile(`<a href="(/[a-z0-9-]+-\d+\.html)">`)

// parseCarpartsKind reads the shop's list of one kind of part for one model. Only the first page has it as data. On the
// later ones, the parts' links are the ones without a class.
func parseCarpartsKind(data []byte) ([]string, error) {
	blocks, err := linkedData(data)
	if err != nil {
		return nil, err
	}
	for _, b := range blocks {
		if !strings.Contains(string(b), `"CollectionPage"`) {
			continue
		}
		var out []string
		for _, m := range carpartsProduct.FindAllStringSubmatch(string(b), -1) {
			out = append(out, m[1])
		}
		return out, nil
	}
	if strings.Contains(string(data), `class="s3l-kempty"`) {
		return nil, nil // the kind is there, with no part in it
	}
	if strings.Contains(string(data), "data-s3-page=") {
		var out []string
		for _, m := range carpartsCard.FindAllStringSubmatch(string(data), -1) {
			if u := carparts + m[1]; !slices.Contains(out, u) {
				out = append(out, u)
			}
		}
		if len(out) > 0 {
			return out, nil
		}
	}
	return nil, fmt.Errorf("carparts247: no list on the page for a kind of part, so its layout changed")
}

// parseCarparts reads a part's page of carparts247.co.uk, which passes on what the makers publish. It also says if the
// maker lists the part for this model.
func parseCarparts(data []byte, address, date string) (Item, error) {
	blocks, err := linkedData(data)
	if err != nil {
		return Item{}, err
	}
	it := Item{Source: "carparts247", URL: address, Date: date}
	for _, b := range blocks {
		var part struct {
			Type               any `json:"@type"`
			Name, MPN          string
			Brand              struct{ Name string }
			AdditionalProperty []struct{ Name, Value string }
			Identifier         []struct{ Name, Value string }
			Fits               []struct {
				Type any `json:"@type"`
				Name string
			} `json:"isAccessoryOrSparePartFor"`
		}
		if json.Unmarshal(b, &part) != nil || part.Type != "Product" || part.MPN == "" {
			continue
		}
		it.Number, it.Maker, it.Title = part.MPN, strings.ToUpper(part.Brand.Name), part.Name
		for _, r := range part.Identifier {
			if maker, ok := strings.CutSuffix(r.Name, " OEM"); ok {
				it.Refs = append(it.Refs, Ref{strings.ToUpper(maker), r.Value})
			}
		}
		for _, p := range part.AdditionalProperty {
			if p.Name == "Brand" || p.Name == "Category" {
				continue
			}
			value := p.Value
			if m := unitAtEnd.FindStringSubmatch(p.Name); m != nil {
				value = strings.TrimSuffix(value, " "+m[1]) // the unit is there twice
			}
			it.Props = append(it.Props, Normalize(p.Name, value))
		}
		fits := "not listed"
		for _, f := range part.Fits {
			if f.Type == "Vehicle" && strings.Contains(strings.ToUpper(f.Name), "PRIUS PLUS") {
				fits = "yes"
			}
		}
		it.Props = append(it.Props, Normalize("Fits Prius Plus", fits))
	}
	if it.Number == "" {
		return it, fmt.Errorf("%s: no part number on the page, so its layout changed", address)
	}
	// Other makers' numbers for the same part, which lead to more pages elsewhere.
	doc, err := html.Parse(strings.NewReader(string(data)))
	if err != nil {
		return it, err
	}
	for n := range doc.Descendants() {
		if n.Data != "ul" || !has(n, "class", "s3p-eql") {
			continue
		}
		for li := range n.ChildNodes() {
			var maker, number string
			for d := range li.Descendants() {
				switch {
				case d.Data == "b" && d.Type == html.ElementNode:
					maker = strings.ToUpper(text(d))
				case has(d, "class", "s3p-mono"):
					number = text(d)
				}
			}
			if maker != "" && number != "" {
				it.Refs = append(it.Refs, Ref{maker, number})
			}
		}
	}
	it.settle()
	return it, nil
}

var shopItem = regexp.MustCompile(`https://www\.ws-autoteile\.com/en/i\d+/[a-z0-9-]+`)
