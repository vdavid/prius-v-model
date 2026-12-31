// Command parts imports the private parts catalog, searches it, and checks our own list.
package main

import (
	"database/sql"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"time"

	"github.com/vdavid/prius-v-model/internal/catalog"
	"github.com/vdavid/prius-v-model/internal/factory"
	"github.com/vdavid/prius-v-model/internal/imports"
	"github.com/vdavid/prius-v-model/internal/partslist"
	"github.com/vdavid/prius-v-model/internal/why"
)

const usage = `Usage, from the repo's root:
  go run ./cmd/parts import [-max 200] [-details | -details-for 4702,4703] [-drawings-for 4702] [-offline]
  go run ./cmd/parts query [-section 4702] [-group 43512] [-number 90105] [-name "wheel nut"] [-figure 390521A]
                           [-applies yes,unknown | all] [-limit 100] [-json]
  go run ./cmd/parts query -sections
  go run ./cmd/parts fmt [parts/engine.json …]
  go run ./cmd/parts check
  go run ./cmd/parts status [-json | -missing engine]
  go run ./cmd/parts looks [assembly or part …]   (-set part -grade good -photo … -why …)
  go run ./cmd/parts place -set part -basis neighbor -to part   (or -from places.json: { "part": { "basis": … }, … })
  go run ./cmd/parts why front-door-inner-frame   (-missing, -open, or -unusual, for all or for the assemblies named)
  go run ./cmd/parts sizes find 43512-42050     (more: sizes -help, and docs/part-sizes.md)

import   fetches the catalog's pages into private/, one every 2.5 seconds, and builds private/catalog.sqlite.
         Stop it any time and run it again: it goes on where it was. -details also reads the lines' own pages,
         for their notes (sizes and options) and the numbers they replace. -offline only rebuilds the database.
query    searches that database. Without -applies it leaves out what can't be on this car.
fmt      lays out the files of parts/, or only those named, the same way each time. Run it after changing one by script.
check    validates parts/, why/, and imports/. Run it before each commit.
looks    which parts lack a detail that every part of their kind has (docs/looks.md), and writes grades for looks.
place    writes how we know where a part sits: published, scan, photo, drawing, neighbor, guess, room, or unknown.
why      all that we know about a part, from all places at once, and first of all what it's for. -missing lists the
         features with a reason that our model lacks, and -open what nobody knows for sure, and -unusual what other cars don't have. why/README.md
status   how many named parts are found, listed, and modeled, how true they are, and what moves.
`

func main() {
	if len(os.Args) < 2 {
		fmt.Fprint(os.Stderr, usage)
		os.Exit(2)
	}
	var err error
	switch os.Args[1] {
	case "import":
		err = runImport(os.Args[2:])
	case "query":
		err = runQuery(os.Args[2:])
	case "status":
		err = runStatus(os.Args[2:])
	case "fmt":
		err = runFormat(os.Args[2:])
	case "check":
		err = runCheck(os.Args[2:])
	case "looks":
		err = runLooks(os.Args[2:])
	case "place":
		err = runPlace(os.Args[2:])
	case "why":
		err = runWhy(os.Args[2:])
	case "sizes":
		err = runSizes(os.Args[2:])
	default:
		fmt.Fprint(os.Stderr, usage)
		os.Exit(2)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, "parts:", err)
		os.Exit(1)
	}
}

func runImport(args []string) error {
	fs := flag.NewFlagSet("import", flag.ExitOnError)
	dir := fs.String("dir", "private", "where the private files are")
	budget := fs.Int("max", -1, "stop after this many requests")
	details := fs.Bool("details", false, "also read the notes of every line that may be on this car")
	detailsFor := fs.String("details-for", "", "read the notes of these sections only, with commas between")
	drawingsFor := fs.String("drawings-for", "", "fetch the drawings of these sections into private/drawings")
	offline := fs.Bool("offline", false, "only rebuild the database from the pages on disk")
	pause := fs.Duration("pause", 2500*time.Millisecond, "time between requests, at least two seconds")
	base := fs.String("site", "https://toyota-epc.aftermarketcatalog.com", "the catalog's site")
	carPath := fs.String("car", "/vehicle/EU/225510", "the car's page on it")
	if err := fs.Parse(args); err != nil {
		return err
	}
	car := catalog.DefaultCar
	if data, err := os.ReadFile(filepath.Join(*dir, "car.json")); err == nil {
		if err := json.Unmarshal(data, &car); err != nil {
			return fmt.Errorf("car.json: %w", err)
		}
	}
	im := &catalog.Importer{
		Fetch: &catalog.Fetcher{Base: *base, Dir: filepath.Join(*dir, "pages"), Pause: *pause, Budget: *budget,
			Client: &http.Client{Timeout: time.Minute}},
		Car: *carPath, Match: car,
	}
	path := filepath.Join(*dir, "catalog.sqlite")
	var crawl error
	if !*offline {
		crawl = im.Crawl()
	}
	if err := im.Build(path); err != nil {
		return errors.Join(crawl, err)
	}
	if crawl == nil && !*offline && (*details || *detailsFor != "") {
		db, err := sql.Open("sqlite", path)
		if err != nil {
			return err
		}
		var sections []string
		if *detailsFor != "" {
			sections = strings.Split(*detailsFor, ",")
		}
		left, err := im.Details(db, sections)
		db.Close()
		crawl = err
		if left > 0 {
			fmt.Printf("%d note pages left\n", left)
		}
		if err := im.Build(path); err != nil {
			return errors.Join(crawl, err)
		}
	}
	if crawl == nil && !*offline && *drawingsFor != "" {
		db, err := sql.Open("sqlite", path)
		if err != nil {
			return err
		}
		crawl = im.Drawings(db, strings.Split(*drawingsFor, ","), filepath.Join(*dir, "drawings"))
		db.Close()
	}
	fmt.Printf("%d requests this time\n", im.Fetch.Requests)
	if err := catalog.Summary(path, os.Stdout); err != nil {
		return err
	}
	return crawl
}

func runQuery(args []string) error {
	fs := flag.NewFlagSet("query", flag.ExitOnError)
	path := fs.String("db", "private/catalog.sqlite", "the database")
	var q catalog.Query
	fs.StringVar(&q.Section, "section", "", "section number")
	fs.StringVar(&q.Group, "group", "", "group code, or its start")
	fs.StringVar(&q.Number, "number", "", "part number, or its start, dashes or not")
	fs.StringVar(&q.Name, "name", "", "words in the name, in any order")
	fs.StringVar(&q.Figure, "figure", "", "drawing")
	applies := fs.String("applies", "yes,unknown", "yes, no, unknown, with commas between, or all")
	fs.IntVar(&q.Limit, "limit", 100, "at most this many lines")
	fs.BoolVar(&q.JSON, "json", false, "print JSON")
	sections := fs.Bool("sections", false, "list the sections")
	if err := fs.Parse(args); err != nil {
		return err
	}
	if fs.NArg() > 0 {
		return fmt.Errorf("use a flag for %q, such as -name", fs.Arg(0))
	}
	if *applies != "all" {
		q.Applies = strings.Split(*applies, ",")
	}
	if *sections {
		return catalog.Sections(*path, os.Stdout)
	}
	return q.Run(*path, os.Stdout)
}

func runCheck(args []string) error {
	fs := flag.NewFlagSet("check", flag.ExitOnError)
	dir := fs.String("dir", "parts", "where the list is")
	path := fs.String("db", "private/catalog.sqlite", "the catalog's database, to compare part numbers with when it's there")
	allMasses := fs.Bool("masses", false, "show each mass that looks wrong")
	importsDir := fs.String("imports", "imports", "where the records of borrowed shapes are")
	if err := fs.Parse(args); err != nil {
		return err
	}
	list, problems := partslist.Load(*dir)
	problems = append(problems, list.Check()...)
	if _, err := os.Stat(*path); err == nil {
		numbers, err := catalog.Numbers(*path)
		if err != nil {
			return err
		}
		problems = append(problems, list.CheckNumbers(numbers)...)
	} else {
		fmt.Println("No private catalog here, so the part numbers aren't compared with it.")
	}
	shapes, err := factory.ReadShapes(filepath.Join(*importsDir, "../factory"))
	if err != nil {
		return err
	}
	problems = append(problems, list.CheckSized(func(number string) bool {
		return slices.ContainsFunc(shapes, func(s factory.Shape) bool { return s.PartNumber == number && partslist.Real(s.Sizes) })
	})...)
	borrowed, err := imports.Read(*importsDir)
	if err != nil {
		return err
	}
	models, _ := filepath.Glob(filepath.Join(*importsDir, "../assemblies/*/*.glb"))
	credits, err := os.ReadFile(filepath.Join(*importsDir, "../CREDITS.md"))
	if err != nil {
		return err
	}
	problems = append(problems, borrowed.Check(list, models, string(credits))...)
	book, wrong := why.Load(filepath.Join(*importsDir, "../why"))
	problems = append(problems, wrong...)
	problems = append(problems, book.Check(list, why.Folders(filepath.Join(*importsDir, "..")))...)
	lacking, err := partslist.CheckDensities(filepath.Join(*importsDir, "../materials/materials.json"), filepath.Join(*importsDir, "../blender/weights.json"))
	if err != nil {
		return err
	}
	problems = append(problems, lacking...)
	leaks, err := partslist.ReadLeaks(filepath.Join(*importsDir, ".."))
	if err != nil {
		return err
	}
	problems = append(problems, leaks.Problems()...)
	for _, p := range problems {
		fmt.Fprintln(os.Stderr, p)
	}
	if notice := leaks.Notice(); notice != "" {
		fmt.Println(notice)
	}
	masses, err := partslist.ReadMasses(filepath.Join(*dir, "generated/masses.json"))
	if err != nil {
		return err
	}
	if warnings := list.MassWarnings(masses); len(warnings) > 0 {
		fmt.Printf("%d masses look wrong, the worst first (-masses for all, docs/weights.md for more):\n", len(warnings))
		if !*allMasses {
			warnings = warnings[:min(5, len(warnings))]
		}
		for _, w := range warnings {
			fmt.Println("  " + w)
		}
	}
	held, err := partslist.ReadHeld(filepath.Join(*dir, "generated/held.json"))
	if err != nil {
		return err
	}
	if notice := held.Notice(); notice != "" {
		fmt.Println(notice)
	}
	if len(problems) > 0 {
		return fmt.Errorf("%d problems", len(problems))
	}
	fmt.Println(list.Summary())
	fmt.Println(book.Count(list))
	return nil
}
