package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"maps"
	"os"
	"path/filepath"
	"slices"
	"strconv"
	"strings"

	"github.com/vdavid/prius-v-model/internal/catalog"
	"github.com/vdavid/prius-v-model/internal/families"
	"github.com/vdavid/prius-v-model/internal/looks"
	"github.com/vdavid/prius-v-model/internal/partslist"
)

// kindsOf gives each part of the list its kind: by our name, or else by the catalog's.
func kindsOf(list *partslist.List, db string) (map[string]string, error) {
	rules, err := families.Load()
	if err != nil {
		return nil, err
	}
	known := map[string]partslist.CatalogGroup{}
	if _, err := os.Stat(db); err == nil {
		found, err := catalog.Groups(db)
		if err != nil {
			return nil, err
		}
		var groups []partslist.CatalogGroup
		for _, g := range found {
			groups = append(groups, partslist.CatalogGroup(g))
		}
		known = list.CatalogNames(groups)
	}
	out := map[string]string{}
	list.Parts(func(_ partslist.Assembly, p partslist.Part) {
		if p.Kind != "" {
			return
		}
		// Our own name first: the catalog's group is often of the whole that a part belongs to.
		out[p.ID] = looks.KindOf(p.Name)
		if g, ok := known[p.ID]; ok && out[p.ID] == "" {
			if kind := rules.Family(families.Part{Name: g.Name, Numbers: g.Fitting, Sections: g.Sections}); kind != families.Rest {
				out[p.ID] = kind
			}
		}
	})
	return out, nil
}

func fillKinds(data []byte, kinds map[string]string) []byte {
	laid, err := partslist.Format(data, partslist.LineWidth)
	neat := err == nil && string(laid) == string(data)
	for id, kind := range kinds {
		if kind != "" {
			data, _ = looks.Set(data, id, "kind", kind)
		}
	}
	// A file that was laid out by fmt stays so, and others keep their own way.
	if neat {
		if laid, err = partslist.Format(data, partslist.LineWidth); err == nil {
			return laid
		}
	}
	return data
}

func runLooks(args []string) error {
	fs := flag.NewFlagSet("looks", flag.ExitOnError)
	dir := fs.String("dir", "parts", "where the list is")
	fill := fs.Bool("fill-kinds", false, "write a kind into every part that has none, by its number or its name")
	filter := fs.Bool("filter", false, "with -fill-kinds: read one file from stdin and write it to stdout, for commits beside other people's changes")
	set := fs.String("set", "", "write this part's look, from the flags below")
	grade := fs.String("grade", "", "with -set: like-photo, good, plain, or wrong")
	by := fs.String("by", "builder", "with -set: builder, or review for someone who didn't build it")
	photo := fs.String("photo", "", "with -set: the photo it was compared with, below private/photos")
	view := fs.String("view", "", "with -set: around,up,roll in degrees")
	crop := fs.String("crop", "", "with -set: left,top,width,height in the photo's pixels")
	why := fs.String("why", "", "with -set: what still differs")
	without := fs.String("without", "", "with -set: detail=how we know that this part has none")
	asJSON := fs.Bool("json", false, "print all modeled parts as JSON, for blender/seen.mjs")
	all := fs.Bool("all", false, "also parts that lack nothing")
	if err := fs.Parse(args); err != nil {
		return err
	}
	list, problems := partslist.Load(*dir)
	if len(problems) > 0 {
		return fmt.Errorf("the list can't be read: %v", problems)
	}
	root := filepath.Join(*dir, "..")
	if *fill {
		kinds, err := kindsOf(list, filepath.Join(root, "private/catalog.sqlite"))
		if err != nil {
			return err
		}
		if *filter {
			// All kinds, since the file on stdin may lack what's on disk already.
			list.Parts(func(_ partslist.Assembly, p partslist.Part) {
				if p.Kind != "" {
					kinds[p.ID] = p.Kind
				}
			})
			data, err := io.ReadAll(os.Stdin)
			if err != nil {
				return err
			}
			_, err = os.Stdout.Write(fillKinds(data, kinds))
			return err
		}
		files, _ := filepath.Glob(filepath.Join(*dir, "*.json"))
		for _, file := range files {
			if base := filepath.Base(file); base == "sources.json" || base == "couplings.json" {
				continue
			}
			before, err := os.ReadFile(file)
			if err != nil {
				return err
			}
			if after := fillKinds(before, kinds); string(after) != string(before) {
				if err := os.WriteFile(file, after, 0o644); err != nil {
					return err
				}
			}
		}
		for id, kind := range kinds {
			if kind == "" {
				fmt.Println("No kind found for", id+". Write one by hand")
			}
		}
		return nil
	}
	kinds, err := looks.Kinds(filepath.Join(root, "factory/kinds.json"))
	if err != nil {
		return err
	}
	nodes, err := looks.Nodes(looks.Models(root))
	if err != nil {
		return err
	}
	found := looks.Look(list, kinds, nodes)
	if *set != "" {
		at := slices.IndexFunc(found, func(f looks.Finding) bool { return f.Part.ID == *set })
		if at < 0 {
			return fmt.Errorf("no modeled part is called %s", *set)
		}
		look := partslist.Look{}
		if old := found[at].Part.Look; old != nil {
			look = *old
		}
		if *grade != "" {
			look.Grade, look.By, look.Why, look.Triangles = *grade, *by, *why, found[at].Triangles
		}
		if *photo != "" {
			if _, err := os.Stat(filepath.Join(root, "private/photos", *photo)); err != nil {
				return err
			}
			look.Photo = *photo
		}
		for _, one := range []struct {
			text string
			into *[]float64
		}{{*view, &look.View}, {*crop, &look.Crop}} {
			if one.text == "" {
				continue
			}
			*one.into = nil
			for word := range strings.SplitSeq(one.text, ",") {
				value, err := strconv.ParseFloat(strings.TrimSpace(word), 64)
				if err != nil {
					return err
				}
				*one.into = append(*one.into, value)
			}
		}
		if detail, reason, ok := strings.Cut(*without, "="); ok {
			if look.Without == nil {
				look.Without = map[string]string{}
			}
			look.Without[detail] = reason
		} else if *without != "" {
			return errors.New("-without wants detail=how we know")
		}
		files, _ := filepath.Glob(filepath.Join(*dir, "*.json"))
		for _, file := range files {
			data, err := os.ReadFile(file)
			if err != nil {
				return err
			}
			if after, err := looks.SetLook(data, *set, look); err == nil {
				return os.WriteFile(file, after, 0o644)
			}
		}
		return fmt.Errorf("%s isn't in %s", *set, *dir)
	}
	if *asJSON {
		type row struct {
			ID      string   `json:"id"`
			File    string   `json:"file"`
			Nodes   []string `json:"nodes"`
			Grade   string   `json:"grade"`
			Missing []string `json:"missing"`
			Asked   int      `json:"asked"`
			Old     bool     `json:"old"`
		}
		rows := []row{}
		for _, f := range found {
			one := row{ID: f.Part.ID, File: f.File, Nodes: f.Part.Nodes, Missing: append([]string{}, f.Missing...), Asked: f.Asked, Old: f.Old}
			if f.Part.Look != nil {
				one.Grade = f.Part.Look.Grade
			}
			rows = append(rows, one)
		}
		return json.NewEncoder(os.Stdout).Encode(rows)
	}
	wanted := fs.Args()
	lacking, plain := 0, 0
	old := map[string]bool{}
	for _, f := range found {
		if len(f.Missing) > 0 {
			lacking++
		}
		if f.Part.Kind == "" {
			plain++
		}
		if f.Old {
			old[filepath.Base(filepath.Dir(f.File))] = true
		}
		if len(wanted) > 0 && !slices.Contains(wanted, f.Assembly) && !slices.Contains(wanted, f.Part.ID) && !slices.Contains(wanted, filepath.Base(filepath.Dir(f.File))) {
			continue
		}
		if len(f.Missing) == 0 && !f.Stale && !*all && f.Part.Kind != "" {
			continue
		}
		note := ""
		if f.Part.Kind == "" {
			note = "  no kind"
		}
		if f.Stale {
			note += "  changed since it was graded"
		}
		if look := f.Part.Look; look != nil && look.Grade != "" {
			note += "  " + look.Grade + " by " + look.By
		}
		if len(wanted) > 0 || *all {
			fmt.Printf("%-34s %-28s lacks: %s. has: %s%s\n", f.Part.ID, f.Part.Kind, strings.Join(f.Missing, ", "), strings.Join(f.Has, " "), note)
		}
	}
	fmt.Printf("%d of %d modeled parts lack a detail that every part of their kind has. %d have no kind.\n", lacking, len(found), plain)
	if len(old) > 0 {
		names := slices.Sorted(maps.Keys(old))
		fmt.Printf("Not checked, since they were built before models noted their details. Build them again: %s\n", strings.Join(names, ", "))
	}
	if len(wanted) == 0 && !*all {
		fmt.Println("Name an assembly or a part to see which. What each kind needs: factory/kinds.json, and what draws it: docs/looks.md")
	}
	return nil
}
