package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"maps"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"

	"github.com/vdavid/prius-v-model/internal/factory"
	"github.com/vdavid/prius-v-model/internal/imports"
	"github.com/vdavid/prius-v-model/internal/looks"
	"github.com/vdavid/prius-v-model/internal/partslist"
	"github.com/vdavid/prius-v-model/internal/why"
)

func runWhy(args []string) error {
	fs := flag.NewFlagSet("why", flag.ExitOnError)
	root := fs.String("root", ".", "the repo's root")
	missing := fs.Bool("missing", false, "list the features with a reason that our model lacks, of all assemblies or of those named")
	open := fs.Bool("open", false, "list what nobody knows for sure: purposes and features marked guess or unknown")
	unusual := fs.Bool("unusual", false, "list all that isn't standard, and how an ordinary car does it")
	if err := fs.Parse(args); err != nil {
		return err
	}
	list, problems := partslist.Load(filepath.Join(*root, "parts"))
	book, more := why.Load(filepath.Join(*root, "why"))
	if problems = append(problems, more...); len(problems) > 0 {
		return fmt.Errorf("run check first: %s", problems[0])
	}
	if *unusual {
		listUnusual(book, fs.Args())
		return nil
	}
	if *missing || *open {
		return listReasons(book, fs.Args(), *missing, *open)
	}
	if fs.NArg() == 0 {
		return fmt.Errorf("name a part, such as `why front-door-inner-frame`, or use -missing, -open, or -unusual")
	}
	for i, id := range fs.Args() {
		if i > 0 {
			fmt.Println()
		}
		if err := tell(*root, list, book, id); err != nil {
			return err
		}
	}
	return nil
}

func markOf(m why.Mark) string {
	text := m.Sure
	if len(m.Sources) > 0 {
		text += ": " + strings.Join(m.Sources, " ")
	}
	if m.Model != "" {
		text += "; " + m.Model
	}
	return "(" + text + ")"
}

// comparedOf says it in one line. Without a comparison it's standard.
func comparedOf(c *why.Compared) string {
	if c == nil {
		return "standard: like in most cars"
	}
	return strings.TrimSpace(strings.TrimSuffix(c.Kind+": "+c.Text, ": ")) + " " + markOf(c.Mark)
}

// listUnusual starts with the most special.
func listUnusual(book *why.Book, names []string) {
	in := func(file string) bool {
		return len(names) == 0 || slices.Contains(names, strings.TrimSuffix(filepath.Base(file), ".md"))
	}
	for _, kind := range []string{"unusual", "usual for hybrids", "usual for Toyota"} {
		var out []string
		add := func(what string, c *why.Compared) {
			if c != nil && c.Kind == kind {
				out = append(out, fmt.Sprintf("  %s: %s %s", what, c.Text, markOf(c.Mark)))
			}
		}
		for _, file := range slices.Sorted(maps.Keys(book.Whole)) {
			if !in(file) {
				continue
			}
			add(file, book.Whole[file])
			for _, r := range book.Reasons {
				if r.File != file {
					continue
				}
				add(strings.Join(r.Parts, ", "), r.Compared)
				for _, f := range r.Features {
					add(strings.Join(r.Parts, ", ")+", "+f.Name, f.Compared)
				}
			}
		}
		fmt.Printf("%s (%d)\n%s\n", kind, len(out), strings.Join(out, "\n"))
	}
}

func listReasons(book *why.Book, names []string, missing, open bool) error {
	unsure := func(m why.Mark) bool { return m.Sure == "guess" || m.Sure == "unknown" }
	last := ""
	for _, r := range book.Reasons {
		assembly := strings.TrimSuffix(filepath.Base(r.File), ".md")
		if len(names) > 0 && !slices.Contains(names, assembly) {
			continue
		}
		head := func() {
			if assembly != last {
				fmt.Printf("%s\n", r.File)
				last = assembly
			}
		}
		if open && unsure(r.Mark) {
			head()
			fmt.Printf("  %s: %s %s\n", strings.Join(r.Parts, ", "), r.Purpose, markOf(r.Mark))
		}
		for _, f := range r.Features {
			if missing && f.Model != "in the model" || open && unsure(f.Mark) {
				head()
				fmt.Printf("  %s, %s: %s %s\n", strings.Join(r.Parts, ", "), f.Name, f.Text, markOf(f.Mark))
			}
		}
	}
	return nil
}

// tell prints all that we know about one part, from all places at once.
func tell(root string, list *partslist.List, book *why.Book, id string) error {
	var part *partslist.Part
	var of partslist.Assembly
	system := ""
	for _, s := range list.Systems {
		for _, a := range s.Assemblies {
			for i := range a.Parts {
				if a.Parts[i].ID == id {
					part, of, system = &a.Parts[i], a, s.ID
				}
			}
		}
	}
	if part == nil {
		var near []string
		list.Parts(func(_ partslist.Assembly, p partslist.Part) {
			if strings.Contains(p.ID, id) || strings.Contains(strings.ToLower(p.Name), strings.ToLower(id)) {
				near = append(near, p.ID)
			}
		})
		return fmt.Errorf("there's no part %q. Close to it: %s", id, strings.Join(near, ", "))
	}
	used := map[string]bool{}
	fact := func(name string, f *partslist.Fact) {
		if f == nil {
			return
		}
		value := "unknown"
		if f.Value != nil {
			value = strings.TrimSpace(fmt.Sprint(f.Value, " ", f.Unit))
		}
		from := strings.TrimSpace(f.Basis + " " + f.Source)
		if from != "" {
			from = " (" + from + ")"
		}
		if f.Why != "" {
			from += ". " + f.Why
		}
		for _, one := range strings.Fields(f.Source) {
			used[one] = true
		}
		fmt.Printf("  %s: %s%s\n", name, value, from)
		for _, other := range f.Also {
			fmt.Printf("    also %v %s (%s %s)\n", other.Value, other.Unit, other.Basis, other.Source)
			used[other.Source] = true
		}
	}
	facts := func(of map[string]partslist.Fact) {
		for _, name := range slices.Sorted(maps.Keys(of)) {
			f := of[name]
			fact(strings.ReplaceAll(name, "_", " "), &f)
		}
	}

	fmt.Printf("%s: %s\n%s > %s, below %s", part.ID, part.Name, system, of.ID, part.Parent)
	if part.Kind != "" {
		fmt.Printf(", a %s part", part.Kind)
	}
	fmt.Println()

	fmt.Println("\nWhy")
	if r := book.Of(id); r == nil {
		fmt.Println("  Nobody has written down what it's for. Add it to why/.")
	} else {
		fmt.Printf("  %s %s\n", r.Purpose, markOf(r.Mark))
		for _, s := range r.Sources {
			used[s] = true
		}
		fmt.Printf("  Compared with other cars, %s\n", comparedOf(r.Compared))
		if whole := book.Whole[r.File]; whole != nil {
			fmt.Printf("  Its assembly, %s\n", comparedOf(whole))
		}
		for _, f := range r.Features {
			fmt.Printf("  - %s: %s %s\n", f.Name, f.Text, markOf(f.Mark))
			if f.Compared != nil {
				fmt.Printf("    compared with other cars, %s\n", comparedOf(f.Compared))
			}
			for _, s := range f.Sources {
				used[s] = true
			}
		}
		fmt.Printf("  %s:%d\n", r.File, r.Line)
	}

	fmt.Println("\nWhat it is")
	fact("quantity", part.Quantity)
	fact("on this car", part.Applies)
	fact("part number", part.PartNumber)
	fact("material", part.Material)
	fact("color", part.Color)
	if f := part.Fastener; f != nil {
		fmt.Printf("  fastener: %s, %g mm long, %g mm wrench, %g Nm (%s) %s\n", f.Thread, f.LengthMM, f.WrenchMM, f.TorqueNM, strings.TrimSpace(f.Source+" "+f.TorqueBy), f.Why)
		used[f.Source] = true
		used[f.TorqueBy] = true
	}
	facts(part.Sizes)
	facts(part.Facts)
	if part.Note != "" {
		fmt.Println("  note:", part.Note)
	}

	joints := map[string]bool{}
	if len(part.Motion) > 0 {
		fmt.Println("\nHow it moves")
	}
	for _, j := range part.Motion {
		joints[j.ID] = true
		to := j.To
		if to == "" {
			to = part.Parent
		}
		fmt.Printf("  %s: %s against %s", j.ID, j.Kind, to)
		if l := j.Limits; l != nil {
			bound := func(raw json.RawMessage) string {
				v, state := partslist.Bound(raw)
				if state != "known" {
					return map[string]string{"none": "no limit"}[state] + map[string]string{"unknown": "unknown"}[state]
				}
				return fmt.Sprintf("%g", v)
			}
			fmt.Printf(", from %s to %s %s. %s", bound(l.Min), bound(l.Max), l.Unit, l.Why)
			used[l.Source] = true
		}
		fmt.Println()
	}
	for _, c := range list.Couplings {
		data, _ := json.Marshal(c)
		for id := range joints {
			if strings.Contains(string(data), `"`+id+`"`) {
				fmt.Printf("  coupling %s (%s): %s\n", c.ID, c.Type, c.Why)
				break
			}
		}
	}

	fmt.Println("\nHow it comes off")
	if r := part.Removal; r != nil {
		if len(r.After) > 0 {
			fmt.Println("  after:", strings.Join(r.After, ", "))
		}
		if len(r.Undo) > 0 {
			fmt.Println("  undo:", strings.Join(r.Undo, ", "))
		}
		if r.How != "" {
			fmt.Println("  " + r.How)
		}
		used[r.Source] = true
	} else {
		fmt.Println("  Not written down.")
	}
	var first, below []string
	list.Parts(func(_ partslist.Assembly, p partslist.Part) {
		if p.Removal != nil && slices.Contains(p.Removal.After, id) {
			first = append(first, p.ID)
		}
		if p.Parent == id {
			below = append(below, p.ID)
		}
	})
	if len(first) > 0 {
		fmt.Println("  it's in the way of:", strings.Join(first, ", "))
	}
	if len(below) > 0 {
		fmt.Println("  parts on it:", strings.Join(below, ", "))
	}

	fmt.Println("\nThe model")
	if len(part.Nodes) == 0 {
		fmt.Println("  Not modeled.")
	} else {
		fmt.Printf("  how true: %s. nodes: %s\n", part.Accuracy, strings.Join(part.Nodes, ", "))
		if at := part.Place; at != nil {
			fmt.Printf("  its place: %s\n", strings.TrimSpace(strings.Join([]string{at.Basis, at.To, at.Why}, " ")))
		}
	}
	if nodes, err := looks.Nodes(looks.Models(root)); err == nil {
		for _, n := range part.Nodes {
			if at, ok := nodes[n]; ok {
				folder := filepath.Dir(at.File)
				fmt.Printf("  in %s. Read %s/CLAUDE.md\n", folder, folder)
				break
			}
		}
	}
	if k := part.Look; k != nil {
		fmt.Printf("  how real it looks: %s, by %s, beside %s. %s\n", k.Grade, k.By, k.Photo, k.Why)
	}
	for _, m := range part.Missing {
		fmt.Println("  missing:", m)
	}
	if number := part.PartNumber; number != nil && number.Value != nil {
		if shapes, err := factory.ReadShapes(filepath.Join(root, "factory")); err == nil {
			for _, s := range shapes {
				if s.PartNumber == fmt.Sprint(number.Value) {
					fmt.Printf("  the factory has a shape for its number, graded %s\n", s.Accuracy)
				}
			}
		}
	}
	if borrowed, err := imports.Read(filepath.Join(root, "imports")); err == nil {
		for _, node := range slices.Sorted(maps.Keys(borrowed.Shapes)) {
			if s := borrowed.Shapes[node]; s.Part == id {
				fmt.Printf("  borrowed shape: %s, from %s (docs/imports.md)\n", node, s.Import)
			}
		}
	}

	mentions(root, append([]string{id}, part.Nodes...), book)
	head := true
	for _, s := range slices.Sorted(maps.Keys(used)) {
		one, ok := list.Sources[s]
		if !ok {
			one, ok = book.Sources[s]
		}
		if !ok {
			continue
		}
		if head {
			fmt.Println("\nSources")
			head = false
		}
		fmt.Printf("  %s: %s %s\n", s, one.Title, one.URL)
	}
	return nil
}

// mentions prints the lines of our docs, and the known overlaps, that name the part or one of its nodes.
func mentions(root string, names []string, book *why.Book) {
	for i, n := range names {
		names[i] = regexp.QuoteMeta(n)
	}
	named := regexp.MustCompile(`(^|[^a-z0-9-])(` + strings.Join(names, "|") + `)($|[^a-z0-9-])`)
	var files []string
	for _, glob := range []string{"docs/*.md", "docs/measurements/*.md", "assemblies/*/CLAUDE.md", "assemblies/*/*/CLAUDE.md", "frame/CLAUDE.md", "blender/overlaps.json", "why/*/*.md"} {
		found, _ := filepath.Glob(filepath.Join(root, glob))
		files = append(files, found...)
	}
	head := true
	for _, file := range files {
		data, err := os.ReadFile(file)
		if err != nil {
			continue
		}
		for i, line := range strings.Split(string(data), "\n") {
			if !named.MatchString(line) || slices.ContainsFunc(book.Reasons, func(r *why.Reason) bool {
				return r.File == file && r.Line == i+1 && named.MatchString(strings.Join(r.Parts, " "))
			}) {
				continue
			}
			if head {
				fmt.Println("\nAlso named in")
				head = false
			}
			line = strings.TrimSpace(line)
			if r := []rune(line); len(r) > 240 {
				line = string(r[:240]) + " …"
			}
			fmt.Printf("  %s:%d: %s\n", file, i+1, line)
		}
	}
}
