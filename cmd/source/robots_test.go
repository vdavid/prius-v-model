package main

import "testing"

func TestAllowed(t *testing.T) {
	newsroom := "User-agent: *\nAllow: /\nCrawl-delay: 5\nDisallow: /*?q=*\n"
	wiki := "User-agent: *\nDisallow:\n\nUser-agent: Claude-User\nAllow: /wiki/\nDisallow: /\n"
	for _, c := range []struct {
		robots, path string
		want         bool
	}{
		{"", "/a.pdf", true},
		{newsroom, "/download/1/a.pdf", true},
		{newsroom, "/search?q=prius", false},
		{wiki, "/wiki/P410", true},
		{wiki, "/forum/x", false},
		{"User-agent: a\nUser-agent: *\nDisallow: /private", "/private/x", false},
		{"User-agent: *\nDisallow: /*.pdf$", "/x/a.pdf", false},
		{"User-agent: *\nDisallow: /*.pdf$", "/x/a.pdf?v=1", true},
		{"User-agent: *\nContent-Signal: ai-input=no", "/a", false},
	} {
		if got := allowed(c.robots, c.path); got != c.want {
			t.Errorf("allowed(%q, %q) = %v", c.robots, c.path, got)
		}
	}
}
