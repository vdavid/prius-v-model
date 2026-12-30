# The parts list's format

`parts/<system>.json` holds a tree of system > assembly > part. `parts/couplings.json` holds what makes parts move together. `parts/sources.json` holds where facts come from. `go run ./cmd/parts check` enforces everything here, and refuses fields it doesn't know.

## What belongs where

One fact has one home. The others link to it, or name the part's id.

- **`parts/`: what a part is.** Sizes, numbers, material, motion, order of removal, sources, and what's missing.
- **[`why/`](../why/README.md): what it's for, and why it's shaped that way.** No sizes there. Its own format is on its first page.
- **An assembly's `CLAUDE.md`: how our model of it is built**, in which frame, how sure each measurement is, and what isn't drawn. A reason that you find there goes into `why/`.
- **`docs/measurements/`**: numbers read out of documents, before they belong to a part.
- `go run ./cmd/parts why <part>` prints all of these for one part.

## Facts

- `{ "value": 296, "unit": "mm", "source": "brembo", "basis": "published" }`.
- **`source`**: one or more ids from `parts/sources.json`, with spaces between. Every known value needs one.
- **`basis`**: how we know. `standard` (follows from a standard, like a thread), `published`, `measured` (on this car or on the real part), `fitted` (worked out from photos by `blender/photos.mjs`, with an error), or `estimated` (by eye, from photos, or reasoned). Sizes and motion need it.
- **`also`**: what other sources say, when there's more than one: `"also": [{ "value": 295, "unit": "mm", "source": "...", "basis": "published" }]`. `value` is the one to build with. When they disagree, `why` says why that one won. Never drop a source that disagrees.
- **Unknown is `"value": null`**, with a `why` that helps the next agent. Never guess a value without `"basis": "estimated"` and a `why`.

## Assembly

- `id`, `name`, `parent` (left out when it's the system), and `catalog_sections`: section numbers for `query -section`.
- `status`: `skeleton` (no parts yet), `listed` (parts are written down), or `modeled`.

## Part

- `id`: unique in the whole list, lowercase with dashes. Ours, never the catalog's.
- `kind`: one of the 20 families of [factory.md](factory.md). `factory/kinds.json` says what every real part of it has, and `go run ./cmd/parts looks -fill-kinds` guesses it from the name.
- `look`: how real it looks beside a photo: `grade`, `by`, `photo`, `view`, `crop`, `without`, `why`. Only written by `go run ./cmd/parts looks -set`: [looks.md](looks.md).
- `name`: our own plain English. `parent`: an assembly or another part.
- `quantity`: a fact, on the whole car. The catalog has no quantities, so it takes another source.
- `applies`: a fact with `yes`, `no`, or `unknown`, and always a `why`.
- `part_number`: a fact. The one for this car, only where it's useful.
- `fastener`: `{ thread: "M10x1.25", length_mm, wrench_mm, class, torque_nm, source, torque_source, why }`. Read [fasteners.md](fasteners.md) before you take a size from a number.
- `material`, `color`: facts. `sizes`: named facts with a unit and a basis. `facts`: anything else.
- `nodes`: the 3D nodes in this repo that show it. **A part counts as modeled only with a node of its own**, and never through a node that shows several parts. `accuracy`: the grade, `none` without nodes.
- **`place`: how we know where it sits.** Every part with nodes has one: `{ "basis": "neighbor", "to": "front-caliper", "why": "…" }`. `why` names the note or the file that says so, when it isn't in `missing`. Write it with `go run ./cmd/parts place -set <part> -basis photo -why …`, or many at once with `-from`.
    - A reason, best first: `published` (a document gives it), `scan`, `photo` (read off one, such as through a fitted camera), `drawing` (the catalog or a maker's drawing shows where), `neighbor` (it follows from the part named in `to`: a bolt in its hole, a clamp on its hose).
    - No reason: `guess` (by eye), `room` (beside what the drawing has it on, where there was room), `unknown` (nobody wrote it down).
    - **A neighbor is as sure as what it follows**: a clip on a cover that stands where there was room counts as `room`.
    - Most were filled by script from older notes. **`unknown` there means that no note says it, so when you know, write it down.**
- **Shape and place are counted apart.** `nodes` means that it's in the car, at its place. A part whose number has a shape in `factory/shapes.json`, and that has no `nodes` yet, counts as "shape only" in `status`. Never give it a node at a made-up place.
- `replaces`: nodes of car-logger's rough model that this part should take over once it's modeled.
- `catalog_groups`: the catalog's codes for this part. Only needed when the part number doesn't find them: for one entry that stands for a left and a right number, or when the number is unknown. `status` matches by them, or else by the part number within the assembly's `catalog_sections`.
- `missing`: what's wrong or unknown, and what to measure or look up to make it better. A `rough` part has to say it.
- `motion` and `removal`: below.

## Masses

`parts/generated/masses.json` has every part's mass. `node blender/weigh.mjs` writes it, never by hand, and `parts/<system>.json` has none of it.

- **`parts`**, by id: `kg` for one of `count`, `basis`, `error` (a share, 0.3 is ± 30%), `source` when published, and `at`, the middle of all of them together in the car, in m. `missing`: it isn't drawn. `sum`: it's made of other parts, which count for themselves, so never add it. `alike`: taken from that part.
- **`nodes`**, by name: `kg`, `center` in m from the node's origin, and `inertia` around that center, `[xx, yy, zz, xy, xz, yz]` in kg·m², all in the node's own axes. That's what a physics engine takes: `xy`, `xz`, and `yz` are the tensor's own entries, with their minus in them. A right side's node is the left's, mirrored with it.
- **`moving`**, by the node that a joint moves: the same for all that hangs on it, at rest, as one rigid body. A wheel with its tire, a door with its glass and lock. **Take this one for a body that moves as a whole.** What moves again within it, such as a window in its door, is in both.
- **`basis`**, best first: `published` (its own number's weight), `whole` (its share of a unit whose weight is published, by our volumes), `closed` (volume times density), `hollowed` (drawn solid, so we take the usual wall of its material), `sheet` (area times a usual wall), and `kind` (not drawn: the middle of its family).
- Where a published weight set the mass, center and inertia still come from our shape, scaled.
- **How sure is a center?** As sure as the part's `place`. The error above is only about its mass.
- `warnings`: what can't be right. `parts check` prints the worst, and `check -masses` all.

## Grades

How true a part's 3D shape is, and what it takes to claim it. When in doubt, take the lower one. The place in the car isn't part of the grade: that has `place`, and doubts about it go into `missing`.

- **`exact`**: within 0.5 mm all over. Everything follows from a standard, a maker's drawing, or measuring or scanning the real part. Bolts, bearings, plugs.
- **`sized`**: its main sizes are `published` or `measured`, good to 1 mm, and they're enough to fix the shape. Details in between are within about 3 mm. A brake disc with a maker's diameter, thickness, and height. **`check` refuses `sized` and `exact` without a `published`, `measured`, or `standard` size**: in the entry, as a `fastener`, or in `factory/shapes.json` for the same number.
- **`shaped`**: the outline follows photos that were fitted together, or one published size plus photos. Within about 10 mm, less for small parts: 5% of its length.
- **`rough`**: the right kind of thing, about the right size and place, by eye. It may be off by several centimeters or 20%.
- **`show`**: nobody can check it, such as the inside of a sealed unit. It only explains how it works.
- **`none`**: not modeled.

## What `status` counts

The catalog's named parts on this car, in five numbers that add up to all that are in the model: own shape at a place with a reason, place not written down, place guessed, place only where there was room, and no shape of their own. **The first one is the number to report.** A part of ours with fewer nodes than names shows only as many names as it has nodes. The others share its shape, such as a seat's foam and frame inside its skin.

## Motion

A list, since a part can move in more than one way. Each entry is a joint. This one belongs to the part `service-plug-lever`:

```json
"motion": [{
  "id": "service-plug-lever-turn",
  "node": "service-plug-handle",
  "joint": "turn",
  "to": "service-plug",
  "axis": { "value": [1, 0, 0], "source": "photos", "basis": "estimated" },
  "limits": { "min": 0, "max": 95, "unit": "deg", "source": "photos", "basis": "estimated", "why": "By eye" }
}]
```

- `id`: unique in the whole list. Couplings refer to it.
- `node`: the node that moves. **`nodes` instead, a list, when several equal pieces each move on their own**, such as 20 wheel nuts: one joint, and each has its own state.
- `joint`:
  - `turn`: around `axis`, in `deg`. A hinge or a shaft.
  - `slide`: along `axis`, in `mm`.
  - `screw`: around `axis`, in `deg`, and along it by `pitch_mm` per turn (a fact). A right-hand thread has a positive pitch: point the axis out of the hole, and positive turns unscrew it. Only a left-hand thread is negative, and its `why` says "left-hand".
  - `ball`: any way around the pivot. `limits.max` is the biggest tilt from rest. `axis` is optional: the direction the tilt is counted from.
  - `shrink`: it gets thinner along `axis`, toward the node's origin, in `mm`. `full_mm` (a fact) is how thick it is at 0, so the node is scaled by `1 − by / full_mm`. A brake lining.
  - `path`: a chain. Its links, all of them in `nodes` and in their order, go around a closed line, in `mm`. `path` (a fact) has the line's points in mm, in the axes of the links' parent, and `pitch_mm` is from one link to the next, so the line is as long as all links together. The first link's first pin is at the first point, and each link turns around `axis` to point at the next pin.
  - `flex`: it bends, like a hose, a boot, a spring, or a cable. No axis. `to` and `also_to` are its two ends. **Its node is a glTF skin** that hangs on both (`kit.flex`), so it follows by itself, in three.js too. Nothing has to be computed or coupled.
  - `fixed`: it never moves against what it's attached to. The default without `motion`, so write it only when that's worth knowing.
- `to`: the part or assembly it moves against. The `parent` when left out.
- **The node's origin is on the pivot, and its rotation is zero at rest.** 0 is how the part sits in the file.
- **`axis` is in the node's own axes**, one unit long, positive by the right-hand rule. For a part without a node it's in the car's axes, which is the same at rest.
- `pivot`: a fact in meters in the car's coordinates, **only while the part has no node**. After that the node's origin is the truth, and `check` refuses a `pivot`.
- **A part that moves two ways at once is two nested nodes**, one joint each. The front wheel steers in one and rolls in the other.
- **`limits.min` or `limits.max` left out means that there is no limit**: a wheel turns forever. **`null` means unknown.** `limits` itself is always there, except for `flex` and `fixed`.
- Data only. No animation, clips, or code in the models: the apps play this.

## Couplings

`parts/couplings.json` is a list. Each names joints by id. A joint has at most one coupling that sets it. Angles in `deg`, slides and `shrink` in `mm`.

**`blender/couplings.mjs` plays them**, for pictures, tests, `clash.py`, and any app: `follow({ 'crankshaft-turn': 90 })` gives every joint that follows, also backward through gears, and with `speeds` it takes rpm. What nobody sets: the car goes straight ahead, then it stands still, and then the engine is off.

- **`linear`**: `output = ratio × input + offset`. `ratio` and `offset` are facts (`offset` is 0 when left out). For gears, chains, belts, and a rack and pinion (then `ratio` is in mm per deg). A minus turns the other way.
- **`crank-slider`**: `input` is the crank's `turn`, `output` the piston's `slide`, `rod` (optional) the rod's `turn` around the piston pin. `crank_radius`, `rod_length` (mm), and `phase` (deg) are facts. `crank_offset` (mm, 0 when left out) is how far the cylinder's middle line passes beside the crank's axis: positive when it lies on the side that the crank pin swings to in the first quarter turn from the top, with `input` growing. With `a = input + phase`, `r` the radius, `l` the rod, and `e` the offset: the pin is `r·cos a + √(l² − (r·sin a − e)²)` above the crank's axis, `a = 0` points the crank along the cylinder, and the slide is that minus its value at `input = 0`.
- **`planetary`**: `sun`, `ring`, and `carrier` are joints, `sun_teeth` and `ring_teeth` facts. Any two set the third: `sun_teeth × sun + ring_teeth × ring = (sun_teeth + ring_teeth) × carrier`. The carrier has no teeth of its own. `planet` and `planet_teeth` are optional, for drawing the small gears.
- **`differential`**: `left`, `right`, and `carrier` are joints. Any two set the third: `left + right = 2 × carrier`. `planet`, `side_teeth`, and `planet_teeth` are optional, for the small gears on their pin: `(left − carrier) × side_teeth / planet_teeth`.
- **`table`**: `points` is a fact, a list of `[input, output]` pairs with straight lines between. For whatever isn't linear, such as the steering arms, the suspension, and cams.
    - `every` (a fact): it starts over after that much input. A cam: 360. The points go from 0 to it, and end where they start.
    - `phase` (a fact) is added to the input, and `plus` names a joint whose value is added as well, such as the shift of a variable camshaft.
    - `like` instead of `points`: the id of a table whose points this one uses. Four cylinders need one curve.

- **`grid`**: a table with two `inputs`, `a` and `b`. `points` is a fact, `{ "a": [...], "b": [...], "out": [[...], ...] }`: a row for each value of `a`, with a number for each of `b`, straight in between. The rack and the arm together set how a front strut stands. An input that nobody sets counts as 0.
- **`mean`**: `output` is the mean of its `inputs`. A twisting beam's middle, between both wheels.

**Left and right**: models have the left side only, and the right side's joints are the same ids with `@right` at the end (`front-lower-arm-swing@right`). A coupling with **`mirror`** holds there too. `mirror` names the inputs that both sides share, each with the sign it has on the right: `{ "steering-rack-slide": -1 }`, since a rack that slides to the left moves outward on one side and inward on the other. `{}` when there's none. As long as nobody gives the right side a value of its own, it does what the left one does.

Every coupling has an `id`, a `type`, and a `why` in plain words.

## Removal

What it takes to get a part off. The first use of the model is maintenance.

```json
"removal": {
  "after": ["front-wheel"],
  "undo": ["front-caliper-slide-bolt"],
  "out": [0, 0.06, -0.12],
  "how": "Hang the caliper up. Never let it hang on the hose.",
  "source": "repair-manual-us"
}
```

- `after`: parts that have to be off first. Only direct ones: the apps follow the chain. `check` refuses circles.
- `undo`: the fasteners that hold it, as part ids. Each comes out along its own joint. Their size and torque are in their own `fastener`.
- `out`: the way it comes off, in meters in the car's axes, for the car's left side when there's one on each.
- `how`: one or two sentences, in our own words.
