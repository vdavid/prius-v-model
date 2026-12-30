package partslist

import (
	"fmt"
	"slices"
	"strings"
)

// LookGrades says how real a part looks, best first. It has nothing to do with its size. docs/looks.md defines them.
var LookGrades = []string{"like-photo", "good", "plain", "wrong"}

// Look is how a part compares with a photo of the real one.
type Look struct {
	Grade     string            `json:"grade,omitempty"`
	By        string            `json:"by,omitempty"`        // builder or review. Only a review is final
	Photo     string            `json:"photo,omitempty"`     // the file it was compared with, below private/photos
	View      []float64         `json:"view,omitempty"`      // where that was taken from: degrees around from the front to the car's left, degrees up, and roll
	Crop      []float64         `json:"crop,omitempty"`      // the part of the photo that shows it: left, top, width, height, in its pixels
	Without   map[string]string `json:"without,omitempty"`   // details of its kind that this one really doesn't have, and how we know
	Triangles int               `json:"triangles,omitempty"` // of the model that was graded, so that a changed one asks for a new grade
	Why       string            `json:"why,omitempty"`
}

func checkLook(p Part, where string, say sayer) {
	look := p.Look
	if look == nil {
		return
	}
	for detail, why := range look.Without {
		if why == "" {
			say(where, "look: say how we know that it has no %s", detail)
		}
	}
	if look.View != nil && len(look.View) != 3 {
		say(where, "look: view is [around, up, roll], in degrees")
	}
	if look.Crop != nil && len(look.Crop) != 4 {
		say(where, "look: crop is [left, top, width, height], in the photo's pixels")
	}
	if strings.HasPrefix(look.Photo, "/") || strings.Contains(look.Photo, "private") {
		say(where, "look: write the photo's path below private/photos, like hybrid-battery/06-left-side.jpg")
	}
	if look.Grade == "" {
		return
	}
	switch {
	case !slices.Contains(LookGrades, look.Grade):
		say(where, "look %q: use one of %s", look.Grade, strings.Join(LookGrades, ", "))
	case len(p.Nodes) == 0:
		say(where, "it has a grade for its looks, and no nodes")
	case look.By != "builder" && look.By != "review":
		say(where, "look: by is builder or review")
	case look.By == "builder" && look.Grade == "like-photo":
		say(where, "look: whoever built a part can't call it like-photo")
	case look.Photo == "" && (look.Grade == "like-photo" || look.Grade == "good"):
		say(where, "look %s needs the photo that it was compared with", look.Grade)
	case look.Why == "":
		say(where, "look: say in why what still differs from the photo, or what's plain")
	}
}

// LookCount counts grades. Those that only the builder gave are apart, since they aren't final.
type LookCount struct {
	Reviewed map[string]int `json:"reviewed"`
	Builder  map[string]int `json:"only_by_the_builder"`
	None     int            `json:"not_compared"`
}

func (c *LookCount) add(look *Look) {
	if c.Reviewed == nil {
		c.Reviewed, c.Builder = map[string]int{}, map[string]int{}
	}
	switch {
	case look == nil || look.Grade == "":
		c.None++
	case look.By == "review":
		c.Reviewed[look.Grade]++
	default:
		c.Builder[look.Grade]++
	}
}

func (c LookCount) String() string {
	line := func(of map[string]int) string {
		var out []string
		for _, g := range LookGrades {
			out = append(out, fmt.Sprintf("%s %d", g, of[g]))
		}
		return strings.Join(out, ", ")
	}
	return fmt.Sprintf("reviewed: %s. Only by who built them: %s. Not compared with a photo: %d", line(c.Reviewed), line(c.Builder), c.None)
}

// Parts are all parts, with the assembly that each is in.
func (l *List) Parts(visit func(Assembly, Part)) {
	for _, s := range l.Systems {
		for _, a := range s.Assemblies {
			for _, p := range a.Parts {
				visit(a, p)
			}
		}
	}
}

// CatalogNames gives each part the names that the private catalog has for it.
func (l *List) CatalogNames(groups []CatalogGroup) map[string]CatalogGroup {
	byCode, byNumber := map[string]CatalogGroup{}, map[string][]CatalogGroup{}
	for _, g := range groups {
		byCode[g.Code] = g
		for _, n := range g.Numbers {
			byNumber[n] = append(byNumber[n], g)
		}
	}
	out := map[string]CatalogGroup{}
	for _, s := range l.Systems {
		var sections []string
		for _, a := range s.Assemblies {
			sections = append(sections, a.CatalogSections...)
		}
		for _, a := range s.Assemblies {
			for _, p := range a.Parts {
				if found := p.match(a.CatalogSections, sections, byCode, byNumber); len(found) > 0 {
					out[p.ID] = byCode[found[0]]
				}
			}
		}
	}
	return out
}
