// Command frame checks the car's hard points, and lists them by region.
package main

import (
	"fmt"
	"os"
	"strings"

	"github.com/vdavid/prius-v-model/internal/frame"
)

const usage = `Usage, from the repo's root:
  go run ./cmd/frame check            is frame/points.json in order?
  go run ./cmd/frame list [region]    where things are, in mm: to the car's left, up, to the front from the car's middle
  go run ./cmd/frame status           how many points are known, and how well, by region
`

func main() {
	if len(os.Args) < 2 {
		fmt.Fprint(os.Stderr, usage)
		os.Exit(2)
	}
	f, err := frame.Load(".")
	if err != nil {
		fail(err)
	}
	switch os.Args[1] {
	case "check":
		known, err := frame.Sources(".")
		if err != nil {
			fail(err)
		}
		if bad := f.Check(known); len(bad) > 0 {
			fail(fmt.Errorf("%d problems:\n%s", len(bad), strings.Join(bad, "\n")))
		}
		fmt.Printf("%d points and %d distances are in order\n", len(f.Points), len(f.Links))
	case "list":
		list(f, strings.Join(os.Args[2:], ""))
	case "status":
		status(f)
	default:
		fmt.Fprint(os.Stderr, usage)
		os.Exit(2)
	}
}

func fail(err error) {
	fmt.Fprintln(os.Stderr, "frame:", err)
	os.Exit(1)
}

func show(at, e *float64) string {
	if at == nil {
		return "unknown"
	}
	return fmt.Sprintf("%.0f ±%.0f", *at, *e)
}

func list(f frame.Frame, region string) {
	if _, ok := f.Regions[region]; region != "" && !ok {
		fail(fmt.Errorf("no region %q. There are: %s", region, strings.Join(order(f), ", ")))
	}
	for _, p := range f.Points {
		if region != "" && p.Region != region {
			continue
		}
		id := p.ID
		if p.Mirror {
			id += " (and right)"
		}
		fmt.Printf("%-36s x %-12s y %-12s z %-12s %-8s %s\n", id, show(p.At[0], p.Error[0]), show(p.At[1], p.Error[1]), show(p.At[2], p.Error[2]), p.Grade(), p.Source)
	}
}

// order is the regions as the points come.
func order(f frame.Frame) []string {
	var out []string
	seen := map[string]bool{}
	for _, p := range f.Points {
		if !seen[p.Region] {
			seen[p.Region] = true
			out = append(out, p.Region)
		}
	}
	return out
}

func status(f frame.Frame) {
	count := map[string]map[string]int{}
	total := map[string]int{}
	for _, p := range f.Points {
		if count[p.Region] == nil {
			count[p.Region] = map[string]int{}
		}
		count[p.Region][p.Grade()] += p.Count()
		total[p.Grade()] += p.Count()
	}
	row := func(name string, by map[string]int) {
		fmt.Printf("%-18s", name)
		for _, g := range frame.Grades {
			fmt.Printf(" %8d", by[g])
		}
		fmt.Println()
	}
	fmt.Printf("Points, left and right counted apart. Worst axis: close is ±30 mm or better, rough ±60, loose worse.\n%-18s", "")
	for _, g := range frame.Grades {
		fmt.Printf(" %8s", g)
	}
	fmt.Println()
	for _, id := range order(f) {
		row(id, count[id])
	}
	row("all", total)
}
