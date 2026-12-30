package factory

import (
	"strings"
	"testing"
)

func facts(t *testing.T) Facts {
	t.Helper()
	f, err := ReadFacts("../../factory")
	if err != nil {
		t.Fatal(err)
	}
	return f
}

func TestNumbersSayTheirSizes(t *testing.T) {
	f := facts(t)
	for num, want := range map[string]struct {
		thread         string
		length, washer float64
	}{
		"91551-80620": {"M6x1.0", 20, 0},
		"91551-F0835": {"M8x1.25", 35, 0},
		"91612-61035": {"M10x1.25", 35, 0},
		"91671-A0825": {"M8x1.25", 25, 20},
		"93219-14008": {"M4x0.7", 8, 0},
		"94151-21241": {"M12x1.25", 0, 0},
	} {
		s, err := f.ByNumber(num)
		if err != nil {
			t.Errorf("%s: %v", num, err)
			continue
		}
		got := func(name string) float64 { v, _ := s.Sizes[name].Value.(float64); return v }
		if s.Thread != want.thread || got("length") != want.length || got("washer") != want.washer {
			t.Errorf("%s: got %s, length %v, washer %v", num, s.Thread, got("length"), got("washer"))
		}
	}
	for _, num := range []string{"90119-06786", "91511-B0610", "93229-15020", "94185-60600", "90105-W0201"} {
		if s, err := f.ByNumber(num); err == nil {
			t.Errorf("%s: nothing says what this is, and it became %q", num, s.Name)
		}
	}
}

func TestClampSizes(t *testing.T) {
	f := facts(t)
	for num, want := range map[string]float64{"96111-10650": 65, "96136-42501": 25, "96132-51100": 11, "96136-44301": 43} {
		s, err := f.ByNumber(num)
		if err != nil || s.Sizes["inner"].Value != want {
			t.Errorf("%s: %v, %v", num, s.Sizes["inner"].Value, err)
		}
		if s.Accuracy != "rough" {
			t.Errorf("%s: its size is read by a rule that nobody confirms, so it can't be %s", num, s.Accuracy)
		}
	}
}

func TestASwappedShapeKeepsItsID(t *testing.T) {
	f := facts(t)
	before, _ := f.Make([]string{"91551-80620"})
	f.Files = map[string]struct {
		Path     string `json:"path"`
		Accuracy string `json:"accuracy"`
		Source   string `json:"source"`
	}{before[0].ID: {"cad/flange-m6x20.obj", "exact", "x"}}
	after, _ := f.Make([]string{"91551-80620"})
	if after[0].ID != before[0].ID || after[0].File == "" || after[0].Accuracy != "exact" {
		t.Errorf("got %+v", after[0])
	}
}

func TestTheListIsSound(t *testing.T) {
	shapes, err := ReadShapes("../../factory")
	if err != nil {
		t.Fatal(err)
	}
	problems, err := Check("../../factory", "../../parts", shapes)
	if err != nil {
		t.Fatal(err)
	}
	if len(problems) > 0 {
		t.Error(strings.Join(problems, "\n"))
	}
}
