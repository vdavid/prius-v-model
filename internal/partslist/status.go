package partslist

import (
	_ "embed"
	"fmt"
	"io"
	"slices"
	"sort"
	"strings"
)

// CatalogGroup is one named part of the private catalog.
type CatalogGroup struct {
	Code     string
	Sections []string
	Applies  string // its best line: yes, unknown, or no
	Numbers  []string
	Fitting  []string // the ones that fit this car
	Name     string
	Welded   bool // a sheet of the body that only comes off with a saw
}

// Shell is the part that stands for all welded sheets, which nobody takes apart: they count as this one.
const Shell = "body-shell-frame"

// Made is what the factory has, for Status: its shapes by part number, and the standard fasteners that the catalog only draws.
type Made struct {
	Shapes map[string]string // part number to grade
	Drawn  []string
}

// SystemStatus is one row of the status.
type SystemStatus struct {
	ID      string `json:"id"`
	OnCar   int    `json:"on_this_car"`
	Listed  int    `json:"listed"`
	Shape   int    `json:"shape_only"` // it has a shape, and no place in the car yet
	Modeled int    `json:"modeled"`    // shape and place
}

//go:embed no-model.txt
var noModelText string

// noModel says why a named part of the catalog gets no shape of its own, by its code.
func noModel() map[string]string {
	reasons := map[string]string{}
	for _, line := range strings.Split(noModelText, "\n") {
		if code, why, found := strings.Cut(line, ": "); found && !strings.HasPrefix(line, "#") {
			reasons[code] = why
		}
	}
	return reasons
}

// NotPlaced is a named part on this car that has no shape at its place yet.
type NotPlaced struct {
	System string
	Group  CatalogGroup
	Listed bool // our list has it, without a node
}

// Status counts what we have. It keeps what's known apart from what's guessed, and has no single number for accuracy,
// since that would hide more than it says.
type Status struct {
	Named struct {
		Total   int `json:"total"`
		OnCar   int `json:"on_this_car"`
		Unknown int `json:"unknown"`
		No      int `json:"not_on_this_car"`
		Welded  int `json:"welded_into_the_shell"` // on this car, but in none of the counts: the shell counts as one instead
	} `json:"named_parts"`
	Modeled struct {
		Count   int            `json:"count"`
		Of      int            `json:"of"`
		Percent float64        `json:"percent"`
		Systems []SystemStatus `json:"systems"`
	} `json:"modeled"`
	Places    PlaceCount  `json:"places_of_named_parts"`
	NotPlaced []NotPlaced `json:"-"` // `status -missing` prints it
	Shapes    struct {
		Made        int            `json:"made"` // part numbers with a shape from the factory
		Grades      map[string]int `json:"grades"`
		NamedOnly   int            `json:"named_parts_with_only_a_shape"`
		Drawn       int            `json:"fasteners_only_drawn"`
		DrawnShaped int            `json:"of_them_with_a_shape"`
		DrawnPlaced int            `json:"of_them_placed"`
	} `json:"shapes"`
	List struct {
		Parts           int      `json:"parts"`
		Modeled         int      `json:"modeled"`
		WithoutCatalog  []string `json:"without_catalog_group"`
		SectionsNowhere []string `json:"catalog_sections_in_no_assembly"`
	} `json:"our_list"`
	Grades map[string]int `json:"grades_of_modeled_parts"`
	Looks  LookCount      `json:"looks_of_modeled_parts"`
	Sizes  struct {
		Published int `json:"published"`
		Measured  int `json:"measured"`
		Fitted    int `json:"fitted_to_photos"`
		Guessed   int `json:"guessed"`
		Unknown   int `json:"unknown"`
		Disputed  int `json:"sources_disagree"`
	} `json:"sizes"`
	Motion struct {
		Parts        int `json:"moving_parts"`
		Joints       int `json:"joints"`
		UnknownAxis  int `json:"unknown_axis"`
		UnknownLimit int `json:"unknown_limit"`
		Couplings    int `json:"couplings"`
	} `json:"motion"`
}

// Status compares the list with the catalog.
func (l *List) Status(groups []CatalogGroup, made Made) Status {
	var st Status
	systemOf := map[string]string{} // catalog section to our system
	for _, s := range l.Systems {
		for _, a := range s.Assemblies {
			for _, section := range a.CatalogSections {
				if systemOf[section] == "" {
					systemOf[section] = s.ID
				}
			}
		}
	}
	byCode, byNumber := map[string]CatalogGroup{}, map[string][]CatalogGroup{}
	nowhere := map[string]bool{}
	for _, g := range groups {
		byCode[g.Code] = g
		for _, n := range g.Numbers {
			byNumber[n] = append(byNumber[n], g)
		}
		for _, s := range g.Sections {
			if systemOf[s] == "" {
				nowhere[s] = true
			}
		}
	}
	listed, modeled := map[string]string{}, map[string]bool{} // listed: group to the system that has it
	byID, shows := l.byID(), map[string][]*Part{}             // shows: group to our parts that show it
	st.Grades = map[string]int{}
	st.List.WithoutCatalog, st.List.SectionsNowhere = []string{}, []string{}
	for _, s := range l.Systems {
		var sections []string
		for _, a := range s.Assemblies {
			sections = append(sections, a.CatalogSections...)
		}
		for _, a := range s.Assemblies {
			for _, p := range a.Parts {
				st.List.Parts++
				has3D := len(p.Nodes) > 0 && p.Accuracy != "none"
				if has3D {
					st.List.Modeled++
					st.Grades[p.Accuracy]++
					st.Looks.add(p.Look)
				}
				matches := p.match(a.CatalogSections, sections, byCode, byNumber)
				if len(matches) == 0 && p.ID != Shell {
					st.List.WithoutCatalog = append(st.List.WithoutCatalog, p.ID)
				}
				for _, code := range matches {
					listed[code] = s.ID
					modeled[code] = modeled[code] || has3D
					if has3D {
						shows[code] = append(shows[code], byID[p.ID])
					}
				}
				for _, size := range p.Sizes {
					st.countSize(size)
				}
				if f := p.Fastener; f != nil {
					st.Sizes.Published++
				}
				moves := false
				for _, j := range p.Motion {
					if jointUnits[j.Kind] == "" && j.Kind != "flex" {
						continue
					}
					moves = true
					st.Motion.Joints++
					if j.Axis != nil && j.Axis.Value == nil {
						st.Motion.UnknownAxis++
					}
					if j.Limits != nil {
						_, low := Bound(j.Limits.Min)
						_, high := Bound(j.Limits.Max)
						if low == "unknown" || high == "unknown" {
							st.Motion.UnknownLimit++
						}
					}
				}
				if moves {
					st.Motion.Parts++
				}
			}
		}
	}
	st.Motion.Couplings = len(l.Couplings)
	placed := map[string][]*Part{} // those of them that count
	rows := map[string]*SystemStatus{}
	for _, s := range l.Systems {
		rows[s.ID] = &SystemStatus{ID: s.ID}
	}
	rows[""] = &SystemStatus{ID: "(no system)"}
	for _, g := range groups {
		if g.Welded && g.Applies == "yes" && !modeled[g.Code] {
			st.Named.Welded++
			continue
		}
		st.Named.Total++
		switch g.Applies {
		case "no":
			st.Named.No++
			continue
		case "unknown":
			st.Named.Unknown++
			continue
		}
		st.Named.OnCar++
		system := listed[g.Code] // several systems can share a section
		for _, section := range g.Sections {
			if system == "" {
				system = systemOf[section]
			}
		}
		row := rows[system]
		row.OnCar++
		if listed[g.Code] != "" {
			row.Listed++
		}
		if modeled[g.Code] {
			row.Modeled++
			st.Modeled.Count++
			placed[g.Code] = shows[g.Code]
			continue
		}
		st.NotPlaced = append(st.NotPlaced, NotPlaced{System: system, Group: g, Listed: listed[g.Code] != ""})
		if slices.ContainsFunc(g.Fitting, func(n string) bool { return made.Shapes[plainColor(n)] != "" }) {
			row.Shape++
			st.Shapes.NamedOnly++
		}
	}
	if st.Named.Welded > 0 {
		l.countShell(&st, rows)
		if shell := byID[Shell]; shell != nil && len(shell.Nodes) > 0 {
			placed[Shell] = []*Part{shell}
		}
	}
	st.Places = countPlaces(placed, byID)
	st.Shapes.Made, st.Shapes.Grades = len(made.Shapes), map[string]int{}
	for _, grade := range made.Shapes {
		st.Shapes.Grades[grade]++
	}
	numbers := map[string]bool{}
	for _, p := range l.parts() {
		if p.PartNumber != nil && len(p.Nodes) > 0 {
			numbers[fmt.Sprint(p.PartNumber.Value)] = true
		}
	}
	st.Shapes.Drawn = len(made.Drawn)
	for _, n := range made.Drawn {
		if made.Shapes[plainColor(n)] != "" {
			st.Shapes.DrawnShaped++
		}
		if numbers[n] {
			st.Shapes.DrawnPlaced++
		}
	}
	st.Modeled.Of = st.Named.OnCar
	if st.Modeled.Of > 0 {
		st.Modeled.Percent = 100 * float64(st.Modeled.Count) / float64(st.Modeled.Of)
	}
	for id, row := range rows {
		if id != "" || row.OnCar > 0 {
			st.Modeled.Systems = append(st.Modeled.Systems, *row)
		}
	}
	slices.SortFunc(st.Modeled.Systems, func(a, b SystemStatus) int {
		if a.OnCar != b.OnCar {
			return b.OnCar - a.OnCar
		}
		if a.ID < b.ID {
			return -1
		}
		return 1
	})
	for s := range nowhere {
		st.List.SectionsNowhere = append(st.List.SectionsNowhere, s)
	}
	sort.Strings(st.List.SectionsNowhere)
	return st
}

// countShell adds the one part that stands for the welded sheets.
func (l *List) countShell(st *Status, rows map[string]*SystemStatus) {
	for _, s := range l.Systems {
		for _, a := range s.Assemblies {
			for _, p := range a.Parts {
				if p.ID != Shell {
					continue
				}
				st.Named.Total++
				st.Named.OnCar++
				rows[s.ID].OnCar++
				rows[s.ID].Listed++
				if len(p.Nodes) > 0 && p.Accuracy != "none" {
					rows[s.ID].Modeled++
					st.Modeled.Count++
				}
			}
		}
	}
}

// plainColor cuts off what follows a number for its color: 90467-08186-C0 has the shape of 90467-08186.
func plainColor(number string) string { return number[:min(11, len(number))] }

func (st *Status) countSize(f Fact) {
	if f.Value == nil {
		st.Sizes.Unknown++
		return
	}
	switch f.Basis {
	case "standard", "published":
		st.Sizes.Published++
	case "measured":
		st.Sizes.Measured++
	case "fitted":
		st.Sizes.Fitted++
	default:
		st.Sizes.Guessed++
	}
	for _, other := range f.Also {
		if fmt.Sprint(other.Value) != fmt.Sprint(f.Value) {
			st.Sizes.Disputed++
			break
		}
	}
}

// match finds a part's catalog groups: by the codes it names, or by its number, first within its assembly's sections, and
// then within its system's. The same bolt sits in many places, so it never looks further.
func (p Part) match(assembly, system []string, byCode map[string]CatalogGroup, byNumber map[string][]CatalogGroup) []string {
	var out []string
	for _, code := range p.Groups {
		if _, ok := byCode[code]; ok {
			out = append(out, code)
		}
	}
	if len(p.Groups) > 0 || p.PartNumber == nil || p.PartNumber.Value == nil {
		return out
	}
	number, _ := p.PartNumber.Value.(string)
	for _, sections := range [][]string{assembly, system} {
		for _, g := range byNumber[number] {
			if slices.ContainsFunc(g.Sections, func(s string) bool { return slices.Contains(sections, s) }) {
				out = append(out, g.Code)
			}
		}
		if len(out) > 0 {
			break
		}
	}
	return out
}

// PrintMissing lists the named parts of one system that have no shape at their place, by catalog section. It says no
// when there's no such system.
func (st Status) PrintMissing(w io.Writer, system string) bool {
	if !slices.ContainsFunc(st.Modeled.Systems, func(s SystemStatus) bool { return s.ID == system }) {
		return false
	}
	var rows []NotPlaced
	for _, p := range st.NotPlaced {
		if p.System == system {
			rows = append(rows, p)
		}
	}
	slices.SortFunc(rows, func(a, b NotPlaced) int {
		return strings.Compare(strings.Join(a.Group.Sections, ",")+a.Group.Code, strings.Join(b.Group.Sections, ",")+b.Group.Code)
	})
	reasons, needless := noModel(), 0
	for _, p := range rows {
		note := ""
		if why := reasons[p.Group.Code]; why != "" {
			needless++
			note = "  needs none: " + why
		}
		if p.Listed {
			note = "  (listed, without a node)"
		}
		fmt.Fprintf(w, "%-10s %-8s %-52s %s%s\n", strings.Join(p.Group.Sections, ","), p.Group.Code, p.Group.Name, strings.Join(p.Group.Fitting, " "), note)
	}
	fmt.Fprintf(w, "%d named parts of %s have no place yet. %d of them need none.\n", len(rows), system, needless)
	return true
}

// Print writes the status for people.
func (st Status) Print(w io.Writer) {
	fmt.Fprintf(w, "%d of %d named parts on this car (%.1f%%) have a shape of their own at a place with a reason. That's the number to report first.\n\n",
		st.Places.Reason, st.Modeled.Of, 100*float64(st.Places.Reason)/float64(max(1, st.Modeled.Of)))
	fmt.Fprint(w, st.Places)
	fmt.Fprintf(w, "All five: %d of %d are in the model somewhere (%.1f%%). Shape only: %d more, with no place yet.\n\n", st.Modeled.Count, st.Modeled.Of, st.Modeled.Percent, st.Shapes.NamedOnly)
	fmt.Fprintf(w, "Named parts in the catalog: %d. On this car: %d. Unknown: %d. Not on it: %d.\n", st.Named.Total, st.Named.OnCar, st.Named.Unknown, st.Named.No)
	if st.Named.Welded > 0 {
		fmt.Fprintf(w, "Left out: %d welded sheets under the skin. They never come apart, so all of them count as one part, the body shell.\n", st.Named.Welded)
	}
	fmt.Fprintf(w, "Fasteners that the catalog only draws: %d. With a shape: %d. Placed: %d.\n", st.Shapes.Drawn, st.Shapes.DrawnShaped, st.Shapes.DrawnPlaced)
	fmt.Fprintf(w, "The factory's shapes: %d part numbers:", st.Shapes.Made)
	for _, g := range Grades[:len(Grades)-1] {
		fmt.Fprintf(w, " %s %d", g, st.Shapes.Grades[g])
	}
	fmt.Fprint(w, ".\n\n")
	fmt.Fprintln(w, "system                   on car  listed  shape only  placed")
	for _, s := range st.Modeled.Systems {
		fmt.Fprintf(w, "%-24s %6d  %6d  %10d  %6d\n", s.ID, s.OnCar, s.Listed, s.Shape, s.Modeled)
	}
	fmt.Fprintf(w, "\nOur list: %d parts, %d with a 3D node of their own. How true those are:", st.List.Parts, st.List.Modeled)
	for _, g := range Grades[:len(Grades)-1] {
		fmt.Fprintf(w, " %s %d", g, st.Grades[g])
	}
	fmt.Fprintf(w, ".\nHow real they look: %s", st.Looks)
	z := st.Sizes
	fmt.Fprintf(w, ".\nSizes: %d published or standard, %d measured, %d fitted to photos, %d guessed, %d unknown. Sources disagree on %d.\n",
		z.Published, z.Measured, z.Fitted, z.Guessed, z.Unknown, z.Disputed)
	m := st.Motion
	fmt.Fprintf(w, "Motion: %d moving parts with %d joints, %d with an unknown axis, %d with an unknown limit. %d couplings.\n",
		m.Parts, m.Joints, m.UnknownAxis, m.UnknownLimit, m.Couplings)
	if n := len(st.List.WithoutCatalog); n > 0 {
		fmt.Fprintf(w, "In our list but in no catalog group (%d): %v\n", n, st.List.WithoutCatalog)
	}
	if len(st.List.SectionsNowhere) > 0 {
		fmt.Fprintf(w, "Catalog sections in no assembly of ours: %v\n", st.List.SectionsNowhere)
	}
}

// CheckNumbers compares our part numbers with the catalog's, for those that name it as their source. It catches typos and
// numbers written from memory.
func (l *List) CheckNumbers(catalog map[string]string) []string {
	var out []string
	for _, p := range l.parts() {
		if p.PartNumber == nil || p.PartNumber.Value == nil || !slices.Contains(strings.Fields(p.PartNumber.Source), "catalog") {
			continue
		}
		number := fmt.Sprint(p.PartNumber.Value)
		switch applies, known := catalog[number]; {
		case !known:
			out = append(out, p.ID+": the catalog has no part number "+number)
		case applies == "no" && p.Applies != nil && p.Applies.Value == "yes":
			out = append(out, p.ID+": the catalog says that "+number+" isn't for this car")
		}
	}
	return out
}
