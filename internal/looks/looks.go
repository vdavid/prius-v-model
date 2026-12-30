// Package looks checks how real our parts look, as far as a program can: which details of its kind each has. docs/looks.md explains it.
package looks

import (
	"bytes"
	_ "embed"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

// Kind is what every real part of a family has.
type Kind struct {
	Details string   `json:"details"`
	Needs   []string `json:"needs"` // each wants one of its names, split by |
}

// Kinds reads factory/kinds.json.
func Kinds(path string) (map[string]Kind, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	var file struct {
		Kinds map[string]Kind `json:"kinds"`
	}
	return file.Kinds, json.Unmarshal(data, &file)
}

// Node is what a model's file says about one of its nodes.
type Node struct {
	File      string
	Details   []string
	Children  []string
	Triangles int
}

// Nodes reads all models: by node name.
func Nodes(files []string) (map[string]Node, error) {
	out := map[string]Node{}
	for _, file := range files {
		if err := read(file, out); err != nil {
			return nil, fmt.Errorf("%s: %w", file, err)
		}
	}
	return out, nil
}

func read(file string, out map[string]Node) error {
	data, err := os.ReadFile(file)
	if err != nil {
		return err
	}
	if len(data) < 20 {
		return fmt.Errorf("too short")
	}
	size := int(binary.LittleEndian.Uint32(data[12:]))
	if 20+size > len(data) {
		return fmt.Errorf("cut off")
	}
	var gltf struct {
		Nodes []struct {
			Name     string `json:"name"`
			Children []int  `json:"children"`
			Mesh     *int   `json:"mesh"`
			Extras   struct {
				Details string `json:"details"`
				Shape   string `json:"shape"`
			} `json:"extras"`
		} `json:"nodes"`
		Meshes []struct {
			Primitives []struct {
				Indices *int `json:"indices"`
			} `json:"primitives"`
		} `json:"meshes"`
		Accessors []struct {
			Count int `json:"count"`
		} `json:"accessors"`
	}
	if err := json.NewDecoder(bytes.NewReader(data[20 : 20+size])).Decode(&gltf); err != nil {
		return err
	}
	for _, n := range gltf.Nodes {
		if _, taken := out[n.Name]; taken || n.Name == "" {
			continue
		}
		node := Node{File: file, Details: strings.Fields(n.Extras.Details)}
		if n.Extras.Shape != "" {
			node.Details = append(node.Details, "shape")
		}
		meshes := []*int{n.Mesh}
		for _, c := range n.Children {
			if child := gltf.Nodes[c]; child.Name != "" {
				node.Children = append(node.Children, child.Name)
			} else {
				meshes = append(meshes, child.Mesh) // packing moves a mesh into a child without a name
			}
		}
		for _, mesh := range meshes {
			if mesh == nil {
				continue
			}
			for _, p := range gltf.Meshes[*mesh].Primitives {
				if p.Indices != nil {
					node.Triangles += gltf.Accessors[*p.Indices].Count / 3
				}
			}
		}
		out[n.Name] = node
	}
	return nil
}

// Finding is what's known about one part's looks.
type Finding struct {
	Part      partslist.Part
	Assembly  string
	File      string
	Has       []string
	Missing   []string // groups of its kind's needs that it has none of
	Asked     int      // how many groups its kind needs
	Triangles int
	Stale     bool // the model changed after it was graded
	Old       bool // its file was built before models noted their details, so nothing can be said
}

// Look compares every modeled part with what its kind needs. Nodes of other parts below a part's node don't count for it.
func Look(list *partslist.List, kinds map[string]Kind, nodes map[string]Node) []Finding {
	owner := map[string]string{}
	list.Parts(func(_ partslist.Assembly, p partslist.Part) {
		for _, n := range p.Nodes {
			owner[n] = p.ID
		}
	})
	noted := map[string]bool{}
	for _, n := range nodes {
		if slices.ContainsFunc(n.Details, func(d string) bool { return d != "shape" }) {
			noted[n.File] = true
		}
	}
	var out []Finding
	list.Parts(func(a partslist.Assembly, p partslist.Part) {
		if len(p.Nodes) == 0 {
			return
		}
		f := Finding{Part: p, Assembly: a.ID}
		has := map[string]bool{}
		var walk func(name string)
		walk = func(name string) {
			node, ok := nodes[name]
			if !ok {
				return
			}
			f.File = node.File
			f.Triangles += node.Triangles
			for _, d := range node.Details {
				has[d] = true
			}
			for _, child := range node.Children {
				if who := owner[child]; who == "" || who == p.ID && !slices.Contains(p.Nodes, child) {
					walk(child)
				} else if hardware := nodes[child]; slices.Contains(hardware.Details, "shape") {
					has["shape"] = true // its bolts are parts of their own
				}
			}
		}
		for _, n := range p.Nodes {
			walk(n)
		}
		for d := range has {
			f.Has = append(f.Has, d)
		}
		slices.Sort(f.Has)
		var without map[string]string
		if p.Look != nil {
			without = p.Look.Without
			f.Stale = p.Look.Triangles != 0 && p.Look.Triangles != f.Triangles
		}
		if f.Old = !noted[f.File]; f.Old {
			out = append(out, f)
			return
		}
		for _, group := range kinds[p.Kind].Needs {
			f.Asked++
			names := strings.Split(group, "|")
			if !slices.ContainsFunc(names, func(n string) bool { _, no := without[n]; return has[n] || no }) {
				f.Missing = append(f.Missing, group)
			}
		}
		out = append(out, f)
	})
	return out
}

// Models are all assemblies' files.
func Models(root string) []string {
	files, _ := filepath.Glob(filepath.Join(root, "assemblies/*/*.glb"))
	return slices.DeleteFunc(files, func(f string) bool { return strings.Contains(f, "/details/") || strings.Contains(f, "/hardware/") })
}

// Set writes a field of one part into a list's file, right behind its name, and touches nothing else. An empty value takes it out.
func Set(data []byte, id, field, value string) ([]byte, bool) {
	at := regexp.MustCompile(`"id": "` + regexp.QuoteMeta(id) + `"(,\s*)"name": "(?:[^"\\]|\\.)*"`).FindSubmatchIndex(data)
	if at == nil {
		return data, false
	}
	gap := string(data[at[2]:at[3]])
	rest := data[at[1]:]
	if old := regexp.MustCompile(`^,\s*"` + field + `": "[^"]*"`).FindIndex(rest); old != nil {
		rest = rest[old[1]:]
	}
	out := append([]byte{}, data[:at[1]]...)
	if value != "" {
		out = append(out, gap+`"`+field+`": "`+value+`"`...)
	}
	return append(out, rest...), true
}

//go:embed kinds.txt
var kindRules string

// What follows one of these says where a part is or what it's for, and not what it is.
var aside = regexp.MustCompile(`,| \(| (of|for|with|that|on|in|at|to|from|between|under|behind|over|and|by) `)

// KindOf guesses a part's kind from our name for it: by the word that comes last, so "hose bracket" is a bracket.
func KindOf(name string) string {
	name = strings.ToLower(name)
	if at := aside.FindStringIndex(name); at != nil && at[0] > 0 {
		name = name[:at[0]]
	}
	best, end := "", 0
	for line := range strings.Lines(kindRules) {
		kind, rule, ok := strings.Cut(strings.TrimSpace(line), " | ")
		if !ok || strings.HasPrefix(kind, "#") {
			continue
		}
		if all := regexp.MustCompile(rule).FindAllStringIndex(name, -1); len(all) > 0 && all[len(all)-1][1] > end {
			best, end = kind, all[len(all)-1][1]
		}
	}
	return best
}

// SetLook writes a part's look right behind its accuracy, in place of the old one, and touches nothing else.
func SetLook(data []byte, id string, look partslist.Look) ([]byte, error) {
	at := bytes.Index(data, []byte(`"id": "`+id+`"`))
	if at < 0 {
		return nil, fmt.Errorf("no part %s", id)
	}
	accuracy := regexp.MustCompile(`"accuracy": "[^"]*"`).FindIndex(data[at:])
	if accuracy == nil || bytes.Contains(data[at+6:at+accuracy[0]], []byte(`"accuracy"`)) {
		return nil, fmt.Errorf("%s has no accuracy", id)
	}
	end := at + accuracy[1]
	rest := data[end:]
	if old := regexp.MustCompile(`^,\s*"look": `).FindIndex(rest); old != nil {
		var skipped json.RawMessage
		d := json.NewDecoder(bytes.NewReader(rest[old[1]:]))
		if err := d.Decode(&skipped); err != nil {
			return nil, err
		}
		rest = rest[old[1]+int(d.InputOffset()):]
	}
	var text bytes.Buffer
	e := json.NewEncoder(&text)
	e.SetEscapeHTML(false)
	if err := e.Encode(look); err != nil {
		return nil, err
	}
	laid, err := partslist.Format(text.Bytes(), 1<<20)
	if err != nil {
		return nil, err
	}
	out := append([]byte{}, data[:end]...)
	out = append(out, ",\n          \"look\": "...)
	out = append(out, bytes.TrimSpace(laid)...)
	return append(out, rest...), nil
}
