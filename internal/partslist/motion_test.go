package partslist

import (
	"encoding/json"
	"strings"
	"testing"
)

// problems checks one part with these joints, and these couplings.
func problems(t *testing.T, motion, couplings string) string {
	t.Helper()
	part := `{"id": "wheel", "name": "Wheel", "parent": "gears", "nodes": ["a", "b", "c"], "place": {"basis": "unknown"}, "missing": ["All"], "accuracy": "rough",
	  "quantity": {"value": 1, "source": "book"}, "applies": {"value": "yes", "source": "book", "why": "It is"}, "motion": [` + motion + `]}`
	return strings.Join(check(t, map[string]string{
		"sources.json":   sources,
		"couplings.json": `[` + couplings + `]`,
		"things.json":    `{"id": "things", "name": "Things", "assemblies": [{"id": "gears", "name": "Gears", "status": "modeled", "parts": [` + part + `]}]}`,
	}), "\n")
}

const fact = `, "source": "book", "basis": "published"}`

func turn(id, node string) string {
	return `{"id": "` + id + `", "joint": "turn", "node": "` + node + `", "axis": {"value": [1, 0, 0]` + fact + `, "limits": {"unit": "deg"` + fact + `}`
}

func TestDifferentialAndTables(t *testing.T) {
	joints := turn("one", "a") + "," + turn("two", "b") + "," + turn("three", "c")
	for name, c := range map[string]struct{ coupling, want string }{
		"a good differential":    {`{"id": "d", "type": "differential", "why": "w", "left": "one", "right": "two", "carrier": "three"}`, ""},
		"a side is missing":      {`{"id": "d", "type": "differential", "why": "w", "left": "one", "carrier": "three"}`, `right: joint "" doesn't exist`},
		"a cam that starts over": {`{"id": "t", "type": "table", "why": "w", "input": "one", "plus": "three", "output": "two", "every": {"value": 360` + fact + `, "points": {"value": [[0, 1], [90, 2], [360, 1]]` + fact + `}`, ""},
		"a cam with a step":      {`{"id": "t", "type": "table", "why": "w", "input": "one", "output": "two", "every": {"value": 360` + fact + `, "points": {"value": [[0, 1], [360, 2]]` + fact + `}`, "end where they start"},
		"points of nobody":       {`{"id": "t", "type": "table", "why": "w", "input": "one", "output": "two", "like": "x"}`, `no table "x"`},
	} {
		if got := problems(t, joints, c.coupling); c.want == "" && got != "" || !strings.Contains(got, c.want) {
			t.Errorf("%s: got %q, want %q", name, got, c.want)
		}
	}
}

func TestChainIsAsLongAsItsLine(t *testing.T) {
	chain := func(side int) string {
		points, _ := json.Marshal([][]int{{0, 0, 0}, {0, side, 0}, {0, 0, side}})
		return `{"id": "chain", "joint": "path", "nodes": ["a", "b", "c"], "axis": {"value": [1, 0, 0]` + fact + `, "path": {"value": ` + string(points) + fact +
			`, "pitch_mm": {"value": 11.38` + fact + `, "limits": {"unit": "mm"` + fact + `}`
	}
	if got := problems(t, chain(10), ""); got != "" {
		t.Errorf("a good chain: %s", got)
	}
	if got := problems(t, chain(12), ""); !strings.Contains(got, "3 links of 11.38 mm") {
		t.Errorf("a chain that doesn't close: %q", got)
	}
}
