package sizes

import (
	"regexp"
	"strconv"
	"strings"
)

// Plain is a part number without its dashes, dots, and spaces, so that everyone's spelling matches.
func Plain(number string) string {
	var b strings.Builder
	for _, r := range strings.ToUpper(number) {
		if r >= 'A' && r <= 'Z' || r >= '0' && r <= '9' {
			b.WriteRune(r)
		}
	}
	return b.String()
}

// Prop is one thing a source says about a part.
type Prop struct {
	Name  string    // ours, so that sources can be compared
	Raw   string    // theirs
	Value string    // as published
	Unit  string    // mm, kg, or empty
	Nums  []float64 // in Unit; empty when it isn't a number
}

// Different names for one and the same size. Only those that really are: "Thickness" of a disc is its height at some
// makers, so it keeps its own name.
var same = map[string]string{
	"diameter": "outer_diameter", "diameter_o": "outer_diameter", "brake_disc_diameter": "outer_diameter",
	"centering_diameter": "center_bore", "bolt_hole_circle_o": "bolt_circle", "bolt_hole_circle_diameter": "bolt_circle",
	"rim_hole_number": "wheel_bolts", "number_of_holes": "wheel_bolts", "brake_disc_thickness": "disc_thickness",
	"minimum_thickness": "min_thickness", "min_thickness": "min_thickness", "net_weight": "weight",
	"spanner_size": "wrench", "wheel_bolt_bore_diameter": "bolt_hole", "bore_o": "bolt_hole",
	"width_across_flats": "wrench",
	// Brembo's, with the letters of its drawings.
	"thickness_th": "thickness", "height_a": "height", "centering_b": "center_bore",
	"number_of_holes_c": "wheel_bolts", "diameter_piston": "piston_diameter",
}

var unitAtEnd = regexp.MustCompile(`\s*\[([^\]]+)\]\s*:?\s*$`)
var notWord = regexp.MustCompile(`[^a-z0-9]+`)
var number = regexp.MustCompile(`\d+(?:[.,]\d+)?`)
var onlyNumbers = regexp.MustCompile(`^[\d.,\s/;xX×-]+$`)

// Normalize turns a source's line into ours. All lengths come out in mm, and all weights in kg.
func Normalize(raw, value string) Prop {
	raw = strings.TrimSuffix(strings.TrimSpace(raw), ":")
	value = strings.Join(strings.Fields(value), " ")
	p := Prop{Raw: raw, Value: value}
	name := raw
	if m := unitAtEnd.FindStringSubmatch(raw); m != nil {
		p.Unit, name = strings.ToLower(m[1]), raw[:len(raw)-len(m[0])]
	}
	name = strings.NewReplacer("ø", "o", "Ø", "o", "°", "").Replace(strings.ToLower(name))
	p.Name = strings.Trim(notWord.ReplaceAllString(name, "_"), "_")
	if s, ok := same[p.Name]; ok {
		p.Name = s
	}
	if !onlyNumbers.MatchString(value) {
		return p
	}
	scale := 1.0
	switch p.Unit {
	case "cm":
		p.Unit, scale = "mm", 10
	case "m":
		p.Unit, scale = "mm", 1000
	case "g":
		p.Unit, scale = "kg", 0.001
	}
	for _, n := range number.FindAllString(value, -1) {
		if f, err := strconv.ParseFloat(strings.ReplaceAll(n, ",", "."), 64); err == nil {
			p.Nums = append(p.Nums, f*scale)
		}
	}
	return p
}
