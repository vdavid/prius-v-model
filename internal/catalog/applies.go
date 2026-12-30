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
	NoteRules map[string]string `json:"note_rules"` // words in a fitting note, to yes or no. With a "=" in front, they have to be the whole piece
}

// DefaultCar is a 2019 Prius Plus with seven seats and the wheel on the left, sold in Sweden. docs/this-car.md says how we
// know its options. A chassis number lookup lists them all, so an option that it doesn't name isn't on the car.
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

		"MADE IN UK": "yes", // the engine
		"*149":       "yes", // engine numbers from U000001 to W999999, the British ones
		"*119":       "no",  // the other engines: it stands beside *149 for the same part

		"COLD AREA SPEC":                  "yes",
		"PRE-COLLISION SYSTEM-WITHOUT":    "no",
		"PRE-COLLISIONSYSTEM-WITHOUT":     "no", // the catalog's own typo
		"W/O(MILLIMETER WAVE RADAR":       "no",
		"CRUISE CONTROL-WITH(MICRO WAVE":  "yes",
		"REUNION":                         "no", // the island
		"EU ENTRY GRADE":                  "no",
		"EU MID-HIGH GRADE":               "yes",
		"EU HIGH GRADE":                   "no",
		"PANORAMIC ROOF-WITH":             "no",
		"SPARE TIRE-TEMPORARY":            "no", // it has a repair kit
		"INTELLIGENT PARKING ASSIST":      "no",
		"BACK MONITOR-WITHOUT":            "no",
		"TONNEAU COVER-WITHOUT":           "no",
		"JBL":                             "no",
		"AUDIO LESS":                      "no",
		"SMART ENTRY-W(DRIVER SIDE ONLY)": "no",

		"SEAT COVER MATERIAL-FABRIC":            "no",
		"SEAT COVER MATERIAL-SYNTHETIC LEATHER": "yes",
		"4-SPOKE":                               "yes", // the steering wheel
		"=LEATHER":                              "yes",
		"URETHANE":                              "no",

		// The trim is LB22: these stand for the codes ending in 10 to 19, and in 20 to 29.
		"TRIM1#": "no",
		"TRIM2#": "yes",
		anyTrim:  "yes",
		// The paint is 218. The catalog has these others for the same years.
		"=218": "yes", "=040": "no", "=070": "no", "=1F7": "no", "=1G3": "no", "=221": "no", "=3Q3": "no", "=4W4": "no", "=4X1": "no", "=8T5": "no",
	},
}

func (c Car) months() (first, last string) {
	if len(c.Built) == 4 {
		return c.Built + "-01", c.Built + "-12"
	}
	return c.Built, c.Built
}

// Pieces of a note that only describe the part: a thread, a thickness, a brand's mark, or which one in the drawing.
// They say nothing about which car. "(J)" and "(L)" aren't among them: the part was made in Japan or locally, and which one
// is on the car stays open.
var onlySize = regexp.MustCompile(`^(\*?\d+-\d+(\.\d+)?PX[\d.\-]+|(T|L|D|ID|OD)=\s*[\d.]+( ?MM)?|.*\bMARK\b.*|NO\.\d+|\d+(\.\d+)?MM|(TYPE [A-Z]|NO\.\d+):REFER ILLUST\.|[RL]H|(DRIVER|PASSENGER) SIDE|STD|MARK\d|#|)$`)

// anyTrim is how readNote sees "TRIM1#,2#": both trims, written with a comma in between.
const anyTrim = "EITHER TRIM"

// A color beside a trim or a paint code only says what that one looks like. Alone it may mean a choice, so it stays open.
var (
	color    = regexp.MustCompile(`^((LT|DK)\. ?|DARK )?(BLACK|GRAY|BLUE|RED|SHERRY|SILVER|WHITE|STEEL BLONDE|ATTITUDE BLACK|BLACKISH AGEHA)[A-Z0-9 .]*(/(BLACK|GRAY))*$`)
	hasColor = regexp.MustCompile(`TRIM\d#|(^|,)[0-9][0-9A-Z][0-9](,|$)`)
)

// readNote judges a note piece by piece. An open piece makes the whole note open, and a "no" beats everything.
func (c Car) readNote(note string) string {
	answer := "yes"
	colored := hasColor.MatchString(note)
	note = strings.ReplaceAll(note, "TRIM1#,2#", anyTrim)
	for piece := range strings.FieldsFuncSeq(note, func(r rune) bool { return r == ',' || r == '&' }) {
		piece = strings.TrimSpace(piece)
		rule := ""
		for words, r := range c.NoteRules {
			whole, exact := strings.CutPrefix(words, "=")
			if rule != "no" && (exact && piece == whole || !exact && strings.Contains(piece, words)) {
				rule = r
			}
		}
		if rule == "no" {
			return "no"
		}
		if rule == "" && !onlySize.MatchString(piece) && !(colored && color.MatchString(piece)) {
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
