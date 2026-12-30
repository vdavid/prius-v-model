// Package frame reads and checks frame/points.json, the hard points that every assembly is placed by.
package frame

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
)

// Triple is a place or its error in millimeters: to the car's left, up, and to the front. nil is unknown.
type Triple [3]*float64

type Region struct {
	Name     string   `json:"name"`
	Sections []string `json:"sections"`
}

type Other struct {
	At     Triple `json:"at"`
	Source string `json:"source"`
	Why    string `json:"why"`
}

type Point struct {
	ID     string      `json:"id"`
	Region string      `json:"region"`
	What   string      `json:"what"`
	At     Triple      `json:"at"`
	Error  Triple      `json:"error"`
	Mirror bool        `json:"mirror"`
	Axis   *[3]float64 `json:"axis"`
	Basis  string      `json:"basis"`
	Source string      `json:"source"`
	Why    string      `json:"why"`
	Also   []Other     `json:"also"`
}

// Link is a distance between two points that a source gives, whatever the points' own errors are.
type Link struct {
	A      string  `json:"a"`
	B      string  `json:"b"`
	MM     float64 `json:"mm"`
	Within float64 `json:"within"`
	Source string  `json:"source"`
	Why    string  `json:"why"`
}

type Frame struct {
	Unit    string            `json:"unit"`
	Regions map[string]Region `json:"regions"`
	Points  []Point           `json:"points"`
	Links   []Link            `json:"links"`
}

// Grades, best first, by the worst axis that's known.
const (
	Close   = "close"   // 30 mm or better
	Rough   = "rough"   // 60 mm or better
	Loose   = "loose"   // worse
	Unknown = "unknown" // no axis is known
)

var Grades = []string{Close, Rough, Loose, Unknown}

func (p Point) Grade() string {
	worst := -1.0
	for _, e := range p.Error {
		if e != nil {
			worst = max(worst, *e)
		}
	}
	switch {
	case worst < 0:
		return Unknown
	case worst <= 30:
		return Close
	case worst <= 60:
		return Rough
	}
	return Loose
}

// Count is 2 for a point that the right side has too.
func (p Point) Count() int {
	if p.Mirror {
		return 2
	}
	return 1
}

func Load(root string) (Frame, error) {
	var f Frame
	file, err := os.Open(filepath.Join(root, "frame/points.json"))
	if err != nil {
		return f, err
	}
	defer file.Close()
	d := json.NewDecoder(file)
	d.DisallowUnknownFields()
	if err := d.Decode(&f); err != nil {
		return f, fmt.Errorf("frame/points.json: %w", err)
	}
	return f, nil
}

var docID = regexp.MustCompile("`([a-z0-9-]+)`")

// Sources are the ids that a point may name: the parts list's, the frame's own, and the documents in docs/sources.md.
func Sources(root string) (map[string]bool, error) {
	known := map[string]bool{}
	for _, name := range []string{"parts/sources.json", "frame/sources.json"} {
		data, err := os.ReadFile(filepath.Join(root, name))
		if err != nil {
			return nil, err
		}
		var list map[string]json.RawMessage
		if err := json.Unmarshal(data, &list); err != nil {
			return nil, fmt.Errorf("%s: %w", name, err)
		}
		for id := range list {
			known[id] = true
		}
	}
	data, err := os.ReadFile(filepath.Join(root, "docs/sources.md"))
	if err != nil {
		return nil, err
	}
	for _, m := range docID.FindAllStringSubmatch(string(data), -1) {
		known[m[1]] = true
	}
	return known, nil
}

var (
	idShape = regexp.MustCompile(`^[a-z0-9]+(-[a-z0-9]+)*$`)
	bases   = []string{"standard", "published", "measured", "fitted", "estimated"}
	// The car's outside, with some room.
	limits = [3][2]float64{{-1000, 1000}, {0, 1700}, {-2400, 2400}}
	axes   = [3]string{"x", "y", "z"}
)

// Check returns everything that's wrong, one line each.
func (f Frame) Check(sources map[string]bool) []string {
	var bad []string
	say := func(format string, args ...any) { bad = append(bad, fmt.Sprintf(format, args...)) }
	source := func(where, ids string) {
		if ids == "" {
			say("%s: needs a source", where)
		}
		for _, id := range strings.Fields(ids) {
			if !sources[id] {
				say("%s: source %q isn't in parts/sources.json, frame/sources.json, or docs/sources.md", where, id)
			}
		}
	}
	if f.Unit != "mm" {
		say("unit has to be mm")
	}
	seen := map[string]Point{}
	used := map[string]bool{}
	for _, p := range f.Points {
		if !idShape.MatchString(p.ID) {
			say("%q: ids are lowercase with dashes", p.ID)
		}
		if _, twice := seen[p.ID]; twice {
			say("%s: twice", p.ID)
		}
		seen[p.ID] = p
		used[p.Region] = true
		if _, ok := f.Regions[p.Region]; !ok {
			say("%s: no region %q", p.ID, p.Region)
		}
		if p.What == "" {
			say("%s: say what it is", p.ID)
		}
		if !slices.Contains(bases, p.Basis) {
			say("%s: basis has to be one of %s", p.ID, strings.Join(bases, ", "))
		}
		source(p.ID, p.Source)
		open := false
		for i := range 3 {
			at, e := p.At[i], p.Error[i]
			if (at == nil) != (e == nil) {
				say("%s: %s needs both a place and an error, or null for both", p.ID, axes[i])
				continue
			}
			if at == nil {
				open = true
				continue
			}
			if *e <= 0 {
				say("%s: %s has no error. Nothing here is perfect", p.ID, axes[i])
			}
			if *at < limits[i][0] || *at > limits[i][1] {
				say("%s: %s = %.0f is outside the car", p.ID, axes[i], *at)
			}
		}
		if p.Why == "" && (open || p.Basis == "estimated" || p.Basis == "fitted") {
			say("%s: say why, or how it was found", p.ID)
		}
		if p.Mirror && (p.At[0] == nil && !open || p.At[0] != nil && *p.At[0] <= 0) {
			say("%s: a mirrored point is given for the car's left, so x is above 0", p.ID)
		}
		if a := p.Axis; a != nil && math.Abs(math.Hypot(math.Hypot(a[0], a[1]), a[2])-1) > 0.002 {
			say("%s: its axis isn't one unit long", p.ID)
		}
		for _, o := range p.Also {
			source(p.ID+" also", o.Source)
			if o.Why == "" {
				say("%s: say what %s means with its place", p.ID, o.Source)
			}
			if o.At == (Triple{}) {
				say("%s: %s gives no place", p.ID, o.Source)
			}
		}
	}
	for id := range f.Regions {
		if !used[id] {
			say("region %s has no points", id)
		}
	}
	for _, l := range f.Links {
		where := l.A + " to " + l.B
		source(where, l.Source)
		a, okA := seen[l.A]
		b, okB := seen[l.B]
		if !okA || !okB {
			say("%s: no such point", where)
			continue
		}
		sum := 0.0
		for i := range 3 {
			// An axis that one of them doesn't know can't be held against it.
			if a.At[i] != nil && b.At[i] != nil {
				sum += math.Pow(*a.At[i]-*b.At[i], 2)
			}
		}
		if got := math.Sqrt(sum); math.Abs(got-l.MM) > l.Within {
			say("%s: %.0f mm apart, but %s says %.0f within %.0f", where, got, l.Source, l.MM, l.Within)
		}
	}
	slices.Sort(bad)
	return bad
}
