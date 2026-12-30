// Command scan measures in a phone scan of the car: it draws it straight from any side with a ruler, puts it into the car's axes by
// picked points, and gives distances. See docs/scans.md.
package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"image/png"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"

	"github.com/vdavid/prius-v-model/internal/scan"
)

const usage = `Usage, from the repo's root. <id> is a file in scans/. Millimeters in the car's axes: x left, y up, z front.
  go run ./cmd/scan view <id> [flags]              draws it with a ruler into private/compare/scans/<id>/
  go run ./cmd/scan pick <id> [flags] a,b …        the surface at the two numbers that the ruler shows, also as raw_points
  go run ./cmd/scan circle <id> [flags] a,b …      the middle and radius of a round thing, from places on its edge
  go run ./cmd/scan compare <id> <photo>           what sits elsewhere in the car of a photo (from "photos" in the file)
  go run ./cmd/scan align <id>                     how well each rule is met
  go run ./cmd/scan scale <id>                     known lengths against the scan's
  go run ./cmd/scan points <id> [name name]        all points in the car's axes, or the distance between two
Flags:
`

var idShape = regexp.MustCompile(`^[a-z0-9-]+$`)

var place = regexp.MustCompile(`^-?[0-9.]+,-?[0-9.]+$`)

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, "scan:", err)
		os.Exit(1)
	}
}

func run(args []string) error {
	flags := flag.NewFlagSet("scan", flag.ContinueOnError)
	name := flags.String("view", "top", "top, front, rear, left, right, or yaw,pitch in degrees")
	mm := flags.Float64("mm", 1, "millimeters per pixel")
	grid := flags.Float64("grid", 100, "millimeters between ruler lines, 0 for none")
	shade := flags.Bool("shade", false, "gray by shape instead of the photo colors")
	marks := flags.Bool("marks", false, "draw the named points")
	where := flags.String("box", "", "only what's in x0:x1,y0:y1,z0:z1; leave any number out")
	out := flags.String("out", "", "the picture's name, by default the view's")
	flags.Usage = func() { fmt.Fprint(os.Stderr, usage); flags.PrintDefaults() }
	if len(args) < 2 {
		flags.Usage()
		return errors.New("which command, and which scan?")
	}
	command, id := args[0], args[1]
	if !idShape.MatchString(id) {
		return fmt.Errorf("bad id %q", id)
	}
	// The places come last, and one that starts with a minus would pass for a flag.
	end := len(args)
	for (command == "pick" || command == "circle") && end > 2 && place.MatchString(args[end-1]) && (end < 4 || !slices.Contains([]string{"-view", "--view"}, args[end-2])) {
		end--
	}
	if err := flags.Parse(args[2:end]); err != nil {
		return err
	}
	if flags.NArg() > 0 && command != "points" && command != "compare" {
		return fmt.Errorf("what's %q? Flags come before places", flags.Arg(0))
	}
	box, err := boxOf(*where)
	if err != nil {
		return err
	}
	setup, err := read(filepath.Join("scans", id+".json"))
	if err != nil {
		return err
	}
	pose, misses, err := setup.Align()
	if err != nil {
		return err
	}
	names := make([]string, 0, len(setup.Points))
	for name := range setup.Points {
		names = append(names, name)
	}
	slices.Sort(names)

	switch command {
	case "align":
		for _, miss := range misses {
			what := miss.Rule.Point + strings.Join(miss.Rule.Pair, " / ") + strings.Join(miss.Rule.Level, " = ")
			fmt.Printf("%5.1f sigma  %-50s off by %.1f mm  (%s)\n", miss.Worst, what, miss.MM, miss.Rule.Why)
		}
		return nil
	case "scale":
		list, factor, sigma, err := setup.Scales(3)
		if err != nil {
			return err
		}
		for _, one := range list {
			fmt.Printf("%.3f ± %.3f  scanned %.1f, really %.1f ± %.1f  %s\n", one.Factor, one.Error, one.Raw, one.Known.MM, one.Known.Sigma, one.Known.Why)
		}
		fmt.Printf("Multiply the scan by %.3f ± %.3f. The file uses %.3f.\n", factor, sigma, setup.Scale)
		return nil
	case "points":
		if flags.NArg() == 2 {
			a, ok1 := setup.Points[flags.Arg(0)]
			b, ok2 := setup.Points[flags.Arg(1)]
			if !ok1 || !ok2 {
				return errors.New("no such point")
			}
			d := pose.Apply(b).Sub(pose.Apply(a))
			fmt.Printf("%.0f mm apart: x %+.0f, y %+.0f, z %+.0f\n", d.Length(), d[0], d[1], d[2])
			return nil
		}
		for _, name := range names {
			p := pose.Apply(setup.Points[name])
			fmt.Printf("%-28s x %5.0f  y %5.0f  z %5.0f\n", name, p[0], p[1], p[2])
		}
		return nil
	case "compare":
		photo, ok := setup.Photos[flags.Arg(0)]
		if !ok {
			return fmt.Errorf("no photo %q in the file", flags.Arg(0))
		}
		shifts, err := setup.Compare(photo, pose)
		if err != nil {
			return err
		}
		fmt.Println("Where the photo's car has it, against the scan's, in mm across the line of sight:")
		for _, one := range shifts {
			kind := "      "
			if one.Same {
				kind = "camera"
			}
			fmt.Printf("%s  %-28s %+5.0f right  %+5.0f up\n", kind, one.Name, one.Right, one.Up)
		}
		return nil
	case "view", "pick", "circle":
	default:
		flags.Usage()
		return fmt.Errorf("no command %q", command)
	}

	view, err := scan.ViewOf(*name)
	if err != nil {
		return err
	}
	var places [][2]float64
	for _, pair := range args[end:] {
		a, b, _ := strings.Cut(pair, ",")
		u, err1 := strconv.ParseFloat(a, 64)
		v, err2 := strconv.ParseFloat(b, 64)
		if err1 != nil || err2 != nil {
			return fmt.Errorf("bad place %q: two numbers, as in 120,-300", pair)
		}
		places = append(places, [2]float64{u, v})
	}
	if command == "circle" {
		a, b, radius, miss, err := scan.Circle(places)
		if err != nil {
			return err
		}
		if view.Names[0] == "" {
			return errors.New("circle works in top, front, rear, left, or right")
		}
		// The view leaves the third axis open: it's given for 0.
		at := scan.Vec{}
		at[view.Names[0][0]-'x'], at[view.Names[1][0]-'x'] = a, b
		raw := pose.Raw(at)
		fmt.Printf("%s %.0f  %s %.0f  radius %.1f  mean miss %.1f   raw [%.1f, %.1f, %.1f]\n", view.Names[0], a, view.Names[1], b, radius, miss, raw[0], raw[1], raw[2])
		return nil
	}
	texture := setup.Texture
	if *shade || command == "pick" {
		texture = ""
	}
	mesh, err := scan.Open(setup.OBJ, texture, setup.Unit)
	if err != nil {
		return err
	}
	if command == "pick" {
		for _, place := range places {
			hit, err := mesh.Pick(pose, view, box, place[0], place[1])
			if err != nil {
				fmt.Printf("%v: %v\n", place, err)
				continue
			}
			note := ""
			if hit.Spread > 10 {
				note = fmt.Sprintf("  on an edge: depth differs by %.0f mm within 3 mm", hit.Spread)
			}
			fmt.Printf("x %5.0f  y %5.0f  z %5.0f   raw [%.1f, %.1f, %.1f]%s\n", hit.At[0], hit.At[1], hit.At[2], hit.Raw[0], hit.Raw[1], hit.Raw[2], note)
		}
		return nil
	}
	options := scan.Options{MM: *mm, Box: box, Shade: *shade, Grid: *grid}
	if *marks {
		options.Marks = map[string]scan.Vec{}
		for name, p := range setup.Points {
			options.Marks[name] = pose.Apply(p)
		}
	}
	picture, err := mesh.Draw(pose, view, options)
	if err != nil {
		return err
	}
	if *out == "" {
		*out = strings.ReplaceAll(*name, ",", "_")
	}
	// Always private: a picture of a scan is a copy of somebody else's work.
	path := filepath.Join("private/compare/scans", id, filepath.Base(*out)+".png")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	file, err := os.Create(path)
	if err != nil {
		return err
	}
	if err := errors.Join(png.Encode(file, picture), file.Close()); err != nil {
		return err
	}
	fmt.Println(path, picture.Rect.Dx(), "x", picture.Rect.Dy())
	return nil
}

func read(path string) (*scan.Setup, error) {
	file, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer file.Close()
	setup := &scan.Setup{}
	decoder := json.NewDecoder(file)
	decoder.DisallowUnknownFields()
	if err := decoder.Decode(setup); err != nil {
		return nil, fmt.Errorf("%s: %w", path, err)
	}
	if setup.Unit <= 0 {
		return nil, fmt.Errorf("%s: unit_mm is missing: 1000 for a scan in meters", path)
	}
	return setup, nil
}

func boxOf(text string) (scan.Box, error) {
	box := scan.Everything()
	if text == "" {
		return box, nil
	}
	parts := strings.Split(text, ",")
	if len(parts) != 3 {
		return box, errors.New("a box is x0:x1,y0:y1,z0:z1")
	}
	for k, part := range parts {
		low, high, _ := strings.Cut(part, ":")
		for side, word := range []string{low, high} {
			if word == "" {
				continue
			}
			v, err := strconv.ParseFloat(word, 64)
			if err != nil {
				return box, fmt.Errorf("bad number %q in the box", word)
			}
			box[k][side] = v
		}
	}
	return box, nil
}
