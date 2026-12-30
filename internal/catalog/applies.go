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
		"TAIWAN SPEC": "no", // built for another market
	},
}

func (c Car) months() (first, last string) {
	if len(c.Built) == 4 {
		return c.Built + "-01", c.Built + "-12"
	}
	return c.Built, c.Built
}

// A note that only describes the part: a size, a brand's mark, a thickness, or which of several in the drawing. It says nothing about which car.
var onlySize = regexp.MustCompile(`^(\*?[A-Z]{0,3}\d+(\.\d+)?([X\-]\d*(\.\d+)?P?X?\d*(\.\d+)?)*(-\d+(\.\d+)?)?|(T|L|D|ID|OD)=\s*[\d.]+( ?MM)?|.*\bMARK\b.*|NO\.\d+|\d+(\.\d+)?MM)$`)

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
		answer := ""
		for words, rule := range c.NoteRules {
			if strings.Contains(note, words) && answer != "no" {
				answer = rule
			}
		}
		switch {
		case answer == "no":
			return "no", "note: " + note
		case answer == "yes" || onlySize.MatchString(note):
		default:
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
