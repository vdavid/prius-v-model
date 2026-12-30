package partslist

import (
	"bytes"
	"encoding/json"
	"fmt"
	"regexp"
	"slices"
	"strings"
)

// Place says how we know where a part sits in the car. docs/format.md explains each basis.
type Place struct {
	Basis string `json:"basis"`
	To    string `json:"to,omitempty"`  // with neighbor: the part whose place this one follows
	Why   string `json:"why,omitempty"` // the note, or the file, that says so
}

// PlaceBases, best first. The first five are a reason, and the others aren't.
var PlaceBases = []string{"published", "scan", "photo", "drawing", "neighbor", "guess", "room", "unknown"}

// placeOf follows neighbors to the one that has a place of its own, since a bolt in a part that stands anywhere stands anywhere too. It
// says reason, guess, room, or unknown.
func placeOf(p *Part, byID map[string]*Part) string {
	for range len(byID) + 1 {
		switch {
		case p == nil || p.Place == nil:
			return "unknown"
		case p.Place.Basis == "neighbor":
			p = byID[p.Place.To]
		case slices.Contains(PlaceBases[:4], p.Place.Basis):
			return "reason"
		default:
			return p.Place.Basis
		}
	}
	return "unknown"
}

func (l *List) byID() map[string]*Part {
	out := map[string]*Part{}
	for s := range l.Systems {
		for a := range l.Systems[s].Assemblies {
			for p := range l.Systems[s].Assemblies[a].Parts {
				part := &l.Systems[s].Assemblies[a].Parts[p]
				out[part.ID] = part
			}
		}
	}
	return out
}

func (l *List) checkPlaces(say sayer) {
	byID := l.byID()
	for _, s := range l.Systems {
		for _, a := range s.Assemblies {
			for _, p := range a.Parts {
				where := s.file + " " + p.ID
				switch {
				case p.Place == nil && len(p.Nodes) == 0:
					continue
				case p.Place == nil:
					say(where, "it has nodes, so say how we know its place: `go run ./cmd/parts place -set %s -basis photo -why …`, or unknown", p.ID)
					continue
				case len(p.Nodes) == 0:
					say(where, "it has a place, and no nodes")
				case !slices.Contains(PlaceBases, p.Place.Basis):
					say(where, "place: basis %q: use one of %s", p.Place.Basis, strings.Join(PlaceBases, ", "))
				case (p.Place.Basis == "neighbor") != (p.Place.To != ""):
					say(where, "place: a neighbor needs `to`, and nothing else has it")
				}
				if p.Place.To == "" {
					continue
				}
				if to := byID[p.Place.To]; to == nil || len(to.Nodes) == 0 {
					say(where, "place: no placed part is called %q", p.Place.To)
				}
				at := p.Place.To
				for range len(byID) {
					if at == p.ID {
						say(where, "place: it follows itself")
						break
					}
					if byID[at] == nil || byID[at].Place == nil {
						break
					}
					at = byID[at].Place.To
				}
			}
		}
	}
}

// checkRough asks a rough part what's wrong with it.
func checkRough(p Part, where string, say sayer) {
	if p.Accuracy == "rough" && !slices.ContainsFunc(p.Missing, func(m string) bool { return strings.TrimSpace(m) != "" }) {
		say(where, "rough: say in missing what's wrong or unknown")
	}
}

// Real says that at least one of these sizes comes from a standard, a document, or a ruler.
func Real(sizes map[string]Fact) bool {
	for _, size := range sizes {
		if size.Value != nil && slices.Contains([]string{"standard", "published", "measured"}, size.Basis) {
			return true
		}
	}
	return false
}

// CheckSized refuses sized and exact without a real size: here, as a fastener's thread, or in the factory's shape of the same part number.
func (l *List) CheckSized(factory func(number string) bool) []string {
	var out []string
	for _, p := range l.parts() {
		if p.Accuracy != "sized" && p.Accuracy != "exact" || p.Fastener != nil || Real(p.Sizes) {
			continue
		}
		if p.PartNumber != nil && p.PartNumber.Value != nil && factory(plainColor(fmt.Sprint(p.PartNumber.Value))) {
			continue
		}
		out = append(out, p.ID+": "+p.Accuracy+" without a real size: write down a published, standard, or measured one, or grade it shaped or rough")
	}
	return out
}

// PlaceCount splits the named parts that are placed by what stands behind it. They add up to all of them.
type PlaceCount struct {
	Reason  int `json:"own_shape_at_a_place_with_a_reason"`
	Room    int `json:"own_shape_where_there_was_room"`
	Guess   int `json:"own_shape_at_a_guessed_place"`
	Unknown int `json:"own_shape_with_no_word_on_its_place"`
	Shared  int `json:"no_shape_of_their_own"`
}

// countPlaces gives each named part to one of ours: a part with fewer nodes than names shows only as many as it has nodes, and the
// others share its shape. A name that several parts show counts by the best of them.
func countPlaces(names map[string][]*Part, byID map[string]*Part) PlaceCount {
	order := []string{"reason", "unknown", "guess", "room", "shared"}
	best := map[string]int{}
	codes := map[*Part][]string{}
	for code, parts := range names {
		best[code] = len(order) - 1
		for _, p := range parts {
			codes[p] = append(codes[p], code)
		}
	}
	for p, mine := range codes {
		slices.Sort(mine)
		rank := slices.Index(order, placeOf(p, byID))
		for k, code := range mine {
			if k < len(p.Nodes) {
				best[code] = min(best[code], rank)
			}
		}
	}
	n := map[string]int{}
	for _, rank := range best {
		n[order[rank]]++
	}
	return PlaceCount{n["reason"], n["room"], n["guess"], n["unknown"], n["shared"]}
}

func (c PlaceCount) String() string {
	return fmt.Sprintf(`Own shape, at a place with a reason:  %d
Own shape, place not written down:    %d
Own shape, place guessed:             %d
Own shape, only where there's room:   %d
No shape of their own, so they share another part's: %d
`, c.Reason, c.Unknown, c.Guess, c.Room, c.Shared)
}

var oldPlace = regexp.MustCompile(`"place": \{[^{}]*\},\s*$`)

// SetPlace writes a part's place right in front of its accuracy, in place of the old one, and touches nothing else.
func SetPlace(data []byte, id string, place Place) ([]byte, error) {
	at := bytes.Index(data, []byte(`"id": "`+id+`"`))
	if at < 0 {
		return nil, fmt.Errorf("no part %s", id)
	}
	accuracy := bytes.Index(data[at:], []byte(`"accuracy": `))
	if accuracy < 0 {
		return nil, fmt.Errorf("%s has no accuracy", id)
	}
	if strings.ContainsAny(place.Why, "{}") {
		return nil, fmt.Errorf("%s: no braces in why", id)
	}
	end := at + accuracy
	start := end
	if old := oldPlace.FindIndex(data[at:end]); old != nil {
		start = at + old[0]
	}
	var text bytes.Buffer
	e := json.NewEncoder(&text)
	e.SetEscapeHTML(false)
	if err := e.Encode(place); err != nil {
		return nil, err
	}
	laid, err := Format(text.Bytes(), 1<<20)
	if err != nil {
		return nil, err
	}
	out := append([]byte{}, data[:start]...)
	out = append(append(append(out, `"place": `...), bytes.TrimSpace(laid)...), ",\n          "...)
	return append(out, data[end:]...), nil
}
