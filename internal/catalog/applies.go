package catalog

import (
	"regexp"
	"strings"
)

// Car is what decides whether a line applies. The month can stay unknown: then the whole year has to fit.
type Car struct {
	Built     string            `json:"built"`      // YYYY or YYYY-MM
	Codes     []string          `json:"codes"`      // conditions the car meets, such as LHD
	NotCodes  []string          `json:"not_codes"`  // conditions it doesn't, such as RHD
	NoteRules map[string]string `json:"note_rules"` // words in a fitting note, to yes or no
}

// DefaultCar is a 2019 Prius Plus with seven seats and the wheel on the left.
var DefaultCar = Car{
	Built:    "2019",
	Codes:    []string{"ZVW40", "ZVW40L", "LHD", "2ZRFXE", "CVT", "07S", "7S", "EUR", "WG", "ION", "AWXEBW"},
	NotCodes: []string{"RHD", "ZVW40R"},
	NoteRules: map[string]string{
		"TAIWAN SPEC":   "no", // built for another market
		"17X7J":         "no", // this car came on 16-inch wheels
		"215/5OR17":     "no", // written with a letter O in the catalog
		"16X6.5J":       "yes",
		"CARTRIGE TYPE": "yes", // the screw-on oil filter, which this car has (parts/engine.json says how we know)
		"S46B24R":       "yes", // the 12 V battery's size
		"SC16HR11":      "yes", // the spark plug's type
	},
}

func (c Car) months() (first, last string) {
	if len(c.Built) == 4 {
		return c.Built + "-01", c.Built + "-12"
	}
	return c.Built, c.Built
}

// Pieces of a note that only describe the part: a thread, a thickness, a brand's mark, or which one in the drawing.
// They say nothing about which car. "*119" and "*149" aren't among them: they're footnotes that nobody explains.
var onlySize = regexp.MustCompile(`^(\*?\d+-\d+(\.\d+)?PX[\d.\-]+|(T|L|D|ID|OD)=\s*[\d.]+( ?MM)?|.*\bMARK\b.*|NO\.\d+|\d+(\.\d+)?MM|TYPE [A-Z]:REFER ILLUST\.|STD|MARK\d|#|)$`)

// readNote judges a note piece by piece. An open piece makes the whole note open, and a "no" beats everything.
func (c Car) readNote(note string) string {
	answer := "yes"
	for piece := range strings.FieldsFuncSeq(note, func(r rune) bool { return r == ',' || r == '&' }) {
		piece = strings.TrimSpace(piece)
		rule := ""
		for words, r := range c.NoteRules {
			if strings.Contains(piece, words) && rule != "no" {
				rule = r
			}
		}
		if rule == "no" {
			return "no"
		}
		if rule == "" && !onlySize.MatchString(piece) {
			answer = "unknown"
		}
	}
	return answer
}

// Applies says yes, no, or unknown, and why. It never guesses: a condition it can't read makes the answer unknown.
func (c Car) Applies(l Line, detailRead bool, notes []string) (answer, why string) {
	first, last := c.months()
	if l.To != "" && l.To < first {
		return "no", "fitted until " + l.To
	}
	if l.From != "" && l.From > last {
		return "no", "fitted from " + l.From
	}
	var open []string
	for _, code := range l.Codes {
		switch {
		case has(c.NotCodes, code.Code):
			return "no", "only for " + code.Code
		case !has(c.Codes, code.Code):
			open = append(open, "condition "+code.Code)
		}
	}
	for _, note := range notes {
		switch c.readNote(note) {
		case "no":
			return "no", "note: " + note
		case "unknown":
			open = append(open, "note: "+note)
		}
	}
	if l.HasNote && !detailRead {
		open = append(open, "has a note that isn't imported")
	}
	if l.From > first || (l.To != "" && l.To < last) {
		open = append(open, "changed during "+c.Built)
	}
	if len(open) > 0 {
		return "unknown", strings.Join(open, "; ")
	}
	return "yes", "period and conditions fit"
}

func has(list []string, s string) bool {
	for _, x := range list {
		if x == s {
			return true
		}
	}
	return false
}
