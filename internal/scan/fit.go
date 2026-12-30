package scan

import (
	"errors"
	"fmt"
	"math"
	"slices"
)

// Circle fits one through places in a view (as its ruler shows them): a cap, a hole, a wheel arch. miss is the mean distance from it.
func Circle(places [][2]float64) (a, b, radius, miss float64, err error) {
	if len(places) < 3 {
		return 0, 0, 0, 0, errors.New("a circle needs three places or more")
	}
	for _, p := range places {
		a += p[0] / float64(len(places))
		b += p[1] / float64(len(places))
	}
	far := 0.0
	for _, p := range places {
		far = max(far, math.Hypot(p[0]-a, p[1]-b))
	}
	guess := []float64{a, b, far}
	at := func(v []float64) []float64 {
		out := make([]float64, len(places))
		for i, p := range places {
			out[i] = math.Hypot(p[0]-v[0], p[1]-v[1]) - v[2]
		}
		return out
	}
	v := least(guess, []float64{1e-3, 1e-3, 1e-3}, at)
	for _, r := range at(v) {
		miss += math.Abs(r) / float64(len(places))
	}
	return v[0], v[1], v[2], miss, nil
}

// Photo is a picture, often of another car, with points of the scan found in it.
type Photo struct {
	File string `json:"file"`
	Size Vec2   `json:"size"`
	// Same are the points that hold the camera: on parts that both cars surely share.
	Same   []string        `json:"same"`
	Pixels map[string]Vec2 `json:"pixels"`
	Note   string          `json:"note"`
}

type Vec2 [2]float64

// Shift is how far a point of the photo's car is from the scan's, across the line of sight. Along it, one photo can't tell.
type Shift struct {
	Name      string
	Same      bool
	Right, Up float64 // mm, as the photo shows it
}

// Compare places the photo's camera by the shared points, then says where the others are in the photo's car.
func (s *Setup) Compare(photo Photo, pose Pose) ([]Shift, error) {
	if len(photo.Same) < 6 {
		return nil, errors.New("the camera needs six shared points or more, on different heights")
	}
	see := func(camera []float64, p Vec) (x, y, depth float64) {
		sy, cy := math.Sincos(camera[3])
		sp, cp := math.Sincos(camera[4])
		sr, cr := math.Sincos(camera[5])
		// Yaw 0 looks to the car's rear (-z), and a positive pitch looks down.
		ahead := Vec{sy * cp, -sp, -cy * cp}
		right := Vec{cy, 0, sy}
		up := right.Cross(ahead)
		d := p.Sub(Vec{camera[0], camera[1], camera[2]})
		depth = d.Dot(ahead)
		u, v := d.Dot(right), d.Dot(up)
		f := camera[6] * photo.Size[0] / depth
		return photo.Size[0]/2 + (u*cr-v*sr)*f, photo.Size[1]/2 - (u*sr+v*cr)*f, depth
	}
	point := func(name string) (Vec, Vec2, error) {
		raw, ok := s.Points[name]
		pixel, ok2 := photo.Pixels[name]
		if !ok || !ok2 {
			return Vec{}, pixel, fmt.Errorf("%q needs a point in the scan and a pixel in the photo", name)
		}
		return pose.Apply(raw), pixel, nil
	}
	var places []Vec
	var pixels []Vec2
	var middle Vec
	for _, name := range photo.Same {
		p, pixel, err := point(name)
		if err != nil {
			return nil, err
		}
		places, pixels = append(places, p), append(pixels, pixel)
		middle = middle.Add(p.Times(1 / float64(len(photo.Same))))
	}
	miss := func(camera []float64) []float64 {
		var out []float64
		for i, p := range places {
			x, y, depth := see(camera, p)
			if depth < 50 {
				x, y = 1e5, 1e5
			}
			out = append(out, x-pixels[i][0], y-pixels[i][1])
		}
		return out
	}
	total := func(r []float64) (sum float64) {
		for _, v := range r {
			sum += v * v
		}
		return sum
	}
	var best []float64
	for _, pitch := range []float64{0.4, 0.8, 1.2} {
		for _, yaw := range []float64{-0.5, 0, 0.5} {
			const away = 1400
			start := []float64{middle[0] - away*math.Sin(yaw)*math.Cos(pitch), middle[1] + away*math.Sin(pitch), middle[2] + away*math.Cos(yaw)*math.Cos(pitch), yaw, pitch, 0, 0.8}
			camera := least(start, []float64{0.1, 0.1, 0.1, 1e-5, 1e-5, 1e-5, 1e-5}, miss)
			if best == nil || total(miss(camera)) < total(miss(best)) {
				best = camera
			}
		}
	}
	var out []Shift
	for name := range photo.Pixels {
		p, pixel, err := point(name)
		if err != nil {
			return nil, err
		}
		x, y, depth := see(best, p)
		mm := depth / (best[6] * photo.Size[0])
		out = append(out, Shift{name, slices.Contains(photo.Same, name), (pixel[0] - x) * mm, (y - pixel[1]) * mm})
	}
	slices.SortFunc(out, func(a, b Shift) int {
		if a.Same != b.Same {
			if a.Same {
				return -1
			}
			return 1
		}
		return slices.Compare([]rune(a.Name), []rune(b.Name))
	})
	return out, nil
}

// least is Levenberg-Marquardt with slopes from small steps.
func least(v, step []float64, miss func([]float64) []float64) []float64 {
	v = slices.Clone(v)
	n := len(v)
	r := miss(v)
	sum := func(r []float64) (s float64) {
		for _, x := range r {
			s += x * x
		}
		return s
	}
	damp := 1e-3
	for range 300 {
		slope := make([][]float64, n)
		for k := range n {
			moved := slices.Clone(v)
			moved[k] += step[k]
			slope[k] = miss(moved)
			for i := range r {
				slope[k][i] = (slope[k][i] - r[i]) / step[k]
			}
		}
		a := make([][]float64, n)
		for i := range n {
			a[i] = make([]float64, n+1)
			for j := range n {
				for m := range r {
					a[i][j] += slope[i][m] * slope[j][m]
				}
			}
			for m := range r {
				a[i][n] -= slope[i][m] * r[m]
			}
			a[i][i] *= 1 + damp
			a[i][i] += 1e-12
		}
		by := eliminate(a)
		next := slices.Clone(v)
		for k := range n {
			next[k] += by[k]
		}
		if after := miss(next); sum(after) < sum(r) {
			done := sum(r)-sum(after) < 1e-9*(1+sum(r))
			v, r, damp = next, after, damp/3
			if done {
				break
			}
		} else if damp *= 5; damp > 1e12 {
			break
		}
	}
	return v
}

// eliminate solves n equations, given as rows of n factors and the right side.
func eliminate(a [][]float64) []float64 {
	n := len(a)
	for i := range n {
		best := i
		for r := i; r < n; r++ {
			if math.Abs(a[r][i]) > math.Abs(a[best][i]) {
				best = r
			}
		}
		a[i], a[best] = a[best], a[i]
		for r := range n {
			if r != i {
				f := a[r][i] / a[i][i]
				for c := i; c <= n; c++ {
					a[r][c] -= f * a[i][c]
				}
			}
		}
	}
	out := make([]float64, n)
	for i := range n {
		out[i] = a[i][n] / a[i][i]
	}
	return out
}
