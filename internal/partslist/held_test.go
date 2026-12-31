package partslist

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestHeldNamesWhatHangsInTheAir(t *testing.T) {
	path := filepath.Join(t.TempDir(), "held.json")
	if held, err := ReadHeld(path); err != nil || held.Notice() != "" {
		t.Fatalf("without the file: %v, %q", err, held.Notice())
	}
	if err := os.WriteFile(path, []byte(`{"about": "x", "loose": [{"parts": ["lamp", "bulb"], "drawings": ["815608D"]}], "pierce": [{"pair": ["lamp", "housing"], "most": 3}]}`), 0o600); err != nil {
		t.Fatal(err)
	}
	held, err := ReadHeld(path)
	if err != nil {
		t.Fatal(err)
	}
	if notice := held.Notice(); !strings.HasPrefix(notice, "1 parts or small groups") || !strings.Contains(notice, "lamp (815608D)") {
		t.Errorf("notice: %q", notice)
	}
}
