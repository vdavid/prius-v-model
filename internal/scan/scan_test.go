package scan

import (
	"math"
	"strings"
	"testing"
)

func near(t *testing.T, what string, got, want, off float64) {
	t.Helper()
	if math.Abs(got-want) > off {
		t.Errorf("%s: got %.3f, want %.3f", what, got, want)
	}
}

func TestReadRefusesBadFiles(t *testing.T) {
	for name, text := range map[string]string{
		"no triangles": "v 0 0 0\n", "corner out of range": "v 0 0 0\nf 1 2 3\n", "not a number": "v 0 x 0\n", "nan": "v 0 NaN 0\n",
	} {
		if _, err := Read(strings.NewReader(text), 1); err == nil {
			t.Error(name, "was read")
		}
	}
}

func TestPickSeesTheTopSurface(t *testing.T) {
	// Two squares over each other, in meters.
	mesh, err := Read(strings.NewReader("v 0 0 0\nv 1 0 0\nv 1 0 1\nv 0 0 1\nv 0 .5 0\nv 1 .5 0\nv 1 .5 1\nv 0 .5 1\nf 1 2 3 4\nf 5 6 7 8\n"), 1000)
	if err != nil {
		t.Fatal(err)
	}
	pose := Pose{Scale: 1, Turn: turn(Vec{})}
	top, _ := ViewOf("top")
	hit, err := mesh.Pick(pose, top, Everything(), 300, 600)
	if err != nil {
		t.Fatal(err)
	}
	near(t, "height", hit.At[1], 500, 1e-6)
	box := Everything()
	box[1][1] = 100
	if hit, err = mesh.Pick(pose, top, box, 300, 600); err != nil {
		t.Fatal(err)
	}
	near(t, "height below the box's lid", hit.At[1], 0, 1e-6)
	near(t, "x", hit.At[0], 300, 1e-6)
	near(t, "z", hit.At[2], 600, 1e-6)
}

// A made-up bay, turned and shifted as a phone would leave it.
var bay = map[string]Vec{
	"l1": {600, 800, 400}, "r1": {-600, 800, 400}, "l2": {700, 850, -100}, "r2": {-700, 850, -100},
	"front": {0, 700, 800}, "a": {200, 790, 300}, "b": {450, 780, 310}, "c": {210, 750, 520}, "d": {440, 760, 530}, "e": {340, 880, 170}, "f": {-90, 850, 250}, "g": {-250, 840, 150},
}

func made(tilt float64) *Setup {
	phone := Pose{Scale: 1.02, Turn: turn(Vec{tilt, 7, 0.5}), Shift: Vec{90, -30, 250}}
	s := &Setup{Scale: 1 / 1.02, Points: map[string]Vec{}}
	for name, p := range bay {
		s.Points[name] = phone.Apply(p)
	}
	zero, high := 800.0, 700.0
	s.Rules = []Rule{
		{Pair: []string{"l1", "r1"}, Sigma: 3}, {Pair: []string{"l2", "r2"}, Sigma: 3},
		{Point: "front", At: [3]*float64{nil, &high, &zero}, Sigma: 3},
	}
	return s
}

func TestAlignFindsTheCar(t *testing.T) {
	s := made(0)
	pose, _, err := s.Align()
	if err != nil {
		t.Fatal(err)
	}
	for name, want := range bay {
		got := pose.Apply(s.Points[name])
		if off := got.Sub(want).Length(); off > 5 {
			t.Errorf("%s is off by %.1f mm", name, off)
		}
		if back := pose.Raw(got).Sub(s.Points[name]).Length(); back > 1e-6 {
			t.Errorf("Raw doesn't undo Apply: %g", back)
		}
	}
}

// Left and right pairs say nothing about pitch. It once drifted by 8 degrees on a real scan.
func TestAlignKeepsThePhonesUp(t *testing.T) {
	s := made(0)
	s.Rules = s.Rules[:2]
	pose, _, err := s.Align()
	if err != nil {
		t.Fatal(err)
	}
	pitch := math.Asin(pose.Turn[2][1]) * 180 / math.Pi
	near(t, "pitch", pitch, 0, 0.5)
}

func TestScales(t *testing.T) {
	s := made(0)
	s.Known = []Known{{From: "l1", To: "r1", MM: 1200, Sigma: 5}, {From: "a", To: "b", MM: bay["a"].Sub(bay["b"]).Length(), Sigma: 1}}
	_, factor, sigma, err := s.Scales(3)
	if err != nil {
		t.Fatal(err)
	}
	near(t, "factor", factor, 1/1.02, 1e-6)
	if sigma <= 0 || sigma > 0.01 {
		t.Errorf("sigma is %g", sigma)
	}
}

func TestCircle(t *testing.T) {
	var places [][2]float64
	for _, angle := range []float64{0.2, 0.6, 1.1, 1.9} { // Only part of the way around
		places = append(places, [2]float64{40 + 30*math.Cos(angle), -10 + 30*math.Sin(angle)})
	}
	a, b, radius, miss, err := Circle(places)
	if err != nil {
		t.Fatal(err)
	}
	near(t, "a", a, 40, 0.01)
	near(t, "b", b, -10, 0.01)
	near(t, "radius", radius, 30, 0.01)
	near(t, "miss", miss, 0, 0.01)
}

func TestCompareFindsWhatMoved(t *testing.T) {
	s := &Setup{Points: map[string]Vec{}}
	pose := Pose{Scale: 1, Turn: turn(Vec{})}
	photo := Photo{Size: Vec2{1600, 1000}, Pixels: map[string]Vec2{}, Same: []string{"a", "b", "c", "d", "e", "f"}}
	// Straight from the front, 1.5 m away: x to the right, y up.
	for name, p := range bay {
		s.Points[name] = p
		if name == "g" {
			p = p.Add(Vec{40, -20, 0})
		}
		depth := 1700 - p[2]
		photo.Pixels[name] = Vec2{800 + (p[0]-100)*1200/depth, 500 - (p[1]-900)*1200/depth}
	}
	shifts, err := s.Compare(photo, pose)
	if err != nil {
		t.Fatal(err)
	}
	for _, one := range shifts {
		right, up := 0.0, 0.0
		if one.Name == "g" {
			right, up = 40, -20
		}
		near(t, one.Name+" right", one.Right, right, 1)
		near(t, one.Name+" up", one.Up, up, 1)
	}
}
