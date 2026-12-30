package partslist

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"maps"
	"os"
	"os/exec"
	"path/filepath"
	"slices"
	"strings"
)

const retest = "run node blender/leaks.mjs --changed"

// Leaks is what the last leak test of each fluid's way found, and which of its models changed since.
type Leaks struct {
	// Wrong lists what leaks or is blocked, a line each.
	Wrong []string
	// Stale has the ways whose committed models differ from those that were tested, and Working those whose models somebody is still changing.
	Stale, Working []string
}

// ReadLeaks compares blender/leaks-seen.json, which leaks.mjs writes, with the models on disk. Without a file there's nothing to say.
func ReadLeaks(root string) (Leaks, error) {
	return readLeaks(root, func(path string) bool {
		out, err := exec.Command("git", "-C", root, "status", "--porcelain", "--", path).Output()
		return err == nil && len(out) > 0
	})
}

func readLeaks(root string, changing func(path string) bool) (Leaks, error) {
	var out Leaks
	data, err := os.ReadFile(filepath.Join(root, "blender/leaks-seen.json"))
	if errors.Is(err, fs.ErrNotExist) {
		return out, nil
	}
	if err != nil {
		return out, err
	}
	var seen map[string]struct {
		Models map[string]string `json:"models"`
		Wrong  []string          `json:"wrong"`
	}
	if err := json.Unmarshal(data, &seen); err != nil {
		return out, fmt.Errorf("blender/leaks-seen.json: %w", err)
	}
	sums := map[string]string{}
	for _, name := range slices.Sorted(maps.Keys(seen)) {
		for _, wrong := range seen[name].Wrong {
			out.Wrong = append(out.Wrong, name+": "+wrong)
		}
		var committed, working []string
		for _, path := range slices.Sorted(maps.Keys(seen[name].Models)) {
			if _, ok := sums[path]; !ok {
				model, err := os.ReadFile(filepath.Join(root, path))
				if err != nil {
					return out, err
				}
				sum := sha256.Sum256(model)
				sums[path] = hex.EncodeToString(sum[:])[:16]
			}
			if sums[path] == seen[name].Models[path] {
				continue
			}
			if short := filepath.Base(filepath.Dir(path)); changing(path) {
				working = append(working, short)
			} else {
				committed = append(committed, short)
			}
		}
		if len(committed) > 0 {
			out.Stale = append(out.Stale, fmt.Sprintf("%s (%s)", name, strings.Join(committed, ", ")))
		} else if len(working) > 0 {
			out.Working = append(out.Working, fmt.Sprintf("%s (%s)", name, strings.Join(working, ", ")))
		}
	}
	return out, nil
}

// Problems fails the check: a leak, or a model that was committed without the test. A break often comes from a neighbor that moved, and whoever moved it didn't look.
func (l Leaks) Problems() []string {
	var out []string
	for _, wrong := range l.Wrong {
		out = append(out, "leak test: "+wrong)
	}
	if len(l.Stale) > 0 {
		out = append(out, fmt.Sprintf("leak test: these were committed after their last test: %s. Please %s (half a minute)", strings.Join(l.Stale, ", "), retest))
	}
	return out
}

// Notice is about models that aren't committed yet: they may be another agent's, so they don't fail the check.
func (l Leaks) Notice() string {
	if len(l.Working) == 0 {
		return ""
	}
	return fmt.Sprintf("Before you push: %s, since these changed: %s", retest, strings.Join(l.Working, ", "))
}
