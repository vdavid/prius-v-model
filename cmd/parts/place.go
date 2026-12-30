package main

import (
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"maps"
	"os"
	"path/filepath"
	"slices"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

func runPlace(args []string) error {
	fs := flag.NewFlagSet("place", flag.ExitOnError)
	dir := fs.String("dir", "parts", "where the list is")
	set := fs.String("set", "", "the part")
	var one partslist.Place
	fs.StringVar(&one.Basis, "basis", "", "how we know: docs/format.md, Part")
	fs.StringVar(&one.To, "to", "", "with neighbor: the part whose place this one follows")
	fs.StringVar(&one.Why, "why", "", "the note or file that says so")
	from := fs.String("from", "", "a file with many: part id to place")
	if err := fs.Parse(args); err != nil {
		return err
	}
	all := map[string]partslist.Place{}
	if *from != "" {
		data, err := os.ReadFile(*from)
		if err != nil {
			return err
		}
		if err := json.Unmarshal(data, &all); err != nil {
			return err
		}
	}
	if *set != "" {
		all[*set] = one
	}
	if len(all) == 0 {
		return fmt.Errorf("name a part with -set, or a file with -from")
	}
	for id, p := range all {
		if !slices.Contains(partslist.PlaceBases, p.Basis) {
			return fmt.Errorf("%s: basis %q: use one of %v", id, p.Basis, partslist.PlaceBases)
		}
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
		laid, err := partslist.Format(before, partslist.LineWidth)
		neat := err == nil && bytes.Equal(laid, before)
		data := before
		for _, id := range slices.Sorted(maps.Keys(all)) {
			if after, err := partslist.SetPlace(data, id, all[id]); err == nil {
				data = after
				delete(all, id)
			}
		}
		if neat {
			if data, err = partslist.Format(data, partslist.LineWidth); err != nil {
				return err
			}
		}
		if !bytes.Equal(before, data) {
			if err := os.WriteFile(file, data, 0o644); err != nil {
				return err
			}
		}
	}
	if len(all) > 0 {
		return fmt.Errorf("not in %s: %v", *dir, slices.Sorted(maps.Keys(all)))
	}
	return nil
}
