# Sizes by part number

Makers of replacement parts publish sizes, because a part has to fit. `go run ./cmd/parts sizes` collects them by Toyota's number and shows who said what. What's read stays in `private/sizes/`.

## The shortest path

1. **Brakes first look at Brembo's drawings**: `sizes drawings` puts them into `private/sizes/drawings/`. They're real technical drawings for this car, with every diameter, step, and thickness of the discs, and the outlines of the pads. Look things up in them, and never trace or commit them. **They're drawn to scale**, so what has no printed size can be measured in them within 0.4 mm. The front disc is 09.A417 (296 × 28), and 09.B520 is the American 275 mm one.
2. **`sizes find 43512-42050`** for one number, or `sizes find "disc front"` for names. `sizes run -sections 4705` asks about a whole section: about ten seconds for each new shop page. Stop it any time and run it again. `sizes report -sections 4705` lists what's there and what disagrees.
   **Many numbers? Add `-direct`**: it asks only by Toyota's number, two seconds a page. Without it, the tool also follows every other maker's number, ten seconds each.
3. **"Nothing published"? See what makers list for the car under another number**: `sizes model shock-absorber-00854`. Then try a seed** (below) before you give up.
4. **Put a size into `parts/`** with the maker in `source`, `"basis": "published"`, and every other value in `also`. See [format.md](format.md).

## Reading an answer

- `AGREE`: two or more makers say the same. `ROUNDING`: the same, written with fewer digits (114 and 114.3). `ONE SOURCE`: one maker only. `DISAGREE`: look at each. The tool never picks or averages.
- **Agreement isn't always independent.** The shop passes on what makers enter into one shared trade database (TecDoc), and makers copy from each other. Brembo, FEBEST, and Quaro come from their own sites.
- **Length, width, and height trade places** between makers: febi calls a pad 146.7 long and 57 wide, Textar 146.5 wide and 57 high. Match the numbers before you call it a disagreement.
- **`BOX` is FEBEST's `width`, `height`, and `depth`**: the box around the part, or sometimes its packaging (205 × 95 × 115 turns up for several small parts). A last resort.
- **A page can be about a piece of the part.** FEBEST lists a piston and a seal kit under the whole caliper's number. Read the title under the sizes.
- **`outer_diameter` of a hub** is the flange at some makers and the bearing at others.
- **Filters really differ by maker.** Oil filters for one number are 65 to 69.5 mm wide and 72 to 77 high. Only Toyota's own size is the car's. Where they agree (thread, gasket), it's safe.
- **Does it fit this car?** Trust the number, never the car's name in a title. The number has to be one that our catalog gives for this car. Its older and newer numbers are asked too, and the answer says through which one a page came (`by`).

## Sources

- **Brembo** (bremboparts.com): the best there is. Has a page for the ZVW40/41, a text version of each part for AI assistants, open robots.txt, and drawings to 0.1 mm. Discs, pads, parking brake shoes (outline only), hoses (length), calipers (only the piston). It doesn't name Toyota's numbers, so `find` shows it through other makers' cross-references, and `sizes drawings` lists all 18 parts. It also offers a 275 mm front disc: this car has 296 mm by the catalog's number.
- **FEBEST** (catalog.febest.eu): the only one that can be asked by Toyota's number. JSON, own data, no robots.txt. Good for rubber, bushings, joints, boots, and seals, where it gives inner and outer diameters. For the rest only the box. A few numbers answer with an error 500. The run goes on without them.
- **carparts247.co.uk**: a shop that can be asked by Toyota's number, too. Its robots.txt welcomes AI readers, and its [llms.txt](https://carparts247.co.uk/llms.txt) describes the lookup. KYB, Sachs, SKF, Monroe, Denso, NRF, Nissens, Yuasa, Elring, Corteco, and others. **Each page says if the maker lists the part for the Prius Plus** (`Fits Prius Plus`). "Not listed" isn't a no. We read eight makers for a number. Its data is mostly TecDoc's, like the other shop's, so the two agreeing proves little.
- **`sizes model <kind>`** reads its list of one kind of part for this car, all pages of it. `sizes kinds -offline` lists the 237 kinds and how many parts each has (2,565 in all, a quarter of them oils, tires, filters, and wiper blades). `-brief -for 100s` reads what's new in short batches.
- **It answered 429 three times on 2026-12-30**, after many hundreds of pages in a few hours at one every two seconds. So it's closed until David says otherwise: the tool keeps a refusal in `private/sizes/pages/<site>.refused` and doesn't ask that site again, and what's on disk still works. If it's ever opened again: a much longer pause, and far fewer pages a day.
- **`Fits Prius Plus: yes` doesn't mean this car.** The shop mixes the variants: it also lists condensers for 88460-47150, compressors for 88370-47030 (ES14C), front hubs for 43550-47010 (125 mm), dust shields for 47781-52030 (284 mm), and rear pistons of 38 mm. Go by our catalog's number.
- **Denso** (denso-am.eu/catalog/part/SC16HR11): its own data by its own number. The shops pass on exactly the same (checked for the compressor, an oxygen sensor, and the pressure switch), so there's nothing more to get. The page fills itself in by script, so read it in a headless browser. For the spark plug it adds the spark position (4.0 mm) and the projection (2.5 mm). No overall length.
- **Yuasa** (yuasa.com/uk/hj-s46b24r): the 12 V battery, from the maker.
- **ws-autoteile.com**: a shop with 193,000 pages, each with the maker's own values and the numbers it replaces. febi, Herth+Buss, Meyle, Zimmermann, Textar, Delphi, NGK, Denso, Mahle, Elring, NRF, and others. The broadest one. robots.txt wants ten seconds between requests and closes the search. So we find pages through its public list of addresses, by other makers' numbers.
- **Quaro** (quaro.eu): own pages with sizes and Toyota's numbers. Discs, pads, links, and ball joints. Needs a seed.
- **For bolts, nuts, and clips**: [fasteners.md](fasteners.md). Makers rarely list them.

## Seeds

The shop can't be asked by Toyota's number. One other maker's number opens the door, since its page names the rest, and the tool follows them.

- **Find one with a web search** for `"43512-42050" Toyota brake disc`, limited to `ws-autoteile.com`. With Firecrawl, `firecrawl_batch_create` takes 50 at once, and `firecrawl_batch_export` as `csv` with the columns `tag,url` keeps the answer short.
- Add the end of the address (`j3302178`) to `internal/sizes/seeds.txt`, and run `find`. A wrong seed does no harm: only pages that name the Toyota number count. Take it out again.
- `sizes harvest 'herth-buss-jakoparts-querlenker-j...2'` reads a whole kind of part. Herth+Buss marks Toyota with a 2 as the fourth digit. Ten seconds a page, so choose narrowly.

## Coverage

On 2026-12-30, for numbers that are or may be on this car:

- **36 sections together** (engine, transaxle, suspension, steering, brakes, wipers, lamps, 12 V battery): 70 of 655 numbers have a size, 46 without carparts247. Of 257 sizes, 56 are the same or rounded at several makers, 159 come from one, 42 differ.
- **Suspension, axles, steering, and batteries**: 27 of 130.
- **Oil pump, brake booster, transaxle** (1501, 4702, 3901): asked in full, and only one gasket has a size. Don't ask again. Bumper and spoiler clips (7601): 3 of 11. Injection (2211): 5 of 16.
- **After carparts247's lists by kind, FEBEST, and ws-autoteile** (same day, later): 109 of all 2,125 numbers have a size, 94 before. In nearly the same 36 sections, 81 of 678, 71 before.
- **Read in full there**: brakes (without calipers, discs, and pads), exhaust, fuel, doors, tailgate, washer, climate, engine mounts, fans, wheel bearings and hubs, crankshaft and camshaft seals.
- **Not read there**: bulbs, most sensors, drive shaft seals, engine gaskets, bearings, and chains, steering, control arms and their bushings, thermostat, radiator hoses, wheel nuts, TPMS, side mirrors, wiper blades, bumper parts. `sizes model -offline <kind>` says how far each got.
- **New by kind**: rear wiper arm (85241-42060: 275 mm), tailgate strut (615.5 mm, stroke 165.5, 555 N, rod 8, tube 18.5), compressor (222.4 × 132 mm, 5.6 kg, ports 18.3 and 15.5), condenser (core about 670 × 290 × 16 to 22), heater core (154 × 197 × 26, pipes 17), parking brake cables 2 and 3 (1850 and 1898 mm), hoses, front dust shield (310 and 90), exhaust gaskets (60 × 76 × 15 and 43 × 54 × 12), rear crankshaft seal (78 × 110 × 8.5), both oxygen sensors (M18x1.5, cables 570 and 375 mm).
- **Brake hoses differ by up to 37 mm between makers**, since some measure the rubber and others the whole hose. Brembo's: front 670, rear right 156, rear left 190.
- **New with carparts247**: coil springs (front 363 mm long, 170 wide, wire 13.2; rear 325 long, 127 wide, wire 13.2, by most makers), engine radiator (core 600 × 370 × 16), inverter radiator (core 600 × 102 × 22), throttle body, valve guides, crankshaft front seal, EGR gaskets, stabilizer bushings, drive shafts.
- **Doors and tailgate** (6701 to 6709): only the gas struts have sizes, four makers alike. Locks, hinges, check straps, speakers, seals, and window motors have none. Don't ask again.
- **Good**: discs, pads, front and rear hub, air and cabin filter, spark plug, stabilizer link, steering boot, parking brake shoes, flexible hoses, dust shield.
- **Thin**: calipers (piston only), thermostat (36 mm and 82 °C), ball joint, control arm (bushings only), drive shaft (joint and splines), strut bearing, head gasket (thickness).
- **Pages, but no sizes**: engine water pump, coils.

## What can't be found this way

- **Shapes.** Except for Brembo's drawings, this gives the outer sizes, never the form of a casting. Take that from photos and scans.
- **Shock absorbers**: makers list them for this car, under older Toyota numbers (48530-80601, 48510-80548, 48520-80270), and publish only how they're mounted: a pin on top, an eye below at the back. No lengths.
- **Front engine mount**: makers sell one part for our 12361-37150 and the older 12361-37090. For the older one they give 70 mm wide, a 14 mm hole, M12x1.25, and 95 mm between the bolts. The other mounts: nothing.
- **Radiators' outer size**: only the core. Two makers say 394 mm high in place of 370.
- **Wiper blades and most bulbs** by Toyota's number. A bulb's type gives its size by standard: the fog lamp's is H16, base PGJ19-3.
- **Belts**: this engine has none outside. The water pump and the compressor are electric.
- **The 12 V battery's terminals**: Yuasa says T3, the thin Japanese posts, on yuasa.com. An older page of its own says T1. Its size is settled: 238 × 129 × 227 mm, 12.7 kg.
- **Rear caliper** (only its piston, 47831-30300: 43 mm wide, 48 long), parking brake cable 1, driveshaft oil seals, rear axle bushing, door locks, window lifters, door and hood hinges, blower wheel, engine fans, the engine mounts but the front one: nothing with our numbers, or pages without sizes.
- Everything only Toyota makes: brackets, covers, body, interior, hoses of the engine bay, the transaxle, hybrid parts.

## Sites that are closed to us

Don't try them again with a tool, and don't get their data through a search service either.

- **Refuse automated readers** (403 or a bot check): Autodoc and its other names (onlinecarparts.co.uk, buycarparts.co.uk, autoteiledirekt.de), Spareto's search, Trodo, Skruvat, Schaeffler, Gates, Dayco, denso.com, yuasabatteries.com (US), PartSouq, iparts.pl, ucando.pl, FCP Euro, ShowMeTheParts.
- **robots.txt says no to Claude**: RockAuto, Textar, Pagid, Brakebook, K&N, aateile.com. RockAuto's data in Firecrawl's library is the same data, so that's out too.
- **robots.txt closes the part we need**: febi, SWAG, and Blue Print's own site (sizes come through a closed address), Unix (the whole shop, signed in or not), Mekonomen's search.
- **TecDoc**, the trade database behind most shops: from €10.99 a month in its app. Its terms forbid copying it systematically and any use with AI, so it's only for looking something up by hand.
- **No public catalog found**: NRF (its site has no parts), Nissens, Stabilus, Metzger. abs.bv and quickbrake.com didn't answer.
- **Not useful**: Sketchfab has no scan of our parts. Mann, NGK, KYB, and TRW have catalogs that need JavaScript and weren't tested to the end. The shop has most of their data.

## The code

`internal/sizes`: `web.go` (one request at a time per site, also across runs, a cache, robots.txt), `sources.go` (a parser per site), `names.go` (their names to ours), `collect.go` (what to ask), `store.go` (the database, and the comparison). A new source needs a parser, a line in `collect.go`, and a made-up page in the test. A page without a part number is an error, so a changed layout gets noticed. When two makers use different names for one size, add it to `same` in `names.go`: it also applies to what's stored.
