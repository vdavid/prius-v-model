// Package imports knows which shapes are borrowed from others: imports/files.json has each file's origin and license, and
// imports/shapes.json which part takes which piece of it. docs/imports.md explains it.
package imports

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"math"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strings"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

// File is one borrowed file. The file itself is in private/imports/<id>/.
type File struct {
	Title   string `json:"title"`
	Link    string `json:"link"`
	Author  string `json:"author"`
	License string `json:"license"` // as stated where it was found
	// MayShare says whether the file, and shapes made from it, may be passed on: yes, no, or unclear.
	MayShare string `json:"may_share"`
	Ask      string `json:"ask"` // whom to ask, or what passing it on takes
	Posted   string `json:"posted,omitempty"`
	Fetched  string `json:"fetched"`
	File     string `json:"file"`
	SHA256   string `json:"sha256"`
	Kind     string `json:"kind"`
	Shows    string `json:"shows"`
	Used     bool   `json:"used"`
	Why      string `json:"why,omitempty"` // why it isn't used
}

// Shape is one borrowed shape at its place. Its key is the node that it hangs on.
type Shape struct {
	Part     string        `json:"part"`
	Model    string        `json:"model"` // the folder in assemblies/ whose copy it goes into
	In       string        `json:"in"`    // the node whose frame `turn` and `move` lead into. Empty is the model's own
	Import   string        `json:"import"`
	Files    []string      `json:"files"`
	Turn     [3][3]float64 `json:"turn"`
	Move     [3]float64    `json:"move"`
	Crumbs   int           `json:"crumbs,omitempty"`
	Material string        `json:"material"`
	Grade    string        `json:"grade"`
	Ours     string        `json:"ours"` // our own version of it: none, simple, or full
	Checked  string        `json:"checked"`
}

// All is both files.
type All struct {
	Files   map[string]File
	Shapes  map[string]Shape
	Hybrids []string // what has a file in hybrid/made/, which are ours
}

func read(path string, into any) error {
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.DisallowUnknownFields()
	if err := dec.Decode(into); err != nil {
		return fmt.Errorf("%s: %w", path, err)
	}
	return nil
}

// Read reads both files from the imports folder.
func Read(dir string) (All, error) {
	var a All
	if err := read(filepath.Join(dir, "files.json"), &a.Files); err != nil {
		return a, err
	}
	made, err := filepath.Glob(filepath.Join(dir, "../hybrid/made/*.glb"))
	if err != nil {
		return a, err
	}
	for _, file := range made {
		a.Hybrids = append(a.Hybrids, strings.TrimSuffix(filepath.Base(file), ".glb"))
	}
	return a, read(filepath.Join(dir, "shapes.json"), &a.Shapes)
}

func parts(list *partslist.List) map[string]*partslist.Part {
	out := map[string]*partslist.Part{}
	for s := range list.Systems {
		for a := range list.Systems[s].Assemblies {
			for p := range list.Systems[s].Assemblies[a].Parts {
				part := &list.Systems[s].Assemblies[a].Parts[p]
				out[part.ID] = part
			}
		}
	}
	return out
}

// Check returns what's wrong. `models` are the committed .glb files. A borrowed shape in one needs its file's id on the node
// (`"import"`), a license that lets everybody pass it on, and a credit in `credits`, the text of CREDITS.md.
func (a All) Check(list *partslist.List, models []string, credits string) []string {
	var out []string
	say := func(where, format string, args ...any) { out = append(out, where+": "+fmt.Sprintf(format, args...)) }
	used := map[string]bool{}
	for id, f := range a.Files {
		where := "imports/files.json " + id
		for name, value := range map[string]string{"title": f.Title, "link": f.Link, "author": f.Author, "license": f.License, "ask": f.Ask, "fetched": f.Fetched, "file": f.File, "sha256": f.SHA256, "kind": f.Kind, "shows": f.Shows} {
			if value == "" {
				say(where, "%s is empty", name)
			}
		}
		if !slices.Contains([]string{"yes", "no", "unclear"}, f.MayShare) {
			say(where, "may_share %q: use yes, no, or unclear", f.MayShare)
		}
		if !f.Used && f.Why == "" {
			say(where, "it isn't used, so say why")
		}
	}
	known := parts(list)
	for node, s := range a.Shapes {
		where := "imports/shapes.json " + node
		used[s.Import] = true
		if f, ok := a.Files[s.Import]; !ok {
			say(where, "files.json has no %q", s.Import)
		} else if !f.Used {
			say(where, "files.json says that %s isn't used", s.Import)
		}
		if !slices.Contains(partslist.Grades, s.Grade) || s.Grade == "none" {
			say(where, "grade %q", s.Grade)
		}
		if s.Checked == "" {
			say(where, "say what it was compared with")
		}
		if !turns(s.Turn) {
			say(where, "turn isn't a rotation: it would bend, mirror, or scale the shape")
		}
		part, ok := known[s.Part]
		if !ok {
			say(where, "the parts list has no %q", s.Part)
			continue
		}
		switch has := len(part.Nodes) > 0; {
		case !slices.Contains([]string{"none", "simple", "full"}, s.Ours):
			say(where, "ours %q: use none, simple, or full", s.Ours)
		case has != (s.Ours != "none"):
			say(where, "ours is %s, but the part has %d nodes of our own", s.Ours, len(part.Nodes))
		case has && !slices.Contains(part.Nodes, node):
			say(where, "the part's own nodes are %v, so this would show it twice", part.Nodes)
		}
	}
	for id, f := range a.Files {
		if f.Used && !used[id] {
			say("imports/files.json "+id, "no shape uses it")
		}
	}
	for _, path := range models {
		if data, err := os.ReadFile(path); err == nil && bytes.Contains(data, []byte(`"borrowed"`)) {
			ids := importIDs.FindAllSubmatch(data, -1)
			if len(ids) == 0 {
				say(path, "it has a borrowed shape in it, and doesn't say from where. Those belong in private/models/")
			}
			told := map[string]bool{}
			for _, found := range ids {
				id := string(found[1])
				if told[id] {
					continue
				}
				told[id] = true
				if a.Files[id].MayShare != "yes" {
					say(path, "it has a borrowed shape from %q in it, which may not be passed on. Those belong in private/models/", id)
				} else if !strings.Contains(credits, id) {
					say(path, "it has a borrowed shape from %q in it, and CREDITS.md doesn't name it", id)
				}
			}
		}
	}
	sort.Strings(out)
	return out
}

// importIDs finds which file a borrowed node says it's from.
var importIDs = regexp.MustCompile(`"import":"([a-z0-9-]+)"`)

func turns(m [3][3]float64) bool {
	dot := func(a, b [3]float64) float64 { return a[0]*b[0] + a[1]*b[1] + a[2]*b[2] }
	cross := [3]float64{m[0][1]*m[1][2] - m[0][2]*m[1][1], m[0][2]*m[1][0] - m[0][0]*m[1][2], m[0][0]*m[1][1] - m[0][1]*m[1][0]}
	for i := range 3 {
		for j := range 3 {
			if want := map[bool]float64{true: 1}[i == j]; math.Abs(dot(m[i], m[j])-want) > 1e-3 {
				return false
			}
		}
	}
	return dot(cross, m[2]) > 0
}

// Count is what status says about borrowed shapes.
type Count struct {
	Parts      int            `json:"parts"`
	Grades     map[string]int `json:"grades"`
	NotOurs    int            `json:"we_could_not_publish"`
	Unfinished int            `json:"without_a_full_version_of_ours"`
	// Placed is how many more named parts have a shape at their place, thanks to them.
	Placed int `json:"more_named_parts_placed"`
	// Hybrids is how many parts of our models have a shape in hybrid/made/.
	Hybrids int `json:"hybrid_parts"`
	// HybridOthers are what's in there and isn't a part, such as the fluid in a tank.
	HybridOthers []string `json:"hybrid_shapes_that_are_no_part"`
}

// Lend gives each part without a node of its own the borrowed one, so that Status can count again. It changes the list.
func (a All) Lend(list *partslist.List) {
	known := parts(list)
	for node, s := range a.Shapes {
		if part := known[s.Part]; part != nil && len(part.Nodes) == 0 {
			part.Nodes, part.Accuracy = []string{node}, s.Grade
		}
	}
}

// Count counts parts, not shapes: a part may take several.
func (a All) Count(list *partslist.List) Count {
	c := Count{Grades: map[string]int{}, HybridOthers: []string{}}
	known := parts(list)
	for _, id := range a.Hybrids {
		if known[id] != nil {
			c.Hybrids++
		} else {
			c.HybridOthers = append(c.HybridOthers, id)
		}
	}
	notOurs, unfinished, grade := map[string]bool{}, map[string]bool{}, map[string]string{}
	for _, s := range a.Shapes {
		if at, ok := grade[s.Part]; !ok || slices.Index(partslist.Grades, s.Grade) > slices.Index(partslist.Grades, at) {
			grade[s.Part] = s.Grade // the worst one speaks for the part
		}
		if a.Files[s.Import].MayShare != "yes" {
			notOurs[s.Part] = true
		}
		if s.Ours != "full" {
			unfinished[s.Part] = true
		}
	}
	for _, g := range grade {
		c.Grades[g]++
	}
	c.Parts, c.NotOurs, c.Unfinished = len(grade), len(notOurs), len(unfinished)
	return c
}

// Print writes the count for people.
func (c Count) Print(w io.Writer) {
	fmt.Fprintf(w, "Hybrid parts (surface from photos, holes and sizes from us, in the models and in the numbers above): %d.", c.Hybrids)
	if len(c.HybridOthers) > 0 {
		fmt.Fprintf(w, " Also made so, and no part: %s.", strings.Join(c.HybridOthers, ", "))
	}
	fmt.Fprintln(w)
	fmt.Fprintf(w, "Borrowed shapes (from others, in private/models only, and not in the numbers above): %d parts use one:", c.Parts)
	for _, g := range partslist.Grades[:len(partslist.Grades)-1] {
		fmt.Fprintf(w, " %s %d", g, c.Grades[g])
	}
	fmt.Fprintf(w, ". %d we couldn't publish. %d still need a full version of ours. With them, %d more named parts are placed.\n", c.NotOurs, c.Unfinished, c.Placed)
}
