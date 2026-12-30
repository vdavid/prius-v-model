package partslist

import (
	"encoding/json"
	"math"
	"slices"
	"strings"
)

// Joint is one way a part moves. docs/format.md has the conventions.
type Joint struct {
	ID     string   `json:"id"`
	Node   string   `json:"node,omitempty"`
	Nodes  []string `json:"nodes,omitempty"` // several equal pieces, such as five wheel nuts: each moves on its own
	Kind   string   `json:"joint"`
	To     string   `json:"to,omitempty"`
	AlsoTo string   `json:"also_to,omitempty"`
	Axis   *Fact    `json:"axis,omitempty"`
	Pivot  *Fact    `json:"pivot,omitempty"`
	Pitch  *Fact    `json:"pitch_mm,omitempty"`
	Path   *Fact    `json:"path,omitempty"`    // the closed line that a chain's links follow
	Full   *Fact    `json:"full_mm,omitempty"` // how thick it is at 0, for what shrinks
	Limits *Limits  `json:"limits,omitempty"`
	Why    string   `json:"why,omitempty"`
}

// Moves lists the joint's nodes.
func (j Joint) Moves() []string {
	if j.Node != "" {
		return append([]string{j.Node}, j.Nodes...)
	}
	return j.Nodes
}

// Limits is how far a joint goes. A bound that's left out means no limit, and null means unknown, so both stay raw.
type Limits struct {
	Min    json.RawMessage `json:"min,omitempty"`
	Max    json.RawMessage `json:"max,omitempty"`
	Unit   string          `json:"unit"`
	Source string          `json:"source,omitempty"`
	Basis  string          `json:"basis,omitempty"`
	Why    string          `json:"why,omitempty"`
}

// Bound reads one bound: a number, none, or unknown.
func Bound(raw json.RawMessage) (value float64, state string) {
	switch {
	case raw == nil:
		return 0, "none"
	case string(raw) == "null":
		return 0, "unknown"
	case json.Unmarshal(raw, &value) != nil:
		return 0, "bad"
	}
	return value, "known"
}

// Removal is how a part comes off.
type Removal struct {
	After  []string  `json:"after,omitempty"`
	Undo   []string  `json:"undo,omitempty"`
	Out    []float64 `json:"out,omitempty"`
	How    string    `json:"how,omitempty"`
	Source string    `json:"source,omitempty"`
}

// Coupling makes joints move together.
type Coupling struct {
	ID   string `json:"id"`
	Type string `json:"type"`
	Why  string `json:"why"`

	Input  string             `json:"input,omitempty"`
	Inputs []string           `json:"inputs,omitempty"` // for a grid, which has two, and a mean
	Mirror map[string]float64 `json:"mirror,omitempty"` // it exists on the right side too; the inputs that both sides share, and their sign there
	Output string             `json:"output,omitempty"`
	Ratio  *Fact              `json:"ratio,omitempty"`
	Offset *Fact              `json:"offset,omitempty"`
	Points *Fact              `json:"points,omitempty"`
	Like   string             `json:"like,omitempty"` // another table, whose points this one uses
	Every  *Fact              `json:"every,omitempty"`
	Plus   string             `json:"plus,omitempty"` // a joint whose value is added to the input

	Rod         string `json:"rod,omitempty"`
	CrankRadius *Fact  `json:"crank_radius,omitempty"`
	RodLength   *Fact  `json:"rod_length,omitempty"`
	CrankOffset *Fact  `json:"crank_offset,omitempty"`
	Phase       *Fact  `json:"phase,omitempty"`

	Sun         string `json:"sun,omitempty"`
	Ring        string `json:"ring,omitempty"`
	Carrier     string `json:"carrier,omitempty"`
	Planet      string `json:"planet,omitempty"`
	SunTeeth    *Fact  `json:"sun_teeth,omitempty"`
	RingTeeth   *Fact  `json:"ring_teeth,omitempty"`
	PlanetTeeth *Fact  `json:"planet_teeth,omitempty"`

	Left      string `json:"left,omitempty"`
	Right     string `json:"right,omitempty"`
	SideTeeth *Fact  `json:"side_teeth,omitempty"`
}

var jointUnits = map[string]string{"turn": "deg", "screw": "deg", "ball": "deg", "slide": "mm", "shrink": "mm", "path": "mm", "flex": "", "fixed": ""}

func (l *List) parts() []Part {
	var out []Part
	for _, s := range l.Systems {
		for _, a := range s.Assemblies {
			out = append(out, a.Parts...)
		}
	}
	return out
}

func triple(value any) ([]float64, bool) {
	list, ok := value.([]any)
	if !ok || len(list) != 3 {
		return nil, false
	}
	out := make([]float64, 3)
	for i, x := range list {
		if out[i], ok = x.(float64); !ok {
			return nil, false
		}
	}
	return out, true
}

func (l *List) checkMotion(seen map[string]string, say sayer) {
	joints := map[string]Joint{}
	movedNodes := map[string]string{}
	for _, p := range l.parts() {
		for _, j := range p.Motion {
			where := p.ID + " motion " + j.ID
			if !idShape.MatchString(j.ID) {
				say(where, "id %q: use lowercase words with dashes", j.ID)
			}
			if _, taken := joints[j.ID]; taken {
				say(where, "this id is already in use")
			}
			joints[j.ID] = j
			l.checkJoint(where, p, j, seen, say)
			for _, node := range j.Moves() {
				if other, taken := movedNodes[node]; taken {
					say(where, "node %q already moves by %s: nest two nodes", node, other)
				}
				movedNodes[node] = j.ID
			}
		}
	}
	ids, setBy, tables := map[string]bool{}, map[string]string{}, map[string]Coupling{}
	for _, c := range l.Couplings {
		if c.Type == "table" && c.Points != nil {
			tables[c.ID] = c
		}
	}
	for _, c := range l.Couplings {
		where := "couplings.json " + c.ID
		if !idShape.MatchString(c.ID) || ids[c.ID] {
			say(where, "the id is missing, badly written, or taken")
		}
		ids[c.ID] = true
		if c.Why == "" {
			say(where, "no why")
		}
		joint := func(field, id string, kinds ...string) {
			// The list has the left side's joints only. An `@right` is the same one on the other side.
			j, ok := joints[strings.TrimSuffix(id, "@right")]
			if !ok {
				say(where, "%s: joint %q doesn't exist", field, id)
			} else if len(kinds) > 0 && !slices.Contains(kinds, j.Kind) {
				say(where, "%s: %s has to be a %s", field, id, strings.Join(kinds, " or "))
			}
		}
		sets := func(id string) {
			if other, taken := setBy[id]; taken {
				say(where, "%s is already set by %s", id, other)
			}
			setBy[id] = c.ID
		}
		number := func(field string, f *Fact, positive bool) float64 {
			if f == nil {
				say(where, "%s is missing: write a null value when it's unknown", field)
				return 0
			}
			l.checkFact(where, field, f, say)
			if f.Value == nil {
				return 0
			}
			n, ok := f.Value.(float64)
			if !ok || positive && n <= 0 {
				say(where, "%s: %v doesn't work", field, f.Value)
			}
			if f.Basis == "" {
				say(where, "%s has no basis", field)
			}
			return n
		}
		for id, sign := range c.Mirror {
			if id != c.Input && !slices.Contains(c.Inputs, id) || math.Abs(sign) != 1 {
				say(where, "mirror: %s has to be one of its inputs, with 1 or -1", id)
			}
		}
		switch c.Type {
		case "linear":
			joint("input", c.Input)
			joint("output", c.Output)
			sets(c.Output)
			number("ratio", c.Ratio, false)
			if c.Offset != nil {
				number("offset", c.Offset, false)
			}
		case "crank-slider":
			joint("input", c.Input, "turn")
			joint("output", c.Output, "slide")
			sets(c.Output)
			if c.Rod != "" {
				joint("rod", c.Rod, "turn")
				sets(c.Rod)
			}
			r, rod := number("crank_radius", c.CrankRadius, true), number("rod_length", c.RodLength, true)
			number("phase", c.Phase, false)
			if c.CrankOffset != nil {
				number("crank_offset", c.CrankOffset, false)
			}
			if r > 0 && rod > 0 && rod <= r {
				say(where, "the rod is shorter than the crank's radius, so it can't turn")
			}
		case "planetary":
			for field, id := range map[string]string{"sun": c.Sun, "ring": c.Ring, "carrier": c.Carrier} {
				joint(field, id, "turn")
			}
			sun, ring := number("sun_teeth", c.SunTeeth, true), number("ring_teeth", c.RingTeeth, true)
			if c.Planet != "" {
				joint("planet", c.Planet, "turn")
			}
			if c.PlanetTeeth != nil {
				if planet := number("planet_teeth", c.PlanetTeeth, true); sun*ring*planet > 0 && math.Abs(sun+2*planet-ring) > 2 {
					say(where, "%v + 2 × %v teeth don't fit a ring of %v", sun, planet, ring)
				}
			}
		case "table":
			joint("input", c.Input)
			joint("output", c.Output)
			sets(c.Output)
			if c.Plus != "" {
				joint("plus", c.Plus)
			}
			if c.Phase != nil {
				number("phase", c.Phase, false)
			}
			points := c.Points
			if c.Like != "" {
				if points != nil {
					say(where, "it has points of its own, so drop like")
				}
				if points = tables[c.Like].Points; points == nil {
					say(where, "like: no table %q with points", c.Like)
					break
				}
			}
			if points == nil {
				say(where, "points is missing")
				break
			}
			if c.Every != nil && !around(points.Value, number("every", c.Every, true)) {
				say(where, "every: the points have to go from 0 to it, and end where they start")
			}
			if c.Like != "" {
				break
			}
			l.checkFact(where, "points", c.Points, say)
			if list, ok := c.Points.Value.([]any); c.Points.Value != nil && (!ok || !rising(list)) {
				say(where, "points: use two or more [input, output] pairs, with the input going up")
			}
		case "grid":
			if len(c.Inputs) != 2 {
				say(where, "inputs: a grid has two")
				break
			}
			joint("inputs", c.Inputs[0])
			joint("inputs", c.Inputs[1])
			joint("output", c.Output)
			sets(c.Output)
			if c.Points == nil {
				say(where, "points is missing")
				break
			}
			l.checkFact(where, "points", c.Points, say)
			if !isGrid(c.Points.Value) {
				say(where, "points: use {a, b, out}: two lists that go up, and a row for each of a with a number for each of b")
			}
		case "mean":
			for _, id := range c.Inputs {
				joint("inputs", id)
			}
			joint("output", c.Output)
			sets(c.Output)
			if len(c.Inputs) < 2 {
				say(where, "inputs: a mean needs two or more")
			}
		case "differential":
			for field, id := range map[string]string{"left": c.Left, "right": c.Right, "carrier": c.Carrier} {
				joint(field, id, "turn")
			}
			if c.Planet != "" {
				joint("planet", c.Planet, "turn")
				number("side_teeth", c.SideTeeth, true)
				number("planet_teeth", c.PlanetTeeth, true)
			}
		default:
			say(where, "type %q: use linear, crank-slider, planetary, differential, table, grid, or mean", c.Type)
		}
	}
}

func limitsMax(l *Limits) json.RawMessage {
	if l == nil {
		return nil
	}
	return l.Max
}

// around says whether a table can start over after `every`.
func around(points any, every float64) bool {
	list, _ := points.([]any)
	if !rising(list) {
		return false
	}
	first, last := list[0].([]any), list[len(list)-1].([]any)
	return first[0] == 0.0 && last[0] == every && first[1] == last[1]
}

// isGrid checks a table with two inputs.
func isGrid(value any) bool {
	grid, _ := value.(map[string]any)
	marks := func(key string) int {
		list, _ := grid[key].([]any)
		last := math.Inf(-1)
		for _, v := range list {
			x, ok := v.(float64)
			if !ok || x <= last {
				return 0
			}
			last = x
		}
		return len(list)
	}
	rows, columns := marks("a"), marks("b")
	out, _ := grid["out"].([]any)
	if rows < 2 || columns < 2 || len(out) != rows {
		return false
	}
	for _, row := range out {
		list, _ := row.([]any)
		if len(list) != columns {
			return false
		}
		for _, v := range list {
			if _, ok := v.(float64); !ok {
				return false
			}
		}
	}
	return true
}

func rising(points []any) bool {
	last := math.Inf(-1)
	for _, p := range points {
		pair, ok := p.([]any)
		if !ok || len(pair) != 2 {
			return false
		}
		x, okX := pair[0].(float64)
		_, okY := pair[1].(float64)
		if !okX || !okY || x <= last {
			return false
		}
		last = x
	}
	return len(points) > 1
}

func (l *List) checkJoint(where string, p Part, j Joint, seen map[string]string, say sayer) {
	unit, ok := jointUnits[j.Kind]
	if !ok {
		say(where, "joint %q: use turn, slide, screw, ball, shrink, path, flex, or fixed", j.Kind)
		return
	}
	for _, id := range []string{j.To, j.AlsoTo} {
		if id != "" && seen[id] == "" {
			say(where, "it's attached to %q, which doesn't exist", id)
		}
	}
	if j.To == p.ID {
		say(where, "it's attached to itself")
	}
	if j.Node != "" && len(j.Nodes) > 0 {
		say(where, "use node for one, or nodes for several equal pieces")
	}
	for _, node := range j.Moves() {
		if !slices.Contains(p.Nodes, node) {
			say(where, "node %q isn't among the part's nodes", node)
		}
	}
	if len(j.Moves()) == 0 && len(p.Nodes) > 0 && unit != "" {
		say(where, "the part is modeled, so name the node that moves")
	}
	if j.Pivot != nil {
		l.checkFact(where, "pivot", j.Pivot, say)
		if len(p.Nodes) > 0 {
			say(where, "the part is modeled, so its node's origin is the pivot: drop this one")
		}
		if _, ok := triple(j.Pivot.Value); j.Pivot.Value != nil && !ok {
			say(where, "pivot: use [x, y, z] in meters")
		}
		if j.Pivot.Value != nil && j.Pivot.Basis == "" {
			say(where, "pivot has no basis")
		}
	}
	if unit == "" {
		return
	}
	switch {
	case j.Axis == nil:
		if j.Kind != "ball" {
			say(where, "axis is missing: write a null value when it's unknown")
		}
	default:
		l.checkFact(where, "axis", j.Axis, say)
		if j.Axis.Value == nil {
			break
		}
		v, ok := triple(j.Axis.Value)
		if !ok || math.Abs(math.Hypot(math.Hypot(v[0], v[1]), v[2])-1) > 0.01 {
			say(where, "axis: use [x, y, z], one unit long")
		}
		if j.Axis.Basis == "" {
			say(where, "axis has no basis")
		}
	}
	if j.Kind == "screw" {
		if j.Pitch == nil {
			say(where, "pitch_mm is missing: write a null value when it's unknown")
		} else {
			l.checkFact(where, "pitch_mm", j.Pitch, say)
			if pitch, ok := j.Pitch.Value.(float64); ok && pitch < 0 && !strings.Contains(strings.ToLower(j.Pitch.Why), "left-hand") {
				say(where, "pitch_mm is below 0: only a left-hand thread has that, and then why says so")
			}
		}
	}
	if j.Kind == "path" {
		l.checkPath(where, j, say)
	} else if j.Path != nil {
		say(where, "path is only for a chain's links")
	}
	if j.Kind == "shrink" {
		if j.Full == nil {
			say(where, "full_mm is missing: how thick it is when new")
		} else {
			l.checkFact(where, "full_mm", j.Full, say)
			full, _ := j.Full.Value.(float64)
			if high, state := Bound(limitsMax(j.Limits)); full <= 0 || state == "known" && high > full {
				say(where, "full_mm: it can't lose more than it has")
			}
		}
	} else if j.Full != nil {
		say(where, "full_mm is only for what shrinks")
	}
	if j.Limits == nil {
		say(where, "limits is missing: leave out only min or max when there's none")
		return
	}
	if j.Limits.Unit != unit {
		say(where, "limits: a %s is in %s", j.Kind, unit)
	}
	low, lowState := Bound(j.Limits.Min)
	high, highState := Bound(j.Limits.Max)
	if lowState == "bad" || highState == "bad" {
		say(where, "limits: min and max are numbers or null")
	}
	if lowState == "known" && highState == "known" && low >= high {
		say(where, "limits: min isn't below max")
	}
	if lowState != "unknown" || highState != "unknown" {
		l.checkFact(where, "limits", &Fact{Value: "set", Source: j.Limits.Source, Basis: j.Limits.Basis, Why: j.Limits.Why}, say)
		if j.Limits.Basis == "" {
			say(where, "limits has no basis")
		}
	}
}

// checkPath holds a chain to its line: as long as all its links together, so that it closes.
func (l *List) checkPath(where string, j Joint, say sayer) {
	if j.Path == nil || j.Pitch == nil {
		say(where, "a path needs path, the closed line in mm, and pitch_mm, from one link to the next")
		return
	}
	l.checkFact(where, "path", j.Path, say)
	l.checkFact(where, "pitch_mm", j.Pitch, say)
	list, _ := j.Path.Value.([]any)
	pitch, _ := j.Pitch.Value.(float64)
	if len(list) < 3 || pitch <= 0 {
		say(where, "path: use three or more [x, y, z] in mm, and a pitch above 0")
		return
	}
	long := 0.0
	last, ok := triple(list[len(list)-1])
	if !ok {
		say(where, "path: use [x, y, z] in mm")
		return
	}
	for _, p := range list {
		at, ok := triple(p)
		if !ok {
			say(where, "path: use [x, y, z] in mm")
			return
		}
		long += math.Hypot(math.Hypot(at[0]-last[0], at[1]-last[1]), at[2]-last[2])
		last = at
	}
	if n := float64(len(j.Moves())); n > 0 && math.Abs(long-n*pitch) > 0.002*long {
		say(where, "the path is %.1f mm long, but %v links of %v mm are %.1f", long, n, pitch, n*pitch)
	}
}

func (l *List) checkRemoval(say sayer) {
	parts := map[string]Part{}
	for _, p := range l.parts() {
		parts[p.ID] = p
	}
	for _, p := range l.parts() {
		if p.Removal == nil {
			continue
		}
		where := p.ID + " removal"
		r := p.Removal
		l.checkSource(where, "removal", r.Source, say)
		for _, id := range r.After {
			if _, ok := parts[id]; !ok {
				say(where, "after: part %q doesn't exist", id)
			}
		}
		for _, id := range r.Undo {
			if _, ok := parts[id]; !ok {
				say(where, "undo: part %q doesn't exist", id)
			}
		}
		if r.Out != nil && len(r.Out) != 3 {
			say(where, "out: use [x, y, z] in meters")
		}
	}
	const visiting, done = 1, 2
	state := map[string]int{}
	var walk func(id string)
	walk = func(id string) {
		state[id] = visiting
		if r := parts[id].Removal; r != nil {
			for _, before := range r.After {
				switch state[before] {
				case visiting:
					say(id+" removal", "it waits for %s, which waits for it", before)
				case 0:
					walk(before)
				}
			}
		}
		state[id] = done
	}
	for _, p := range l.parts() {
		if state[p.ID] == 0 {
			walk(p.ID)
		}
	}
}
