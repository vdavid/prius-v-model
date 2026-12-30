package scan

import (
	"fmt"
	"image"
	"image/color"
	"math"
	"strconv"
	"strings"
)

// View is a drawing without perspective: a straight look along one direction, where every pixel is the same number of millimeters.
type View struct {
	Right, Up, Toward Vec // Toward points at whoever looks
	Names             [2]string
}

// Views by name. "yaw,pitch" in degrees works too: 0,0 looks at the front, 90,0 at the car's left side, and 0,90 down from above.
func ViewOf(name string) (View, error) {
	x, y, z := Vec{1, 0, 0}, Vec{0, 1, 0}, Vec{0, 0, 1}
	switch name {
	case "top": // The front of the car at the bottom, as someone stands before an open hood
		return View{x, z.Times(-1), y, [2]string{"x", "z"}}, nil
	case "front":
		return View{x, y, z, [2]string{"x", "y"}}, nil
	case "rear":
		return View{x.Times(-1), y, z.Times(-1), [2]string{"x", "y"}}, nil
	case "left":
		return View{z.Times(-1), y, x, [2]string{"z", "y"}}, nil
	case "right":
		return View{z, y, x.Times(-1), [2]string{"z", "y"}}, nil
	}
	a, b, ok := strings.Cut(name, ",")
	yaw, err1 := strconv.ParseFloat(a, 64)
	pitch, err2 := strconv.ParseFloat(b, 64)
	if !ok || err1 != nil || err2 != nil {
		return View{}, fmt.Errorf("no view %q: top, front, rear, left, right, or yaw,pitch", name)
	}
	sy, cy := math.Sincos(yaw * math.Pi / 180)
	sp, cp := math.Sincos(pitch * math.Pi / 180)
	right, toward := Vec{cy, 0, -sy}, Vec{sy * cp, sp, cy * cp}
	return View{Right: right, Up: toward.Cross(right), Toward: toward}, nil
}

// Box is what to draw or measure: [axis][low, high]. A narrow one cuts a slice, or takes away what's in front.
type Box [3][2]float64

func Everything() Box {
	inf := math.Inf(1)
	return Box{{-inf, inf}, {-inf, inf}, {-inf, inf}}
}

func (b Box) Has(p Vec) bool {
	for k := range 3 {
		if p[k] < b[k][0] || p[k] > b[k][1] {
			return false
		}
	}
	return true
}

// Options for Draw.
type Options struct {
	MM    float64 // Millimeters per pixel
	Box   Box
	Shade bool // Gray by shape instead of the texture: it shows edges that a dark part's photo hides
	Grid  float64
	Marks map[string]Vec
}

type triangle struct {
	at     [3][3]float64 // Right, up, toward
	uv     [3][2]float64
	bright float64
}

func (m *Mesh) triangles(pose Pose, view View, box Box, each func(triangle)) {
	points := make([]Vec, len(m.Points))
	in := make([]bool, len(m.Points))
	for i, p := range m.Points {
		points[i] = pose.Apply(p)
		in[i] = box.Has(points[i])
	}
	light := view.Toward.Add(view.Up.Times(0.5)).Sub(view.Right.Times(0.4))
	light = light.Times(1 / light.Length())
	for _, c := range m.Corners {
		if !in[c[0][0]] || !in[c[1][0]] || !in[c[2][0]] {
			continue
		}
		var t triangle
		a, b, d := points[c[0][0]], points[c[1][0]], points[c[2][0]]
		n := b.Sub(a).Cross(d.Sub(a))
		if l := n.Length(); l > 0 {
			t.bright = math.Abs(n.Dot(light)) / l
		}
		for k := range 3 {
			p := points[c[k][0]]
			t.at[k] = [3]float64{p.Dot(view.Right), p.Dot(view.Up), p.Dot(view.Toward)}
			if c[k][1] >= 0 {
				t.uv[k] = m.UV[c[k][1]]
			}
		}
		each(t)
	}
}

// weights are the barycentric ones of (x, y), and whether it's inside.
func (t *triangle) weights(x, y float64) ([3]float64, bool) {
	a, b, c := t.at[0], t.at[1], t.at[2]
	area := (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])
	if area == 0 {
		return [3]float64{}, false
	}
	v := ((x-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(y-a[1])) / area
	w := ((b[0]-a[0])*(y-a[1]) - (x-a[0])*(b[1]-a[1])) / area
	u := 1 - v - w
	const e = -1e-9
	return [3]float64{u, v, w}, u >= e && v >= e && w >= e
}

// Draw draws the scan with a ruler grid. The edges of the picture say where it is: numbers are millimeters in the car's axes.
func (m *Mesh) Draw(pose Pose, view View, o Options) (*image.RGBA, error) {
	low, high := [2]float64{math.Inf(1), math.Inf(1)}, [2]float64{math.Inf(-1), math.Inf(-1)}
	m.triangles(pose, view, o.Box, func(t triangle) {
		for _, p := range t.at {
			for k := range 2 {
				low[k], high[k] = min(low[k], p[k]), max(high[k], p[k])
			}
		}
	})
	if math.IsInf(low[0], 0) {
		return nil, fmt.Errorf("nothing in that box")
	}
	w, h := int((high[0]-low[0])/o.MM)+1, int((high[1]-low[1])/o.MM)+1
	if w > 6000 || h > 6000 {
		return nil, fmt.Errorf("that's %d x %d pixels: take more millimeters per pixel", w, h)
	}
	picture := image.NewRGBA(image.Rect(0, 0, w, h))
	depth := make([]float64, w*h)
	for i := range depth {
		depth[i] = math.Inf(-1)
		picture.Pix[i*4+0], picture.Pix[i*4+1], picture.Pix[i*4+2], picture.Pix[i*4+3] = 70, 90, 130, 255
	}
	m.triangles(pose, view, o.Box, func(t triangle) {
		px := func(v float64) int { return int((v - low[0]) / o.MM) }
		py := func(v float64) int { return int((high[1] - v) / o.MM) }
		x0, x1 := px(min(t.at[0][0], t.at[1][0], t.at[2][0])), px(max(t.at[0][0], t.at[1][0], t.at[2][0]))
		y0, y1 := py(max(t.at[0][1], t.at[1][1], t.at[2][1])), py(min(t.at[0][1], t.at[1][1], t.at[2][1]))
		for y := max(0, y0); y <= min(h-1, y1); y++ {
			for x := max(0, x0); x <= min(w-1, x1); x++ {
				g, ok := t.weights(low[0]+(float64(x)+0.5)*o.MM, high[1]-(float64(y)+0.5)*o.MM)
				if !ok {
					continue
				}
				d := g[0]*t.at[0][2] + g[1]*t.at[1][2] + g[2]*t.at[2][2]
				if d <= depth[y*w+x] {
					continue
				}
				depth[y*w+x] = d
				c := color.RGBA{uint8(30 + 220*t.bright), uint8(30 + 220*t.bright), uint8(30 + 220*t.bright), 255}
				if !o.Shade && m.Texture != nil {
					u := g[0]*t.uv[0][0] + g[1]*t.uv[1][0] + g[2]*t.uv[2][0]
					v := g[0]*t.uv[0][1] + g[1]*t.uv[1][1] + g[2]*t.uv[2][1]
					b := m.Texture.Bounds()
					tx := min(max(int(u*float64(b.Dx())), 0), b.Dx()-1)
					ty := min(max(int((1-v)*float64(b.Dy())), 0), b.Dy()-1)
					c = color.RGBAModel.Convert(m.Texture.At(b.Min.X+tx, b.Min.Y+ty)).(color.RGBA)
				}
				picture.SetRGBA(x, y, c)
			}
		}
	})
	// A slanted view has no axis that runs along the picture, so it gets a plain scale of distances.
	for k := range 2 {
		axis := []Vec{view.Right, view.Up}[k]
		sign := 1.0
		if axis[0]+axis[1]+axis[2] < 0 && view.Names[0] != "" {
			sign = -1
		}
		if o.Grid <= 0 {
			break
		}
		for v := math.Ceil(low[k]/o.Grid) * o.Grid; v <= high[k]; v += o.Grid {
			label := strconv.Itoa(int(math.Round(v * sign)))
			if k == 0 {
				x := int((v - low[0]) / o.MM)
				for y := range h {
					blend(picture, x, y, color.RGBA{255, 230, 0, 255})
				}
				write(picture, x+2, 2, label)
			} else {
				y := int((high[1] - v) / o.MM)
				for x := range w {
					blend(picture, x, y, color.RGBA{0, 255, 255, 255})
				}
				write(picture, 2, y+2, label)
			}
		}
	}
	for name, p := range o.Marks {
		if !o.Box.Has(p) {
			continue
		}
		x, y := int((p.Dot(view.Right)-low[0])/o.MM), int((high[1]-p.Dot(view.Up))/o.MM)
		for i := -6; i <= 6; i++ {
			picture.Set(x+i, y, color.RGBA{255, 0, 80, 255})
			picture.Set(x, y+i, color.RGBA{255, 0, 80, 255})
		}
		write(picture, x+5, y+5, name)
	}
	return picture, nil
}

func blend(picture *image.RGBA, x, y int, c color.RGBA) {
	if !(image.Point{x, y}).In(picture.Rect) {
		return
	}
	old := picture.RGBAAt(x, y)
	mix := func(a, b uint8) uint8 { return uint8((int(a)*2 + int(b)) / 3) }
	picture.SetRGBA(x, y, color.RGBA{mix(old.R, c.R), mix(old.G, c.G), mix(old.B, c.B), 255})
}

// Hit is what a straight look along the view meets first.
type Hit struct {
	At     Vec
	Raw    Vec
	Spread float64 // How much the depth differs within 3 mm around: large on an edge, where the pick isn't to be trusted
}

// Pick finds the surface at two coordinates of the view, along the car's axes that the picture's ruler shows.
func (m *Mesh) Pick(pose Pose, view View, box Box, a, b float64) (Hit, error) {
	if view.Names[0] == "" {
		return Hit{}, fmt.Errorf("pick in top, front, rear, left, or right")
	}
	flip := func(axis Vec, v float64) float64 { return v * (axis[0] + axis[1] + axis[2]) }
	x, y := flip(view.Right, a), flip(view.Up, b)
	var places [][2]float64
	for i := -1; i <= 1; i++ {
		for j := -1; j <= 1; j++ {
			places = append(places, [2]float64{x + 3*float64(i), y + 3*float64(j)})
		}
	}
	depth := make([]float64, len(places))
	for i := range depth {
		depth[i] = math.Inf(-1)
	}
	m.triangles(pose, view, box, func(t triangle) {
		for i, p := range places {
			if g, ok := t.weights(p[0], p[1]); ok {
				depth[i] = max(depth[i], g[0]*t.at[0][2]+g[1]*t.at[1][2]+g[2]*t.at[2][2])
			}
		}
	})
	middle := depth[4]
	if math.IsInf(middle, 0) {
		return Hit{}, fmt.Errorf("nothing there")
	}
	low, high := middle, middle
	for _, d := range depth {
		if !math.IsInf(d, 0) {
			low, high = min(low, d), max(high, d)
		}
	}
	at := view.Right.Times(x).Add(view.Up.Times(y)).Add(view.Toward.Times(middle))
	return Hit{At: at, Raw: pose.Raw(at), Spread: high - low}, nil
}

// Letters of 3 x 5 pixels, drawn double: enough for a ruler and the points' names.
var glyphs = map[rune][5]uint8{
	'0': {7, 5, 5, 5, 7}, '1': {2, 6, 2, 2, 7}, '2': {7, 1, 7, 4, 7}, '3': {7, 1, 7, 1, 7}, '4': {5, 5, 7, 1, 1},
	'5': {7, 4, 7, 1, 7}, '6': {7, 4, 7, 5, 7}, '7': {7, 1, 1, 1, 1}, '8': {7, 5, 7, 5, 7}, '9': {7, 5, 7, 1, 7}, '-': {0, 0, 7, 0, 0},
	'a': {0, 3, 5, 5, 3}, 'b': {4, 6, 5, 5, 6}, 'c': {0, 3, 4, 4, 3}, 'd': {1, 3, 5, 5, 3}, 'e': {7, 4, 6, 4, 7}, 'f': {7, 4, 6, 4, 4},
	'g': {3, 4, 5, 5, 3}, 'h': {4, 4, 6, 5, 5}, 'i': {2, 0, 2, 2, 2}, 'j': {1, 1, 1, 5, 2}, 'k': {4, 5, 6, 5, 5}, 'l': {4, 4, 4, 4, 7},
	'm': {5, 7, 7, 5, 5}, 'n': {0, 6, 5, 5, 5}, 'o': {0, 2, 5, 5, 2}, 'p': {6, 5, 6, 4, 4}, 'q': {3, 5, 3, 1, 1}, 'r': {0, 5, 6, 4, 4},
	's': {3, 4, 2, 1, 6}, 't': {7, 2, 2, 2, 2}, 'u': {5, 5, 5, 5, 7}, 'v': {5, 5, 5, 5, 2}, 'w': {5, 5, 7, 7, 5}, 'x': {5, 5, 2, 5, 5},
	'y': {5, 5, 2, 2, 2}, 'z': {7, 1, 2, 4, 7},
}

func write(picture *image.RGBA, x, y int, text string) {
	for _, letter := range text {
		glyph := glyphs[letter]
		for row := -1; row <= 10; row++ {
			for col := -1; col <= 6; col++ {
				c := color.RGBA{0, 0, 0, 255}
				if row >= 0 && col >= 0 && row < 10 && col < 6 && glyph[row/2]>>(2-col/2)&1 == 1 {
					c = color.RGBA{255, 255, 255, 255}
				}
				picture.Set(x+col, y+row, c)
			}
		}
		x += 8
	}
}
