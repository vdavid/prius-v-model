package partslist

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

const sources = `{"book": {"title": "A made-up book"}}`

const good = `{"id": "widgets", "name": "Widgets", "assemblies": [
 {"id": "front-widget", "name": "Front widget", "status": "listed", "parts": [
  {"id": "widget-bolt", "name": "Widget bolt", "parent": "front-widget",
   "quantity": {"value": null, "why": "Not counted yet"},
   "applies": {"value": "unknown", "why": "Depends on the roof"},
   "part_number": {"value": "90000-10830", "source": "book"},
   "fastener": {"thread": "M8x1.25", "length_mm": 30, "source": "book"},
   "sizes": {"length": {"value": 30, "unit": "mm", "source": "book", "basis": "published"}},
   "nodes": ["widget-bolt"], "place": {"basis": "photo"}, "accuracy": "exact"}]},
 {"id": "rear-widget", "name": "Rear widget", "status": "skeleton"}]}`

func check(t *testing.T, files map[string]string) []string {
	t.Helper()
	dir := t.TempDir()
	for name, text := range files {
		if err := os.WriteFile(filepath.Join(dir, name), []byte(text), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	list, problems := Load(dir)
	return append(problems, list.Check()...)
}

func TestGoodList(t *testing.T) {
	if problems := check(t, map[string]string{"sources.json": sources, "widgets.json": good}); len(problems) > 0 {
		t.Error(problems)
	}
}

func TestFindsProblems(t *testing.T) {
	for _, c := range []struct{ name, old, new, want string }{
		{"the same id twice", `"id": "rear-widget"`, `"id": "widget-bolt"`, "already in"},
		{"a missing parent", `"parent": "front-widget"`, `"parent": "side-widget"`, "doesn't exist"},
		{"its own parent", `"parent": "front-widget"`, `"parent": "widget-bolt"`, "own ancestor"},
		{"an unknown grade", `"accuracy": "exact"`, `"accuracy": "great"`, "accuracy"},
		{"a size without a source", `"unit": "mm", "source": "book"`, `"unit": "mm"`, "no source"},
		{"a source that isn't listed", `"length_mm": 30, "source": "book"`, `"length_mm": 30, "source": "rumor"`, "isn't in sources.json"},
		{"yes without a source", `"value": "unknown", "why"`, `"value": "yes", "why"`, "applies has no source"},
		{"unknown without a reason", `"why": "Depends on the roof"`, `"why": ""`, "why"},
		{"half a quantity", `"value": null, "why": "Not counted yet"`, `"value": 1.5, "source": "book"`, "whole number"},
		{"a grade without a node", `"nodes": ["widget-bolt"], "place": {"basis": "photo"}, `, ``, "neither"},
		{"a node without a word on its place", `"place": {"basis": "photo"}, `, ``, "how we know its place"},
		{"an unknown basis for a place", `{"basis": "photo"}`, `{"basis": "feeling"}`, "use one of"},
		{"a neighbor without a name", `{"basis": "photo"}`, `{"basis": "neighbor"}`, "a neighbor needs"},
		{"a neighbor that isn't there", `{"basis": "photo"}`, `{"basis": "neighbor", "to": "nobody"}`, "no placed part"},
		{"a place that follows itself", `{"basis": "photo"}`, `{"basis": "neighbor", "to": "widget-bolt"}`, "follows itself"},
		{"rough without a word on what's missing", `"accuracy": "exact"`, `"accuracy": "rough", "missing": [" "]`, "say in missing"},
		{"a misspelled field", `"accuracy"`, `"acuracy"`, "unknown field"},
		{"a skeleton with parts", `"status": "listed"`, `"status": "skeleton"`, "isn't a skeleton"},
		{"sources that disagree without a word", `"value": 30, "unit": "mm", "source": "book"`, `"value": 30, "unit": "mm", "source": "book", "also": [{"value": 31, "unit": "mm", "source": "book"}]`, "disagree"},
		{"a badly written thread", `M8x1.25`, `M8`, "thread"},
	} {
		changed := strings.Replace(good, c.old, c.new, 1)
		if changed == good {
			t.Fatalf("%s: nothing changed", c.name)
		}
		problems := strings.Join(check(t, map[string]string{"sources.json": sources, "widgets.json": changed}), "\n")
		if !strings.Contains(problems, c.want) {
			t.Errorf("%s: got %q, want something with %q", c.name, problems, c.want)
		}
	}
}

func TestRealList(t *testing.T) {
	list, problems := Load("../../parts")
	if problems = append(problems, list.Check()...); len(problems) > 0 {
		t.Error(strings.Join(problems, "\n"))
	}
}
