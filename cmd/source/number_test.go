package main

import (
	"slices"
	"testing"
)

func TestItemsAndTheirPictures(t *testing.T) {
	links := []string{
		"https://cdn.autoparts24.eu/images/D/0041/1/a.jpg", "https://cdn.autoparts24.eu/images/D/0041/1/b.jpg",
		"https://cdn.autoparts24.eu/images/D/0041/12/c.jpg", "https://www.autoparts-24.com/logo.png",
	}
	if got := itemsOf(links); !slices.Equal(got, []string{"D/0041/1", "D/0041/12"}) {
		t.Fatal(got)
	}
	if got := wantedPictures(links, "D/0041/1"); len(got) != 2 {
		t.Fatal("another item's picture came along:", got)
	}
}
