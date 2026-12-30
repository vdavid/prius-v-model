package main

import (
	"bytes"
	"compress/gzip"
	"database/sql"
	"encoding/csv"
	"errors"
	"flag"
	"fmt"
	"io"
	"maps"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"time"

	_ "modernc.org/sqlite"
)

// An American dealer whose page for a number says what the part weighs, for more than half of them. Its public list of addresses has every number.
const (
	dealer     = "https://www.toyotapartsdeal.com"
	weightsDir = "private/sizes/weights/numbers"
	refusal    = "private/sizes/weights/refused"
)

var (
	pageNumber = regexp.MustCompile(`([0-9a-z]{5}-[0-9a-z]{5}(?:-[0-9a-z]{2})?)\.html$`)
	location   = regexp.MustCompile(`https?://[^<\s]+`)
	itemWeight = regexp.MustCompile(`<td>Item Weight</td><td>([\d.,]+) (Pounds?|Ounces?)</td>`)
	itemSize   = regexp.MustCompile(`<td>Item Dimensions</td><td>([\d.]+) x ([\d.]+) x ([\d.]+) inches</td>`)
)

// weights asks the dealer for the weight of each number of this car, our own parts' first, and writes private/sizes/weights/found.tsv.
func weights(args []string) error {
	fs := flag.NewFlagSet("weights", flag.ExitOnError)
	most := fs.Duration("for", 9*time.Minute, "how long to go on. Run it again for the rest")
	offline := fs.Bool("offline", false, "only read again what's here")
	if err := fs.Parse(args); err != nil {
		return err
	}
	end := time.Now().Add(*most)
	if !*offline {
		if text, err := os.ReadFile(refusal); err == nil {
			return fmt.Errorf("the site said no before, so leave it: %s", text)
		}
		pages, err := dealerPages()
		if err != nil {
			return err
		}
		wanted, err := wantedNumbers(fs.Args())
		if err != nil {
			return err
		}
		// Another color of the same part weighs the same.
		for _, number := range slices.Sorted(maps.Keys(pages)) {
			if short := number[:11]; pages[short] == "" {
				pages[short] = pages[number]
			}
		}
		left := 0
		for _, number := range wanted {
			address, ok := pages[number]
			if !ok {
				address, ok = pages[number[:min(11, len(number))]]
			}
			file := filepath.Join(weightsDir, number+".html")
			if !ok {
				continue
			}
			if _, err := os.Stat(file); err == nil {
				continue
			}
			if time.Now().After(end) {
				left++
				continue
			}
			time.Sleep(2 * time.Second)
			data, status, err := get(address)
			if err != nil {
				return err
			}
			switch status {
			case http.StatusOK:
			case http.StatusNotFound, http.StatusGone:
				data = nil // so that nobody asks again
			default:
				return errors.Join(fmt.Errorf("the site answered %d, so stop here", status), os.WriteFile(refusal, fmt.Appendf(nil, "%d on %s", status, time.Now().Format(time.DateOnly)), 0o644))
			}
			if err := os.WriteFile(file, data, 0o644); err != nil {
				return err
			}
		}
		fmt.Printf("%d pages to go\n", left)
	}
	return writeWeights()
}

// weightOf reads a dealer's page: kilograms, and the sides of its box in mm, longest first. 0 when it doesn't say.
func weightOf(page []byte) (kg float64, sides []float64) {
	if m := itemWeight.FindSubmatch(page); m != nil {
		kg, _ = strconv.ParseFloat(strings.ReplaceAll(string(m[1]), ",", ""), 64)
		kg *= 0.45359237
		if m[2][0] == 'O' {
			kg /= 16
		}
	}
	if m := itemSize.FindSubmatch(page); m != nil {
		for _, one := range m[1:] {
			v, _ := strconv.ParseFloat(string(one), 64)
			sides = append(sides, v*25.4)
		}
		slices.Sort(sides)
		slices.Reverse(sides)
	}
	return kg, sides
}

func writeWeights() error {
	files, err := filepath.Glob(filepath.Join(weightsDir, "*.html"))
	if err != nil {
		return err
	}
	ids, err := numbersOf("parts")
	if err != nil {
		return err
	}
	ours := map[string]bool{}
	for _, n := range ids {
		ours[n] = true
	}
	// Only our own parts' go into the repo.
	public := []string{}
	var out bytes.Buffer
	found := 0
	for _, file := range files {
		data, err := os.ReadFile(file)
		if err != nil {
			return err
		}
		kg, sides := weightOf(data)
		if kg == 0 {
			continue
		}
		found++
		if number := strings.TrimSuffix(filepath.Base(file), ".html"); ours[number] {
			public = append(public, fmt.Sprintf("\t\t%q: %.2f", number, kg))
		}
		text := make([]string, len(sides))
		for i, v := range sides {
			text[i] = strconv.Itoa(int(v + 0.5))
		}
		fmt.Fprintf(&out, "%s\t%.3f\t%s\n", strings.TrimSuffix(filepath.Base(file), ".html"), kg, strings.Join(text, "x"))
	}
	fmt.Printf("%d of %d pages say a weight: private/sizes/weights/found.tsv. %d are our parts': blender/dealer.json\n", found, len(files), len(public))
	text := fmt.Sprintf("{\n\t\"about\": \"What toyotapartsdeal.com says that our parts weigh, in kg, by number. Written by `go run ./cmd/source weights`, never by hand.\",\n\t\"kg\": {\n%s\n\t}\n}\n", strings.Join(public, ",\n"))
	if err := os.WriteFile("blender/dealer.json", []byte(text), 0o644); err != nil {
		return err
	}
	return os.WriteFile("private/sizes/weights/found.tsv", out.Bytes(), 0o644)
}

// dealerPages is the address for each number, read once from the site's own list of all its pages.
func dealerPages() (map[string]string, error) {
	if err := os.MkdirAll(weightsDir, 0o755); err != nil {
		return nil, err
	}
	index := filepath.Join(filepath.Dir(weightsDir), "index.tsv")
	if data, err := os.ReadFile(index); err == nil {
		r := csv.NewReader(bytes.NewReader(data))
		r.Comma = '\t'
		rows, err := r.ReadAll()
		out := map[string]string{}
		for _, row := range rows {
			out[row[0]] = row[1]
		}
		return out, err
	}
	u, err := url.Parse(dealer + "/sitemap.xml")
	if err != nil {
		return nil, err
	}
	// It also reads robots.txt, which leaves /oem/ open.
	list, err := permitted(u)
	if err != nil {
		return nil, err
	}
	out := map[string]string{}
	for _, one := range location.FindAllString(string(list), -1) {
		if !strings.Contains(one, "partsinfo") {
			continue
		}
		time.Sleep(2 * time.Second)
		packed, status, err := get(one)
		if err != nil || status != http.StatusOK {
			return nil, errors.Join(err, fmt.Errorf("%s answered %d", one, status))
		}
		if r, err := gzip.NewReader(bytes.NewReader(packed)); err == nil {
			if packed, err = io.ReadAll(r); err != nil {
				return nil, err
			}
		}
		for _, address := range location.FindAllString(string(packed), -1) {
			if m := pageNumber.FindStringSubmatch(address); m != nil {
				out[strings.ToUpper(m[1])] = address
			}
		}
	}
	var text strings.Builder
	for _, number := range slices.Sorted(maps.Keys(out)) {
		fmt.Fprintf(&text, "%s\t%s\n", number, out[number])
	}
	return out, os.WriteFile(index, []byte(text.String()), 0o644)
}

// wantedNumbers are the ones given, or else our parts' and then all others that the catalog has for this car.
func wantedNumbers(given []string) ([]string, error) {
	ids, err := numbersOf("parts")
	if err != nil {
		return nil, err
	}
	if len(given) > 0 {
		for i, one := range given {
			if n, ok := ids[one]; ok {
				given[i] = n
			}
		}
		return given, nil
	}
	out := slices.Sorted(maps.Values(ids))
	db, err := sql.Open("sqlite", "file:private/catalog.sqlite?mode=ro")
	if err != nil {
		return nil, err
	}
	defer db.Close()
	rows, err := db.Query("select number from numbers where applies = 'yes' order by number")
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	for rows.Next() {
		var n string
		if err := rows.Scan(&n); err != nil {
			return nil, err
		}
		out = append(out, n)
	}
	seen := map[string]bool{}
	return slices.DeleteFunc(out, func(n string) bool { was := seen[n]; seen[n] = true; return was }), rows.Err()
}
