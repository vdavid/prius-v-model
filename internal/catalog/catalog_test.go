package catalog

import (
	"database/sql"
	"errors"
	"io"
	"net/http"
	"net/http/httptest"
	"path/filepath"
	"strings"
	"testing"
)

// A made-up catalog of a made-up car, in the shape of the real pages.
const (
	indexPage = `<p>2 groups · 1,234 part lines in this catalogue.</p>
<a class="tile" href="/vehicle/XX/1/s/0101"><span class="tile-title">Widgets &amp; more</span></a>
<a class="tile" href="/vehicle/XX/1/s/0102"><span class="tile-title">Gadgets</span></a>`
	sectionOne = `<a class="tile" href="/vehicle/XX/1/f/FIG1?from=0101"><img src="https://pictures.example/FIG1.png">
<span class="tile-meta">2012-03 → 2017-03</span></a>
<table><tr><th>PNC</th><th>Description</th></tr>
<tr><td><a href="/vehicle/XX/1/g/10001">10001</a></td><td>Widget, Front</td></tr>
<tr><td><a href="/vehicle/XX/1/g/10002">10002</a></td><td>Bolt(FOR WIDGET)</td></tr></table>`
	sectionTwo = `<table><tr><td><a href="/vehicle/XX/1/g/20001">20001</a></td><td>Gadget</td></tr></table>`
	figurePage = `<svg><a href="/vehicle/XX/1/g/10001"><rect class="hs" data-pnc="10001" x="10.5" y="20" width="3" height="2"><title>10001 — WIDGET (2 parts)</title></rect></a>
<rect class="hs is-dead" x="1" y="2" width="3" height="4"><title>9000010825 — not listed in this catalogue</title></rect>
<rect class="hs is-dead" x="5" y="2" width="3" height="4"><title>9000010825 — not listed in this catalogue</title></rect></svg>
<table><tr class="group-head" data-pnc="10001"><td colspan="5"><a href="/vehicle/XX/1/g/10001">10001</a></td></tr>
<tr class="part-row" data-pnc="10001"><td class="pn"><a href="/part/1">10001-00010</a></td>
<td>Widget, Front <div class="small nowrap">2012-03 → 2014-11 <span class="chip chip-warn">ended</span></div></td>
<td class="fitment"><span class="chip chip-code">LHD</span></td></tr>
<tr class="part-row" data-pnc="10001"><td class="pn"><a href="/part/2">10001-00020</a></td>
<td>Widget, Front <div class="small nowrap">2014-11 → </div></td>
<td class="fitment"><span class="chip chip-code" title="Left-hand drive">LHD</span></td></tr>
<tr class="part-row" data-pnc="10001"><td class="pn"><a href="/part/3">10001-00030</a></td>
<td>Widget, Front <div class="small nowrap">2014-11 → </div></td><td class="fitment"><span class="chip chip-code">RHD</span></td></tr>
<tr class="part-row" data-pnc="10002"><td class="pn"><a href="/part/4">90000-10830</a> <span class="chip chip-info">note</span></td>
<td>Bolt <div class="small nowrap">2012-03 → </div></td><td class="fitment"></td></tr></table>`
	groupPage = `<table><tr><td class="pn"><a href="/part/5">20001-00010</a></td><td><span class="chip chip-code">FANCY</span></td>
<td class="nowrap">2012-03 → 2021-09</td><td><span class="chip chip-warn">ended</span></td></tr></table>`
	partPage = `<h1>Bolt</h1><div class="notice"><strong>Fitting notes</strong><p>*8-1.25PX30</p></div>
<dl><dt>Model period</dt><dd>500X</dd><dt>Destination †</dt><dd>07</dd></dl>
<div class="card"><h2>Replacement history</h2><div class="chips"><span class="chip">90000-10830</span> <a class="chip">90000-10831</a></div><h3>Replaces</h3><div class="chips"><a class="chip">90000-10829</a><a class="chip">90000-10829</a></div></div>`
)

func site(t *testing.T, robots string, block string) (*Importer, *[]string) {
	t.Helper()
	pages := map[string]string{
		"/part/2":     `<h1>Widget</h1>`,
		"/robots.txt": robots, "/vehicle/XX/1": indexPage, "/vehicle/XX/1/s/0101": sectionOne, "/vehicle/XX/1/s/0102": sectionTwo,
		"/vehicle/XX/1/f/FIG1": figurePage, "/vehicle/XX/1/g/20001": groupPage, "/part/4": partPage,
		"/vehicle/XX/1/info": `<table><tr><td>one</td><td>two</td></tr></table>`,
	}
	for _, p := range infoPages {
		pages["/vehicle/XX/1/info/"+p] = `<p>nothing</p>`
	}
	asked := &[]string{}
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		*asked = append(*asked, r.URL.Path)
		if r.URL.Path == block {
			w.WriteHeader(http.StatusTooManyRequests)
			return
		}
		page, ok := pages[r.URL.Path]
		if !ok {
			http.NotFound(w, r)
			return
		}
		io.WriteString(w, page)
	}))
	t.Cleanup(server.Close)
	return &Importer{
		Fetch: &Fetcher{Base: server.URL, Dir: t.TempDir(), Budget: -1, Client: server.Client()},
		Car:   "/vehicle/XX/1", Match: DefaultCar,
	}, asked
}

func TestImportAndQuery(t *testing.T) {
	im, asked := site(t, "", "")
	if err := im.Crawl(); err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(t.TempDir(), "catalog.sqlite")
	if err := im.Build(path); err != nil {
		t.Fatal(err)
	}
	find := func(q Query) string {
		db, err := sql.Open("sqlite", path)
		if err != nil {
			t.Fatal(err)
		}
		defer db.Close()
		found, _, err := q.Find(db)
		if err != nil {
			t.Fatal(err)
		}
		var out []string
		for _, f := range found {
			out = append(out, f.Number+" "+f.Applies)
		}
		return strings.Join(out, ", ")
	}
	for _, c := range []struct {
		name, want string
		q          Query
	}{
		{"words in any order", "10001-00010 no, 10001-00020 yes, 10001-00030 no", Query{Name: "front widget"}},
		{"only what applies", "10001-00020 yes", Query{Section: "0101", Applies: []string{"yes"}}},
		{"a note that isn't read is unknown", "90000-10830 unknown", Query{Group: "10002"}},
		{"a number without dashes", "10001-00020 yes", Query{Number: "1000100020"}},
		{"a group without a drawing", "20001-00010 unknown", Query{Section: "0102"}},
	} {
		if got := find(c.q); got != c.want {
			t.Errorf("%s: got %q, want %q", c.name, got, c.want)
		}
	}

	db, err := sql.Open("sqlite", path)
	if err != nil {
		t.Fatal(err)
	}
	standards, err := Query{Figure: "FIG1"}.Standards(db)
	if err != nil || len(standards) != 1 || standards[0].Labels != 2 {
		t.Errorf("standard fasteners: %v, %v", standards, err)
	}
	if left, err := im.Details(db, []string{"0101"}); err != nil || left != 0 {
		t.Fatalf("details: %d left, %v", left, err)
	}
	db.Close()
	if err := im.Build(path); err != nil {
		t.Fatal(err)
	}
	if got := find(Query{Group: "10002"}); got != "90000-10830 yes" {
		t.Errorf("a size in the note: got %q", got)
	}

	db, err = sql.Open("sqlite", path)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	var numbers string
	if err := db.QueryRow(`select group_concat(number || ' ' || seen_as, ', ') from (select * from numbers where plain like '90000%' order by number)`).Scan(&numbers); err != nil {
		t.Fatal(err)
	}
	if want := "90000-10825 drawing, 90000-10829 link, 90000-10830 line, 90000-10831 link"; numbers != want {
		t.Errorf("numbers: got %q, want %q", numbers, want)
	}

	before := len(*asked)
	if err := im.Crawl(); err != nil {
		t.Fatal(err)
	}
	if len(*asked) != before {
		t.Errorf("the second import fetched again: %v", (*asked)[before:])
	}
}

func TestStopsWhenBlocked(t *testing.T) {
	im, asked := site(t, "", "/vehicle/XX/1/s/0102")
	if err := im.Crawl(); !errors.Is(err, ErrBlocked) {
		t.Fatalf("got %v", err)
	}
	if last := (*asked)[len(*asked)-1]; last != "/vehicle/XX/1/s/0102" {
		t.Errorf("it went on to %s", last)
	}
}

func TestObeysRobots(t *testing.T) {
	for _, robots := range []string{"User-agent: *\nDisallow: /vehicle/", "User-agent: *\nContent-Signal: search=yes, ai-input=no\nAllow: /"} {
		im, asked := site(t, robots, "")
		if err := im.Crawl(); !errors.Is(err, ErrBlocked) {
			t.Errorf("%q: got %v", robots, err)
		}
		if len(*asked) != 1 {
			t.Errorf("%q: asked for %v", robots, *asked)
		}
	}
	im, _ := site(t, "# Content-signal: ai-input=no\nUser-agent: Other\nDisallow: /", "")
	if err := im.Crawl(); err != nil {
		t.Errorf("a comment and another robot's rule: %v", err)
	}
}

func TestBudget(t *testing.T) {
	im, asked := site(t, "", "")
	im.Fetch.Budget = 3
	if err := im.Crawl(); !errors.Is(err, ErrBudget) {
		t.Fatalf("got %v", err)
	}
	if len(*asked) != 4 { // robots.txt comes on top
		t.Errorf("asked for %v", *asked)
	}
}

func TestDetail(t *testing.T) {
	d, err := ParseDetail([]byte(partPage))
	if err != nil {
		t.Fatal(err)
	}
	if len(d.Notes) != 1 || d.Notes[0] != "*8-1.25PX30" || d.ModelPeriod != "500X" || d.Destination != "07" || strings.Join(d.ReplacedBy, "") != "90000-10831" || strings.Join(d.Replaces, " ") != "90000-10829" {
		t.Errorf("got %+v", d)
	}
}

func TestApplies(t *testing.T) {
	april := DefaultCar
	april.Built = "2019-03"
	april.NoteRules = map[string]string{"W(FANCY ROOF)": "no", "STANDARD ROOF": "yes", "TAIWAN SPEC": "no"}
	for _, c := range []struct {
		name  string
		car   Car
		line  Line
		read  bool
		notes []string
		want  string
	}{
		{"open end", april, Line{From: "2012-03"}, false, nil, "yes"},
		{"ended before", april, Line{From: "2012-03", To: "2017-03"}, false, nil, "no"},
		{"started later", april, Line{From: "2019-05"}, false, nil, "no"},
		{"changed that year, month known", april, Line{From: "2019-02"}, false, nil, "yes"},
		{"changed that year, month unknown", DefaultCar, Line{From: "2019-02"}, false, nil, "unknown"},
		{"changed in that very month", april, Line{From: "2019-03"}, false, nil, "yes"},
		{"other side", april, Line{Codes: []Code{{Code: "RHD"}}}, false, nil, "no"},
		{"unknown condition", april, Line{Codes: []Code{{Code: "FANCY"}}}, false, nil, "unknown"},
		{"thickness note", april, Line{HasNote: true}, true, []string{"T=2.20"}, "yes"},
		{"several sizes", april, Line{HasNote: true}, true, []string{"L=12,OD=4.0", "*8-1.00PX23-15"}, "yes"},
		{"a footnote", april, Line{HasNote: true}, true, []string{"*119"}, "unknown"},
		{"a size and another market", april, Line{HasNote: true}, true, []string{"17X4T,TAIWAN SPEC&T=2"}, "no"},
		{"option note", april, Line{HasNote: true}, true, []string{"W(SOMETHING)"}, "unknown"},
		{"option we know it lacks", april, Line{HasNote: true}, true, []string{"W(FANCY ROOF)"}, "no"},
		{"option we know it has", april, Line{HasNote: true}, true, []string{"STANDARD ROOF"}, "yes"},
	} {
		if got, why := c.car.Applies(c.line, c.read, c.notes); got != c.want {
			t.Errorf("%s: got %s (%s), want %s", c.name, got, why, c.want)
		}
	}
}

// These notes are from the catalog, and the answers from this car's own data (docs/this-car.md).
func TestNotesOfThisCar(t *testing.T) {
	for note, want := range map[string]string{
		"ENGINE-2ZR-FXE(MADE IN UK),*149":              "yes",
		"ENGINE-2ZR-FXE(MADE IN UK),(L),*149":          "unknown", // who made the part, not the engine
		"MARK1,*119:REFER R/M":                         "no",
		"SC16HR11,*119":                                "no",
		"COLD AREA SPEC,NO.1":                          "yes",
		"GRAY,TRIM1#":                                  "no",
		"BLACK,TRIM2#,RH":                              "yes",
		"BLACK,TRIM1#,2#":                              "yes",
		"LT. GRAY,TRIM1#,2#,MARK 62211-47170":          "yes",
		"PANORAMIC ROOF-WITH(FIXED),LT.GRAY,TRIM1#,2#": "no",
		"SEAT COVER MATERIAL-SYNTHETIC LEATHER,BLACK/BLACK/BLACK,TRIM2#": "yes",
		"SEAT COVER MATERIAL-FABRIC & SYNTHETIC LEATHER":                 "no",
		"SEAT COVER MATERIAL-SYNTHETIC LEATHER&AUDIO-*DA&JBL&8SPEAKER":   "no",
		"ATTITUDE BLACK MC.,218,DRIVER SIDE":                             "yes",
		"BLACKISH AGEHA GF.,221":                                         "no",
		"SUPER WHITE 2,040":                                              "no",
		"SUPER WHITE 2":                                                  "unknown", // a clip's color
		"BLACK":                                                          "unknown",
		"EU HIGH GRADE":                                                  "no",
		"EU MID-HIGH GRADE":                                              "yes",
		"EU HIGH GRADE&CRUISE CONTROL-WITH(MICRO WAVE TYPE)":             "no",
		"CRUISE CONTROL-WITH(MICRO WAVE TYPE)":                           "yes",
		"4-SPOKE,LEATHER,BLACK,TRIM1#,2#":                                "yes",
		"4-SPOKE,URETHANE,EU ENTRY GRADE,BLACK,TRIM1#,2#":                "no",
		"REUNION&EU MID-HIGH GRADE&PRE-COLLISION SYSTEM-WITHOUT":         "no",
		"W/O(MILLIMETER WAVE RADAR SENSOR),EURO6B&EU ENTRY GRADE&PRE-COLLISIONSYSTEM-WITHOUT": "no",
		"17X4T,SPARE TIRE-TEMPORARY(T145/70D17),TYPE E:REFER ILLUST.":                         "no",
		"SMART ENTRY-W(DRIVER SIDE ONLY) & W/O(PANIC SWITCH),ATTITUDE BLACK MC.,218":          "no",
		"NO.2:REFER ILLUST.": "yes",
	} {
		if got := DefaultCar.readNote(note); got != want {
			t.Errorf("%s: got %s, want %s", note, got, want)
		}
	}
}
