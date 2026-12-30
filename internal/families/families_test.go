package families

import "testing"

func TestWelded(t *testing.T) {
	rules, err := Load()
	if err != nil {
		t.Fatal(err)
	}
	comesOff, err := ComesOff()
	if err != nil {
		t.Fatal(err)
	}
	for _, one := range []struct {
		code, name, section string
		want                bool
	}{
		{"58311", "Pan, Rear Floor", "5801", true},
		{"57104E", "Member Sub-assy, Front Cross", "5102", false}, // bolted
		{"52021", "Reinforcement Sub-assy, Front Bumper", "5201", false},
		{"53801", "Fender Sub-assy, Front RH", "5302", false}, // another family
	} {
		if got := rules.Welded(one.code, Part{Name: one.name, Sections: []string{one.section}}, comesOff); got != one.want {
			t.Errorf("%s %s: welded %v", one.code, one.name, got)
		}
	}
}
