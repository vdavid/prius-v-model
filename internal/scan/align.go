package scan

import (
	"errors"
	"fmt"
	"math"
	"sort"
)

// Setup is scans/<id>.json: numbers that we read off a scan, and no part of the scan itself.
type Setup struct {
	Source  string  `json:"source"`
	OBJ     string  `json:"obj"`
	Texture string  `json:"texture"`
	Unit    float64 `json:"unit_mm"`
	// Scale is what the scan's lengths are multiplied by, decided by a person after `scale`.
	Scale     float64 `json:"scale"`
	ScaleNote string  `json:"scale_note"`
	// Start turns the scan roughly into the car's axes (degrees around raw x, then y, then z), so that the first views make sense.
	Start  Vec              `json:"start_degrees"`
	Known  []Known          `json:"known_lengths"`
	Rules  []Rule           `json:"rules"`
	Points map[string]Vec   `json:"raw_points"`
	Photos map[string]Photo `json:"photos,omitempty"`
}

// Known is a length whose real size a source gives.
type Known struct {
	From  string  `json:"from"`
	To    string  `json:"to"`
	MM    float64 `json:"mm"`
	Sigma float64 `json:"sigma"`
	Why   string  `json:"why"`
}

// Rule is something true in the real car that the alignment must meet. One of:
//   - Point and At: this point is there. A null leaves that axis open.
//   - Pair: a left and a right point that mirror each other across the car's middle (x = 0).
//   - Level: these points share one value on Axis ("x", "y", or "z").
type Rule struct {
	Point string      `json:"point,omitempty"`
	At    [3]*float64 `json:"at,omitzero"`
	Pair  []string    `json:"pair,omitempty"`
	Level []string    `json:"level,omitempty"`
	Axis  string      `json:"axis,omitempty"`
	Sigma float64     `json:"sigma"`
	Why   string      `json:"why"`
}

// Pose moves raw points into the car's axes: scale, turn, then shift.
type Pose struct {
	Scale float64
	Turn  [3]Vec
	Shift Vec
}

func (p Pose) Apply(v Vec) Vec {
	v = v.Times(p.Scale)
	return Vec{p.Turn[0].Dot(v), p.Turn[1].Dot(v), p.Turn[2].Dot(v)}.Add(p.Shift)
}

// Raw is Apply's inverse.
func (p Pose) Raw(v Vec) Vec {
	v = v.Sub(p.Shift)
	return p.Turn[0].Times(v[0]).Add(p.Turn[1].Times(v[1])).Add(p.Turn[2].Times(v[2])).Times(1 / p.Scale)
}

func turn(degrees Vec) [3]Vec {
	rows := [3]Vec{{1, 0, 0}, {0, 1, 0}, {0, 0, 1}}
	for axis, angle := range degrees {
		s, c := math.Sincos(angle * math.Pi / 180)
		a, b := (axis+1)%3, (axis+2)%3
		rows[a], rows[b] = rows[a].Times(c).Sub(rows[b].Times(s)), rows[a].Times(s).Add(rows[b].Times(c))
	}
	return rows
}

func times(a, b [3]Vec) (out [3]Vec) {
	for i := range 3 {
		out[i] = b[0].Times(a[i][0]).Add(b[1].Times(a[i][1])).Add(b[2].Times(a[i][2]))
	}
	return out
}

// Miss is how far a rule is from being met.
type Miss struct {
	Rule  Rule
	MM    []float64
	Worst float64
}

func (s *Setup) residuals(rule Rule, pose Pose) ([]float64, error) {
	at := func(name string) (Vec, error) {
		raw, ok := s.Points[name]
		if !ok {
			return Vec{}, fmt.Errorf("no point %q", name)
		}
		return pose.Apply(raw), nil
	}
	switch {
	case rule.Point != "":
		p, err := at(rule.Point)
		var out []float64
		for k, want := range rule.At {
			if want != nil {
				out = append(out, p[k]-*want)
			}
		}
		return out, err
	case len(rule.Pair) == 2:
		l, err := at(rule.Pair[0])
		if err != nil {
			return nil, err
		}
		r, err := at(rule.Pair[1])
		return []float64{(l[0] + r[0]) / 2, l[1] - r[1], l[2] - r[2]}, err
	case len(rule.Level) > 1 && len(rule.Axis) == 1 && rule.Axis >= "x" && rule.Axis <= "z":
		var out []float64
		mean := 0.0
		for _, name := range rule.Level {
			p, err := at(name)
			if err != nil {
				return nil, err
			}
			out = append(out, p[rule.Axis[0]-'x'])
			mean += p[rule.Axis[0]-'x'] / float64(len(rule.Level))
		}
		for i := range out {
			out[i] -= mean
		}
		return out, nil
	}
	return nil, errors.New("a rule needs a point, a pair, or a level with an axis")
}

// How far the scan's up may be from the car's: the phone's own error, a sloping yard, and a car that sits lower at one end.
const gravityDegrees = 2

// Align finds the turn and shift that meet the rules best. What no rule decides stays as Start has it. Scale is never fitted here:
// it has its own evidence, in Known.
func (s *Setup) Align() (Pose, []Miss, error) {
	if s.Scale == 0 {
		s.Scale = 1
	}
	pose := Pose{Scale: s.Scale, Turn: turn(s.Start)}
	start := pose.Turn
	all := func(p Pose) ([]float64, error) {
		// A phone knows which way is down, so the scan's own "up" counts too, as good as gravityDegrees. Without it, left and right
		// pairs leave the pitch free, and it drifts by many degrees.
		var out []float64
		for _, k := range []int{0, 2} {
			out = append(out, start[1].Dot(p.Turn[k])*180/math.Pi/gravityDegrees)
		}
		for _, rule := range s.Rules {
			if rule.Sigma <= 0 {
				return nil, errors.New("a rule needs a sigma")
			}
			r, err := s.residuals(rule, p)
			if err != nil {
				return nil, err
			}
			for _, v := range r {
				out = append(out, v/rule.Sigma)
			}
		}
		return out, nil
	}
	moved := func(p Pose, k int, by float64) Pose {
		if k < 3 {
			var d Vec
			d[k] = by
			t := turn(d)
			p.Turn = times(t, p.Turn)
			p.Shift = Vec{t[0].Dot(p.Shift), t[1].Dot(p.Shift), t[2].Dot(p.Shift)}
		} else {
			p.Shift[k-3] += by
		}
		return p
	}
	for range 60 {
		r, err := all(pose)
		if err != nil {
			return pose, nil, err
		}
		// Gauss-Newton, with a whisper of damping so that what no rule decides stays put.
		a := make([][]float64, 6)
		for i := range a {
			a[i] = make([]float64, 7)
		}
		var slope [6][]float64
		const step = 1e-3
		for k := range 6 {
			near, _ := all(moved(pose, k, step))
			slope[k] = make([]float64, len(r))
			for i := range r {
				slope[k][i] = (near[i] - r[i]) / step
			}
		}
		for i := range 6 {
			for j := range 6 {
				for n := range r {
					a[i][j] += slope[i][n] * slope[j][n]
				}
			}
			for n := range r {
				a[i][6] -= slope[i][n] * r[n]
			}
			a[i][i] += 1e-6
		}
		change := eliminate(a)
		size := 0.0
		for k, by := range change {
			pose = moved(pose, k, by)
			size += math.Abs(by)
		}
		if size < 1e-7 {
			break
		}
	}
	var misses []Miss
	for _, rule := range s.Rules {
		r, err := s.residuals(rule, pose)
		if err != nil {
			return pose, nil, err
		}
		miss := Miss{Rule: rule, MM: r}
		for _, v := range r {
			miss.Worst = max(miss.Worst, math.Abs(v)/rule.Sigma)
		}
		misses = append(misses, miss)
	}
	return pose, misses, nil
}

// Scaled is what the known lengths say about the scan's scale.
type Scaled struct {
	Known  Known
	Raw    float64 // As scanned
	Factor float64 // What the scan has to be multiplied by
	Error  float64
}

// Scales compares each known length with the scan's, and gives the weighted factor. pick is how far off one picked point may be, in mm.
// The error is the larger of what the picks explain and what the lengths' own scatter shows.
func (s *Setup) Scales(pick float64) (list []Scaled, factor, sigma float64, err error) {
	var sum, weight float64
	for _, known := range s.Known {
		a, ok1 := s.Points[known.From]
		b, ok2 := s.Points[known.To]
		if !ok1 || !ok2 {
			return nil, 0, 0, fmt.Errorf("no points %q and %q", known.From, known.To)
		}
		raw := a.Sub(b).Length()
		f := known.MM / raw
		e := f * math.Hypot(known.Sigma/known.MM, pick*math.Sqrt2/raw)
		list = append(list, Scaled{known, raw, f, e})
		sum += f / (e * e)
		weight += 1 / (e * e)
	}
	if len(list) == 0 {
		return nil, 0, 0, errors.New("no known lengths")
	}
	factor = sum / weight
	chi := 0.0
	for _, one := range list {
		chi += math.Pow((one.Factor-factor)/one.Error, 2)
	}
	sigma = math.Sqrt(1 / weight)
	if len(list) > 1 {
		sigma *= math.Sqrt(max(1, chi/float64(len(list)-1)))
	}
	sort.Slice(list, func(i, j int) bool { return list[i].Error < list[j].Error })
	return list, factor, sigma, nil
}
