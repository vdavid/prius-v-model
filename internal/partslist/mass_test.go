package partslist

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestAMaterialWithoutADensityIsAProblem(t *testing.T) {
	dir := t.TempDir()
	materials, weights := filepath.Join(dir, "a.json"), filepath.Join(dir, "b.json")
	for path, text := range map[string]string{materials: `{"materials": {"steel": {}, "jelly": {}}}`, weights: `{"materials": {"steel": {"density": 7.85, "wall": 1}}}`} {
		if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	got, err := CheckDensities(materials, weights)
	if err != nil || len(got) != 1 || !strings.Contains(got[0], "jelly") {
		t.Error(got, err)
	}
}

func TestRealMaterialsHaveADensity(t *testing.T) {
	if got, err := CheckDensities("../../materials/materials.json", "../../blender/weights.json"); err != nil || len(got) > 0 {
		t.Error(got, err)
	}
}

func TestMassWarnings(t *testing.T) {
	l := List{Systems: []System{{Assemblies: []Assembly{{Parts: []Part{{ID: "a"}, {ID: "b"}}}}}}}
	got := l.MassWarnings(Masses{Parts: map[string]Mass{"a": {KG: 1}}, Warnings: []string{"a: too heavy"}})
	if len(got) != 2 || !strings.HasPrefix(got[1], "1 parts") {
		t.Error(got)
	}
	if none, err := ReadMasses(filepath.Join(t.TempDir(), "none.json")); err != nil || len(none.Parts) > 0 {
		t.Error(none, err)
	}
}
