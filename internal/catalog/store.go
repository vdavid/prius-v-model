package catalog

import (
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strings"

	_ "modernc.org/sqlite"
)

const schema = `
create table meta(key text primary key, value text);
create table sections(id text primary key, name text not null);
create table figures(key text primary key, from_month text, to_month text, image_url text);
create table section_figures(section text, figure text, primary key(section, figure));
create table groups(code text primary key, name text not null);
create table section_groups(section text, grp text, primary key(section, grp));
create table callouts(figure text, code text, listed int, x real, y real, w real, h real);
create table lines(
  id integer primary key, grp text not null, number text not null, name text, from_month text, to_month text,
  ended int, has_note int, detail_read int not null default 0, notes text,
  model_period text, destination text, applies text, why text);
create table line_codes(line int, code text, meaning text);
create table figure_lines(figure text, line int, primary key(figure, line));
create table number_links(number text, other text, kind text, primary key(number, other, kind));
create table numbers(number text primary key, plain text not null, seen_as text not null, applies text);
create index numbers_plain on numbers(plain);
create table info(page text, row int, cells text);
create index lines_grp on lines(grp);
create index lines_number on lines(number);
create index callouts_code on callouts(code);
`

var infoPages = []string{"characteristics", "frames", "groups", "new-parts", "notes", "specs"}

// Importer walks one car's catalog.
type Importer struct {
	Fetch *Fetcher
	Car   string // the path of the car in the catalog, such as /vehicle/EU/225510
	Match Car
}

// Crawl fetches what the lists and drawings need. It's safe to stop and start again.
func (im *Importer) Crawl() error {
	index, err := im.Fetch.Get(im.Car)
	if err != nil {
		return err
	}
	sections, _, err := ParseIndex(index)
	if err != nil {
		return err
	}
	for _, page := range append([]string{""}, infoPages...) {
		if _, err := im.Fetch.Get(strings.TrimSuffix(im.Car+"/info/"+page, "/")); err != nil {
			return err
		}
	}
	figures, groups := []string{}, []string{}
	seen := map[string]bool{}
	for _, s := range sections {
		page, err := im.Fetch.Get(im.Car + "/s/" + s.ID)
		if err != nil {
			return err
		}
		figs, grps, err := ParseSection(page)
		if err != nil {
			return fmt.Errorf("section %s: %w", s.ID, err)
		}
		for _, f := range figs {
			if !seen["f"+f.Key] {
				seen["f"+f.Key] = true
				figures = append(figures, f.Key)
			}
		}
		for _, g := range grps {
			if !seen["g"+g.Code] {
				seen["g"+g.Code] = true
				groups = append(groups, g.Code)
			}
		}
	}
	covered := map[string]bool{}
	for _, key := range figures {
		page, err := im.Fetch.Get(im.Car + "/f/" + key)
		if err != nil {
			return err
		}
		lines, err := ParseLines(page, "", "")
		if err != nil {
			return fmt.Errorf("drawing %s: %w", key, err)
		}
		for _, l := range lines {
			covered[l.Group] = true
		}
	}
	// A group that's on no drawing has a page of its own.
	for _, g := range groups {
		if !covered[g] {
			if _, err := im.Fetch.Get(im.Car + "/g/" + g); err != nil {
				return err
			}
		}
	}
	return nil
}

// Details fetches the pages of lines that may be on the car, for the given sections (all of them when none is given).
// It takes each line with a note, and one line of every other number, for the numbers that it replaces.
func (im *Importer) Details(db *sql.DB, sections []string) (left int, err error) {
	query := `select distinct l.id from lines l join section_groups sg on sg.grp = l.grp
		where l.detail_read = 0 and l.applies <> 'no' and (l.has_note = 1 or (
			l.id = (select min(id) from lines where number = l.number and applies <> 'no')
			and not exists (select 1 from lines where number = l.number and detail_read = 1)))`
	var args []any
	if len(sections) > 0 {
		query += ` and sg.section in (?` + strings.Repeat(",?", len(sections)-1) + `)`
		for _, s := range sections {
			args = append(args, s)
		}
	}
	rows, err := db.Query(query+` order by l.has_note desc, l.id`, args...)
	if err != nil {
		return 0, err
	}
	defer rows.Close()
	var ids []int
	for rows.Next() {
		var id int
		if err := rows.Scan(&id); err != nil {
			return 0, err
		}
		ids = append(ids, id)
	}
	if err := rows.Err(); err != nil {
		return 0, err
	}
	for i, id := range ids {
		if _, err := im.Fetch.Get(fmt.Sprintf("/part/%d", id)); err != nil {
			return len(ids) - i, err
		}
	}
	return 0, nil
}

// Drawings fetches the exploded drawings of some sections, for this car's time, into a private folder. The pictures are
// Toyota's: look at them, and never commit or trace them.
func (im *Importer) Drawings(db *sql.DB, sections []string, dir string) error {
	first, last := im.Match.months()
	var urls []string
	for _, s := range sections {
		rows, err := db.Query(`select f.image_url from figures f join section_figures sf on sf.figure = f.key
			where sf.section = ? and (f.to_month = '' or f.to_month >= ?) and f.from_month <= ? order by f.key`, s, first, last)
		if err != nil {
			return err
		}
		for rows.Next() {
			var u string
			if err := rows.Scan(&u); err != nil {
				rows.Close()
				return err
			}
			urls = append(urls, u)
		}
		rows.Close()
		if err := rows.Err(); err != nil {
			return err
		}
	}
	for _, u := range urls {
		host, path, ok := cutHost(u)
		if !ok {
			return fmt.Errorf("a drawing without an address: %q", u)
		}
		// The pictures sit in a plain file store, which has no robots.txt.
		store := &Fetcher{Base: host, Dir: dir, Pause: im.Fetch.Pause, Budget: im.Fetch.Budget, Client: im.Fetch.Client, asked: true, last: im.Fetch.last}
		_, err := store.Get(path)
		im.Fetch.Budget, im.Fetch.last = store.Budget, store.last
		im.Fetch.Requests += store.Requests
		if err != nil {
			return err
		}
	}
	return nil
}

func cutHost(address string) (host, path string, ok bool) {
	u, err := url.Parse(address)
	if err != nil || u.Host == "" {
		return "", "", false
	}
	return u.Scheme + "://" + u.Host, u.EscapedPath(), true
}

// Build makes the database anew from the pages on disk. It never touches the network.
func (im *Importer) Build(path string) error {
	disk := &Fetcher{Base: im.Fetch.Base, Dir: im.Fetch.Dir, Budget: 0, Client: http.DefaultClient, asked: true}
	tmp := path + ".new"
	if err := os.Remove(tmp); err != nil && !errors.Is(err, os.ErrNotExist) {
		return err
	}
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	db, err := sql.Open("sqlite", tmp)
	if err != nil {
		return err
	}
	defer db.Close()
	if _, err := db.Exec(schema); err != nil {
		return err
	}
	tx, err := db.Begin()
	if err != nil {
		return err
	}
	defer tx.Rollback()
	var failed error
	put := func(query string, args ...any) {
		if failed == nil {
			_, failed = tx.Exec(query, args...)
		}
	}
	missing := 0
	get := func(p string) []byte {
		page, err := disk.Get(p)
		if err != nil {
			missing++
			return nil
		}
		return page
	}

	index := get(im.Car)
	if index == nil {
		return fmt.Errorf("nothing is imported yet: run `import` first")
	}
	sections, total, err := ParseIndex(index)
	if err != nil {
		return err
	}
	put(`insert into meta values('source', ?), ('lines_promised', ?), ('built', ?)`, im.Fetch.Base+im.Car, total, im.Match.Built)
	for _, name := range append([]string{""}, infoPages...) {
		page := get(strings.TrimSuffix(im.Car+"/info/"+name, "/"))
		if page == nil {
			continue
		}
		table, err := ParseTable(page)
		if err != nil {
			return err
		}
		if name == "" {
			name = "variants"
		}
		for i, row := range table {
			cells, _ := json.Marshal(row)
			put(`insert into info values(?, ?, ?)`, name, i, string(cells))
		}
	}
	addLines := func(lines []Line, figure string) {
		for _, l := range lines {
			if figure != "" {
				put(`insert or ignore into figure_lines values(?, ?)`, figure, l.ID)
			}
			var known int
			if failed == nil {
				failed = tx.QueryRow(`select count(*) from lines where id = ?`, l.ID).Scan(&known)
			}
			if failed != nil || known > 0 {
				continue
			}
			var d Detail
			read := disk.Cached(fmt.Sprintf("/part/%d", l.ID))
			if read {
				page := get(fmt.Sprintf("/part/%d", l.ID))
				if d, failed = ParseDetail(page); failed != nil {
					return
				}
			}
			answer, why := im.Match.Applies(l, read, d.Notes)
			put(`insert into lines values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)`, l.ID, l.Group, l.Number, l.Name, l.From, l.To,
				l.Ended, l.HasNote, read, strings.Join(d.Notes, "\n"),
				d.ModelPeriod, d.Destination, answer, why)
			link := func(number, other, kind string) {
				if number != other {
					put(`insert or ignore into number_links values(?, ?, ?)`, number, other, kind)
				}
			}
			from := l.Number
			for _, next := range d.ReplacedBy {
				link(from, next, "replaced_by")
				from = next
			}
			for _, old := range d.Replaces {
				link(old, l.Number, "replaced_by")
			}
			for _, pair := range d.Interchanges {
				link(pair[0], pair[1], "alternative")
			}
			for _, c := range l.Codes {
				put(`insert into line_codes values(?, ?, ?)`, l.ID, c.Code, c.Meaning)
			}
		}
	}
	doneFigures := map[string]bool{}
	var groups []Group
	for _, s := range sections {
		put(`insert into sections values(?, ?)`, s.ID, s.Name)
		page := get(im.Car + "/s/" + s.ID)
		if page == nil {
			continue
		}
		figs, grps, err := ParseSection(page)
		if err != nil {
			return fmt.Errorf("section %s: %w", s.ID, err)
		}
		for _, g := range grps {
			put(`insert or ignore into groups values(?, ?)`, g.Code, g.Name)
			put(`insert or ignore into section_groups values(?, ?)`, s.ID, g.Code)
			groups = append(groups, g)
		}
		for _, f := range figs {
			put(`insert or ignore into figures values(?, ?, ?, ?)`, f.Key, f.From, f.To, f.Image)
			put(`insert or ignore into section_figures values(?, ?)`, s.ID, f.Key)
			if doneFigures[f.Key] {
				continue
			}
			doneFigures[f.Key] = true
			page := get(im.Car + "/f/" + f.Key)
			if page == nil {
				continue
			}
			lines, err := ParseLines(page, "", "")
			if err != nil {
				return fmt.Errorf("drawing %s: %w", f.Key, err)
			}
			addLines(lines, f.Key)
			callouts, err := ParseCallouts(page)
			if err != nil {
				return err
			}
			for _, c := range callouts {
				put(`insert into callouts values(?,?,?,?,?,?,?)`, f.Key, c.Code, c.Listed, c.X, c.Y, c.W, c.H)
			}
		}
	}
	for _, g := range groups {
		if p := im.Car + "/g/" + g.Code; disk.Cached(p) {
			lines, err := ParseLines(get(p), g.Code, g.Name)
			if err != nil {
				return fmt.Errorf("group %s: %w", g.Code, err)
			}
			addLines(lines, "")
		}
	}
	put(`insert into meta values('pages_missing', ?)`, missing)
	// Every number once, with the best answer of its lines. The standard fasteners on the drawings have no line, and a
	// drawing may be of another year, so whether they apply stays unknown.
	put(`insert into numbers select number, replace(number, '-', ''), 'line',
		case when sum(applies = 'yes') > 0 then 'yes' when sum(applies = 'unknown') > 0 then 'unknown' else 'no' end
		from lines group by number`)
	put(`insert or ignore into numbers select substr(code, 1, 5) || '-' || substr(code, 6, 5) || case when length(code) > 10 then '-' || substr(code, 11) else '' end, code, 'drawing', 'unknown'
		from callouts where listed = 0 and length(code) in (10, 12) group by code`)
	put(`insert or ignore into numbers select n, replace(n, '-', ''), 'link', null from
		(select number n from number_links union select other from number_links)`)
	if failed != nil {
		return failed
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	if err := db.Close(); err != nil {
		return err
	}
	return os.Rename(tmp, path)
}
