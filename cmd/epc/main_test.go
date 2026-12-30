package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestFileName(t *testing.T) {
	long := "Which rear caliper does this car have, and which bolts hold it to the axle"
	a, b := fileName(long+"?"), fileName(long+", and why?")
	if a == b || !strings.HasPrefix(a, "which-rear-caliper-does-this-car-have") || !strings.HasSuffix(a, ".md") || strings.Count(a, ".md") != 1 {
		t.Errorf("got %q and %q", a, b)
	}
	if fileName("x") != fileName("x") {
		t.Error("the same question has two files")
	}
}

func TestChassisNumber(t *testing.T) {
	path := filepath.Join(t.TempDir(), "car.json")
	for text, want := range map[string]string{`{"identity":{"chassis_number":"ABC"}}`: "ABC", `{"built":"2019"}`: ""} {
		if err := os.WriteFile(path, []byte(text), 0o600); err != nil {
			t.Fatal(err)
		}
		if got, err := chassisNumber(path); got != want || (want == "") != (err != nil) {
			t.Errorf("%s: got %q, %v", text, got, err)
		}
	}
}
