package catalog

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"strings"
)

// Query searches the catalog. Every field that's set has to match.
type Query struct {
	Section, Group, Number, Name, Figure string
	Applies                              []string
	Limit                                int
	JSON                                 bool
}

func open(path string) (*sql.DB, error) {
	if _, err := os.Stat(path); err != nil {
		return nil, fmt.Errorf("no database at %s: run `import` first", path)
	}
	return sql.Open("sqlite", "file:"+path+"?mode=ro")
}

// Found is one line of an answer.
type Found struct {
	Sections string `json:"sections"`
	Figures  string `json:"figures"`
	Group    string `json:"group"`
	Number   string `json:"number"`
	Name     string `json:"name"`
	From     string `json:"from,omitempty"`
	To       string `json:"to,omitempty"`
	Codes    string `json:"codes,omitempty"`
	Notes    string `json:"notes,omitempty"`
	Applies  string `json:"applies"`
	Why      string `json:"why"`
}

// Find returns the matching lines and how many there are beyond the limit.
func (q Query) Find(db *sql.DB) ([]Found, int, error) {
	var where []string
	var args []any
	add := func(clause string, values ...any) {
		where = append(where, clause)
		args = append(args, values...)
	}
	if q.Section != "" {
		add(`l.grp in (select grp from section_groups where section = ?)`, q.Section)
	}
	if q.Group != "" {
		add(`l.grp like ? || '%'`, strings.ToUpper(q.Group))
	}
	if q.Number != "" {
		add(`replace(l.number, '-', '') like ? || '%'`, strings.ToUpper(strings.ReplaceAll(q.Number, "-", "")))
	}
	for _, word := range strings.Fields(q.Name) {
		add(`l.name like '%' || ? || '%'`, word)
	}
	if q.Figure != "" {
		add(`l.id in (select line from figure_lines where figure = ?)`, q.Figure)
	}
	if len(q.Applies) > 0 {
		var values []any
		for _, a := range q.Applies {
			values = append(values, a)
		}
		add(`l.applies in (?`+strings.Repeat(",?", len(values)-1)+`)`, values...)
	}
	cond := "1"
	if len(where) > 0 {
		cond = strings.Join(where, " and ")
	}
	rows, err := db.Query(`select
		coalesce((select group_concat(section, ' ') from section_groups where grp = l.grp), ''),
		coalesce((select group_concat(figure, ' ') from figure_lines where line = l.id), ''),
		l.grp, l.number, l.name, l.from_month, l.to_month,
		coalesce((select group_concat(code, ' ') from line_codes where line = l.id), ''),
		l.notes, l.applies, l.why from lines l where `+cond+` order by l.grp, l.from_month, l.number`, args...)
	if err != nil {
		return nil, 0, err
	}
	defer rows.Close()
	var out []Found
	more := 0
	for rows.Next() {
		var f Found
		if err := rows.Scan(&f.Sections, &f.Figures, &f.Group, &f.Number, &f.Name, &f.From, &f.To, &f.Codes, &f.Notes, &f.Applies, &f.Why); err != nil {
			return nil, 0, err
		}
		if q.Limit > 0 && len(out) >= q.Limit {
			more++
			continue
		}
		out = append(out, f)
	}
	return out, more, rows.Err()
}

// Standard is a standard fastener that a drawing shows without a line of its own.
type Standard struct {
	Figure string `json:"figure"`
	Number string `json:"number"`
	Labels int    `json:"labels"`
}

// Standards lists those fasteners for a drawing or a section, or by number.
func (q Query) Standards(db *sql.DB) ([]Standard, error) {
	if q.Group != "" || q.Name != "" || (q.Section == "" && q.Figure == "" && q.Number == "") {
		return nil, nil
	}
	rows, err := db.Query(`select figure, code, count(*) from callouts where listed = 0 and length(code) >= 10
		and (? = '' or figure = ?) and (? = '' or figure in (select figure from section_figures where section = ?))
		and (? = '' or code like ? || '%') group by figure, code order by figure, code`,
		q.Figure, q.Figure, q.Section, q.Section, q.Number, strings.ToUpper(strings.ReplaceAll(q.Number, "-", "")))
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	var out []Standard
	for rows.Next() {
		var s Standard
		if err := rows.Scan(&s.Figure, &s.Number, &s.Labels); err != nil {
			return nil, err
		}
		out = append(out, s)
	}
	return out, rows.Err()
}

// Run prints an answer.
func (q Query) Run(path string, w io.Writer) error {
	db, err := open(path)
	if err != nil {
		return err
	}
	defer db.Close()
	found, more, err := q.Find(db)
	if err != nil {
		return err
	}
	standards, err := q.Standards(db)
	if err != nil {
		return err
	}
	if q.JSON {
		enc := json.NewEncoder(w)
		enc.SetIndent("", "  ")
		return enc.Encode(map[string]any{"lines": found, "more": more, "standard_fasteners": standards})
	}
	for _, f := range found {
		fmt.Fprintf(w, "%-7s %-12s %-7s %s | %s–%s | %s", f.Group, f.Number, f.Applies, f.Name, f.From, f.To, f.Codes)
		if f.Notes != "" {
			fmt.Fprintf(w, " | note: %s", strings.ReplaceAll(f.Notes, "\n", " / "))
		}
		if f.Applies != "yes" {
			fmt.Fprintf(w, " | %s", f.Why)
		}
		fmt.Fprintf(w, " | drawings %s\n", f.Figures)
	}
	fmt.Fprintf(w, "%d lines, %d more. The catalog has no quantities.\n", len(found), more)
	if len(standards) > 0 {
		fmt.Fprintln(w, "\nStandard fasteners drawn without a line (labels on the drawing, which isn't a quantity):")
		for _, s := range standards {
			fmt.Fprintf(w, "%s  %s  ×%d\n", s.Figure, s.Number, s.Labels)
		}
	}
	return nil
}

// Sections prints the catalog's sections.
func Sections(path string, w io.Writer) error {
	db, err := open(path)
	if err != nil {
		return err
	}
	defer db.Close()
	rows, err := db.Query(`select s.id, s.name, count(distinct sg.grp), count(distinct case when l.applies = 'yes' then l.grp end),
		count(distinct case when l.applies = 'unknown' then l.grp end)
		from sections s left join section_groups sg on sg.section = s.id left join lines l on l.grp = sg.grp group by s.id order by s.id`)
	if err != nil {
		return err
	}
	defer rows.Close()
	fmt.Fprintln(w, "section  groups  with a line that applies  with an unknown one  name")
	for rows.Next() {
		var id, name string
		var n, yes, unknown int
		if err := rows.Scan(&id, &name, &n, &yes, &unknown); err != nil {
			return err
		}
		fmt.Fprintf(w, "%s %4d %4d %4d  %s\n", id, n, yes, unknown, name)
	}
	return rows.Err()
}

// Summary prints how much there is, and what's missing.
func Summary(path string, w io.Writer) error {
	db, err := open(path)
	if err != nil {
		return err
	}
	defer db.Close()
	for _, item := range []struct{ label, query string }{
		{"sections", `select count(*) from sections`},
		{"groups", `select count(*) from groups`},
		{"groups without a line", `select count(*) from groups where code not in (select grp from lines)`},
		{"drawings", `select count(*) from figures`},
		{"lines", `select count(*) from lines`},
		{"lines the catalog says it has", `select value from meta where key = 'lines_promised'`},
		{"different part numbers", `select count(distinct number) from lines`},
		{"lines that apply", `select count(*) from lines where applies = 'yes'`},
		{"lines that don't", `select count(*) from lines where applies = 'no'`},
		{"lines unknown", `select count(*) from lines where applies = 'unknown'`},
		{"groups with a line that applies", `select count(distinct grp) from lines where applies = 'yes'`},
		{"groups with only unknown ones", `select count(distinct grp) from lines where applies = 'unknown' and grp not in (select grp from lines where applies = 'yes')`},
		{"lines with a note", `select count(*) from lines where has_note = 1`},
		{"notes read", `select count(*) from lines where has_note = 1 and detail_read = 1`},
		{"notes that matter and aren't read", `select count(*) from lines where has_note = 1 and detail_read = 0 and applies <> 'no'`},
		{"standard fasteners only drawn", `select count(*) from numbers where seen_as = 'drawing'`},
		{"older, newer, and alternative numbers", `select count(*) from numbers where seen_as = 'link'`},
		{"numbers in all", `select count(*) from numbers`},
		{"pages missing", `select value from meta where key = 'pages_missing'`},
	} {
		var v string
		if err := db.QueryRow(item.query).Scan(&v); err != nil {
			return fmt.Errorf("%s: %w", item.label, err)
		}
		fmt.Fprintf(w, "%7s  %s\n", v, item.label)
	}
	return nil
}

// GroupInfo is one named part of the catalog, with the best answer of its lines.
type GroupInfo struct {
	Code     string
	Sections []string
	Applies  string
	Numbers  []string
	Fitting  []string // the ones among them that say yes
	Name     string
}

// Groups returns all named parts.
func Groups(path string) ([]GroupInfo, error) {
	db, err := open(path)
	if err != nil {
		return nil, err
	}
	defer db.Close()
	rows, err := db.Query(`select g.code, (select group_concat(section, ' ') from section_groups where grp = g.code),
		case when sum(l.applies = 'yes') > 0 then 'yes' when sum(l.applies = 'unknown') > 0 then 'unknown' else 'no' end,
		coalesce(group_concat(distinct l.number), ''),
		coalesce(group_concat(distinct case when l.applies = 'yes' then l.number end), ''), g.name from groups g left join lines l on l.grp = g.code group by g.code order by g.code`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	var out []GroupInfo
	for rows.Next() {
		var g GroupInfo
		var sections, numbers, fitting string
		if err := rows.Scan(&g.Code, &sections, &g.Applies, &numbers, &fitting, &g.Name); err != nil {
			return nil, err
		}
		g.Sections, g.Numbers = strings.Fields(sections), strings.Split(numbers, ",")
		if fitting != "" {
			g.Fitting = strings.Split(fitting, ",")
		}
		out = append(out, g)
	}
	return out, rows.Err()
}

// Numbers returns every part number, and whether it applies: yes, no, unknown, or nothing when the catalog doesn't say.
func Numbers(path string) (map[string]string, error) {
	db, err := open(path)
	if err != nil {
		return nil, err
	}
	defer db.Close()
	rows, err := db.Query(`select number, coalesce(applies, '') from numbers`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := map[string]string{}
	for rows.Next() {
		var number, applies string
		if err := rows.Scan(&number, &applies); err != nil {
			return nil, err
		}
		out[number] = applies
	}
	return out, rows.Err()
}
