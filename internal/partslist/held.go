package partslist

import (
	"encoding/json"
	"fmt"
	"os"
	"strings"
)

// Held is what blender/gaps.mjs found hanging in the air, or standing in a neighbor that has no opening for it.
type Held struct {
	Loose []struct {
		Parts    []string `json:"parts"`
		Drawings []string `json:"drawings"`
	} `json:"loose"`
	Pierce []struct {
		Pair []string `json:"pair"`
		Most float64  `json:"most"`
	} `json:"pierce"`
}

// ReadHeld reads parts/generated/held.json. Without the file there's nothing to say.
func ReadHeld(path string) (Held, error) {
	var held Held
	data, err := os.ReadFile(path)
	if os.IsNotExist(err) {
		return held, nil
	}
	if err != nil {
		return held, err
	}
	if err := json.Unmarshal(data, &held); err != nil {
		return held, fmt.Errorf("%s: %w", path, err)
	}
	return held, nil
}

// Notice names the first few. It never fails the check: the list is for the owner to pick from.
func (h Held) Notice() string {
	if len(h.Loose)+len(h.Pierce) == 0 {
		return ""
	}
	var first []string
	for _, one := range h.Loose[:min(4, len(h.Loose))] {
		name := one.Parts[0]
		if len(one.Drawings) > 0 {
			name += " (" + one.Drawings[0] + ")"
		}
		first = append(first, name)
	}
	return fmt.Sprintf("%d parts or small groups touch nothing, and %d stand in a neighbor without an opening (docs/redo.md, with the drawings that show what holds them): %s, …", len(h.Loose), len(h.Pierce), strings.Join(first, ", "))
}
