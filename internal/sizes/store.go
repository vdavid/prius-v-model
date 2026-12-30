package sizes

import (
	"database/sql"
	"math"
	"os"
	"path/filepath"
	"slices"
	"sort"
	"strconv"
	"strings"

	_ "modernc.org/sqlite" // the database driver
)

const schema = `
create table if not exists items(url text primary key, source text, maker text, number text, title text, date text);
create table if not exists refs(url text, maker text, number text, plain text, primary key(url, maker, plain));
create index if not exists refs_plain on refs(plain);
create table if not exists props(url text, pos int, name text, raw text, value text, unit text, primary key(url, pos));
create table if not exists shop(url text primary key, last text);
create index if not exists shop_last on shop(last);`

// Store is our own database of what was published. It never touches the catalog's.
type Store struct{ db *sql.DB }

// Open opens it, and makes it when it isn't there.
func Open(path string) (*Store, error) {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return nil, err
	}
	db, err := sql.Open("sqlite", "file:"+path+"?_pragma=busy_timeout(10000)")
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(1)
	if _, err := db.Exec(schema); err != nil {
		return nil, err
	}
	return &Store{db}, nil
}

// Close closes it.
func (s *Store) Close() error { return s.db.Close() }

// Save writes an item, in place of what the same page said before.
func (s *Store) Save(it Item) error {
	tx, err := s.db.Begin()
	if err != nil {
		return err
	}
	defer tx.Rollback()
	for _, table := range []string{"items", "refs", "props"} {
		if _, err := tx.Exec(`delete from `+table+` where url = ?`, it.URL); err != nil {
			return err
		}
	}
	if _, err := tx.Exec(`insert into items values(?,?,?,?,?,?)`, it.URL, it.Source, it.Maker, it.Number, it.Title, it.Date); err != nil {
		return err
	}
	for _, r := range append([]Ref{{it.Maker, it.Number}}, it.Refs...) {
		if _, err := tx.Exec(`insert or ignore into refs values(?,?,?,?)`, it.URL, r.Maker, r.Number, Plain(r.Number)); err != nil {
			return err
		}
	}
	for i, p := range it.Props {
		if _, err := tx.Exec(`insert into props values(?,?,?,?,?,?)`, it.URL, i, p.Name, p.Raw, p.Value, p.Unit); err != nil {
			return err
		}
	}
	return tx.Commit()
}

// Items returns what's known about a Toyota part number: every page that names it as Toyota's.
func (s *Store) Items(oe string) ([]Item, error) {
	rows, err := s.db.Query(`select distinct i.url, i.source, i.maker, i.number, i.title, i.date from items i join refs r on r.url = i.url
		where r.plain = ? and r.maker like 'TOYOTA%' order by i.maker, i.number, i.source`, Plain(oe))
	if err != nil {
		return nil, err
	}
	var out []Item
	for rows.Next() {
		var it Item
		if err := rows.Scan(&it.URL, &it.Source, &it.Maker, &it.Number, &it.Title, &it.Date); err != nil {
			rows.Close()
			return nil, err
		}
		out = append(out, it)
	}
	rows.Close()
	if err := rows.Err(); err != nil {
		return nil, err
	}
	for i := range out {
		if err := s.fill(&out[i]); err != nil {
			return nil, err
		}
	}
	return out, nil
}

func (s *Store) fill(it *Item) error {
	rows, err := s.db.Query(`select raw, value from props where url = ? order by pos`, it.URL)
	if err != nil {
		return err
	}
	for rows.Next() {
		var raw, value string
		if err := rows.Scan(&raw, &value); err != nil {
			rows.Close()
			return err
		}
		it.Props = append(it.Props, Normalize(raw, value))
	}
	rows.Close()
	it.settle() // named again on the way out, so a better rule helps what's already stored
	refs, err := s.db.Query(`select maker, number from refs where url = ?`, it.URL)
	if err != nil {
		return err
	}
	defer refs.Close()
	for refs.Next() {
		var r Ref
		if err := refs.Scan(&r.Maker, &r.Number); err != nil {
			return err
		}
		it.Refs = append(it.Refs, r)
	}
	return refs.Err()
}

// Said is one value and everyone who published it.
type Said struct {
	Value string   `json:"value"`
	By    []string `json:"by"`
	URLs  []string `json:"urls"`
	Dates []string `json:"dates"`
	nums  []float64
	maker []string
}

// Size is one size of a part, with every value that was published for it.
type Size struct {
	Name    string `json:"name"`
	Unit    string `json:"unit,omitempty"`
	Verdict string `json:"verdict"` // agree, rounding, disagree, one source, or box
	Said    []Said `json:"said"`
}

// Compare puts the sources side by side. It never picks or averages: that's for whoever uses the size.
func Compare(items []Item) []Size {
	byName := map[string]*Size{}
	var order []string
	for _, it := range items {
		for _, p := range it.Props {
			if len(p.Nums) == 0 || skip(p.Name) {
				continue
			}
			key := p.Name + "|" + p.Unit
			sz := byName[key]
			if sz == nil {
				sz = &Size{Name: p.Name, Unit: p.Unit}
				byName[key] = sz
				order = append(order, key)
			}
			var parts []string
			for _, n := range p.Nums {
				parts = append(parts, strconv.FormatFloat(math.Round(n*1e4)/1e4, 'f', -1, 64))
			}
			value, by := strings.Join(parts, " / "), it.Maker+" "+it.Number
			i := slices.IndexFunc(sz.Said, func(s Said) bool { return s.Value == value })
			if i < 0 {
				sz.Said = append(sz.Said, Said{Value: value, nums: p.Nums})
				i = len(sz.Said) - 1
			}
			if !slices.Contains(sz.Said[i].By, by) {
				sz.Said[i].By = append(sz.Said[i].By, by)
				sz.Said[i].maker = append(sz.Said[i].maker, it.Maker)
				sz.Said[i].URLs = append(sz.Said[i].URLs, it.URL)
				sz.Said[i].Dates = append(sz.Said[i].Dates, it.Date)
			}
		}
	}
	sort.Strings(order)
	var out []Size
	for _, key := range order {
		sz := byName[key]
		sort.SliceStable(sz.Said, func(a, b int) bool { return len(sz.Said[a].By) > len(sz.Said[b].By) })
		sz.Verdict = verdict(sz.Said)
		if strings.HasPrefix(sz.Name, "box_") {
			sz.Verdict = "box" // of the part or of its packaging, and we can't tell which
		}
		out = append(out, *sz)
	}
	return out
}

func verdict(said []Said) string {
	makers := map[string]bool{}
	for _, s := range said {
		for _, m := range s.maker {
			makers[m] = true
		}
	}
	if len(said) == 1 {
		if len(makers) > 1 {
			return "agree"
		}
		return "one source"
	}
	for _, a := range said {
		for _, b := range said {
			if !rounded(a.nums, b.nums) {
				return "disagree"
			}
		}
	}
	return "rounding"
}

// rounded says if two values can be one size, written with more or fewer digits: 114 and 114.3, but not 53.3 and 54.
func rounded(a, b []float64) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		step := math.Pow(10, -float64(min(decimals(a[i]), decimals(b[i]))))
		if math.Abs(a[i]-b[i]) > step/2+1e-9 {
			return false
		}
	}
	return true
}

func decimals(f float64) int {
	_, after, _ := strings.Cut(strconv.FormatFloat(math.Round(f*1e4)/1e4, 'f', -1, 64), ".")
	return len(after)
}

func skip(name string) bool {
	return strings.HasPrefix(name, "packag") || strings.HasPrefix(name, "ean") || name == "gross_weight" || name == "required_quantity" ||
		strings.Contains(name, "article_number") || name == "for_oe_number" || strings.Contains(name, "wva")
}
