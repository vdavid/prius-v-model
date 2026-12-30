package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"

	"github.com/vdavid/prius-v-model/internal/sizes"
)

const sizesUsage = `Published sizes from replacement parts. Run from the repo's root:
  sizes find 43512-42050          what's published for a Toyota number, and who said it. Asks the sources first
  sizes find "disc front"         the same for parts with these words in their name, from what's on disk only
  sizes run -sections 4705,4707   ask the sources about every number in these catalog sections
  sizes report -sections 4705     which numbers have sizes, and where the sources disagree
  sizes drawings                  Brembo's dimensioned drawings of its parts for this car, into private/sizes/drawings
  sizes model shock-absorber-00854,radiator   what carparts247.co.uk lists for the Prius Plus, by its names for kinds of parts
  sizes kinds                     its names for kinds of parts, and how many it has of each. -offline: only what's been read
  sizes index                     read the shop's list of pages. Once, and again after some months
  sizes harvest 'regex'           read the shop's pages whose address matches, to find numbers nothing else leads to

Flags go before the number or words: -offline, -json, -max 50 (requests), -for 100s (then run it again to go on),
-brief (model: only read and count what's new), -dir private, and -direct: only ask by Toyota's number, without following other makers' numbers. Much faster for many parts.
`

func runSizes(args []string) error {
	if len(args) == 0 {
		fmt.Print(sizesUsage)
		return nil
	}
	command := args[0]
	fs := flag.NewFlagSet("sizes", flag.ExitOnError)
	fs.Usage = func() { fmt.Fprint(os.Stderr, sizesUsage) }
	dir := fs.String("dir", "private", "where the private files are")
	offline := fs.Bool("offline", false, "only what's on disk")
	asJSON := fs.Bool("json", false, "print JSON")
	budget := fs.Int("max", -1, "stop after this many requests")
	limit := fs.Duration("for", 0, "stop asking after this time")
	brief := fs.Bool("brief", false, "for model: read what isn't stored yet, and only count it")
	direct := fs.Bool("direct", false, "only the sources that can be asked by Toyota's number")
	sections := fs.String("sections", "", "catalog sections, with commas between")
	if strings.HasPrefix(command, "-") {
		fs.Usage()
		return nil
	}
	if err := fs.Parse(args[1:]); err != nil {
		return err
	}
	store, err := sizes.Open(filepath.Join(*dir, "sizes", "sizes.sqlite"))
	if err != nil {
		return err
	}
	defer store.Close()
	web := &sizes.Web{Dir: filepath.Join(*dir, "sizes", "pages"), Pause: 2 * time.Second, Budget: *budget, Offline: *offline,
		Client: &http.Client{Timeout: 2 * time.Minute}, Log: func(s string) { fmt.Fprintln(os.Stderr, s) }}
	if *limit > 0 {
		web.Until = time.Now().Add(*limit)
	}
	c := sizes.NewCollector(web, store)
	c.Direct = *direct
	c.OnlyNew = *brief
	catalog := filepath.Join(*dir, "catalog.sqlite")
	asked := strings.Join(fs.Args(), " ")

	switch command {
	case "index":
		n, err := c.Index()
		fmt.Printf("%d new pages known\n", n)
		return err
	case "drawings":
		lines, err := c.Drawings(filepath.Join(*dir, "sizes", "drawings"))
		for _, line := range lines {
			fmt.Println(line)
		}
		return err
	case "kinds":
		kinds, err := c.Kinds()
		if err != nil {
			return err
		}
		for _, kind := range kinds {
			urls, err := c.ModelList(kind)
			switch {
			case errors.Is(err, sizes.ErrMissing):
				fmt.Println("   0", kind)
			case errors.Is(err, sizes.ErrBudget) && *offline:
				fmt.Println("   ?", kind)
			case err != nil:
				return err
			default:
				fmt.Printf("%4d %s\n", len(urls), kind)
			}
		}
		return nil
	case "model":
		for _, kind := range strings.Split(asked, ",") {
			items, err := c.Model(kind)
			if errors.Is(err, sizes.ErrMissing) {
				fmt.Println(kind + ": no such kind for this car")
				continue
			}
			if *brief {
				fmt.Printf("%4d %s\n", len(items), kind)
			}
			for _, it := range items {
				if *brief {
					break
				}
				if err := printModel(catalog, it); err != nil {
					return err
				}
			}
			if err != nil {
				return err
			}
		}
		return nil
	case "harvest":
		n, err := c.Harvest(asked)
		fmt.Printf("%d pages read\n", n)
		return err
	case "find":
		if asked == "" {
			return errors.New("find what? A part number, or words from a name")
		}
		isNumber := strings.ContainsAny(asked, "0123456789") && !strings.Contains(asked, " ")
		var wanted []sizes.Wanted
		if isNumber {
			wanted, err = sizes.FromCatalog(catalog, "", asked, "")
			if err == nil && len(wanted) == 0 {
				wanted = []sizes.Wanted{{Number: asked, Name: "not in this car's catalog", Applies: "unknown"}}
			}
		} else {
			wanted, err = sizes.FromCatalog(catalog, *sections, "", asked)
			web.Offline = true
		}
		if err != nil {
			return err
		}
		for _, w := range wanted {
			if err := c.Lookup(w.All()...); err != nil && !errors.Is(err, sizes.ErrBudget) {
				return err
			}
			if err := printSizes(store, w, *asJSON, isNumber); err != nil {
				return err
			}
		}
		printSkipped(c)
		return nil
	case "run", "report":
		if *sections == "" {
			return errors.New("name some sections: `query -sections` lists them")
		}
		wanted, err := sizes.FromCatalog(catalog, *sections, "", asked)
		if err != nil {
			return err
		}
		if command == "run" {
			for _, w := range wanted {
				if err := c.Lookup(w.All()...); err != nil {
					return err
				}
			}
			printSkipped(c)
		}
		return report(store, wanted)
	}
	return fmt.Errorf("no such command as sizes %s", command)
}

// printModel shows a part listed for the model on one line, and which of its Toyota numbers our catalog gives for this car.
func printModel(catalog string, it sizes.Item) error {
	line := it.Title
	for _, p := range it.Props {
		if p.Name != "fits_prius_plus" && !strings.HasPrefix(p.Name, "ean") {
			line += "; " + p.Raw + " " + p.Value
		}
	}
	for _, r := range it.Refs {
		if !strings.HasPrefix(r.Maker, "TOYOTA") {
			continue
		}
		ours, err := sizes.FromCatalog(catalog, "", r.Number, "")
		if err != nil {
			return err
		}
		mark := ""
		if len(ours) > 0 {
			mark = " (" + ours[0].Applies + ": " + ours[0].Name + ")"
		}
		line += " | " + r.Number + mark
	}
	fmt.Println(line)
	return nil
}

func printSkipped(c *sizes.Collector) {
	for source, why := range c.Skipped {
		fmt.Fprintf(os.Stderr, "Skipped %s: %v\n", source, why)
	}
	for _, why := range c.Trouble {
		fmt.Fprintln(os.Stderr, why)
	}
}

// evidence collects the pages for a number and for the older and newer ones, and says through which each came.
func evidence(store *sizes.Store, w sizes.Wanted) ([]sizes.Item, map[string]string, error) {
	var items []sizes.Item
	via := map[string]string{}
	for _, n := range w.All() {
		found, err := store.Items(n)
		if err != nil {
			return nil, nil, err
		}
		for _, it := range found {
			if via[it.URL] == "" {
				via[it.URL] = n
				items = append(items, it)
			}
		}
	}
	return items, via, nil
}

func printSizes(store *sizes.Store, w sizes.Wanted, asJSON, empty bool) error {
	items, via, err := evidence(store, w)
	if err != nil {
		return err
	}
	if len(items) == 0 && !empty {
		return nil
	}
	compared := sizes.Compare(items)
	if asJSON {
		enc := json.NewEncoder(os.Stdout)
		enc.SetIndent("", "  ")
		return enc.Encode(map[string]any{"part": w, "sizes": compared, "pages": via})
	}
	fmt.Printf("\n%s  %s  (on this car: %s)", w.Number, w.Name, w.Applies)
	if len(w.Others) > 0 {
		fmt.Printf("  also as %s", strings.Join(w.Others, ", "))
	}
	fmt.Println()
	if len(items) == 0 {
		fmt.Println("  Nothing published that we know of. A seed may help: docs/part-sizes.md.")
		return nil
	}
	for _, sz := range compared {
		fmt.Printf("  %-10s %s", strings.ToUpper(sz.Verdict), sz.Name)
		if sz.Unit != "" {
			fmt.Printf(" [%s]", sz.Unit)
		}
		fmt.Println()
		for _, said := range sz.Said {
			fmt.Printf("             %-12s %s\n", said.Value, strings.Join(said.By, ", "))
		}
	}
	for _, it := range items {
		fmt.Printf("  - %s %s: %s | %s, read %s, by %s\n    %s\n", it.Maker, it.Number, it.Title, it.Source, it.Date, via[it.URL], it.URL)
		var words []string
		for _, p := range it.Props {
			if len(p.Nums) == 0 {
				words = append(words, p.Raw+": "+p.Value)
			}
		}
		if len(words) > 0 {
			fmt.Printf("    %s\n", strings.Join(words, "; "))
		}
	}
	return nil
}

func report(store *sizes.Store, wanted []sizes.Wanted) error {
	covered, agree, single, disagree := 0, 0, 0, 0
	for _, w := range wanted {
		items, _, err := evidence(store, w)
		if err != nil {
			return err
		}
		var differ []string
		n := 0
		for _, sz := range sizes.Compare(items) {
			if sz.Unit != "mm" || sz.Verdict == "box" {
				continue
			}
			n++
			switch sz.Verdict {
			case "agree", "rounding":
				agree++
			case "disagree":
				disagree++
				var values []string
				for _, s := range sz.Said {
					values = append(values, fmt.Sprintf("%s (×%d)", s.Value, len(s.By)))
				}
				differ = append(differ, sz.Name+" "+strings.Join(values, " or "))
			default:
				single++
			}
		}
		if n > 0 {
			covered++
		}
		fmt.Printf("%-12s %-7s %2d pages %2d sizes  %s", w.Number, w.Applies, len(items), n, w.Name)
		if len(differ) > 0 {
			fmt.Printf("  DISAGREE: %s", strings.Join(differ, "; "))
		}
		fmt.Println()
	}
	fmt.Printf("%d of %d numbers have a size in mm, without FEBEST's boxes. Sizes: %d where makers agree, %d from one maker, %d where they disagree.\n",
		covered, len(wanted), agree, single, disagree)
	return nil
}
