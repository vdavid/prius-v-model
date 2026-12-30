// Package families sorts the car's parts by how they can be made. rules.txt has the rules, docs/factory.md what they mean.
package families

import (
	_ "embed"
	"fmt"
	"regexp"
	"slices"
	"strings"
)

//go:embed rules.txt
var rulesText string

// Rest is where a part lands that no rule fits.
const Rest = "unsorted"

type rule struct {
	family, look string
	fits         *regexp.Regexp
}

// Part is what the rules look at.
type Part struct {
	Name     string
	Numbers  []string // only those that may be on this car
	Sections []string
}

// Rules sorts parts.
type Rules []rule

// Load reads the rules.
func Load() (Rules, error) {
	var out Rules
	for i, line := range strings.Split(rulesText, "\n") {
		line = strings.TrimSpace(line)
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		cells := strings.SplitN(line, " | ", 3)
		if len(cells) != 3 || !slices.Contains([]string{"name", "number", "section", "both"}, cells[1]) {
			return nil, fmt.Errorf("rules.txt:%d: write it as family | name, number, section, or both | expression", i+1)
		}
		fits, err := regexp.Compile(cells[2])
		if err != nil {
			return nil, fmt.Errorf("rules.txt:%d: %w", i+1, err)
		}
		out = append(out, rule{cells[0], cells[1], fits})
	}
	return out, nil
}

// Family names the first family that fits.
func (r Rules) Family(p Part) string {
	for _, one := range r {
		var texts []string
		switch one.look {
		case "name":
			texts = []string{p.Name}
		case "number":
			texts = p.Numbers
		case "section":
			texts = p.Sections
		case "both":
			for _, s := range p.Sections {
				texts = append(texts, s+" "+p.Name)
			}
		}
		if slices.ContainsFunc(texts, one.fits.MatchString) {
			return one.family
		}
	}
	return Rest
}

//go:embed comes-off.txt
var comesOffText string

// ComesOff has the codes of body structure that isn't welded, with why. comes-off.txt says how they were found.
func ComesOff() (map[string]string, error) {
	out := map[string]string{}
	for i, line := range strings.Split(comesOffText, "\n") {
		if line = strings.TrimSpace(line); line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		code, why, ok := strings.Cut(line, " ")
		if !ok || out[code] != "" {
			return nil, fmt.Errorf("comes-off.txt:%d: write each code once, and why it comes off", i+1)
		}
		out[code] = why
	}
	return out, nil
}

// Welded says whether a part is a sheet of the body that only comes off with a saw.
func (r Rules) Welded(code string, p Part, comesOff map[string]string) bool {
	return comesOff[code] == "" && r.Family(p) == "body-structure"
}
