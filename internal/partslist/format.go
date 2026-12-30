package partslist

import (
	"bytes"
	"encoding/json"
	"fmt"
	"strings"
	"unicode/utf8"
)

// LineWidth is how long a line of the list's JSON may get.
const LineWidth = 180

// Format lays out a list's JSON: what fits in a line stays in one, and everything else gets a line per entry. The order of the
// fields and the way numbers are written stay as they are.
func Format(data []byte, width int) ([]byte, error) {
	d := json.NewDecoder(bytes.NewReader(data))
	d.UseNumber()
	root, err := read(d)
	if err != nil {
		return nil, err
	}
	if d.More() {
		return nil, fmt.Errorf("something follows the end of the JSON")
	}
	return []byte(root.lay(0, 0, width) + "\n"), nil
}

// value is a scalar (text), a list (entries), or an object (entries with keys).
type value struct {
	text    string
	open    string
	keys    []string
	entries []value
}

func read(d *json.Decoder) (value, error) {
	token, err := d.Token()
	if err != nil {
		return value{}, err
	}
	delim, ok := token.(json.Delim)
	if !ok {
		text, err := plain(token)
		return value{text: text}, err
	}
	v := value{open: delim.String()}
	for d.More() {
		if v.open == "{" {
			key, err := d.Token()
			if err != nil {
				return v, err
			}
			text, err := plain(key)
			if err != nil {
				return v, err
			}
			v.keys = append(v.keys, text)
		}
		entry, err := read(d)
		if err != nil {
			return v, err
		}
		v.entries = append(v.entries, entry)
	}
	_, err = d.Token()
	return v, err
}

func plain(token any) (string, error) {
	var b bytes.Buffer
	e := json.NewEncoder(&b)
	e.SetEscapeHTML(false)
	err := e.Encode(token)
	return strings.TrimSpace(b.String()), err
}

func (v value) shut() string { return map[string]string{"{": "}", "[": "]"}[v.open] }

func (v value) key(i int) string {
	if v.keys == nil {
		return ""
	}
	return v.keys[i] + ": "
}

func (v value) flat() string {
	if v.open == "" {
		return v.text
	}
	parts := make([]string, len(v.entries))
	for i, entry := range v.entries {
		parts[i] = v.key(i) + entry.flat()
	}
	return v.open + strings.Join(parts, ", ") + v.shut()
}

// lay writes it at a depth, with `used` characters already in the line.
func (v value) lay(depth, used, width int) string {
	if flat := v.flat(); v.open == "" || len(v.entries) == 0 || used+utf8.RuneCountInString(flat) <= width {
		return flat
	}
	pad := strings.Repeat("  ", depth+1)
	lines := make([]string, len(v.entries))
	for i, entry := range v.entries {
		key := pad + v.key(i)
		lines[i] = key + entry.lay(depth+1, utf8.RuneCountInString(key), width)
	}
	return v.open + "\n" + strings.Join(lines, ",\n") + "\n" + strings.Repeat("  ", depth) + v.shut()
}
