// Package why reads why/: what each part is for, and why it's shaped the way it is. why/README.md describes the format.
package why

import (
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strings"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

// Sures says how sure a reason is, best first.
var Sures = []string{"known", "likely", "guess", "unknown"}

// InModel says whether our model has a feature.
var InModel = []string{"in the model", "partly in the model", "missing"}

// Kinds of a comparison with other cars. A part without one is standard.
var Kinds = []string{"standard", "usual for hybrids", "usual for Toyota", "unusual"}

// Standard is the first of them: like in most cars.
const Standard = "standard"

// Compared says how an ordinary car does it.
type Compared struct {
	Kind, Text string
	Mark
}

// ReadmeHeading is what every system's README.md has.
const ReadmeHeading = "## Compared with an ordinary car"

// Shared are folders of assemblies/ that hold samples and small parts for all others, so they have no reasons of their own.
var Shared = []string{"details", "hardware"}

// Mark is what stands in parentheses at the end of each reason.
type Mark struct {
	Sure    string
	Sources []string
	Model   string // only for features
}

// Feature is one notch, bead, hole, or slant, and its reason.
type Feature struct {
	Name, Text string
	Mark
	Compared *Compared
}

// Reason is why a part exists.
type Reason struct {
	Parts    []string
	Purpose  string
	Features []Feature
	File     string
	Line     int
	Mark
	Compared *Compared // nil when nobody wrote one, and then it's standard
}

// Kind is how the part compares with other cars'.
func (r *Reason) Kind() string {
	if r.Compared == nil {
		return Standard
	}
	return r.Compared.Kind
}

// Book is all of why/.
type Book struct {
	Dir     string
	Reasons []*Reason
	Whole   map[string]*Compared        // how each assembly as a whole compares, by file
	Sources map[string]partslist.Source // only those that parts/sources.json doesn't have
	Files   []string                    // <system>/<assembly>, without .md
	Folders []string                    // the systems' folders
	Readme  map[string]bool             // by system
}

var (
	ids    = regexp.MustCompile("^`[a-z0-9-]+`(, `[a-z0-9-]+`)*")
	oneID  = regexp.MustCompile("`([a-z0-9-]+)`")
	marked = regexp.MustCompile(`^(?s)(.*\S)\s+\(([^()]+)\)$`)
	// `- **Compared, unusual**: how an ordinary car does it. (likely)`
	compared = regexp.MustCompile(`^- \*\*Compared, ([^*]+)\*\*(:? .+)$`)
	feature  = regexp.MustCompile(`^(?s)\*\*(.+?)\*\*: (.+)$`)
)

// Load reads the folder. What can't be read comes back as problems.
func Load(dir string) (*Book, []string) {
	b := &Book{Dir: dir, Sources: map[string]partslist.Source{}, Readme: map[string]bool{}, Whole: map[string]*Compared{}}
	var problems []string
	if data, err := os.ReadFile(filepath.Join(dir, "sources.json")); err == nil {
		if err := json.Unmarshal(data, &b.Sources); err != nil {
			problems = append(problems, fmt.Sprintf("%s/sources.json: %v", dir, err))
		}
	} else if !errors.Is(err, fs.ErrNotExist) {
		problems = append(problems, err.Error())
	}
	folders, _ := os.ReadDir(dir)
	for _, folder := range folders {
		if !folder.IsDir() {
			continue
		}
		b.Folders = append(b.Folders, folder.Name())
		files, _ := filepath.Glob(filepath.Join(dir, folder.Name(), "*.md"))
		for _, file := range files {
			name := strings.TrimSuffix(filepath.Base(file), ".md")
			if name == "README" {
				b.Readme[folder.Name()] = true
				if data, err := os.ReadFile(file); err == nil && !strings.Contains(string(data), ReadmeHeading+"\n") {
					problems = append(problems, fmt.Sprintf("%s has no %q", file, ReadmeHeading))
				}
				continue
			}
			b.Files = append(b.Files, folder.Name()+"/"+name)
			data, err := os.ReadFile(file)
			if err != nil {
				problems = append(problems, err.Error())
				continue
			}
			reasons, whole, wrong := Parse(string(data), file)
			b.Whole[file] = whole
			b.Reasons = append(b.Reasons, reasons...)
			problems = append(problems, wrong...)
		}
	}
	return b, problems
}

// Parse reads one assembly's file.
func Parse(text, file string) (out []*Reason, whole *Compared, problems []string) {
	say := func(line int, format string, args ...any) {
		problems = append(problems, fmt.Sprintf("%s:%d: %s", file, line, fmt.Sprintf(format, args...)))
	}
	var now *Reason      // the part whose heading we're under
	var above **Compared // where an indented comparison goes: the line before it
	done := func() {
		if now != nil && now.Purpose == "" {
			say(now.Line, "%s has no purpose below its heading", strings.Join(now.Parts, ", "))
		}
	}
	for i, line := range strings.Split(text, "\n") {
		n := i + 1
		indented := strings.HasPrefix(line, " ") || strings.HasPrefix(line, "\t")
		line = strings.TrimSpace(line)
		if m := compared.FindStringSubmatch(line); m != nil {
			c := &Compared{Kind: m[1]}
			words, mark, err := read(strings.TrimSpace("x "+strings.TrimPrefix(m[2], ":")), false)
			c.Text, c.Mark = strings.TrimSpace(strings.TrimPrefix(words, "x")), mark
			to := &whole
			switch {
			case indented:
				to = above
			case now != nil:
				to = &now.Compared
			case len(out) > 0:
				to = nil
			}
			switch {
			case err != nil:
				say(n, "%v", err)
			case !slices.Contains(Kinds, c.Kind):
				say(n, "%q: use one of %s", c.Kind, strings.Join(Kinds, ", "))
			case c.Kind != Standard && c.Text == "":
				say(n, "say how an ordinary car does it")
			case to == nil:
				say(n, "nothing here to compare: indent it below a part or a feature, or put the assembly's above all parts")
			case *to != nil:
				say(n, "it's compared twice")
			default:
				*to = c
			}
			continue
		}
		switch {
		case strings.HasPrefix(line, "#"):
			done()
			now, above = nil, nil
			title := strings.TrimSpace(strings.TrimLeft(line, "#"))
			if found := ids.FindString(title); found != "" {
				if found != title {
					say(n, "a part's heading holds only ids")
				}
				now = &Reason{Parts: list(found), File: file, Line: n}
				out = append(out, now)
			}
		case line == "":
		case strings.HasPrefix(line, "- "):
			item := line[2:]
			if found := ids.FindString(item); found != "" && strings.HasPrefix(item[len(found):], ": ") {
				words, mark, err := read(item[len(found)+2:], false)
				if err != nil {
					say(n, "%v", err)
				}
				one := &Reason{Parts: list(found), Purpose: words, File: file, Line: n, Mark: mark}
				out, above = append(out, one), &one.Compared
				continue
			}
			if now == nil {
				continue
			}
			f := feature.FindStringSubmatch(item)
			if f == nil {
				say(n, "write a feature as `- **Its name**: its reason. (likely; in the model)`")
				continue
			}
			words, mark, err := read(f[2], true)
			if err != nil {
				say(n, "%v", err)
			}
			now.Features = append(now.Features, Feature{Name: f[1], Text: words, Mark: mark})
			// Its slot moves when the next feature comes, and by then nobody writes to it any more.
			above = &now.Features[len(now.Features)-1].Compared
		case now != nil:
			if now.Purpose != "" {
				say(n, "one paragraph with the purpose, then the features as a list")
				continue
			}
			words, mark, err := read(line, false)
			if err != nil {
				say(n, "%v", err)
			}
			now.Purpose, now.Mark = words, mark
		}
	}
	done()
	return out, whole, problems
}

func list(text string) (out []string) {
	for _, m := range oneID.FindAllStringSubmatch(text, -1) {
		out = append(out, m[1])
	}
	return out
}

// read takes the mark off the end: (known: a b), (likely), (likely: a), and for a feature also "; missing" and the like.
func read(text string, isFeature bool) (string, Mark, error) {
	var mark Mark
	m := marked.FindStringSubmatch(text)
	if m == nil {
		return text, mark, errors.New("it doesn't end with how sure it is, such as (likely)")
	}
	sure, model, has := strings.Cut(m[2], "; ")
	sure, sources, _ := strings.Cut(sure, ": ")
	mark = Mark{Sure: sure, Sources: strings.Fields(sources), Model: model}
	switch {
	case !slices.Contains(Sures, sure):
		return m[1], mark, fmt.Errorf("%q: use one of %s", sure, strings.Join(Sures, ", "))
	case sure == "known" && len(mark.Sources) == 0:
		return m[1], mark, errors.New("what's known has a source: (known: toyota-club-zr)")
	case isFeature && (!has || !slices.Contains(InModel, model)):
		return m[1], mark, fmt.Errorf("say if our model has it: one of %s", strings.Join(InModel, ", "))
	case !isFeature && has:
		return m[1], mark, errors.New("only a feature says if it's in the model")
	}
	return m[1], mark, nil
}

// Folders finds the models' folders below assemblies/, flat or sorted by system: name to system ("" when flat).
func Folders(root string) map[string]string {
	out := map[string]string{}
	flat, _ := filepath.Glob(filepath.Join(root, "assemblies/*/build.py"))
	deep, _ := filepath.Glob(filepath.Join(root, "assemblies/*/*/build.py"))
	for _, file := range append(flat, deep...) {
		folder := filepath.Dir(file)
		system := filepath.Base(filepath.Dir(folder))
		if slices.Contains(flat, file) {
			system = ""
		}
		if name := filepath.Base(folder); !slices.Contains(Shared, name) {
			out[name] = system
		}
	}
	return out
}

// Check compares the book with the parts list and the models' folders.
func (b *Book) Check(l *partslist.List, folders map[string]string) []string {
	var out []string
	say := func(format string, args ...any) { out = append(out, fmt.Sprintf(format, args...)) }
	parts, assemblies, systems := map[string]bool{}, map[string]bool{}, map[string]bool{}
	for _, s := range l.Systems {
		systems[s.ID] = true
		if !b.Readme[s.ID] {
			say("%s/%s/README.md is missing", b.Dir, s.ID)
		}
		for _, a := range s.Assemblies {
			assemblies[a.ID] = true
			for _, p := range a.Parts {
				parts[p.ID] = true
			}
		}
	}
	for _, name := range b.Folders {
		if !systems[name] {
			say("%s/%s isn't a system of the parts list", b.Dir, name)
		}
	}
	has := map[string]string{}
	for _, file := range b.Files {
		system, name, _ := strings.Cut(file, "/")
		if other := has[name]; other != "" {
			say("%s: %s is in %s too", b.Dir, name, other)
		}
		has[name] = system
		in, isFolder := folders[name]
		if !isFolder && !assemblies[name] {
			say("%s/%s.md: there's no model and no assembly called %s", b.Dir, file, name)
		}
		if in != "" && in != system {
			say("%s/%s.md: its model is in assemblies/%s", b.Dir, file, in)
		}
	}
	for file, whole := range b.Whole {
		if whole == nil {
			say("%s: say above its parts how the assembly compares: `- **Compared, standard**: like in most cars. (likely)`", file)
		}
	}
	for name := range folders {
		if has[name] == "" {
			say("assemblies/%s has no file in %s/<system>/", name, b.Dir)
		}
	}
	for id := range b.Sources {
		if _, twice := l.Sources[id]; twice {
			say("%s/sources.json: %s is in parts/sources.json already", b.Dir, id)
		}
	}
	for file, whole := range b.Whole {
		for _, id := range sourcesOf(whole) {
			_, here := b.Sources[id]
			if _, there := l.Sources[id]; !here && !there {
				say("%s: source %q is in no sources.json", file, id)
			}
		}
	}
	seen := map[string]string{}
	for _, r := range b.Reasons {
		at := fmt.Sprintf("%s:%d", r.File, r.Line)
		for _, id := range r.Parts {
			if !parts[id] {
				say("%s: there's no part %q", at, id)
			}
			if seen[id] != "" {
				say("%s: %s is at %s too", at, id, seen[id])
			}
			seen[id] = at
		}
		marks := []Mark{r.Mark}
		if r.Compared != nil {
			marks = append(marks, r.Compared.Mark)
		}
		for _, f := range r.Features {
			marks = append(marks, f.Mark)
			if f.Compared != nil {
				marks = append(marks, f.Compared.Mark)
			}
		}
		for _, m := range marks {
			for _, id := range m.Sources {
				_, here := b.Sources[id]
				if _, there := l.Sources[id]; !here && !there {
					say("%s: source %q is in no sources.json", at, id)
				}
			}
		}
	}
	sort.Strings(out)
	return out
}

// Of finds a part's reason, or nil.
func (b *Book) Of(id string) *Reason {
	for _, r := range b.Reasons {
		if slices.Contains(r.Parts, id) {
			return r
		}
	}
	return nil
}

// Count is what `parts status` says about reasons.
type Count struct {
	Modeled  int            `json:"modeled_parts"`
	With     int            `json:"with_a_purpose"`
	Sure     map[string]int `json:"how_sure"`
	Features int            `json:"features"`
	OfSure   map[string]int `json:"how_sure_features"`
	InModel  map[string]int `json:"features_in_the_model"`
	Kinds    map[string]int `json:"compared_with_other_cars"`
	Without  []string       `json:"modeled_without_a_purpose"`
}

// Count counts modeled parts. A feature that two parts share counts once.
func (b *Book) Count(l *partslist.List) Count {
	c := Count{Sure: map[string]int{}, OfSure: map[string]int{}, InModel: map[string]int{}, Kinds: map[string]int{}, Without: []string{}}
	by := map[string]*Reason{}
	for _, r := range b.Reasons {
		for _, id := range r.Parts {
			by[id] = r
		}
		for _, f := range r.Features {
			c.Features++
			c.OfSure[f.Sure]++
			c.InModel[f.Model]++
		}
	}
	l.Parts(func(_ partslist.Assembly, p partslist.Part) {
		if len(p.Nodes) == 0 {
			return
		}
		c.Modeled++
		if r := by[p.ID]; r != nil {
			c.With++
			c.Sure[r.Sure]++
			c.Kinds[r.Kind()]++
		} else {
			c.Without = append(c.Without, p.ID)
		}
	})
	return c
}

func (c Count) String() string {
	say := func(order []string, of map[string]int) string {
		var out []string
		for _, one := range order {
			out = append(out, fmt.Sprintf("%s %d", one, of[one]))
		}
		return strings.Join(out, ", ")
	}
	text := fmt.Sprintf("Why (why/): %d of %d modeled parts have a purpose: %s. %d features with a reason: %s. Of these, %s.",
		c.With, c.Modeled, say(Sures, c.Sure), c.Features, say(Sures, c.OfSure), say(InModel, c.InModel))
	text += fmt.Sprintf(" Compared with other cars, the parts are: %s.", say(Kinds, c.Kinds))
	if len(c.Without) > 0 {
		text += fmt.Sprintf(" Without a purpose: %s.", strings.Join(c.Without, ", "))
	}
	return text
}

func sourcesOf(c *Compared) []string {
	if c == nil {
		return nil
	}
	return c.Sources
}
