package sizes

import (
	"database/sql"
	_ "embed"
	"errors"
	"fmt"
	"maps"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
)

//go:embed seeds.txt
var seedText string

// Seeds reads the list of starting points: Toyota's number to addresses and other makers' numbers.
func Seeds(text string) map[string][]string {
	out := map[string][]string{}
	for line := range strings.Lines(text) {
		line, _, _ = strings.Cut(line, "#")
		if words := strings.Fields(line); len(words) > 1 {
			out[Plain(words[0])] = append(out[Plain(words[0])], words[1:]...)
		}
	}
	return out
}

// Collector asks the sources and fills the store.
type Collector struct {
	Web   *Web
	Store *Store
	Seeds map[string][]string
	// Direct asks only the sources that know Toyota's numbers, and doesn't follow other makers' numbers.
	Direct bool
	// OnlyNew makes Model leave out the parts that are stored already.
	OnlyNew bool
	// Skipped holds the sites that refused us in this run, and why.
	Skipped map[string]error
	// Trouble holds the pages that failed.
	Trouble []error

	car map[string]string // Brembo's parts for this car
}

// NewCollector makes one with the repo's own seeds.
func NewCollector(w *Web, s *Store) *Collector {
	return &Collector{Web: w, Store: s, Seeds: Seeds(seedText), Skipped: map[string]error{}}
}

// skip remembers a site that refuses us. Any other trouble goes on up.
func (c *Collector) skip(source string, err error) error {
	if errors.Is(err, ErrRefused) {
		c.Skipped[source] = err
		return nil
	}
	if errors.Is(err, ErrTrouble) {
		c.Trouble = append(c.Trouble, err)
		return nil
	}
	return err
}

// Lookup asks every source about a Toyota part number, given with its older and newer ones.
func (c *Collector) Lookup(numbers ...string) error {
	for _, oe := range numbers {
		if err := c.febest(oe); err != nil {
			return err
		}
		if err := c.carparts(oe); err != nil {
			return err
		}
		for _, seed := range c.Seeds[Plain(oe)] {
			if !strings.HasPrefix(seed, "https://") {
				if err := c.shopNumber(seed, ""); err != nil {
					return err
				}
				continue
			}
			if err := c.page(seed); err != nil {
				return err
			}
		}
	}
	if c.Direct {
		return nil
	}
	return c.follow(numbers)
}

func (c *Collector) febest(oe string) error {
	if c.Skipped["febest"] != nil {
		return nil
	}
	page, err := c.Web.Get(febestAPI + url.QueryEscape(oe))
	if errors.Is(err, ErrMissing) {
		return nil
	}
	if err != nil {
		return c.skip("febest", err)
	}
	items, err := parseFebest(page.Body, page.Date)
	if err != nil {
		return err
	}
	for _, it := range items {
		// The number may match in part only. What we keep has to name it as Toyota's.
		for _, r := range it.Refs {
			if Plain(r.Number) == Plain(oe) {
				if err := c.Store.Save(it); err != nil {
					return err
				}
				break
			}
		}
	}
	return nil
}

// carpartsMost is how many makers' pages we read for one number there. Beyond that they repeat each other.
const carpartsMost = 8

// carparts asks carparts247.co.uk by Toyota's number. Its llms.txt says how, and that crawlers like us are welcome.
func (c *Collector) carparts(oe string) error {
	if c.Skipped["carparts247"] != nil {
		return nil
	}
	page, err := c.Web.Get(carparts + "/oe-part-number/" + strings.ToLower(Plain(oe)) + ".html")
	if errors.Is(err, ErrMissing) {
		return nil
	}
	if err != nil {
		return c.skip("carparts247", err)
	}
	urls, err := parseCarpartsList(page.Body)
	if err != nil {
		return err
	}
	if len(urls) > carpartsMost {
		if c.Web.Log != nil {
			c.Web.Log(fmt.Sprintf("%s: reading %d of %d makers' pages", oe, carpartsMost, len(urls)))
		}
		urls = urls[:carpartsMost]
	}
	for _, u := range urls {
		if err := c.page(u); err != nil {
			return err
		}
	}
	return nil
}

// Model reads the shop's parts of one kind for the Prius Plus, whatever Toyota number they name. A maker may list a part
// for the car under an older number than our catalog has, or under none.
func (c *Collector) Model(kind string) ([]Item, error) {
	urls, err := c.ModelList(kind)
	if err != nil {
		return nil, err
	}
	var out []Item
	for _, u := range urls {
		if c.OnlyNew {
			known, err := c.Store.strings(`select url from items where url = ?`, u)
			if err != nil {
				return out, err
			}
			if len(known) > 0 {
				continue
			}
		}
		page, err := c.Web.Get(u)
		if errors.Is(err, ErrMissing) {
			continue
		}
		if err != nil {
			return out, err
		}
		it, err := parseCarparts(page.Body, u, page.Date)
		if err != nil {
			return out, err
		}
		if err := c.Store.Save(it); err != nil {
			return out, err
		}
		out = append(out, it)
	}
	return out, nil
}

// ModelList returns the addresses of all parts of one kind that the shop has for the Prius Plus. It shows 24 at a time.
func (c *Collector) ModelList(kind string) ([]string, error) {
	address := carparts + "/spare-parts/toyota/" + url.PathEscape(kind) + "/prius-plus-w4.html"
	var out []string
	for n, next := 1, address; ; n++ {
		page, err := c.Web.Get(next)
		if n > 1 && errors.Is(err, ErrMissing) {
			return out, nil
		}
		if err != nil {
			return nil, err
		}
		urls, err := parseCarpartsKind(page.Body)
		if err != nil {
			return nil, err
		}
		for _, u := range urls {
			if !slices.Contains(out, u) {
				out = append(out, u)
			}
		}
		if len(urls) == 0 || !strings.Contains(string(page.Body), fmt.Sprintf("data-s3-page=\"%d\"", n+1)) {
			return out, nil
		}
		next = fmt.Sprintf("%s?page=%d", address, n+1)
	}
}

var carpartsKind = regexp.MustCompile(`/prius-plus-w4/10538/([a-z0-9-]+)\.html`)

// Kinds returns the shop's names for the kinds of parts that it has for the Prius Plus.
func (c *Collector) Kinds() ([]string, error) {
	page, err := c.Web.Get(carparts + "/car-brands/spare-parts-toyota/prius-plus-w4/10538.html")
	if err != nil {
		return nil, err
	}
	kinds := map[string]bool{}
	for _, m := range carpartsKind.FindAllStringSubmatch(string(page.Body), -1) {
		kinds[m[1]] = true
	}
	if len(kinds) == 0 {
		return nil, errors.New("carparts247: no kinds of parts on the car's page, so its layout changed")
	}
	return slices.Sorted(maps.Keys(kinds)), nil
}

// brembo reads Brembo's page for one of its numbers, when Brembo lists it for this car. Its pages don't name Toyota's
// numbers, so the part goes under the ones that led here.
func (c *Collector) brembo(number string, oe []string) error {
	if c.Skipped["brembo"] != nil {
		return nil
	}
	if err := c.bremboParts(); err != nil {
		return c.skip("brembo", err)
	}
	address := c.car[Plain(number)]
	if address == "" {
		return nil
	}
	page, err := c.Web.Get(address)
	if errors.Is(err, ErrMissing) {
		return nil
	}
	if err != nil {
		return c.skip("brembo", err)
	}
	it, err := parseBrembo(page.Body, address, page.Date)
	if err != nil {
		return err
	}
	known, err := c.Store.strings(`select number from refs where url = ? and maker = 'TOYOTA'`, it.URL)
	if err != nil {
		return err
	}
	for _, n := range append(known, oe...) {
		it.Refs = append(it.Refs, Ref{"TOYOTA", n})
	}
	return c.Store.Save(it)
}

// bremboParts reads the list of Brembo's parts for this car, once a run.
func (c *Collector) bremboParts() error {
	if c.car != nil {
		return nil
	}
	page, err := c.Web.Get(bremboCar)
	if err != nil {
		return err
	}
	if c.car = parseBremboCar(page.Body); len(c.car) == 0 {
		return errors.New("brembo: no parts on the car's page, so its layout changed")
	}
	return nil
}

var bremboDrawing = regexp.MustCompile(`\[Drawing_\d+\]\((https://www\.bremboparts\.com/[^)]+)\)`)

// Drawings saves Brembo's dimensioned drawings of its parts for this car, and returns what it has of each part.
func (c *Collector) Drawings(dir string) ([]string, error) {
	if err := c.bremboParts(); err != nil {
		return nil, err
	}
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return nil, err
	}
	var out []string
	for _, code := range slices.Sorted(maps.Keys(c.car)) {
		page, err := c.Web.Get(c.car[code])
		if errors.Is(err, ErrMissing) {
			continue
		}
		if err != nil {
			return out, err
		}
		it, err := parseBrembo(page.Body, c.car[code], page.Date)
		if err != nil {
			return out, err
		}
		line := it.Title
		for _, p := range it.Props {
			if len(p.Nums) > 0 && p.Unit == "mm" || p.Name == "axle" || p.Name == "assembly_side" {
				line += "; " + p.Name + " " + p.Value
			}
		}
		for i, m := range bremboDrawing.FindAllStringSubmatch(string(page.Body), -1) {
			picture, err := c.Web.Get(m[1])
			if err != nil {
				return out, err
			}
			name := filepath.Join(dir, fmt.Sprintf("brembo-%s-%d.webp", code, i+1))
			if err := os.WriteFile(name, picture.Body, 0o644); err != nil {
				return out, err
			}
			line += " | " + name
		}
		out = append(out, line)
	}
	return out, nil
}

// follow reads the shop's pages for every other number that a known page gives, until nothing new turns up.
func (c *Collector) follow(numbers []string) error {
	asked := map[Ref]bool{}
	for {
		var next []Ref
		for _, oe := range numbers {
			items, err := c.Store.Items(oe)
			if err != nil {
				return err
			}
			for _, it := range items {
				for _, r := range it.Refs {
					if n := (Ref{r.Maker, Plain(r.Number)}); !asked[n] && !strings.HasPrefix(r.Maker, "TOYOTA") {
						asked[n] = true
						next = append(next, n)
					}
				}
			}
		}
		if len(next) == 0 {
			return nil
		}
		for _, n := range next {
			if n.Maker == "BREMBO" {
				if err := c.brembo(n.Number, numbers); err != nil {
					return err
				}
			}
			if err := c.shopNumber(n.Number, n.Maker); err != nil {
				return err
			}
		}
	}
}

// shopNumber reads the shop's pages for a number. With a maker, only that maker's: short numbers mean many parts.
func (c *Collector) shopNumber(number, maker string) error {
	urls, err := c.Store.shopURLs(number)
	if err != nil {
		return err
	}
	for _, u := range urls {
		if name := u[strings.LastIndex(u, "/")+1:]; !strings.HasPrefix(name, slug(maker)) || bundle.MatchString(name) {
			continue
		}
		if err := c.page(u); err != nil {
			return err
		}
	}
	return nil
}

// bundle matches the shop's own packages, such as a filter with five liters of oil. Their sizes are of anything in them.
var bundle = regexp.MustCompile(`-(pkt\d+w\d+|a\d+w\d+)$|inspektionspakete|oelwechsel-sets`)

// slug is how the shop writes a maker's name in an address.
func slug(maker string) string {
	name := strings.NewReplacer("ä", "ae", "ö", "oe", "ü", "ue").Replace(strings.ToLower(maker))
	return strings.Trim(notWord.ReplaceAllString(name, "-"), "-")
}

// page reads one page of a site that we know how to read.
func (c *Collector) page(address string) error {
	source, parse := "ws-autoteile", parseShop
	switch {
	case strings.HasPrefix(address, quaro+"/"):
		source, parse = "quaro", parseQuaro
	case strings.HasPrefix(address, carparts+"/"):
		source, parse = "carparts247", parseCarparts
	case !strings.HasPrefix(address, shop+"/"):
		return fmt.Errorf("no way to read %s: sources.go knows febest, quaro.eu, carparts247.co.uk, and ws-autoteile.com", address)
	}
	if c.Skipped[source] != nil {
		return nil
	}
	page, err := c.Web.Get(address)
	if errors.Is(err, ErrMissing) {
		return nil
	}
	if err != nil {
		return c.skip(source, err)
	}
	it, err := parse(page.Body, address, page.Date)
	if err != nil {
		return err
	}
	return c.Store.Save(it)
}

// Index reads the shop's list of addresses, which is how we find a page there without its search.
func (c *Collector) Index() (int, error) {
	list, err := c.Web.Fresh(shop + "/feeds/sitemap-index.xml")
	if err != nil {
		return 0, err
	}
	total := 0
	for _, u := range regexp.MustCompile(`https://www\.ws-autoteile\.com/feeds/sitemap-products-\d+\.xml`).FindAllString(string(list), -1) {
		data, err := c.Web.Fresh(u)
		if err != nil {
			return total, err
		}
		n, err := c.Store.addShop(shopItem.FindAllString(string(data), -1))
		total += n
		if err != nil {
			return total, err
		}
	}
	return total, nil
}

// Harvest reads the shop's pages whose address matches, to find Toyota numbers that nothing else leads to.
func (c *Collector) Harvest(pattern string) (int, error) {
	re, err := regexp.Compile(pattern)
	if err != nil {
		return 0, err
	}
	urls, err := c.Store.shopAll()
	if err != nil {
		return 0, err
	}
	n := 0
	for _, u := range urls {
		if !re.MatchString(u) {
			continue
		}
		if err := c.page(u); err != nil {
			return n, err
		}
		if why := c.Skipped["ws-autoteile"]; why != nil {
			return n, why
		}
		n++
	}
	return n, nil
}

func (s *Store) addShop(urls []string) (int, error) {
	tx, err := s.db.Begin()
	if err != nil {
		return 0, err
	}
	defer tx.Rollback()
	n := 0
	for _, u := range urls {
		res, err := tx.Exec(`insert or ignore into shop values(?,?)`, u, u[strings.LastIndex(u, "-")+1:])
		if err != nil {
			return 0, err
		}
		added, _ := res.RowsAffected()
		n += int(added)
	}
	return n, tx.Commit()
}

func (s *Store) shopURLs(number string) ([]string, error) {
	key := strings.ToLower(Plain(number))
	if len(key) < 4 {
		return nil, nil // too short to mean one part
	}
	return s.strings(`select url from shop where last = ? order by url`, key)
}

func (s *Store) shopAll() ([]string, error) { return s.strings(`select url from shop order by url`) }

func (s *Store) strings(query string, args ...any) ([]string, error) {
	rows, err := s.db.Query(query, args...)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	var out []string
	for rows.Next() {
		var v string
		if err := rows.Scan(&v); err != nil {
			return nil, err
		}
		out = append(out, v)
	}
	return out, rows.Err()
}

// Wanted is a part number from the catalog, with the older, newer, and alternative ones that mean the same part.
type Wanted struct {
	Number  string   `json:"number"`
	Name    string   `json:"name"`
	Applies string   `json:"applies"`
	Others  []string `json:"other_numbers,omitempty"`
}

// All returns the number with its others.
func (w Wanted) All() []string { return append([]string{w.Number}, w.Others...) }

// FromCatalog reads part numbers from the catalog's database: by section, by number, or by words in the name.
func FromCatalog(path, sections, number, words string) ([]Wanted, error) {
	if _, err := os.Stat(path); err != nil {
		return nil, fmt.Errorf("no catalog at %s: run `import` first", path)
	}
	db, err := sql.Open("sqlite", "file:"+path+"?mode=ro&_pragma=busy_timeout(10000)")
	if err != nil {
		return nil, err
	}
	defer db.Close()
	db.SetMaxOpenConns(1)
	where, args := []string{"1"}, []any{}
	if sections != "" {
		var in []string
		for _, s := range strings.Split(sections, ",") {
			in, args = append(in, "?"), append(args, s)
		}
		where = append(where, `grp in (select grp from section_groups where section in (`+strings.Join(in, ",")+`))`)
	}
	if number != "" {
		where, args = append(where, `replace(number, '-', '') = ?`), append(args, Plain(number))
	} else {
		where = append(where, `applies <> 'no'`)
	}
	for _, w := range strings.Fields(words) {
		where, args = append(where, `name like '%' || ? || '%'`), append(args, w)
	}
	rows, err := db.Query(`select number, min(name), max(applies) from lines where `+strings.Join(where, " and ")+` group by number order by min(grp), number`, args...)
	if err != nil {
		return nil, err
	}
	var out []Wanted
	for rows.Next() {
		var w Wanted
		if err := rows.Scan(&w.Number, &w.Name, &w.Applies); err != nil {
			rows.Close()
			return nil, err
		}
		out = append(out, w)
	}
	rows.Close()
	if err := rows.Err(); err != nil {
		return nil, err
	}
	for i := range out {
		if err := others(db, &out[i]); err != nil {
			return nil, err
		}
	}
	return out, nil
}

// others takes one step along the catalog's links. Further ones can lead to a part that no longer fits.
func others(db *sql.DB, w *Wanted) error {
	rows, err := db.Query(`select other from number_links where number = ?1 and other <> ?1 union select number from number_links where other = ?1 and number <> ?1`, w.Number)
	if err != nil {
		return err
	}
	defer rows.Close()
	for rows.Next() {
		var o string
		if err := rows.Scan(&o); err != nil {
			return err
		}
		w.Others = append(w.Others, o)
	}
	return rows.Err()
}
