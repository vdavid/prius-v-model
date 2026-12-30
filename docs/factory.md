# The production line

How a part number becomes a shape at its place, for a car with thousands of parts. What runs by itself, what needs an agent, and what each kind of part can become. The order of work is in [plan.md](plan.md).

## The rule (David, 2026-12-30)

1. **Where a standard or published sizes exist, go for `exact` or `sized` right away.**
2. **Everything else gets one version**, good enough to see, understand, and maintain the car. Never polish its sizes by eye. Details that every real part of its kind has belong to it, from the library: [looks.md](looks.md).
3. **Replace that only when there's a real source**: a standard, a maker's drawing or size, or a CAD file or scan by others. For private use any of those will do, whatever its license: keep it out of git, with a record of its license ([imports.md](imports.md)).

Nobody will scan or measure a part, so no plan may count on that.

## The steps

1. **Number**: `private/catalog.sqlite` says which numbers may be on this car. By itself.
2. **Kind**: `go run ./cmd/factory families` sorts all named parts by how they can be made, with the rules in `internal/families/rules.txt`. By itself. The result is in `private/families.json`, since it covers the whole catalog.
3. **Sizes**: from the number itself ([fasteners.md](fasteners.md)), then `parts sizes find`, `docs/measurements/`, and `cmd/epc`. An agent, for what the first two don't know.
4. **Shape**: `go run ./cmd/factory shapes`, then `blender/make.sh hardware`. By itself for the kinds it knows. For the rest, an agent writes `build.py`.
5. **Drawing**: what it touches, in which order, how many. An agent has to look at it.
6. **Place**: from what it touches (`factory/place.mjs`), see below. An agent writes the contacts, the tool adds them up.
7. **Check**: `make.sh` holds sizes, `--clash` finds parts that poke through each other, `photos.mjs --draw` lays the model over photos. By itself, but an agent has to look at the pictures.
8. **Grade**: the factory sets it by rule and can't claim more than its sources. For an agent's parts, [format.md](format.md) has the grades.

**Where a wrong guess spreads**, so look twice: a rule in `facts.json` (`threads`, `prefixes`) reaches up to 76 bolts at once, a family rule can move dozens of parts, a wrong `root` moves a whole corner, and a wrong `applies` puts a part into the car that isn't there.

## Shapes from part numbers

- **`factory/facts.json`** is what we wrote down by hand: what a number's first four digits are (`prefixes`), sizes by thread, and `single` parts, each size with its source. `[7, "?", "why"]` is an estimate.
- **`factory/shapes.json` is made from it**, for every number that may be on this car. Never edit it. `shapes -why` lists the numbers without a shape, and why.
- **`factory/shapes.py`** has a generator per kind. **All shapes stand the same way**: z = 0 is where it presses, +z points out of the metal, and what goes into the hole points to −z. The library is [assemblies/hardware](../assemblies/hardware/CLAUDE.md).
- **A better shape takes the old one's place** with one entry under `files` in `facts.json`: `"bolt-9155180620": { "path": "cad/x.obj", "accuracy": "exact", "source": "…" }`. In millimeters, standing as above. Its id and node stay, so whatever uses it keeps its name, pivot, motion, and place. The library's test holds it to the same seat and sizes. **Its license doesn't decide whether we use it, only where it goes**: a file that may not be shared stays in `private/`, never in git, with its record in `imports/files.json` ([imports.md](imports.md)). Only a shape that may be passed on goes into `facts.json`, since the library is committed.
- **Grades**: `exact` only for shapes that two or three published sizes describe fully (pins, flat rings, O-rings). An O-ring's or a gasket's size is a replacement maker's, not Toyota's. Bolts stay `sized`: threads are drawn smooth, and nobody says that Toyota's heads follow JIS. `rough` when a visible size is a guess.
- **Hoses and pipes**: `hose()` and `pipe()` are ready, with real bends. But a hose is its route, so without one there's no shape to make, and none is counted.

## Families

1,909 named parts on this car on 2026-12-30, or 1,761 as `parts status` counts them, with the 149 welded sheets as one. And 460 more fasteners that the catalog only draws. The numbers change when more notes are read. **Best**: the grade that can be reached without scanning. "In service" are those in the catalog sections that an owner opens for maintenance.

- **Covers and trims**: 337, 24 in service. Best: `shaped` from photos. An agent each. Most of what one sees inside.
- **Body structure**: 204, 9 in service. Best: `rough`, or `shaped` with Toyota's body dimensions. Hidden. **149 are welded sheets that only come off with a saw: we draw them as one, `body-shell-frame`, and `status` counts that one.** The other 55 come off, by the bolts and clips in the catalog's drawings (`internal/families/comes-off.txt`), and stay in the count: bumper beams, crossmember, rails, braces, the wipers' tray, the dash beam, liners. A sheet that gets a node of its own counts by itself.
- **Clips and clamps**: 176, 40 in service. Best: `sized`. **Factory**, as far as shops publish sizes.
- **Sealed units** (computers, motors, sensors, airbags): 154, 31 in service. Best: `shaped` outside, `show` inside. A box with its plug and feet, so a generator is worth it.
- **Mechanisms** (locks, hinges, levers, mirrors): 144, 33 in service. Best: `shaped`. An agent each, and they carry most of the motion.
- **Brackets and pressed sheets**: 132, 20 in service. Best: `shaped`. `kit.sheet`, one description each.
- **Soft trim** (pads, carpets, seat covers, belts): 111, 3 in service. Best: `shaped`. Visible inside.
- **Wires and connectors**: 89, 13 in service. Best: connectors `sized`, wiring `rough`, since nobody publishes its route.
- **Castings and machined parts**: 83, 30 in service. Best: `sized` for discs, gears, and shafts, `shaped` for housings. An agent each.
- **Fasteners**: 76, 21 in service, and the 460 drawn ones. Best: `sized`. **Factory.**
- **Hoses and pipes**: 76, 31 in service. Best: `shaped`, limited by the route. **Factory, once an agent gives the route.**
- **Bearings, pins, and shims**: 66, 9 in service. Best: `exact`. **Factory**, where sizes are published.
- **Seals and gaskets**: 57, 14 in service. Best: `exact` for rings, `shaped` for flat gaskets, which follow the part they seal. **Factory** for the rings.
- **Weatherstrips**: 55, 5 in service. Best: `shaped`. One profile along the edge of an opening, so they come after the doors.
- **Lamps**: 28, 23 in service. Best: `shaped`. An agent each.
- **Kits and tools**: 26. Kits repeat other parts, so they need no model.
- **Body panels**: 22. Best: `shaped`. The hardest to get smooth.
- **Springs**: 19, 4 in service. Best: `sized`, where a maker gives wire, turns, and length. A generator of a few lines.
- **Labels and emblems**: 17, 4 in service. Best: `shaped`, and never Toyota's text.
- **Glass**: 11. Best: `shaped`.

**Outside, few parts cover nearly all**: by area in car-logger's model, without the black lower parts, 22 body panels are 43%, 11 panes 22%, wheels and tires 26%, and lamps, grille edges, and chrome 9%. So the factory's parts matter for taking the car apart, and hardly for how it looks.

**Left and right**: about 370 names exist for both sides. Mirroring one makes the other, so 1,761 names are about 1,400 shapes.

## Getting places at scale

What we tried on the front brake, against the finished model:

- **Contacts: the best way.** `node factory/place.mjs front-corner`: starting from one known face, published thicknesses alone put disc, pads, piston, wheel, and studs within 1.4 mm, half within 0.2. **What it doesn't prove**: the finished brakes use the same published sizes, so this shows that the chain adds up, and not that the car agrees. It ends at the first casting whose thickness nobody publishes: we don't know where the bracket's bolts press.
- **Exploded drawings give lengths within one part**: `node factory/drawing.mjs`. One circle of a known size sets the scale. On 16 lengths that we know: **9% off on average, 19% at worst**. So a hole 80 mm from the middle is good to 7 mm: `rough`. Two drawings of the same four holes differ by up to 13%.
- **They don't give the place of one part to another.** Parts in one drawing differ in scale by up to 9%, and are moved along bent dashed lines. Fasteners are symbols: an M8 x 23 and an M12 x 29.5 are drawn almost equally big. Take from a drawing: what touches what, the order, how many, and where the holes are in the part.
- **Callouts are only where the text stands.** Not worth reading as places.
- **Photos with a fitted camera** (`photos.mjs`, `scan compare`): 3 to 10 mm, for one assembly at a time. The best for castings and for whatever sits in the engine bay.
- **car-logger's car**: only for where to look. It's 10 cm longer between the axles than the real one.

So: **photos or documents place the big parts, drawings say which hole, contacts do the rest.** Without a place, a part gets its shape and counts as "shape only".

Contacts are in `factory/contacts/<name>.json`, explained on top of `place.mjs`. Lengths off drawings are in `factory/drawings.json`: numbers only, never the picture.

## Size

**One full-detail model, built once** (David, 2026-12-30). No second versions, and no triangle limits. If it turns out to be slow on the phone, a generator will simplify it on demand: [ideas.md](ideas.md).

What keeps it loadable without costing detail or work:

- **One file per assembly**, loaded when someone opens it. The whole car from outside is car-logger's shell (2.2 MB).
- **Every standard part exists once, in the library**: `hardware.glb`. An assembly has an empty node at the bolt's seat (`kit.standard`), with `extras.shape` set to the shape's id. `factory/attach.mjs` hangs the shapes on, draws equal ones in one go, and follows nodes that move or hide. The brakes do it for 10 bolts. The battery still has its own.
- **Packed in the build** (`blender/pack.mjs`): meshopt, which three.js unpacks with its own decoder: 29 KB, in WebAssembly, which Android's WebView can run. Places are rounded to 14 bits: 0.04 mm on a wheel.
- **Texture coordinates are laid when a file is loaded** (`lay` in `materials/dress.mjs`), and only turned metal stores its own. They were a third of the brakes.

**What it weighs on 2026-12-30**, as a file, zipped as an app package or a server would, and drawn:

- brakes-and-wheels, two corners with both sets of wheels: 759 KB, 377 zipped, 144,000 triangles and 131 draws. One corner with one set of wheels: about 55,000. Before the packing got better, it was 1,133 KB (628 zipped) for 136,000.
- hybrid-battery: 302 KB, 122 zipped, 59,438 triangles, 129 draws. Before: 337 KB.
- hardware, 148 shapes: 407 KB, 141 zipped, 44,000 triangles.
- At this rate, 70 assemblies are about 35 MB, 17 zipped, and 7 million triangles, if all were open at once.

**How fast**: `node blender/load.mjs` loads and draws each, at a phone's size. In headless Chrome on David's laptop, the brakes unpack in 4 ms and draw in 1 to 2, and the battery in 2 and 1 to 2. That says nothing about a phone.

**Not tested on a phone yet.** To do it: plug it in with USB debugging on, run `node blender/load.mjs --serve`, forward the port with `adb reverse tcp:<port> tcp:<port>`, and open the address in its Chrome, which has the same engine as the WebView. The page shows the same numbers. Then try it in car-logger itself, with all assemblies that one would open together. It's slow if a frame takes more than 33 ms, or opening one takes over a second.
