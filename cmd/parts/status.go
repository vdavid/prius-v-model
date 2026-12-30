package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"

	"github.com/vdavid/prius-v-model/internal/catalog"
	"github.com/vdavid/prius-v-model/internal/factory"
	"github.com/vdavid/prius-v-model/internal/partslist"
)

func runStatus(args []string) error {
	fs := flag.NewFlagSet("status", flag.ExitOnError)
	dir := fs.String("dir", "parts", "where the list is")
	path := fs.String("db", "private/catalog.sqlite", "the catalog's database")
	shapesDir := fs.String("factory", "factory", "where shapes.json is")
	asJSON := fs.Bool("json", false, "print JSON")
	if err := fs.Parse(args); err != nil {
		return err
	}
	list, problems := partslist.Load(*dir)
	if len(problems) > 0 {
		return fmt.Errorf("the list can't be read: %v", problems)
	}
	found, err := catalog.Groups(*path)
	if err != nil {
		return err
	}
	var groups []partslist.CatalogGroup
	for _, g := range found {
		groups = append(groups, partslist.CatalogGroup(g))
	}
	made := partslist.Made{Shapes: map[string]string{}}
	shapes, err := factory.ReadShapes(*shapesDir)
	if err != nil {
		return err
	}
	for _, s := range shapes {
		made.Shapes[s.PartNumber] = s.Accuracy
	}
	if made.Drawn, err = catalog.Drawn(*path); err != nil {
		return err
	}
	status := list.Status(groups, made)
	if *asJSON {
		enc := json.NewEncoder(os.Stdout)
		enc.SetIndent("", "  ")
		return enc.Encode(status)
	}
	status.Print(os.Stdout)
	return nil
}
