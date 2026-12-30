package partslist

import (
	"strings"
	"testing"
)

func TestPlacesAreCountedApart(t *testing.T) {
	part := func(id string, place Place, codes ...string) Part {
		return Part{ID: id, Groups: codes, Nodes: []string{id}, Place: &place, Accuracy: "rough"}
	}
	list := &List{Systems: []System{{ID: "s", Assemblies: []Assembly{{ID: "a", Parts: []Part{
		part("seat", Place{Basis: "photo"}, "1", "2", "3"),                            // one node for three names: two share it
		part("bolt", Place{Basis: "neighbor", To: "seat"}, "4"),                       // as sure as the seat
		part("clip", Place{Basis: "room"}, "5", "4"),                                  // 4 has a better one
		part("washer", Place{Basis: "neighbor", To: "clip"}, "6"),                     // where its clip had room
		{ID: "new", Groups: []string{"7"}, Nodes: []string{"new"}, Accuracy: "rough"}, // nobody said
	}}}}}}
	var groups []CatalogGroup
	for _, code := range []string{"1", "2", "3", "4", "5", "6", "7"} {
		groups = append(groups, CatalogGroup{Code: code, Applies: "yes"})
	}
	st := list.Status(groups, Made{})
	// The clip's one node stands for 4, the first of its two names, so 5 has no shape of its own.
	if want := (PlaceCount{Reason: 2, Room: 1, Unknown: 1, Shared: 3}); st.Places != want {
		t.Errorf("got %+v, want %+v", st.Places, want)
	}
	if c := st.Places; c.Reason+c.Room+c.Guess+c.Unknown+c.Shared != st.Modeled.Count {
		t.Errorf("they don't add up to %d: %+v", st.Modeled.Count, c)
	}
}

func TestSizedNeedsARealSize(t *testing.T) {
	size := func(basis string) map[string]Fact { return map[string]Fact{"length": {Value: 3.0, Basis: basis}} }
	list := &List{Systems: []System{{Assemblies: []Assembly{{Parts: []Part{
		{ID: "bare", Accuracy: "sized"},
		{ID: "by-eye", Accuracy: "exact", Sizes: size("estimated")},
		{ID: "ruler", Accuracy: "sized", Sizes: size("measured")},
		{ID: "bolt", Accuracy: "sized", Fastener: &Fastener{Thread: "M6x1.0"}},
		{ID: "clip", Accuracy: "sized", PartNumber: &Fact{Value: "90467-07220-C0"}},
		{ID: "cover", Accuracy: "shaped"},
	}}}}}}
	got := list.CheckSized(func(number string) bool { return number == "90467-07220" })
	if len(got) != 2 || !strings.HasPrefix(got[0], "bare:") || !strings.HasPrefix(got[1], "by-eye:") {
		t.Errorf("got %q", got)
	}
}

func TestSetPlaceReplacesTheOldOne(t *testing.T) {
	data := []byte(`{"id": "a", "facts": {"place": {"value": 1}}, "accuracy": "rough"}, {"id": "b", "accuracy": "none"}`)
	once, err := SetPlace(data, "a", Place{Basis: "room"})
	if err != nil {
		t.Fatal(err)
	}
	twice, err := SetPlace(once, "a", Place{Basis: "photo", Why: "x"})
	if text := string(twice); err != nil || strings.Contains(text, "room") || strings.Count(text, `"place"`) != 2 || !strings.HasSuffix(text, `{"id": "b", "accuracy": "none"}`) {
		t.Errorf("%v: %s", err, text)
	}
}
