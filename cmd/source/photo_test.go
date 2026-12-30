package main

import (
	"net/url"
	"slices"
	"testing"
)

func TestPicturesOfAPage(t *testing.T) {
	page, _ := url.Parse("https://shop.example/item/1")
	got := pictures(`<img src="/img/a.jpg"><img src='/img/a.jpg'><a href="https://cdn.example/b.webp">{"i":"https:\/\/cdn.example\/b.webp"}`, page)
	want := []string{"https://shop.example/img/a.jpg", "https://cdn.example/b.webp"}
	if !slices.Equal(got, want) {
		t.Errorf("got %v, want %v", got, want)
	}
}
