package partslist

import (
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
}

// SystemStatus is one row of the status.
type SystemStatus struct {
	ID      string `json:"id"`
	OnCar   int    `json:"on_this_car"`
	Listed  int    `json:"listed"`
	Modeled int    `json:"modeled"`
}

// Status counts what we have. It keeps what's known apart from what's guessed, and has no single number for accuracy,
// since that would hide more than it says.
type Status struct {
	Named struct {
		Total   int `json:"total"`
		OnCar   int `json:"on_this_car"`
		Unknown int `json:"unknown"`
		No      int `json:"not_on_this_car"`
	} `json:"named_parts"`
	Modeled struct {
		Count   int            `json:"count"`
		Of      int            `json:"of"`
		Percent float64        `json:"percent"`
		Systems []SystemStatus `json:"systems"`
	} `json:"modeled"`
	List struct {
		Parts           int      `json:"parts"`
		Modeled         int      `json:"modeled"`
		WithoutCatalog  []string `json:"without_catalog_group"`
		SectionsNowhere []string `json:"catalog_sections_in_no_assembly"`
	} `json:"our_list"`
	Grades map[string]int `json:"grades_of_modeled_parts"`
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
func (l *List) Status(groups []CatalogGroup) Status {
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
				}
				matches := p.match(a.CatalogSections, sections, byCode, byNumber)
				if len(matches) == 0 {
					st.List.WithoutCatalog = append(st.List.WithoutCatalog, p.ID)
				}
				for _, code := range matches {
					listed[code] = s.ID
					modeled[code] = modeled[code] || has3D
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
	rows := map[string]*SystemStatus{}
	for _, s := range l.Systems {
		rows[s.ID] = &SystemStatus{ID: s.ID}
	}
	rows[""] = &SystemStatus{ID: "(no system)"}
	for _, g := range groups {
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

// Print writes the status for people.
func (st Status) Print(w io.Writer) {
	fmt.Fprintf(w, "Named parts in the catalog: %d. On this car: %d. Unknown: %d. Not on it: %d.\n", st.Named.Total, st.Named.OnCar, st.Named.Unknown, st.Named.No)
	fmt.Fprintf(w, "Modeled: %d of %d named parts on this car (%.1f%%).\n\n", st.Modeled.Count, st.Modeled.Of, st.Modeled.Percent)
	fmt.Fprintln(w, "system                   on car  listed  modeled")
	for _, s := range st.Modeled.Systems {
		fmt.Fprintf(w, "%-24s %6d  %6d  %7d\n", s.ID, s.OnCar, s.Listed, s.Modeled)
	}
	fmt.Fprintf(w, "\nOur list: %d parts, %d with a 3D node of their own. How true those are:", st.List.Parts, st.List.Modeled)
	for _, g := range Grades[:len(Grades)-1] {
		fmt.Fprintf(w, " %s %d", g, st.Grades[g])
	}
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
