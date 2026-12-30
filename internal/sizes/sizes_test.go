package sizes

import (
	"errors"
	"net/http"
	"net/http/httptest"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestNormalize(t *testing.T) {
	for _, c := range []struct {
		raw, value, name, unit string
		nums                   []float64
	}{
		{"Bolt Hole Circle Ø [mm]:", "114,3", "bolt_circle", "mm", []float64{114.3}},
		{"weight [g]", "224", "weight", "kg", []float64{0.224}},
		{"Length [cm]", "2,5", "length", "mm", []float64{25}},
		{"Hole Arrangement/Number", "8/5", "hole_arrangement_number", "", []float64{8, 5}},
		{"Thread Size", "M12 x 1,5", "thread_size", "", nil},
		{"Brake Disc Type", "solid", "brake_disc_type", "", nil},
	} {
		p := Normalize(c.raw, c.value)
		if p.Name != c.name || p.Unit != c.unit || len(p.Nums) != len(c.nums) {
			t.Errorf("%s = %s: got %+v", c.raw, c.value, p)
			continue
		}
		for i := range c.nums {
			if d := p.Nums[i] - c.nums[i]; d > 1e-9 || d < -1e-9 {
				t.Errorf("%s: %v, want %v", c.raw, p.Nums, c.nums)
			}
		}
	}
}

func item(maker, height string) Item {
	return Item{Source: "x", URL: "https://example.test/" + maker, Maker: maker, Number: "1", Props: []Prop{Normalize("Height [mm]", height)}}
}

func TestCompareShowsEveryValue(t *testing.T) {
	for _, c := range []struct {
		heights []string
		verdict string
		values  int
	}{
		{[]string{"50"}, "one source", 1},
		{[]string{"50", "50,0"}, "agree", 1},
		{[]string{"53", "53,3"}, "rounding", 2},
		{[]string{"54", "53,3"}, "disagree", 2},
		{[]string{"10", "10,5", "10"}, "rounding", 2},
		{[]string{"10,0", "11"}, "disagree", 2},
	} {
		var items []Item
		for i, h := range c.heights {
			items = append(items, item(string(rune('A'+i)), h))
		}
		got := Compare(items)
		if len(got) != 1 || got[0].Verdict != c.verdict || len(got[0].Said) != c.values {
			t.Errorf("%v: %+v, want %s with %d values", c.heights, got, c.verdict, c.values)
		}
	}
}

func TestRobots(t *testing.T) {
	rules, delay := parseRobots("User-agent: *\nCrawl-delay: 10\nDisallow: /*searchresult\nDisallow: /en/json/\n\nUser-agent: OtherBot\nDisallow: /\n")
	if delay != 10*time.Second {
		t.Errorf("delay %v", delay)
	}
	for path, want := range map[string]bool{"/en/i1/part": true, "/en/searchresult.html": false, "/en/json/x": false} {
		if allowed(rules, path) != want {
			t.Errorf("%s: want %v", path, want)
		}
	}
	for _, text := range []string{"User-agent: *\nAllow: /\n\nUser-agent: ClaudeBot\nDisallow: /\n", "User-agent: *\nContent-Signal: search=yes, ai-input=no\nAllow: /\n"} {
		if rules, _ := parseRobots(text); allowed(rules, "/x") {
			t.Errorf("open to us: %q", text)
		}
	}
	if rules, _ := parseRobots("<!DOCTYPE html><p>Disallow: /</p>"); !allowed(rules, "/x") {
		t.Error("a web page isn't robots.txt")
	}
}

func TestTwoRunsTakeTurns(t *testing.T) {
	var times []time.Time
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { times = append(times, time.Now()) }))
	defer srv.Close()
	dir := t.TempDir()
	for range 3 { // each a run of its own
		w := &Web{Dir: dir, Client: srv.Client()}
		if _, err := w.request(&site{pause: 50 * time.Millisecond}, srv.URL+"/x"); err != nil {
			t.Fatal(err)
		}
	}
	for i := 1; i < len(times); i++ {
		if gap := times[i].Sub(times[i-1]); gap < 45*time.Millisecond {
			t.Errorf("only %v between two requests", gap)
		}
	}
}

const shopPage = `<h1> ACME Test disc </h1><meta itemprop="mpn" content="AB-12.3"><meta itemprop="brand" content="Acme">
<div class="name-col">Outer Diameter [mm]:</div>
<div class="value-col">123,4</div>
<div id="detail-reference-number"><ul><li>TOYOTA - 11111-22222 / 1111122222</li><li>OTHER ONE - X 99 88 / X9988</li><li>OTHER ONE - X9988</li></ul></div>`

func TestParsers(t *testing.T) {
	it, err := parseShop([]byte(shopPage), "https://example.test/1", "2026-01-02")
	if err != nil || it.Maker != "ACME" || it.Number != "AB-12.3" || it.Title != "ACME Test disc" || len(it.Refs) != 2 || len(it.Props) != 1 || it.Props[0].Name != "outer_diameter" {
		t.Errorf("shop: %+v %v", it, err)
	}
	if _, err := parseShop([]byte("<h1>New layout</h1>"), "x", ""); err == nil {
		t.Error("a page without a part number has to be an error")
	}
	row := func(k, v string) string {
		return `<div class="row"><div class="col-md-5 ps-8"> ` + k + ` </div><div class="pe-8">` + v + `</div></div>`
	}
	it, err = parseQuaro([]byte(row("Product Code", "Q1")+row("Height [mm]", "5,5")+row("OE Numbers", "11111-22222, 11111-33333")), "x", "")
	if err != nil || it.Number != "Q1" || len(it.Refs) != 2 || len(it.Props) != 1 {
		t.Errorf("quaro: %+v %v", it, err)
	}
	items, err := parseFebest([]byte(`[{"name":"F-1","description":"bush","analogues":[{"name":"11111-22222","brand":"TOYOTA"}],"attributes":[{"name":"height [mm]","value":"45"}]}]`), "")
	if err != nil || len(items) != 1 || items[0].Props[0].Name != "box_height" || items[0].Refs[0].Number != "11111-22222" {
		t.Errorf("febest: %+v %v", items, err)
	}
}

func TestCarparts(t *testing.T) {
	ld := func(s string) string { return `<script type="application/ld+json">` + s + `</script>` }
	list := ld(`{"@type":"WebSite","name":"x"}`) + ld(`{"@graph":[{"@type":["Product","ProductModel"],"name":"OEM 1"},{"@type":"ItemList","itemListElement":[
		{"item":{"url":"https://carparts247.co.uk/acme-1.html"}},{"item":{"url":"https://elsewhere.test/2"}}]}]}`)
	urls, err := parseCarpartsList([]byte(list))
	if err != nil || len(urls) != 1 || urls[0] != carparts+"/acme-1.html" {
		t.Errorf("%v %v", urls, err)
	}
	if _, err := parseCarpartsList([]byte("<h1>New layout</h1>")); err == nil {
		t.Error("a page without a list has to be an error")
	}
	kind := ld(`{"@type":"CollectionPage","url":"https://carparts247.co.uk/spare-parts/x/y.html","mainEntity":{"itemListElement":[{"url":"https://carparts247.co.uk/acme-1.html"}]}}`)
	if urls, err := parseCarpartsKind([]byte(kind)); err != nil || len(urls) != 1 || urls[0] != carparts+"/acme-1.html" {
		t.Errorf("%v %v", urls, err)
	}
	if _, err := parseCarpartsKind([]byte(list)); err == nil {
		t.Error("a page without a list of its kind has to be an error")
	}
	later := `<a data-s3-page="1">1</a><a class="menu" href="/menu-9.html">x</a><a href="/acme-2.html"><img></a><a href="/acme-2.html">Acme</a>`
	if urls, err := parseCarpartsKind([]byte(later)); err != nil || len(urls) != 1 || urls[0] != carparts+"/acme-2.html" {
		t.Errorf("a later page of a list: %v %v", urls, err)
	}
	if urls, err := parseCarpartsKind([]byte(`<div class="s3l-kempty">None</div>`)); err != nil || len(urls) != 0 {
		t.Errorf("an empty list: %v %v", urls, err)
	}
	part := ld(`{"@type":"Product","name":"Coil Spring ACME A1","mpn":"A1","brand":{"name":"Acme"},
		"additionalProperty":[{"name":"Brand","value":"Acme"},{"name":"Length [mm]","value":"362.5 mm"},{"name":"Thickness [mm]","value":"13.2 mm"},{"name":"Fitting Position","value":"Front Axle"}],
		"identifier":[{"name":"TOYOTA OEM","value":"1111122222"}],
		"isAccessoryOrSparePartFor":[{"@type":"Vehicle","name":"TOYOTA PRIUS PLUS (W4)"},{"@type":"Product","name":"OEM 1"}]}`) +
		`<ul class="s3p-eql"><li><span><b>Other</b> <span class="s3p-mono">X 99 88</span></span></li></ul>`
	it, err := parseCarparts([]byte(part), carparts+"/acme-1.html", "")
	if err != nil || it.Maker != "ACME" || it.Number != "A1" || len(it.Refs) != 2 || it.Refs[0] != (Ref{"TOYOTA", "1111122222"}) || it.Refs[1] != (Ref{"OTHER", "X 99 88"}) {
		t.Fatalf("%+v %v", it, err)
	}
	if p := it.Props[0]; p.Name != "length" || p.Unit != "mm" || len(p.Nums) != 1 || p.Nums[0] != 362.5 {
		t.Errorf("%+v", p)
	}
	if p := it.Props[1]; p.Name != "wire_diameter" {
		t.Errorf("a spring's thickness is its wire's: %+v", p)
	}
	if p := it.Props[len(it.Props)-1]; p.Name != "fits_prius_plus" || p.Value != "yes" {
		t.Errorf("%+v", p)
	}
	if _, err := parseCarparts([]byte("<h1>New layout</h1>"), "x", ""); err == nil {
		t.Error("a page without a part number has to be an error")
	}
}

func TestBrembo(t *testing.T) {
	car := parseBremboCar([]byte(`<a href="/europe/en/catalogue/disc/01-A234-56">x</a>`))
	if car["01A23456"] != brembo+"/europe/en/markdown/catalogue/disc/01-A234-56" {
		t.Errorf("%v", car)
	}
	it, err := parseBrembo([]byte("# Brembo Disc 01.A234.56\n- **Product code:** 01.A234.56\n| Feature | Value |\n|---|---|\n| Diameter (Ø) | 200 mm |\n| Thickness (TH) | 20 mm |\n| Brake disc type | Solid |\n"),
		brembo+"/europe/en/markdown/catalogue/disc/01-A234-56", "")
	if err != nil || it.Number != "01.A234.56" || len(it.Props) != 3 || it.Props[0].Name != "outer_diameter" || it.Props[1].Name != "disc_thickness" || strings.Contains(it.URL, "markdown") {
		t.Errorf("%+v %v", it, err)
	}
}

func TestWebCachesAndStops(t *testing.T) {
	hits, status := 0, http.StatusOK
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/robots.txt" {
			w.Write([]byte("User-agent: *\nDisallow: /closed\n"))
			return
		}
		hits++
		w.WriteHeader(status)
		w.Write([]byte("hello"))
	}))
	defer srv.Close()
	w := &Web{Dir: t.TempDir(), Budget: 3, Client: srv.Client()}
	for range 2 {
		if p, err := w.Get(srv.URL + "/a"); err != nil || string(p.Body) != "hello" {
			t.Fatal(err)
		}
	}
	if hits != 1 {
		t.Errorf("%d requests for one page", hits)
	}
	if _, err := w.Get(srv.URL + "/closed/x"); !errors.Is(err, ErrRefused) || hits != 1 {
		t.Errorf("closed page: %v", err)
	}
	status = http.StatusNotFound
	for range 2 {
		if _, err := w.Get(srv.URL + "/gone"); !errors.Is(err, ErrMissing) {
			t.Error(err)
		}
	}
	if hits != 2 {
		t.Error("a missing page has to be remembered")
	}
	status = http.StatusForbidden
	if _, err := w.Get(srv.URL + "/b"); !errors.Is(err, ErrRefused) {
		t.Error(err)
	}
	if _, err := w.Get(srv.URL + "/c"); !errors.Is(err, ErrBudget) {
		t.Error(err)
	}
	asked := hits
	again := &Web{Dir: w.Dir, Budget: 3, Client: srv.Client()}
	if _, err := again.Get(srv.URL + "/d"); !errors.Is(err, ErrRefused) || hits != asked {
		t.Errorf("a later run has to remember the refusal: %v", err)
	}
}

func TestLookupFollowsNumbers(t *testing.T) {
	s, err := Open(filepath.Join(t.TempDir(), "s.sqlite"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	a, b := shop+"/en/i1/acme-disc-ab123", shop+"/en/i2/other-one-disc-x9988"
	// Someone else's part with the same number isn't worth a request.
	if _, err := s.addShop([]string{a, b, shop + "/en/i3/third-lamp-x9988"}); err != nil {
		t.Fatal(err)
	}
	answers := map[string]string{
		a: shopPage,
		b: strings.NewReplacer("AB-12.3", "X 99 88", "Acme", "Other One", "123,4", "125").Replace(shopPage),
	}
	client := &http.Client{Transport: roundTrip(func(r *http.Request) *http.Response {
		rec := httptest.NewRecorder()
		switch body := answers[r.URL.String()]; {
		case body != "":
			rec.WriteString(body)
		case strings.HasPrefix(r.URL.String(), febestAPI):
			rec.WriteString("[]")
		default:
			rec.WriteHeader(http.StatusNotFound)
		}
		return rec.Result()
	})}
	c := NewCollector(&Web{Dir: t.TempDir(), Budget: -1, Client: client}, s)
	c.Seeds = Seeds("# why\n11111-22222 AB123\n")
	if err := c.Lookup("11111-22222"); err != nil {
		t.Fatal(err)
	}
	if got := c.Web.Budget; got != -5 {
		t.Errorf("budget %d: want two questions and two pages", got)
	}
	items, err := s.Items("1111122222")
	if err != nil || len(items) != 2 {
		t.Fatalf("%+v %v", items, err)
	}
	if got := Compare(items); got[0].Verdict != "disagree" {
		t.Errorf("%+v", got)
	}
}

type roundTrip func(*http.Request) *http.Response

func (f roundTrip) RoundTrip(r *http.Request) (*http.Response, error) { return f(r), nil }
