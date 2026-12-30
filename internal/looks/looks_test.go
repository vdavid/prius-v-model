package looks

import (
	"strings"
	"testing"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

func TestKindOfTakesTheLastWord(t *testing.T) {
	for name, want := range map[string]string{
		"Front brake hose bracket": "brackets-and-pressed-sheets", "Hose clamp, lower": "clips-and-clamps", "Radiator hose 1": "hoses-and-pipes",
		"Cover for the engine": "covers-and-trims", "Fuel pump": "sealed-units", "Mounting bolt": "fasteners",
	} {
		if got := KindOf(name); got != want {
			t.Errorf("%s: %s, not %s", name, got, want)
		}
	}
}

func part(kind string, nodes ...string) partslist.Part {
	return partslist.Part{ID: nodes[0], Kind: kind, Nodes: nodes}
}

func TestLookFindsWhatIsMissing(t *testing.T) {
	kinds := map[string]Kind{"hoses": {Needs: []string{"hose|pipe", "clamp|shape"}}}
	list := &partslist.List{Systems: []partslist.System{{Assemblies: []partslist.Assembly{{ID: "a", Parts: []partslist.Part{part("hoses", "bare"), part("hoses", "whole"), part("", "clamp-1")}}}}}}
	nodes := map[string]Node{"bare": {File: "f", Details: []string{"hose"}}, "whole": {File: "f", Children: []string{"look-whole", "clamp-1"}}, "look-whole": {Details: []string{"pipe"}}, "clamp-1": {File: "f", Details: []string{"shape"}}}
	found := Look(list, kinds, nodes)
	if got := strings.Join(found[0].Missing, ","); got != "clamp|shape" {
		t.Error("bare lacks", got)
	}
	if len(found[1].Missing) != 0 {
		t.Error("whole lacks", found[1].Missing)
	}
}

func TestSetLookReplacesTheOldOne(t *testing.T) {
	data := []byte(`{"id": "a", "name": "A", "accuracy": "rough"}, {"id": "b", "name": "B", "accuracy": "none"}`)
	once, err := SetLook(data, "a", partslist.Look{Grade: "plain", By: "builder", Why: "x {y}"})
	if err != nil {
		t.Fatal(err)
	}
	twice, err := SetLook(once, "a", partslist.Look{Grade: "good", By: "review", Why: "z"})
	if err != nil || strings.Contains(string(twice), "plain") || strings.Count(string(twice), `"look"`) != 1 || !strings.HasSuffix(string(twice), `"accuracy": "none"}`) {
		t.Fatal(err, string(twice))
	}
}

func TestSetWritesAKindOnce(t *testing.T) {
	once, _ := Set([]byte(`{"id": "a", "name": "A \"x\"", "parent": "p"}`), "a", "kind", "glass")
	twice, ok := Set(once, "a", "kind", "lamps")
	if !ok || string(twice) != `{"id": "a", "name": "A \"x\"", "kind": "lamps", "parent": "p"}` {
		t.Fatal(string(twice))
	}
}
