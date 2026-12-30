package main

import (
	"math"
	"slices"
	"testing"
)

func TestWeightOf(t *testing.T) {
	kg, sides := weightOf([]byte(`<tr><td>Item Weight</td><td>7.70 Pounds</td></tr><tr><td>Item Dimensions</td><td>10.0 x 48.5 x 2.0 inches</td></tr>`))
	if math.Abs(kg-3.4927) > 0.001 || len(sides) != 3 || !slices.IsSortedFunc(sides, func(a, b float64) int { return int(b - a) }) || math.Abs(sides[0]-1231.9) > 0.01 {
		t.Error(kg, sides)
	}
	if kg, _ := weightOf([]byte(`<td>Item Weight</td><td>4 Ounces</td>`)); math.Abs(kg-0.1134) > 0.001 {
		t.Error(kg)
	}
	if kg, _ := weightOf([]byte(`nothing`)); kg != 0 {
		t.Error(kg)
	}
}
