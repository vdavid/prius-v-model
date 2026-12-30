// Package scan reads a phone scan (an OBJ with a texture), puts it into the car's axes by picked points, and measures in it.
// Lengths are millimeters. The scan's own frame is "raw"; the aligned one is AGENTS.md's: x to the car's left, y up, z to its front.
package scan

import (
	"bufio"
	"errors"
	"fmt"
	"image"
	_ "image/jpeg"
	_ "image/png"
	"io"
	"math"
	"os"
	"strconv"
	"strings"
)

type Vec [3]float64

func (a Vec) Add(b Vec) Vec       { return Vec{a[0] + b[0], a[1] + b[1], a[2] + b[2]} }
func (a Vec) Sub(b Vec) Vec       { return Vec{a[0] - b[0], a[1] - b[1], a[2] - b[2]} }
func (a Vec) Times(k float64) Vec { return Vec{a[0] * k, a[1] * k, a[2] * k} }
func (a Vec) Dot(b Vec) float64   { return a[0]*b[0] + a[1]*b[1] + a[2]*b[2] }
func (a Vec) Length() float64     { return math.Sqrt(a.Dot(a)) }
func (a Vec) Cross(b Vec) Vec {
	return Vec{a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]}
}

// Mesh is a scan's triangles. Each corner is an index into Points and one into UV (-1 without a texture).
type Mesh struct {
	Points  []Vec
	UV      [][2]float64
	Corners [][3][2]int
	Texture image.Image
}

// Read reads an OBJ. unit is how many millimeters one of its units is: 1,000 for meters. Only v, vt, and f lines count:
// a scan is somebody else's file, so nothing in it can name another file to open.
func Read(r io.Reader, unit float64) (*Mesh, error) {
	mesh := &Mesh{}
	lines := bufio.NewScanner(r)
	lines.Buffer(nil, 1<<20)
	for n := 1; lines.Scan(); n++ {
		words := strings.Fields(lines.Text())
		if len(words) == 0 {
			continue
		}
		var err error
		switch words[0] {
		case "v":
			var v []float64
			if v, err = numbers(words[1:], 3); err == nil {
				mesh.Points = append(mesh.Points, Vec{v[0] * unit, v[1] * unit, v[2] * unit})
			}
		case "vt":
			var v []float64
			if v, err = numbers(words[1:], 2); err == nil {
				mesh.UV = append(mesh.UV, [2]float64{v[0], v[1]})
			}
		case "f":
			err = mesh.face(words[1:])
		}
		if err != nil {
			return nil, fmt.Errorf("line %d: %w", n, err)
		}
	}
	if len(mesh.Corners) == 0 {
		return nil, errors.New("no triangles")
	}
	return mesh, lines.Err()
}

func numbers(words []string, n int) ([]float64, error) {
	if len(words) < n {
		return nil, errors.New("too few numbers")
	}
	out := make([]float64, n)
	for i := range out {
		v, err := strconv.ParseFloat(words[i], 64)
		if err != nil || math.IsNaN(v) || math.IsInf(v, 0) {
			return nil, fmt.Errorf("bad number %q", words[i])
		}
		out[i] = v
	}
	return out, nil
}

func (m *Mesh) face(words []string) error {
	corners := make([][2]int, len(words))
	for i, word := range words {
		parts := strings.Split(word, "/")
		corner := [2]int{-1, -1}
		for k, count := range []int{len(m.Points), len(m.UV)} {
			if k >= len(parts) || parts[k] == "" {
				continue
			}
			index, err := strconv.Atoi(parts[k])
			if index < 0 {
				index += count + 1
			}
			if err != nil || index < 1 || index > count {
				return fmt.Errorf("bad corner %q", word)
			}
			corner[k] = index - 1
		}
		if corner[0] < 0 {
			return fmt.Errorf("bad corner %q", word)
		}
		corners[i] = corner
	}
	for i := 2; i < len(corners); i++ {
		m.Corners = append(m.Corners, [3][2]int{corners[0], corners[i-1], corners[i]})
	}
	return nil
}

// Open reads the OBJ and, if there is one, its texture.
func Open(obj, texture string, unit float64) (*Mesh, error) {
	file, err := os.Open(obj)
	if err != nil {
		return nil, err
	}
	defer file.Close()
	mesh, err := Read(file, unit)
	if err != nil {
		return nil, fmt.Errorf("%s: %w", obj, err)
	}
	if texture == "" {
		return mesh, nil
	}
	picture, err := os.Open(texture)
	if err != nil {
		return nil, err
	}
	defer picture.Close()
	if mesh.Texture, _, err = image.Decode(bufio.NewReader(picture)); err != nil {
		return nil, fmt.Errorf("%s: %w", texture, err)
	}
	return mesh, nil
}
