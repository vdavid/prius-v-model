// Package partslist reads and checks our own list, in parts/. docs/format.md describes the format.
package partslist

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strings"
)

// Grades says how true a 3D part is, best first. docs/format.md defines them.
var Grades = []string{"exact", "sized", "shaped", "rough", "show", "none"}

// Source is where facts come from. They're all in parts/sources.json, by id.
type Source struct {
	Title string `json:"title"`
	URL   string `json:"url,omitempty"`
	Note  string `json:"note,omitempty"`
}

// Fact is one thing we know, or know that we don't. A null value means unknown, and Why can say more.
type Fact struct {
	Value  any    `json:"value"`
	Unit   string `json:"unit,omitempty"`
	Source string `json:"source,omitempty"`
	Basis  string `json:"basis,omitempty"`
	Why    string `json:"why,omitempty"`
	Also   []Fact `json:"also,omitempty"` // what other sources say
}

// Bases says how we know a fact.
var Bases = []string{"standard", "published", "measured", "fitted", "estimated"}

// Fastener is a screw's, bolt's, or nut's size.
type Fastener struct {
	Thread   string  `json:"thread"`
	LengthMM float64 `json:"length_mm,omitempty"`
	WrenchMM float64 `json:"wrench_mm,omitempty"`
	Class    string  `json:"class,omitempty"`
	Source   string  `json:"source"`
	TorqueNM float64 `json:"torque_nm,omitempty"`
	TorqueBy string  `json:"torque_source,omitempty"`
	Why      string  `json:"why,omitempty"`
}

// Part is one thing to model.
type Part struct {
	ID         string          `json:"id"`
	Name       string          `json:"name"`
	Kind       string          `json:"kind,omitempty"` // a family of internal/families: what every part of it has is in factory/kinds.json
	Parent     string          `json:"parent"`
	Quantity   *Fact           `json:"quantity"`
	Applies    *Fact           `json:"applies"`
	PartNumber *Fact           `json:"part_number,omitempty"`
	Fastener   *Fastener       `json:"fastener,omitempty"`
	Material   *Fact           `json:"material,omitempty"`
	Color      *Fact           `json:"color,omitempty"`
	Sizes      map[string]Fact `json:"sizes,omitempty"`
	Facts      map[string]Fact `json:"facts,omitempty"`
	Nodes      []string        `json:"nodes,omitempty"`
	Motion     []Joint         `json:"motion,omitempty"`
	Removal    *Removal        `json:"removal,omitempty"`
	// Groups are the catalog's codes for this part, when the part number alone doesn't say it all.
	Groups []string `json:"catalog_groups,omitempty"`
	// Replaces names nodes of car-logger's rough model that this part should take over.
	Replaces []string `json:"replaces,omitempty"`
	Place    *Place   `json:"place,omitempty"` // how we know where it sits
	Accuracy string   `json:"accuracy"`
	Look     *Look    `json:"look,omitempty"`
	Missing  []string `json:"missing,omitempty"`
	Note     string   `json:"note,omitempty"`
}

// Assembly is a group of parts that's modeled in one go. Status is skeleton until its parts are written down.
type Assembly struct {
	ID              string   `json:"id"`
	Name            string   `json:"name"`
	Parent          string   `json:"parent,omitempty"`
	CatalogSections []string `json:"catalog_sections,omitempty"`
	Status          string   `json:"status"`
	Note            string   `json:"note,omitempty"`
	Parts           []Part   `json:"parts,omitempty"`
}

// System is one file.
type System struct {
	ID         string     `json:"id"`
	Name       string     `json:"name"`
	Assemblies []Assembly `json:"assemblies"`
	file       string
}

// List is everything in parts/.
type List struct {
	Sources   map[string]Source
	Systems   []System
	Couplings []Coupling
}

func readStrict(path string, into any) error {
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.DisallowUnknownFields()
	return dec.Decode(into)
}

// Load reads the list. Files that can't be read come back as problems.
func Load(dir string) (*List, []string) {
	list := &List{Sources: map[string]Source{}}
	var problems []string
	files, _ := filepath.Glob(filepath.Join(dir, "*.json"))
	if len(files) == 0 {
		return list, []string{dir + ": no JSON files"}
	}
	for _, file := range files {
		if filepath.Base(file) == "sources.json" {
			if err := readStrict(file, &list.Sources); err != nil {
				problems = append(problems, fmt.Sprintf("%s: %v", file, err))
			}
			continue
		}
		if filepath.Base(file) == "couplings.json" {
			if err := readStrict(file, &list.Couplings); err != nil {
				problems = append(problems, fmt.Sprintf("%s: %v", file, err))
			}
			continue
		}
		s := System{file: filepath.Base(file)}
		if err := readStrict(file, &s); err != nil {
			problems = append(problems, fmt.Sprintf("%s: %v", file, err))
			continue
		}
		list.Systems = append(list.Systems, s)
	}
	return list, problems
}

var (
	idShape     = regexp.MustCompile(`^[a-z0-9]+(-[a-z0-9]+)*$`)
	threadShape = regexp.MustCompile(`^M\d+(\.\d+)?x\d+(\.\d+)?$`)
	numberShape = regexp.MustCompile(`^[0-9A-Z]{5}-[0-9A-Z]{5}(-[0-9A-Z]{2})?$`)
	groupShape  = regexp.MustCompile(`^[0-9A-Z]{5,6}$`)
	vinShape    = regexp.MustCompile(`\b[A-HJ-NPR-Z0-9]{17}\b`)
)

// Check returns everything that's wrong with the list.
func (l *List) Check() []string {
	var out []string
	say := func(where, format string, args ...any) {
		out = append(out, where+": "+fmt.Sprintf(format, args...))
	}
	seen := map[string]string{}  // id to the file it's in
	above := map[string]string{} // id to its parent
	claim := func(id, file, parent string) {
		if !idShape.MatchString(id) {
			say(file, "id %q: use lowercase words with dashes", id)
		}
		if other, taken := seen[id]; taken {
			say(file, "id %q is already in %s", id, other)
		}
		seen[id], above[id] = file, parent
	}
	for id, s := range l.Sources {
		if s.Title == "" {
			say("sources.json", "%s has no title", id)
		}
	}
	for _, s := range l.Systems {
		claim(s.ID, s.file, "")
		if s.file != s.ID+".json" {
			say(s.file, "the file should be called %s.json", s.ID)
		}
		for _, a := range s.Assemblies {
			parent := a.Parent
			if parent == "" {
				parent = s.ID
			}
			claim(a.ID, s.file, parent)
			for _, p := range a.Parts {
				claim(p.ID, s.file, p.Parent)
			}
		}
	}
	nodes := map[string]string{}
	for _, s := range l.Systems {
		if s.Name == "" {
			say(s.file, "the system has no name")
		}
		for _, a := range s.Assemblies {
			where := s.file + " " + a.ID
			if a.Name == "" {
				say(where, "no name")
			}
			if a.Parent != "" && seen[a.Parent] == "" {
				say(where, "parent %q doesn't exist", a.Parent)
			}
			switch {
			case a.Status != "skeleton" && a.Status != "listed" && a.Status != "modeled":
				say(where, "status %q: use skeleton, listed, or modeled", a.Status)
			case a.Status == "skeleton" && len(a.Parts) > 0:
				say(where, "it has parts, so it isn't a skeleton")
			case a.Status != "skeleton" && len(a.Parts) == 0:
				say(where, "it has no parts, so it's a skeleton")
			}
			for _, p := range a.Parts {
				l.checkPart(p, s.file+" "+p.ID, seen, nodes, say)
			}
		}
	}
	for id := range above {
		steps := 0
		for at := id; at != ""; at = above[at] {
			if steps++; steps > len(above) {
				say(seen[id], "%s is its own ancestor", id)
				break
			}
		}
	}
	l.checkMotion(seen, say)
	l.checkRemoval(say)
	l.checkPlaces(say)
	sort.Strings(out)
	return out
}

type sayer func(where, format string, args ...any)

func (l *List) checkSource(where, field, id string, say sayer) {
	if id == "" {
		say(where, "%s has no source", field)
		return
	}
	for one := range strings.SplitSeq(id, " ") {
		if _, ok := l.Sources[one]; !ok {
			say(where, "%s: source %q isn't in sources.json", field, one)
		}
	}
}

func (l *List) checkFact(where, field string, f *Fact, say sayer) {
	if f == nil {
		return
	}
	if f.Value != nil || f.Source != "" {
		l.checkSource(where, field, f.Source, say)
	}
	if f.Basis != "" && !slices.Contains(Bases, f.Basis) {
		say(where, "%s: basis %q: use one of %s", field, f.Basis, strings.Join(Bases, ", "))
	}
	if f.Basis == "estimated" && f.Why == "" {
		say(where, "%s is estimated, so it needs a why", field)
	}
	for _, other := range f.Also {
		if other.Value == nil || other.Unit != f.Unit || len(other.Also) > 0 {
			say(where, "%s: each one in also needs a value and the same unit", field)
		}
		if f.Value != nil && f.Why == "" && fmt.Sprint(other.Value) != fmt.Sprint(f.Value) {
			say(where, "%s: its sources disagree, so say why you took %v", field, f.Value)
		}
		l.checkFact(where, field+" also", &other, say)
	}
	if text := fmt.Sprint(f.Value, " ", f.Why); vinShape.MatchString(text) {
		say(where, "%s looks like a VIN", field)
	}
}

func (l *List) checkPart(p Part, where string, seen, nodes map[string]string, say sayer) {
	if p.Name == "" {
		say(where, "no name")
	}
	if p.Parent == "" || seen[p.Parent] == "" {
		say(where, "parent %q doesn't exist", p.Parent)
	}
	source := func(field, id string) { l.checkSource(where, field, id, say) }
	fact := func(field string, f *Fact) { l.checkFact(where, field, f, say) }
	if p.Quantity == nil {
		say(where, "no quantity: write a null value when it's unknown")
	} else if n, ok := p.Quantity.Value.(float64); p.Quantity.Value != nil && (!ok || n < 1 || n != float64(int(n))) {
		say(where, "quantity %v isn't a whole number", p.Quantity.Value)
	}
	fact("quantity", p.Quantity)
	switch {
	case p.Applies == nil:
		say(where, "applies is missing")
	case p.Applies.Value != "yes" && p.Applies.Value != "no" && p.Applies.Value != "unknown":
		say(where, "applies %v: use yes, no, or unknown", p.Applies.Value)
	default:
		if p.Applies.Why == "" {
			say(where, "applies doesn't say why")
		}
		if p.Applies.Value != "unknown" {
			source("applies", p.Applies.Source)
		}
	}
	fact("part_number", p.PartNumber)
	if p.PartNumber != nil && p.PartNumber.Value != nil {
		if s, ok := p.PartNumber.Value.(string); !ok || !numberShape.MatchString(s) {
			say(where, "part number %v: write it like 90000-12345", p.PartNumber.Value)
		}
	}
	if f := p.Fastener; f != nil {
		source("fastener", f.Source)
		if !threadShape.MatchString(f.Thread) {
			say(where, "thread %q: write it like M10x1.25", f.Thread)
		}
		if f.TorqueNM != 0 {
			source("torque", f.TorqueBy)
		}
	}
	checkLook(p, where, say)
	checkRough(p, where, say)
	fact("material", p.Material)
	fact("color", p.Color)
	for name, size := range p.Sizes {
		fact("size "+name, &size)
		if size.Value != nil {
			if _, ok := size.Value.(float64); !ok {
				say(where, "size %s isn't a number", name)
			}
			if size.Unit == "" {
				say(where, "size %s has no unit", name)
			}
			if size.Basis == "" {
				say(where, "size %s has no basis", name)
			}
		}
	}
	for name, f := range p.Facts {
		fact(name, &f)
	}
	if !slices.Contains(Grades, p.Accuracy) {
		say(where, "accuracy %q: use one of %s", p.Accuracy, strings.Join(Grades, ", "))
	}
	if (p.Accuracy == "none") != (len(p.Nodes) == 0) {
		say(where, "a part has nodes and a grade, or neither (accuracy none)")
	}
	for _, g := range p.Groups {
		if !groupShape.MatchString(g) {
			say(where, "catalog group %q: write its code, like 43512 or 42311U", g)
		}
	}
	for _, n := range p.Nodes {
		if other, taken := nodes[n]; taken {
			say(where, "node %q already belongs to %s", n, other)
		}
		nodes[n] = p.ID
	}
}

// Summary counts what's there.
func (l *List) Summary() string {
	assemblies, listed, parts := 0, 0, 0
	applies, grades := map[string]int{}, map[string]int{}
	for _, s := range l.Systems {
		for _, a := range s.Assemblies {
			assemblies++
			if len(a.Parts) > 0 {
				listed++
			}
			for _, p := range a.Parts {
				parts++
				applies[fmt.Sprint(p.Applies.Value)]++
				grades[p.Accuracy]++
			}
		}
	}
	var by []string
	for _, g := range Grades {
		by = append(by, fmt.Sprintf("%s %d", g, grades[g]))
	}
	joints := 0
	for _, p := range l.parts() {
		joints += len(p.Motion)
	}
	return fmt.Sprintf("All good. %d systems, %d assemblies (%d with parts), %d parts. On this car: yes %d, no %d, unknown %d. 3D: %s. Motion: %d joints, %d couplings.",
		len(l.Systems), assemblies, listed, parts, applies["yes"], applies["no"], applies["unknown"], strings.Join(by, ", "), joints, len(l.Couplings))
}
