package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"

	"github.com/vdavid/prius-v-model/internal/catalog"
	"github.com/vdavid/prius-v-model/internal/factory"
	"github.com/vdavid/prius-v-model/internal/families"
	"github.com/vdavid/prius-v-model/internal/imports"
	"github.com/vdavid/prius-v-model/internal/partslist"
	"github.com/vdavid/prius-v-model/internal/why"
)

func runStatus(args []string) error {
	fs := flag.NewFlagSet("status", flag.ExitOnError)
	dir := fs.String("dir", "parts", "where the list is")
	path := fs.String("db", "private/catalog.sqlite", "the catalog's database")
	shapesDir := fs.String("factory", "factory", "where shapes.json is")
	whyDir := fs.String("why", "why", "where the reasons are")
	importsDir := fs.String("imports", "imports", "where the records of borrowed shapes are")
	asJSON := fs.Bool("json", false, "print JSON")
	missing := fs.String("missing", "", "list the named parts of this system that have no place yet, such as engine")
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
	rules, err := families.Load()
	if err != nil {
		return err
	}
	comesOff, err := families.ComesOff()
	if err != nil {
		return err
	}
	var groups []partslist.CatalogGroup
	for _, g := range found {
		group := catalogGroup(g)
		group.Welded = rules.Welded(g.Code, families.Part{Name: g.Name, Numbers: g.Fitting, Sections: g.Sections}, comesOff)
		groups = append(groups, group)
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
	book, wrong := why.Load(*whyDir)
	if len(wrong) > 0 {
		return fmt.Errorf("why/ can't be read: %v", wrong)
	}
	status, reasons := list.Status(groups, made), book.Count(list)
	if *missing != "" {
		if !status.PrintMissing(os.Stdout, *missing) {
			return fmt.Errorf("no system named %q", *missing)
		}
		return nil
	}
	borrowed, err := imports.Read(*importsDir)
	if err != nil {
		return err
	}
	borrowed.Lend(list)
	count := borrowed.Count(list)
	count.Placed = list.Status(groups, made).Modeled.Count - status.Modeled.Count
	if *asJSON {
		enc := json.NewEncoder(os.Stdout)
		enc.SetIndent("", "  ")
		return enc.Encode(struct {
			partslist.Status
			Borrowed imports.Count `json:"borrowed_shapes"`
			Why      why.Count     `json:"why"`
		}{status, count, reasons})
	}
	status.Print(os.Stdout)
	count.Print(os.Stdout)
	fmt.Println(reasons)
	return nil
}

func catalogGroup(g catalog.GroupInfo) partslist.CatalogGroup {
	return partslist.CatalogGroup{Code: g.Code, Sections: g.Sections, Applies: g.Applies, Numbers: g.Numbers, Fitting: g.Fitting, Name: g.Name}
}
