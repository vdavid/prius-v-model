package why

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

const page = "# Doors\n\nAn idea.\n\n- **Compared, standard**: most cars have them. (likely)\n- a plain list is fine up here\n\n## `door`, `gate`\n\nIt closes a hole. (likely)\n\n" +
	"- **Bead**: it stiffens the sheet. (known: book; in the model)\n  - **Compared, unusual**: others leave it flat. (guess)\n- **Dent**: nobody told us. (unknown; missing)\n\n## Small things\n\n- `bolt`: it holds the door. (guess)\n  - **Compared, usual for hybrids**: others have none. (likely)\n"

func TestParse(t *testing.T) {
	got, whole, problems := Parse(page, "x.md")
	if len(problems) > 0 || len(got) != 2 {
		t.Fatal(got, problems)
	}
	if whole == nil || whole.Kind != Standard || got[0].Kind() != Standard || got[1].Kind() != "usual for hybrids" {
		t.Error(whole, got[1])
	}
	door := got[0]
	if c := door.Features[0].Compared; c == nil || c.Kind != "unusual" || c.Text != "others leave it flat." || c.Sure != "guess" {
		t.Errorf("%+v", c)
	}
	if len(door.Parts) != 2 || door.Purpose != "It closes a hole." || door.Sure != "likely" || len(door.Features) != 2 {
		t.Errorf("%+v", door)
	}
	if f := door.Features[0]; f.Name != "Bead" || f.Sources[0] != "book" || f.Model != "in the model" {
		t.Errorf("%+v", f)
	}
	if got[1].Parts[0] != "bolt" || got[1].Sure != "guess" {
		t.Errorf("%+v", got[1])
	}
}

func TestParseFindsMistakes(t *testing.T) {
	for text, want := range map[string]string{
		"## `a`\n":                                   "no purpose",
		"## `a`\n\nFor doors.":                       "how sure",
		"## `a`\n\nFor doors. (known)":               "has a source",
		"## `a`\n\nFor doors. (sure)":                "use one of",
		"## `a`\n\nX. (likely)\n- **B**: c. (guess)": "if our model has it",
		"## `a`\n\nX. (likely)\n- a bead":            "write a feature",
		"- **Compared, odd**: x. (likely)":           "use one of",
		"- **Compared, unusual** (likely)":           "ordinary car does it",
		"# A\n  - **Compared, standard** (likely)":   "nothing here to compare",
	} {
		if _, _, problems := Parse(text, "x.md"); len(problems) != 1 || !strings.Contains(problems[0], want) {
			t.Errorf("%q: %v", text, problems)
		}
	}
}

func TestCheck(t *testing.T) {
	dir := t.TempDir()
	if err := os.MkdirAll(filepath.Join(dir, "body"), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "body", "doors.md"), []byte(page), 0o644); err != nil {
		t.Fatal(err)
	}
	b, problems := Load(dir)
	list := &partslist.List{Systems: []partslist.System{{ID: "body", Assemblies: []partslist.Assembly{{ID: "side-doors", Parts: []partslist.Part{
		{ID: "door", Nodes: []string{"door"}}, {ID: "bolt"}, {ID: "seal", Nodes: []string{"seal"}}}}}}}}
	problems = append(problems, b.Check(list, map[string]string{"doors": "", "roof": ""})...)
	all := strings.Join(problems, "\n")
	for _, want := range []string{"README.md is missing", `no part "gate"`, `source "book"`, "assemblies/roof has no file"} {
		if !strings.Contains(all, want) {
			t.Errorf("no %q in:\n%s", want, all)
		}
	}
	if len(problems) != 4 {
		t.Error(all)
	}
	if c := b.Count(list); c.Modeled != 2 || c.With != 1 || len(c.Without) != 1 || c.InModel["missing"] != 1 {
		t.Errorf("%+v", c)
	}
}
