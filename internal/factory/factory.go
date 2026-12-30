// Package factory makes shapes from part numbers: it reads what a number, a standard, or a shop says about a part, and writes
// that down for factory/shapes.py to draw. docs/factory.md explains the line.
package factory

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strconv"
	"strings"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

// Shape is one part number's shape. It says nothing about where the part sits: that's an assembly's business.
type Shape struct {
	ID         string                    `json:"id"` // also its node in assemblies/hardware/hardware.glb, whatever draws it
	PartNumber string                    `json:"part_number"`
	Name       string                    `json:"name"`
	Kind       string                    `json:"kind"` // the generator
	Traits     []string                  `json:"traits,omitempty"`
	Thread     string                    `json:"thread,omitempty"`
	Material   string                    `json:"material,omitempty"`
	File       string                    `json:"file,omitempty"` // a CAD file under factory/cad/ that takes the generator's place
	FileSource string                    `json:"file_source,omitempty"`
	Accuracy   string                    `json:"accuracy"`
	Sizes      map[string]partslist.Fact `json:"sizes"`
	Missing    []string                  `json:"missing,omitempty"`
}

// known is a size as facts.json writes it: [value, "source ids"], or [value, "?", "why we think so"].
type known struct {
	value       float64
	source, why string
}

func (k *known) UnmarshalJSON(data []byte) error {
	var cells []any
	if err := json.Unmarshal(data, &cells); err != nil {
		return err
	}
	if len(cells) < 2 || len(cells) > 3 {
		return fmt.Errorf("%s: write a size as [value, source] or [value, \"?\", why]", data)
	}
	value, isNumber := cells[0].(float64)
	source, isText := cells[1].(string)
	if !isNumber || !isText || (source == "?") != (len(cells) == 3) {
		return fmt.Errorf("%s: write a size as [value, source] or [value, \"?\", why]", data)
	}
	k.value, k.source = value, source
	if len(cells) == 3 {
		k.why, _ = cells[2].(string)
	}
	return nil
}

type looks struct {
	Kind      string `json:"kind"`
	Name      string `json:"name"`
	PlainHead bool   `json:"plain_head"`
	Washer    bool   `json:"washer"`
	Spring    bool   `json:"spring"`
	Cap       bool   `json:"cap"`
	Tapping   bool   `json:"tapping"`
}

func (l looks) traits() []string {
	var out []string
	for _, one := range []struct {
		has  bool
		name string
	}{{l.PlainHead, "plain-head"}, {l.Washer, "washer"}, {l.Spring, "spring-washer"}, {l.Cap, "cap"}, {l.Tapping, "tapping"}} {
		if one.has {
			out = append(out, one.name)
		}
	}
	return out
}

type prefix struct {
	looks
	Source string `json:"source"`
}

type single struct {
	looks
	PartNumber string           `json:"part_number"`
	Thread     string           `json:"thread"`
	Material   string           `json:"material"`
	Accuracy   string           `json:"accuracy"`
	From       string           `json:"from"` // the source for what kind of thing it is, when no size has one
	Sizes      map[string]known `json:"sizes"`
	Missing    []string         `json:"missing"`
}

type thread struct {
	Pitch, Wrench, Flange, Head, Nut, Washer float64
}

// Facts is what we wrote down by hand, in factory/facts.json.
type Facts struct {
	Prefixes map[string]prefix `json:"prefixes"`
	Threads  map[string]thread `json:"threads"`
	Single   []single          `json:"single"`
	// Files swaps a generator for a CAD file, by the shape's id. All that refers to the shape stays as it is.
	Files map[string]struct {
		Path     string `json:"path"`
		Accuracy string `json:"accuracy"`
		Source   string `json:"source"`
	} `json:"files"`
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

// ReadFacts reads facts.json from the factory's folder.
func ReadFacts(dir string) (Facts, error) {
	var f Facts
	return f, read(filepath.Join(dir, "facts.json"), &f)
}

// ReadShapes reads the finished list.
func ReadShapes(dir string) ([]Shape, error) {
	var out []Shape
	return out, read(filepath.Join(dir, "shapes.json"), &out)
}

var (
	// 91551-80620: class 8, M6, 20 mm long. The class can be a letter.
	boltNumber = regexp.MustCompile(`^9[12]\d{3}-[0-9A-Z](\d\d)(\d\d)$`)
	// 93560-14010: class 1, M4, 10 mm long.
	screwNumber = regexp.MustCompile(`^93\d{3}-\d(\d)0(\d\d)$`)
	// 94151-80600: class 8, M6. The last two digits are a variant.
	nutNumber = regexp.MustCompile(`^94\d{3}-\d(\d\d)\d\d$`)
	// 95381-03020: 3.0 mm thick, 20 mm long.
	cotterNumber = regexp.MustCompile(`^95381-0(\d\d)(\d\d)$`)
	// 96111-10650: 65 mm. 96136-42501: 25 mm. 96132-51100: 11 mm.
	clampNumber = regexp.MustCompile(`^961(11-1|3\d-\d)(\d\d\d)\d$`)
)

const (
	byNumber = "fasteners-toyotaspace fasteners-overlandmetric"
	jisHead  = "From JIS B 1189, type 1. Nobody says that Toyota's own bolt follows it to the last millimeter"
)

func number(text string) float64 { v, _ := strconv.ParseFloat(text, 64); return v }

func fact(value float64, source, why string) partslist.Fact {
	basis := "published"
	if why != "" {
		basis = "estimated"
	}
	return partslist.Fact{Value: value, Unit: "mm", Source: source, Basis: basis, Why: why}
}

func (f Facts) addHead(s *Shape, l looks, d float64) {
	t := f.Threads[strconv.Itoa(int(d))]
	size := func(name string, value float64, source, why string) {
		if _, there := s.Sizes[name]; !there && value > 0 {
			s.Sizes[name] = fact(value, source, why)
		}
	}
	size("diameter", d, byNumber, "")
	size("pitch", t.Pitch, "fasteners-toyotaspace", map[bool]string{true: "The number never says it. This is Toyota's usual one"}[d >= 8])
	if l.Kind == "nut" {
		if l.PlainHead {
			size("wrench", t.Wrench, "jis-b1190-mcmaster", "As on flange nuts of this thread")
			size("height", t.Nut*0.85, "jis-b1190-mcmaster", "A bit less than a flange nut")
		} else {
			why := "From JIS B 1190. Nobody says that Toyota's own nut follows it to the last millimeter"
			size("wrench", t.Wrench, "jis-b1190-mcmaster", why)
			size("height", t.Nut, "jis-b1190-mcmaster", why)
			size("flange", t.Flange, "jis-b1190-mcmaster", why)
		}
	}
	if l.Kind == "bolt" {
		size("wrench", t.Wrench, "jis-b1189-type1", jisHead)
		if l.PlainHead {
			size("head_height", d*0.7, "jis-b1189-type1", "About 0.7 of the thread, as is usual for a head without a flange")
		} else {
			size("head_height", t.Head, "jis-b1189-type1", jisHead)
			size("flange", t.Flange, "jis-b1189-type1", jisHead)
		}
	}
	if l.Washer {
		size("washer", t.Washer, "fasteners-overlandmetric", "The middle of what was measured on Toyota's bolts of this thread: 13 to 16 mm for M6, 17 to 22 for M8")
	}
}

// ByNumber reads a standard part from its number, or says why it can't.
func (f Facts) ByNumber(num string) (Shape, error) {
	p, ok := f.Prefixes[num[:min(4, len(num))]]
	if !ok {
		return Shape{}, fmt.Errorf("nobody told us what %s numbers are", num[:min(5, len(num))])
	}
	s := Shape{PartNumber: num, Name: p.Name, Kind: p.Kind, Traits: p.traits(), Accuracy: "sized", Sizes: map[string]partslist.Fact{}}
	unread := fmt.Errorf("its digits don't follow the pattern")
	metric := func(d float64) error {
		t, known := f.Threads[strconv.Itoa(int(d))]
		if !known {
			return fmt.Errorf("no sizes for M%v in facts.json", d)
		}
		s.Thread = fmt.Sprintf("M%vx%s", d, pitch(t.Pitch))
		return nil
	}
	switch p.Kind {
	case "bolt", "stud":
		m := boltNumber.FindStringSubmatch(num)
		if m == nil {
			return s, unread
		}
		d := number(m[1])
		if err := metric(d); err != nil {
			return s, err
		}
		s.Sizes["length"] = fact(number(m[2]), byNumber, "")
		s.Name = fmt.Sprintf("%s, M%v x %v", p.Name, d, number(m[2]))
		f.addHead(&s, p.looks, d)
		if p.Kind == "stud" {
			s.Accuracy, s.Missing = "rough", []string{"Whether its length counts the end that stays in the metal"}
		}
	case "screw":
		m := screwNumber.FindStringSubmatch(num)
		if m == nil {
			return s, unread
		}
		d := number(m[1])
		if err := metric(d); err != nil {
			return s, err
		}
		s.Sizes["length"] = fact(number(m[2]), "fasteners-overlandmetric", "")
		s.Sizes["diameter"] = fact(d, "fasteners-overlandmetric", "")
		f.addHead(&s, p.looks, d)
		s.Sizes["head"] = fact(d*2, "fasteners-overlandmetric", "Twice the thread, as is usual for a pan head")
		s.Name = fmt.Sprintf("%s, M%v x %v", p.Name, d, number(m[2]))
		if p.Tapping {
			s.Thread = ""
			delete(s.Sizes, "pitch")
			s.Name = fmt.Sprintf("%s, %v x %v", p.Name, d, number(m[2]))
		}
		if p.Washer {
			s.Accuracy, s.Missing = "rough", []string{"Its head and washer: only siblings were measured"}
		}
	case "nut":
		m := nutNumber.FindStringSubmatch(num)
		if m == nil {
			return s, unread
		}
		d := number(m[1])
		if err := metric(d); err != nil {
			return s, err
		}
		f.addHead(&s, p.looks, d)
		s.Name = fmt.Sprintf("%s, M%v", p.Name, d)
		if p.Cap || p.PlainHead {
			s.Accuracy, s.Missing = "rough", []string{"Its height"}
		}
	case "cotter-pin":
		m := cotterNumber.FindStringSubmatch(num)
		if m == nil {
			return s, unread
		}
		why := "Read off its number, by the pattern of other standard parts. Nobody confirms it"
		s.Sizes["diameter"], s.Sizes["length"] = fact(number(m[1])/10, "toyota-shop-names", why), fact(number(m[2]), "toyota-shop-names", why)
		s.Name, s.Accuracy = fmt.Sprintf("%s, %v x %v", p.Name, number(m[1])/10, number(m[2])), "rough"
	case "screw-clamp", "spring-clamp":
		m := clampNumber.FindStringSubmatch(num)
		if m == nil {
			return s, unread
		}
		d := number(m[2])
		if p.Kind == "spring-clamp" {
			d /= 10
		}
		s.Sizes["inner"] = fact(d, "toyota-shop-names prius-under-bonnet", "Read off its number. One case fits: the air hose is 63 mm across in a scan, and its clamps' numbers say 62 and 65")
		s.Sizes["width"] = fact(12, "toyota-shop-names", "A usual one")
		s.Name, s.Accuracy = fmt.Sprintf("%s, %v mm", p.Name, d), "rough"
	}
	return s, nil
}

func pitch(v float64) string {
	text := strconv.FormatFloat(v, 'f', -1, 64)
	if !strings.Contains(text, ".") {
		text += ".0"
	}
	return text
}

func (f Facts) one(k single) Shape {
	s := Shape{PartNumber: k.PartNumber, Name: k.Name, Kind: k.Kind, Traits: k.traits(), Thread: k.Thread, Material: k.Material,
		Accuracy: k.Accuracy, Missing: k.Missing, Sizes: map[string]partslist.Fact{}}
	if s.Accuracy == "" {
		s.Accuracy = "sized"
	}
	for name, size := range k.Sizes {
		source := size.source
		if source == "?" {
			source = "toyota-shop-names"
		}
		s.Sizes[name] = fact(size.value, source, size.why)
	}
	if d, rest, ok := strings.Cut(strings.TrimPrefix(k.Thread, "M"), "x"); ok {
		from := k.From
		if from == "" {
			from = k.Sizes["length"].source
		}
		s.Sizes["diameter"], s.Sizes["pitch"] = fact(number(d), from, ""), fact(number(rest), from, "")
		f.addHead(&s, k.looks, number(d))
	}
	return s
}

// Make returns a shape for each number it can read, sorted by id, and why it can't make the rest.
func (f Facts) Make(numbers []string) ([]Shape, map[string]string) {
	singles := map[string]single{}
	for _, k := range f.Single {
		singles[k.PartNumber] = k
	}
	var out []Shape
	skipped, seen := map[string]string{}, map[string]bool{}
	for _, num := range numbers {
		plain := num
		if len(num) > 11 {
			plain = num[:11] // what follows is a color
		}
		if seen[plain] {
			continue
		}
		seen[plain] = true
		var s Shape
		var err error
		if k, ok := singles[plain]; ok {
			s = f.one(k)
		} else if s, err = f.ByNumber(plain); err != nil {
			skipped[plain] = err.Error()
			continue
		}
		s.ID = s.Kind + "-" + strings.ToLower(strings.ReplaceAll(plain, "-", ""))
		if file, ok := f.Files[s.ID]; ok {
			s.File, s.Accuracy, s.FileSource = file.Path, file.Accuracy, file.Source
		}
		out = append(out, s)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].ID < out[j].ID })
	return out, skipped
}

// Write saves the list, a line for each shape.
func Write(dir string, shapes []Shape) error {
	var b bytes.Buffer
	b.WriteString("[\n")
	for i, s := range shapes {
		var line bytes.Buffer
		enc := json.NewEncoder(&line)
		enc.SetEscapeHTML(false)
		if err := enc.Encode(s); err != nil {
			return err
		}
		b.WriteString("  ")
		b.Write(bytes.TrimSpace(line.Bytes()))
		if i < len(shapes)-1 {
			b.WriteByte(',')
		}
		b.WriteByte('\n')
	}
	b.WriteString("]\n")
	return os.WriteFile(filepath.Join(dir, "shapes.json"), b.Bytes(), 0o644)
}

// Check returns what's wrong with the shapes. partsDir has the list's own sources.
func Check(dir, partsDir string, shapes []Shape) ([]string, error) {
	sources, own := map[string]partslist.Source{}, map[string]partslist.Source{}
	if err := read(filepath.Join(partsDir, "sources.json"), &sources); err != nil {
		return nil, err
	}
	if err := read(filepath.Join(dir, "sources.json"), &own); err != nil {
		return nil, err
	}
	var out []string
	for id, s := range own {
		if _, twice := sources[id]; twice {
			out = append(out, "source "+id+" is in parts/sources.json too")
		}
		sources[id] = s
	}
	seen := map[string]bool{}
	for _, s := range shapes {
		if seen[s.ID] {
			out = append(out, s.ID+" is there twice")
		}
		seen[s.ID] = true
		if !slices.Contains(partslist.Grades, s.Accuracy) || s.Accuracy == "none" {
			out = append(out, s.ID+": accuracy "+s.Accuracy)
		}
		if _, ok := sources[s.FileSource]; s.File != "" && !ok {
			out = append(out, fmt.Sprintf("%s: the source of its file, %q, isn't known", s.ID, s.FileSource))
		}
		for name, size := range s.Sizes {
			for id := range strings.FieldsSeq(size.Source) {
				if _, ok := sources[id]; !ok {
					out = append(out, fmt.Sprintf("%s: size %s: source %q isn't known", s.ID, name, id))
				}
			}
			if size.Basis == "estimated" && size.Why == "" {
				out = append(out, s.ID+": size "+name+" is estimated, so it needs a why")
			}
			if size.Basis == "estimated" && s.Accuracy == "exact" && s.File == "" {
				out = append(out, s.ID+": exact, with an estimated "+name)
			}
		}
	}
	sort.Strings(out)
	return out, nil
}
