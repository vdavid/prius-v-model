package frame

import (
	"strings"
	"testing"
)

func n(v float64) *float64 { return &v }

func good() Frame {
	at := func(x, y, z float64) Triple { return Triple{n(x), n(y), n(z)} }
	return Frame{Unit: "mm", Regions: map[string]Region{"wheels": {Name: "Wheels"}},
		Points: []Point{
			{ID: "front", Region: "wheels", What: "a", At: at(770, 326, 1390), Error: at(3, 3, 3), Basis: "published", Source: "sheet", Mirror: true},
			{ID: "rear", Region: "wheels", What: "b", At: at(770, 326, -1390), Error: at(3, 40, 3), Basis: "published", Source: "sheet"},
			{ID: "open", Region: "wheels", What: "c", Basis: "estimated", Source: "sheet", Why: "nobody says"},
		},
		Links: []Link{{A: "front", B: "rear", MM: 2780, Within: 6, Source: "sheet"}}}
}

func TestCheckFindsWhatIsWrong(t *testing.T) {
	known := map[string]bool{"sheet": true}
	if bad := good().Check(known); len(bad) > 0 {
		t.Fatalf("a good frame: %v", bad)
	}
	for want, change := range map[string]func(*Frame){
		"twice":              func(f *Frame) { f.Points[1].ID = "front" },
		"isn't in parts":     func(f *Frame) { f.Points[0].Source = "hearsay" },
		"both a place":       func(f *Frame) { f.Points[0].Error[1] = nil },
		"has no error":       func(f *Frame) { f.Points[0].Error[1] = n(0) },
		"outside the car":    func(f *Frame) { f.Points[1].At[1] = n(3260) },
		"say why":            func(f *Frame) { f.Points[2].Why = "" },
		"x is above 0":       func(f *Frame) { f.Points[0].At[0] = n(-770) },
		"one unit long":      func(f *Frame) { f.Points[0].Axis = &[3]float64{1, 1, 0} },
		"says 2780 within 6": func(f *Frame) { f.Points[1].At[2] = n(-1460) },
		"no such point":      func(f *Frame) { f.Links[0].B = "gone" },
		"no region":          func(f *Frame) { f.Points[2].Region = "attic" },
	} {
		f := good()
		change(&f)
		if bad := strings.Join(f.Check(known), "\n"); !strings.Contains(bad, want) {
			t.Errorf("wanted %q, got %q", want, bad)
		}
	}
}

func TestGradeIsTheWorstKnownAxis(t *testing.T) {
	for i, want := range []string{Close, Rough, Unknown} {
		if got := good().Points[i].Grade(); got != want {
			t.Errorf("point %d: %s, wanted %s", i, got, want)
		}
	}
}

func TestTheRealFrame(t *testing.T) {
	f, err := Load("../..")
	if err != nil {
		t.Fatal(err)
	}
	known, err := Sources("../..")
	if err != nil {
		t.Fatal(err)
	}
	for _, bad := range f.Check(known) {
		t.Error(bad)
	}
}
