# The production line

How a part number becomes a shape at its place, for a car with thousands of parts. What runs by itself, what needs an agent, and what each kind of part can become. The order of work is in [plan.md](plan.md).

## The rule (David, 2026-12-30)

1. **Where a standard or published sizes exist, go for `exact` or `sized` right away.**
2. **Everything else gets one quick version**, good enough to see, understand, and maintain the car. Never polish it by eye.
3. **Replace that only when there's a real source**: a standard, a maker's drawing or size, or a CAD file with a license that lets us use it.

Nobody will scan or measure a part, so no plan may count on that.

## The steps

1. **Number**: `private/catalog.sqlite` says which numbers may be on this car. By itself.
2. **Kind**: `go run ./cmd/factory families` sorts all named parts by how they can be made, with the rules in `internal/families/rules.txt`. By itself. The result is in `private/families.json`, since it covers the whole catalog.
3. **Sizes**: from the number itself ([fasteners.md](fasteners.md)), then `parts sizes find`, `docs/measurements/`, and `cmd/epc`. An agent, for what the first two don't know.
4. **Shape**: `go run ./cmd/factory shapes`, then `blender/make.sh hardware`. By itself for the kinds it knows. For the rest, an agent writes `build.py`.
5. **Drawing**: what it touches, in which order, how many. An agent has to look at it.
6. **Place**: from what it touches (`factory/place.mjs`), see below. An agent writes the contacts, the tool adds them up.
7. **Check**: `make.sh` holds sizes and budgets, `--clash` finds parts that poke through each other, `photos.mjs --draw` lays the model over photos. By itself, but an agent has to look at the pictures.
8. **Grade**: the factory sets it by rule and can't claim more than its sources. For an agent's parts, [format.md](format.md) has the grades.

**Where a wrong guess spreads**, so look twice: a rule in `facts.json` (`threads`, `prefixes`) reaches up to 76 bolts at once, a family rule can move dozens of parts, a wrong `root` moves a whole corner, and a wrong `applies` puts a part into the car that isn't there.

## Shapes from part numbers

- **`factory/facts.json`** is what we wrote down by hand: what a number's first four digits are (`prefixes`), sizes by thread, and `single` parts, each size with its source. `[7, "?", "why"]` is an estimate.
- **`factory/shapes.json` is made from it**, for every number that may be on this car. Never edit it. `shapes -why` lists the numbers without a shape, and why.
- **`factory/shapes.py`** has a generator per kind. **All shapes stand the same way**: z = 0 is where it presses, +z points out of the metal, and what goes into the hole points to −z. The library is [assemblies/hardware](../assemblies/hardware/CLAUDE.md).
- **A better shape takes the old one's place** with one entry under `files` in `facts.json`: `"bolt-9155180620": { "path": "cad/x.obj", "accuracy": "exact", "source": "…" }`. In millimeters, standing as above. Its id and node stay, so whatever uses it keeps its name, pivot, motion, and place. The library's test holds it to the same seat and sizes. Check the license first: a file that may not be shared can't go into git.
- **Grades**: `exact` only for shapes that two or three published sizes describe fully (pins, flat rings, O-rings). An O-ring's or a gasket's size is a replacement maker's, not Toyota's. Bolts stay `sized`: threads are drawn smooth, and nobody says that Toyota's heads follow JIS. `rough` when a visible size is a guess.
- **Hoses and pipes**: `hose()` and `pipe()` are ready, with real bends. But a hose is its route, so without one there's no shape to make, and none is counted.

## Families

1,883 named parts on this car on 2026-12-30, and 460 more fasteners that the catalog only draws. The numbers change when more notes are read. **Best**: the grade that can be reached without scanning. "In service" are those in the catalog sections that an owner opens for maintenance.

- **Covers and trims**: 337, 24 in service. Best: `shaped` from photos. An agent each. Most of what one sees inside.
- **Body structure**: 204, 9 in service. Welded sheets that only come off with a saw. Best: `rough`, or `shaped` with Toyota's body dimensions. Hidden.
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

**Left and right**: about 370 names exist for both sides. Mirroring one makes the other, so 1,883 names are about 1,500 shapes.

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

## Size: how thousands of parts stay loadable

- **One file per assembly**, loaded when someone opens it. Budgets as in [modeling.md](modeling.md): 60,000 triangles, 150 draws, 400 KB. At most three of them open at once on a phone.
- **Every standard part exists once, in the library**: `hardware.glb`, under 600 KB, 300 triangles a piece on average. An assembly has an empty node at the bolt's seat, with `extras.shape` set to the shape's id. `factory/attach.mjs` hangs the shapes on, draws equal ones in one go, and follows nodes that move or hide. A thousand bolts of 40 kinds are then under 100 draws. New assemblies should do this. The battery and brakes still have their own bolts.
- **Whole car: car-logger's shell** (2.2 MB), and no fasteners. An assembly shows up in it as a light version: under 3,000 triangles, 4 draws, and 30 KB, so 70 of them stay under 210,000 triangles and 2 MB.
- **Light versions don't exist yet.** We tried to thin out the finished files: with 1% error, the brakes kept 28,000 of their triangles and 285 KB, and the battery about the same. Thinning isn't enough: they need a script that drops what can't be seen from outside first.
- Nothing here was measured on a phone.
