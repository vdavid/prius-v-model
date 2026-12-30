package imports

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

func sample() (All, *partslist.List) {
	list := &partslist.List{Systems: []partslist.System{{ID: "engine", Assemblies: []partslist.Assembly{{ID: "block", Parts: []partslist.Part{
		{ID: "pan", Accuracy: "none"},
		{ID: "head", Nodes: []string{"cylinder-head"}, Accuracy: "rough"},
	}}}}}}
	flat := [3][3]float64{{1, 0, 0}, {0, 1, 0}, {0, 0, 1}}
	full := File{Title: "t", Link: "l", Author: "a", License: "x", Ask: "a", Fetched: "2026-12-30", File: "f", SHA256: "0", Kind: "scan", Shows: "s", Used: true}
	open, closed := full, full
	open.MayShare, closed.MayShare = "yes", "no"
	return All{
		Files: map[string]File{"open": open, "closed": closed},
		Shapes: map[string]Shape{
			"oil-pan":       {Part: "pan", Import: "closed", Turn: flat, Grade: "sized", Ours: "none", Checked: "c"},
			"cylinder-head": {Part: "head", Import: "open", Turn: flat, Grade: "rough", Ours: "simple", Checked: "c"},
		},
	}, list
}

func TestAGoodListHasNoProblems(t *testing.T) {
	all, list := sample()
	if got := all.Check(list, nil, ""); len(got) > 0 {
		t.Errorf("%v", got)
	}
	if c := all.Count(list); c.Parts != 2 || c.NotOurs != 1 || c.Unfinished != 2 || c.Grades["sized"] != 1 {
		t.Errorf("%+v", c)
	}
	all.Lend(list)
	if pan := list.Systems[0].Assemblies[0].Parts[0]; pan.Accuracy != "sized" || len(pan.Nodes) != 1 {
		t.Errorf("the pan got %v, %s", pan.Nodes, pan.Accuracy)
	}
	if head := list.Systems[0].Assemblies[0].Parts[1]; head.Accuracy != "rough" {
		t.Errorf("our own head changed: %+v", head)
	}
}

func TestCheckFindsMistakes(t *testing.T) {
	model := filepath.Join(t.TempDir(), "engine.glb")
	if err := os.WriteFile(model, []byte(`glTF {"extras":{"borrowed":"closed"}}`), 0o644); err != nil {
		t.Fatal(err)
	}
	for wanted, change := range map[string]func(*All){
		"it has a borrowed shape":          func(*All) {},
		"license is empty":                 func(a *All) { f := a.Files["open"]; f.License = ""; a.Files["open"] = f },
		"turn isn't a rotation":            func(a *All) { s := a.Shapes["oil-pan"]; s.Turn[0][0] = -1; a.Shapes["oil-pan"] = s },
		"would show it twice":              func(a *All) { a.Shapes["head"] = a.Shapes["cylinder-head"] },
		"ours is full, but the part has 0": func(a *All) { s := a.Shapes["oil-pan"]; s.Ours = "full"; a.Shapes["oil-pan"] = s },
	} {
		all, list := sample()
		change(&all)
		if got := strings.Join(all.Check(list, []string{model}, ""), "\n"); !strings.Contains(got, wanted) {
			t.Errorf("%q isn't among: %s", wanted, got)
		}
	}
}

func TestCheckAcceptsWhatMayBePassedOn(t *testing.T) {
	model := filepath.Join(t.TempDir(), "body.glb")
	if err := os.WriteFile(model, []byte(`glTF {"extras":{"borrowed":"surface","import":"open"}}`), 0o644); err != nil {
		t.Fatal(err)
	}
	for _, one := range []struct{ share, credits, wanted string }{{"yes", "Record: open", ""}, {"yes", "", "CREDITS.md doesn't name it"}, {"no", "Record: open", "may not be passed on"}, {"unclear", "Record: open", "may not be passed on"}} {
		all, list := sample()
		f := all.Files["open"]
		f.MayShare = one.share
		all.Files["open"] = f
		got := ""
		for _, line := range all.Check(list, []string{model}, one.credits) {
			if strings.HasPrefix(line, model) {
				got += line
			}
		}
		if (one.wanted == "") != (got == "") || !strings.Contains(got, one.wanted) {
			t.Errorf("%+v: got %q", one, got)
		}
	}
}
