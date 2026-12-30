package catalog

import "slices"

const drawn = `select number from numbers n where seen_as = 'drawing' and exists (select 1 from callouts c join figures f on f.key = c.figure,
	(select value as built from meta where key = 'built') where c.code = n.plain and c.listed = 0
	and f.from_month <= built and (coalesce(f.to_month, '') = '' or f.to_month >= built)) order by number`

// Drawn returns the standard fasteners that have no line of their own, from the drawings that hold for the month the car was
// built. Some of them may belong to a variant that this car isn't.
func Drawn(path string) ([]string, error) { return column(path, drawn) }

// Fitting returns every number that may be on this car: those of a line that isn't ruled out, and the drawn ones.
func Fitting(path string) ([]string, error) {
	lines, err := column(path, `select number from numbers where seen_as = 'line' and applies <> 'no' order by number`)
	if err != nil {
		return nil, err
	}
	more, err := Drawn(path)
	return slices.Concat(lines, more), err
}

func column(path, query string) ([]string, error) {
	db, err := open(path)
	if err != nil {
		return nil, err
	}
	defer db.Close()
	rows, err := db.Query(query)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	var out []string
	for rows.Next() {
		var one string
		if err := rows.Scan(&one); err != nil {
			return nil, err
		}
		out = append(out, one)
	}
	return out, rows.Err()
}
