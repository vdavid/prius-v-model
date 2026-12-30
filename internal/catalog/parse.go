package catalog

import (
	"bytes"
	"fmt"
	"regexp"
	"slices"
	"strconv"
	"strings"

	"golang.org/x/net/html"
)

// Section is one of the catalog's groups, such as the cylinder block.
type Section struct{ ID, Name string }

// Figure is one exploded drawing. We keep where it is, and never the picture itself.
type Figure struct{ Key, From, To, Image string }

// Group is a kind of part, with the catalog's six-character code for it.
type Group struct{ Code, Name string }

// Line is one part number for one group, with when and where it was fitted.
type Line struct {
	ID       int
	Group    string
	Number   string
	Name     string
	From, To string
	Ended    bool
	Codes    []Code
	HasNote  bool
}

// Code is a condition printed next to a line, such as LHD.
type Code struct{ Code, Meaning string }

// Callout is a label on a drawing. When Listed is false, Code is a standard part's number that has no line of its own.
type Callout struct {
	Code       string
	Listed     bool
	X, Y, W, H float64
}

// Detail is what only a line's own page tells.
type Detail struct {
	Notes        []string
	ReplacedBy   []string // the chain, oldest first
	Replaces     []string
	ModelPeriod  string
	Destination  string
	Interchanges [][2]string // number, alternative
}

func classes(n *html.Node) []string { return strings.Fields(attr(n, "class")) }

func hasClass(n *html.Node, class string) bool {
	for _, c := range classes(n) {
		if c == class {
			return true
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

func all(root *html.Node, want func(*html.Node) bool) []*html.Node {
	var out []*html.Node
	for n := range root.Descendants() {
		if n.Type == html.ElementNode && want(n) {
			out = append(out, n)
		}
	}
	return out
}

func first(root *html.Node, want func(*html.Node) bool) *html.Node {
	for n := range root.Descendants() {
		if n.Type == html.ElementNode && want(n) {
			return n
		}
	}
	return nil
}

func tag(name string) func(*html.Node) bool {
	return func(n *html.Node) bool { return n.Data == name }
}

func class(name string) func(*html.Node) bool {
	return func(n *html.Node) bool { return hasClass(n, name) }
}

func text(n *html.Node) string {
	if n == nil {
		return ""
	}
	var b strings.Builder
	for d := range n.Descendants() {
		if d.Type == html.TextNode {
			b.WriteString(d.Data)
			b.WriteByte(' ')
		}
	}
	return strings.Join(strings.Fields(b.String()), " ")
}

func parse(page []byte) (*html.Node, error) { return html.Parse(bytes.NewReader(page)) }

func lastSegment(href string) string {
	href, _, _ = strings.Cut(href, "?")
	return href[strings.LastIndex(href, "/")+1:]
}

var span = regexp.MustCompile(`(\d{4}-\d{2})?\s*→\s*(\d{4}-\d{2})?`)

func period(s string) (from, to string) {
	m := span.FindStringSubmatch(s)
	if m == nil {
		return "", ""
	}
	return m[1], m[2]
}

var lineTotal = regexp.MustCompile(`([\d,]+) part lines`)

// ParseIndex reads the list of sections and how many lines the catalog says it has.
func ParseIndex(page []byte) ([]Section, int, error) {
	doc, err := parse(page)
	if err != nil {
		return nil, 0, err
	}
	var out []Section
	for _, a := range all(doc, func(n *html.Node) bool { return n.Data == "a" && strings.Contains(attr(n, "href"), "/s/") }) {
		out = append(out, Section{lastSegment(attr(a, "href")), text(first(a, class("tile-title")))})
	}
	if len(out) == 0 {
		return nil, 0, fmt.Errorf("no sections on the index page: did the site change?")
	}
	total := 0
	if m := lineTotal.FindStringSubmatch(text(doc)); m != nil {
		total, _ = strconv.Atoi(strings.ReplaceAll(m[1], ",", ""))
	}
	return out, total, nil
}

// ParseSection reads a section's drawings and groups.
func ParseSection(page []byte) ([]Figure, []Group, error) {
	doc, err := parse(page)
	if err != nil {
		return nil, nil, err
	}
	var figures []Figure
	var groups []Group
	for _, a := range all(doc, func(n *html.Node) bool { return n.Data == "a" && strings.Contains(attr(n, "href"), "/f/") }) {
		if !hasClass(a, "tile") {
			continue
		}
		f := Figure{Key: lastSegment(attr(a, "href"))}
		f.From, f.To = period(text(first(a, class("tile-meta"))))
		if img := first(a, tag("img")); img != nil {
			f.Image = attr(img, "src")
		}
		figures = append(figures, f)
	}
	for _, tr := range all(doc, tag("tr")) {
		cells := all(tr, tag("td"))
		link := first(tr, func(n *html.Node) bool { return n.Data == "a" && strings.Contains(attr(n, "href"), "/g/") })
		if len(cells) == 2 && link != nil {
			groups = append(groups, Group{lastSegment(attr(link, "href")), text(cells[1])})
		}
	}
	if len(groups) == 0 {
		return nil, nil, fmt.Errorf("no part groups on the section page")
	}
	return figures, groups, nil
}

// ParseLines reads the part lines of a drawing's page or a group's page. On a group's page the rows don't say which
// group they're in, so it's given.
func ParseLines(page []byte, group, name string) ([]Line, error) {
	doc, err := parse(page)
	if err != nil {
		return nil, err
	}
	var out []Line
	for _, tr := range all(doc, tag("tr")) {
		link := first(tr, func(n *html.Node) bool { return n.Data == "a" && strings.HasPrefix(attr(n, "href"), "/part/") })
		if link == nil {
			continue
		}
		id, err := strconv.Atoi(lastSegment(attr(link, "href")))
		if err != nil {
			return nil, fmt.Errorf("a line without a number: %w", err)
		}
		cells := all(tr, tag("td"))
		l := Line{ID: id, Group: group, Name: name, Number: text(link)}
		if pnc := attr(tr, "data-pnc"); pnc != "" {
			l.Group = pnc
			l.Name = text(cells[1])
			if when := text(first(cells[1], class("nowrap"))); when != "" {
				l.Name = strings.TrimSpace(strings.TrimSuffix(l.Name, when))
			}
		}
		l.HasNote = first(tr, class("chip-info")) != nil
		l.Ended = first(tr, class("chip-warn")) != nil
		for _, cell := range cells[1:] {
			if l.From == "" && l.To == "" && len(all(cell, class("chip-code"))) == 0 {
				l.From, l.To = period(text(cell))
			}
		}
		for _, chip := range all(tr, class("chip-code")) {
			l.Codes = append(l.Codes, Code{text(chip), attr(chip, "title")})
		}
		out = append(out, l)
	}
	return out, nil
}

// ParseCallouts reads the labels on a drawing: where each is, in percent of the picture, and what it points to.
func ParseCallouts(page []byte) ([]Callout, error) {
	doc, err := parse(page)
	if err != nil {
		return nil, err
	}
	var out []Callout
	for _, r := range all(doc, func(n *html.Node) bool { return n.Data == "rect" && hasClass(n, "hs") }) {
		c := Callout{Code: attr(r, "data-pnc"), Listed: true}
		if hasClass(r, "is-dead") || c.Code == "" {
			c.Code, _, _ = strings.Cut(text(first(r, tag("title"))), " ")
			c.Listed = false
		}
		for key, to := range map[string]*float64{"x": &c.X, "y": &c.Y, "width": &c.W, "height": &c.H} {
			*to, _ = strconv.ParseFloat(attr(r, key), 64)
		}
		out = append(out, c)
	}
	return out, nil
}

// ParseDetail reads a line's own page.
func ParseDetail(page []byte) (Detail, error) {
	var d Detail
	doc, err := parse(page)
	if err != nil {
		return d, err
	}
	if first(doc, tag("h1")) == nil {
		return d, fmt.Errorf("this isn't a part's page")
	}
	for _, box := range all(doc, class("notice")) {
		if strings.HasPrefix(text(box), "Fitting notes") {
			for _, p := range all(box, tag("p")) {
				d.Notes = append(d.Notes, text(p))
			}
		}
	}
	labels, values := all(doc, tag("dt")), all(doc, tag("dd"))
	for i, dt := range labels {
		if i >= len(values) {
			break
		}
		switch strings.TrimSpace(strings.TrimSuffix(text(dt), "†")) {
		case "Model period":
			d.ModelPeriod = text(values[i])
		case "Destination":
			d.Destination = text(values[i])
		}
	}
	for _, card := range all(doc, class("card")) {
		switch text(first(card, tag("h2"))) {
		case "Replacement history":
			// "Follow the number forward" and "Replaces" are two rows of chips. Only the second has a heading above it.
			replaces := false
			for _, n := range all(card, func(n *html.Node) bool { return n.Data == "h3" || hasClass(n, "chip") }) {
				number := text(n)
				switch {
				case n.Data == "h3":
					replaces = strings.HasPrefix(number, "Replaces")
				case replaces && !slices.Contains(d.Replaces, number):
					d.Replaces = append(d.Replaces, number)
				case !replaces:
					d.ReplacedBy = append(d.ReplacedBy, number)
				}
			}
			if len(d.ReplacedBy) > 0 {
				d.ReplacedBy = d.ReplacedBy[1:] // the chain starts with the number itself
			}
		case "Interchangeable numbers":
			for _, tr := range all(card, tag("tr")) {
				if td := all(tr, tag("td")); len(td) >= 2 {
					d.Interchanges = append(d.Interchanges, [2]string{text(td[0]), text(td[1])})
				}
			}
		}
	}
	return d, nil
}

// ParseTable reads every row of a page's tables, for the pages about the catalog as a whole.
func ParseTable(page []byte) ([][]string, error) {
	doc, err := parse(page)
	if err != nil {
		return nil, err
	}
	var out [][]string
	for _, tr := range all(doc, tag("tr")) {
		var row []string
		for _, c := range all(tr, func(n *html.Node) bool { return n.Data == "td" || n.Data == "th" }) {
			row = append(row, text(c))
		}
		if len(row) > 0 {
			out = append(out, row)
		}
	}
	return out, nil
}
