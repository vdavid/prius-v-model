package partslist

import (
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"maps"
	"os"
	"slices"
)

// Mass is what blender/weigh.mjs found for a part, each piece of it. docs/format.md, "Masses".
type Mass struct {
	KG     float64 `json:"kg"`
	Count  int     `json:"count"`
	Basis  string  `json:"basis"`
	Error  float64 `json:"error"`
	Source string  `json:"source"`
}

func (m Mass) String() string {
	source := ""
	if m.Source != "" {
		source = " by " + m.Source
	}
	return fmt.Sprintf("%.3g kg ± %.0f%%, %s%s", m.KG, m.Error*100, m.Basis, source)
}

// Masses is parts/generated/masses.json.
type Masses struct {
	Parts    map[string]Mass `json:"parts"`
	Warnings []string        `json:"warnings"`
}

// ReadMasses reads the masses that weigh.mjs wrote. Without a file there are none.
func ReadMasses(path string) (Masses, error) {
	var out Masses
	data, err := os.ReadFile(path)
	if errors.Is(err, fs.ErrNotExist) {
		return out, nil
	}
	if err != nil {
		return out, err
	}
	return out, json.Unmarshal(data, &out)
}

// MassWarnings says what's implausible, and what has no mass yet. They never make the check fail: a part may be new, or heavy for a reason.
func (l *List) MassWarnings(m Masses) []string {
	out := slices.Clone(m.Warnings)
	missing := 0
	for _, p := range l.parts() {
		if m.Parts[p.ID].KG == 0 {
			missing++
		}
	}
	if missing > 0 {
		out = append(out, fmt.Sprintf("%d parts have no mass yet: run node blender/weigh.mjs", missing))
	}
	return out
}

// CheckDensities finds materials that weigh.mjs couldn't weigh, since it stops at one without a density.
func CheckDensities(materials, weights string) ([]string, error) {
	var has, known struct {
		Materials map[string]json.RawMessage `json:"materials"`
	}
	for path, into := range map[string]any{materials: &has, weights: &known} {
		data, err := os.ReadFile(path)
		if err != nil {
			return nil, err
		}
		if err := json.Unmarshal(data, into); err != nil {
			return nil, fmt.Errorf("%s: %w", path, err)
		}
	}
	var out []string
	for _, name := range slices.Sorted(maps.Keys(has.Materials)) {
		if known.Materials[name] == nil {
			out = append(out, fmt.Sprintf("materials/materials.json: %s has no density. Add one, and the wall of an open sheet of it, to materials in blender/weights.json", name))
		}
	}
	return out, nil
}
