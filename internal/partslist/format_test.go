package partslist

import "testing"

func TestFormatKeepsOrderAndNumbers(t *testing.T) {
	got, err := Format([]byte(`{"b":1.0,"a":["<é>",null, true],"c":{"why":"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx","n":[]}}`), 40)
	if err != nil {
		t.Fatal(err)
	}
	want := `{
  "b": 1.0,
  "a": ["<é>", null, true],
  "c": {
    "why": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "n": []
  }
}
`
	if string(got) != want {
		t.Errorf("got\n%s\nwant\n%s", got, want)
	}
	if again, _ := Format(got, 40); string(again) != want {
		t.Error("a second time changes it")
	}
}
