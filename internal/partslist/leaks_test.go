package partslist

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"os"
	"path/filepath"
	"testing"
)

func TestLeaks(t *testing.T) {
	root := t.TempDir()
	write := func(path, text string) {
		t.Helper()
		path = filepath.Join(root, path)
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	sum := sha256.Sum256([]byte("tank"))
	write("assemblies/fuel/fuel.glb", "tank")
	seen := func(wrong string) {
		write("blender/leaks-seen.json", fmt.Sprintf(`{"fuel": {"models": {"assemblies/fuel/fuel.glb": %q}, "wrong": [%s]}}`, hex.EncodeToString(sum[:])[:16], wrong))
	}
	try := func(changing bool, problems int, notice bool) {
		t.Helper()
		leaks, err := readLeaks(root, func(string) bool { return changing })
		if err != nil {
			t.Fatal(err)
		}
		if got := leaks.Problems(); len(got) != problems || (leaks.Notice() != "") != notice {
			t.Errorf("problems %q, notice %q", got, leaks.Notice())
		}
	}
	try(false, 0, false) // never tested here
	seen("")
	try(false, 0, false)
	seen(`"leaks at the filler"`)
	try(false, 1, false)
	seen("")
	write("assemblies/fuel/fuel.glb", "a tank that moved")
	try(false, 1, false)
	try(true, 0, true) // somebody is at it
}
