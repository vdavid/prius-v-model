// Command factory runs the production line's steps that need no agent: it sorts the car's parts, and turns part numbers into
// shapes. docs/factory.md explains it.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"slices"
	"sort"
	"strings"

	"github.com/vdavid/prius-v-model/internal/catalog"
	"github.com/vdavid/prius-v-model/internal/factory"
	"github.com/vdavid/prius-v-model/internal/families"
)

const usage = `Usage, from the repo's root:
  go run ./cmd/factory families [name …]   sort all named parts on this car by how they can be made. Names list a family's parts.
                                           The whole result goes to private/families.json, and never into git
  go run ./cmd/factory shapes [-why]       write factory/shapes.json for every number that says enough. -why lists the rest.
                                           Then blender/make.sh hardware draws them
`

func main() {
	if len(os.Args) < 2 {
		fmt.Fprint(os.Stderr, usage)
		os.Exit(2)
	}
	var err error
	switch os.Args[1] {
	case "families":
		err = runFamilies(os.Args[2:])
	case "shapes":
		err = runShapes(os.Args[2:])
	default:
		fmt.Fprint(os.Stderr, usage)
		os.Exit(2)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, "factory:", err)
		os.Exit(1)
	}
}

// service lists the catalog sections that an owner opens for maintenance.
var service = strings.Fields("1502 1703 1901 1603 4103 4102 4303 4705 4707 4601 4702 5102 8101 8102 8103 8106 8111 8113 8117 8121 8201 8432 8501 8502 8503 8504 8714 7402")

func runFamilies(args []string) error {
	fs := flag.NewFlagSet("families", flag.ExitOnError)
	dir := fs.String("dir", "private", "where the private files are")
	if err := fs.Parse(args); err != nil {
		return err
	}
	rules, err := families.Load()
	if err != nil {
		return err
	}
	groups, err := catalog.Groups(filepath.Join(*dir, "catalog.sqlite"))
	if err != nil {
		return err
	}
	type row struct {
		Code, Name, Family string
		Numbers, Sections  []string
	}
	all := []row{}
	count, inService := map[string]int{}, map[string]int{}
	for _, g := range groups {
		if g.Applies != "yes" {
			continue
		}
		family := rules.Family(families.Part{Name: g.Name, Numbers: g.Fitting, Sections: g.Sections})
		all = append(all, row{g.Code, g.Name, family, g.Fitting, g.Sections})
		count[family]++
		if slices.ContainsFunc(g.Sections, func(s string) bool { return slices.Contains(service, s) }) {
			inService[family]++
		}
	}
	data, err := json.MarshalIndent(all, "", " ")
	if err != nil {
		return err
	}
	if err := os.WriteFile(filepath.Join(*dir, "families.json"), data, 0o644); err != nil {
		return err
	}
	names := []string{}
	for name := range count {
		names = append(names, name)
	}
	sort.Slice(names, func(i, j int) bool { return count[names[i]] > count[names[j]] })
	fmt.Println("family                       parts  in maintenance sections")
	touched := 0
	for _, name := range names {
		fmt.Printf("%-28s %5d  %5d\n", name, count[name], inService[name])
		touched += inService[name]
	}
	fmt.Printf("%-28s %5d  %5d\n", "", len(all), touched)
	for _, wanted := range fs.Args() {
		fmt.Println("\n" + wanted)
		for _, r := range all {
			if r.Family == wanted {
				fmt.Printf("  %-7s %s  %s\n", r.Code, r.Name, strings.Join(r.Numbers, " "))
			}
		}
	}
	return nil
}

func runShapes(args []string) error {
	fs := flag.NewFlagSet("shapes", flag.ExitOnError)
	db := fs.String("db", "private/catalog.sqlite", "the catalog's database")
	dir := fs.String("dir", "factory", "where facts.json and shapes.json are")
	why := fs.Bool("why", false, "list the standard parts that got no shape, and why")
	if err := fs.Parse(args); err != nil {
		return err
	}
	facts, err := factory.ReadFacts(*dir)
	if err != nil {
		return err
	}
	numbers, err := catalog.Fitting(*db)
	if err != nil {
		return err
	}
	shapes, skipped := facts.Make(numbers)
	problems, err := factory.Check(*dir, "parts", shapes)
	if err != nil {
		return err
	}
	if len(problems) > 0 {
		return fmt.Errorf("%s", strings.Join(problems, "\n"))
	}
	if err := factory.Write(*dir, shapes); err != nil {
		return err
	}
	grades, kinds := map[string]int{}, map[string]int{}
	for _, s := range shapes {
		grades[s.Accuracy]++
		kinds[s.Kind]++
	}
	fmt.Printf("%d shapes: %v, %v\n", len(shapes), grades, kinds)
	reasons := map[string][]string{}
	for num, reason := range skipped {
		if num[0] == '9' {
			reasons[reason] = append(reasons[reason], num)
		}
	}
	keys := []string{}
	left := 0
	for reason, nums := range reasons {
		keys = append(keys, reason)
		left += len(nums)
	}
	sort.Slice(keys, func(i, j int) bool { return len(reasons[keys[i]]) > len(reasons[keys[j]]) })
	fmt.Printf("%d standard numbers without one\n", left)
	if *why {
		for _, reason := range keys {
			sort.Strings(reasons[reason])
			fmt.Printf("  %s (%d): %s\n", reason, len(reasons[reason]), strings.Join(reasons[reason], " "))
		}
	}
	return nil
}
