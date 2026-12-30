package partslist

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestStatus(t *testing.T) {
	dir := t.TempDir()
	text := `{"id": "widgets", "name": "Widgets", "assemblies": [{"id": "w", "name": "W", "catalog_sections": ["0101"], "status": "modeled", "parts": [
	 {"id": "a", "name": "A", "parent": "w", "quantity": {"value": null}, "applies": {"value": "unknown", "why": "x"}, "part_number": {"value": "10001-00010", "source": "book"},
	  "nodes": ["a"], "accuracy": "sized", "sizes": {"length": {"value": 3, "unit": "mm", "source": "book", "basis": "published", "why": "newer", "also": [{"value": 4, "unit": "mm", "source": "book", "basis": "published"}]}, "width": {"value": null}},
	  "motion": [{"id": "a-turn", "node": "a", "joint": "turn", "axis": {"value": null}, "limits": {"min": 0, "max": null, "unit": "deg", "source": "book", "basis": "published"}},
	             {"id": "a-slide", "joint": "slide", "node": "a", "axis": {"value": [1, 0, 0], "source": "book", "basis": "published"}, "limits": {"unit": "mm", "source": "book", "basis": "published"}}]},
	 {"id": "b", "name": "B", "parent": "w", "quantity": {"value": null}, "applies": {"value": "unknown", "why": "x"}, "catalog_groups": ["20001", "20002"], "accuracy": "none"},
	 {"id": "c", "name": "C", "parent": "w", "quantity": {"value": null}, "applies": {"value": "unknown", "why": "x"}, "accuracy": "none"}]}]}`
	if err := os.WriteFile(filepath.Join(dir, "widgets.json"), []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
	list, problems := Load(dir)
	if len(problems) > 0 {
		t.Fatal(problems)
	}
	st := list.Status([]CatalogGroup{
		{Code: "10001", Sections: []string{"0101"}, Applies: "yes", Numbers: []string{"10001-00010"}},
		{Code: "10009", Sections: []string{"0909"}, Applies: "yes", Numbers: []string{"10001-00010"}},    // the same number elsewhere
		{Code: "20001", Sections: []string{"0101"}, Applies: "yes", Fitting: []string{"20001-00010-C0"}}, // the color doesn't matter
		{Code: "20002", Sections: []string{"0101"}, Applies: "unknown"},
		{Code: "20003", Sections: []string{"0101"}, Applies: "no", Numbers: []string{"20001-00010"}},
	}, Made{Shapes: map[string]string{"20001-00010": "sized", "90001-00010": "rough"}, Drawn: []string{"90001-00010", "90001-00020"}})
	if st.Named.Total != 5 || st.Named.OnCar != 3 || st.Named.Unknown != 1 || st.Named.No != 1 {
		t.Errorf("named: %+v", st.Named)
	}
	if st.Modeled.Count != 1 || st.Modeled.Of != 3 {
		t.Errorf("modeled: %+v", st.Modeled)
	}
	if row := st.Modeled.Systems[0]; row != (SystemStatus{"widgets", 2, 2, 1, 1}) {
		t.Errorf("system: %+v", row)
	}
	if s := st.Shapes; s.Made != 2 || s.NamedOnly != 1 || s.Drawn != 2 || s.DrawnShaped != 1 || s.DrawnPlaced != 0 {
		t.Errorf("a shape without a place counts apart: %+v", s)
	}
	if st.Sizes.Published != 1 || st.Sizes.Unknown != 1 || st.Sizes.Disputed != 1 {
		t.Errorf("sizes: %+v", st.Sizes)
	}
	if m := st.Motion; m.Parts != 1 || m.Joints != 2 || m.UnknownAxis != 1 || m.UnknownLimit != 1 {
		t.Errorf("motion: %+v", m)
	}
	if len(st.List.WithoutCatalog) != 1 || st.List.WithoutCatalog[0] != "c" || len(st.List.SectionsNowhere) != 1 {
		t.Errorf("list: %+v", st.List)
	}
}

func TestWeldedSheetsCountAsOneShell(t *testing.T) {
	part := func(id, code string) Part {
		return Part{ID: id, Groups: []string{code}, Nodes: []string{id}, Accuracy: "rough"}
	}
	shell := Part{ID: Shell, Nodes: []string{"body-shell"}, Accuracy: "rough"}
	list := &List{Systems: []System{{ID: "body", Assemblies: []Assembly{{CatalogSections: []string{"0101"}, Parts: []Part{shell, part("tray", "1")}}}}}}
	sheet := func(code string, welded bool, applies string) CatalogGroup {
		return CatalogGroup{Code: code, Sections: []string{"0101"}, Applies: applies, Welded: welded}
	}
	st := list.Status([]CatalogGroup{sheet("1", true, "yes"), sheet("2", true, "yes"), sheet("3", true, "yes"), sheet("4", false, "yes"), sheet("5", true, "no")}, Made{})
	// The modeled sheet, the bolted part, and the shell.
	if st.Named.Welded != 2 || st.Named.OnCar != 3 || st.Named.Total != 4 || st.Modeled.Count != 2 {
		t.Errorf("named %+v, placed %d", st.Named, st.Modeled.Count)
	}
	if row := st.Modeled.Systems[0]; row != (SystemStatus{"body", 3, 2, 0, 2}) {
		t.Errorf("system: %+v", row)
	}
	if len(st.List.WithoutCatalog) != 0 {
		t.Errorf("the shell stands for its sheets: %v", st.List.WithoutCatalog)
	}
}

func TestCheckNumbers(t *testing.T) {
	part := func(number string) Part {
		return Part{ID: "p" + number[:1], PartNumber: &Fact{Value: number, Source: "catalog"}, Applies: &Fact{Value: "yes"}}
	}
	list := &List{Systems: []System{{Assemblies: []Assembly{{Parts: []Part{part("10001-00010"), part("20001-00010"), part("30001-00010")}}}}}}
	got := list.CheckNumbers(map[string]string{"10001-00010": "yes", "20001-00010": "no"})
	if len(got) != 2 {
		t.Errorf("got %q", got)
	}
}

func TestNoModelHasReasons(t *testing.T) {
	reasons := noModel()
	if len(reasons) < 5 {
		t.Fatalf("only %d reasons", len(reasons))
	}
	for code, why := range reasons {
		if strings.ContainsAny(code, " #") || len(why) < 20 {
			t.Errorf("%q: %q", code, why)
		}
	}
}
