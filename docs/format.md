# The parts list's format

`parts/<system>.json` holds a tree of system > assembly > part. `parts/couplings.json` holds what makes parts move together. `parts/sources.json` holds where facts come from. `go run ./cmd/parts check` enforces everything here, and refuses fields it doesn't know.

## Facts

- `{ "value": 296, "unit": "mm", "source": "brembo", "basis": "published" }`.
- **`source`**: one or more ids from `parts/sources.json`, with spaces between. Every known value needs one.
- **`basis`**: how we know. `standard` (follows from a standard, like a thread), `published`, `measured` (on this car), or `estimated` (by eye, from photos, or reasoned). Sizes and motion need it.
- **`also`**: what other sources say, when there's more than one: `"also": [{ "value": 295, "unit": "mm", "source": "...", "basis": "published" }]`. `value` is the one to build with. When they disagree, `why` says why that one won. Never drop a source that disagrees.
- **Unknown is `"value": null`**, with a `why` that helps the next agent. Never guess a value without `"basis": "estimated"` and a `why`.

## Assembly

- `id`, `name`, `parent` (left out when it's the system), and `catalog_sections`: section numbers for `query -section`.
- `status`: `skeleton` (no parts yet), `listed` (parts are written down), or `modeled`.

## Part

- `id`: unique in the whole list, lowercase with dashes. Ours, never the catalog's.
- `name`: our own plain English. `parent`: an assembly or another part.
- `quantity`: a fact, on the whole car. The catalog has no quantities, so it takes another source.
- `applies`: a fact with `yes`, `no`, or `unknown`, and always a `why`.
- `part_number`: a fact. The one for this car, only where it's useful.
- `fastener`: `{ thread: "M10x1.25", length_mm, wrench_mm, class, torque_nm, source, torque_source, why }`. Read [fasteners.md](fasteners.md) before you take a size from a number.
- `material`, `color`: facts. `sizes`: named facts with a unit and a basis. `facts`: anything else.
- `nodes`: the 3D nodes that show it. `accuracy`: the grade of what's modeled (AGENTS.md has the grades), `none` without nodes.
- `missing`: what to measure or look up to make it better.
- `motion` and `removal`: below.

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
- `joint`:
  - `turn`: around `axis`, in `deg`. A hinge or a shaft.
  - `slide`: along `axis`, in `mm`.
  - `screw`: around `axis`, in `deg`, and along it by `pitch_mm` per turn (a fact). Positive turns move it along the axis' positive direction, so a normal right-hand bolt that comes out along its axis has a negative pitch.
  - `ball`: any way around the pivot. `limits.max` is the biggest tilt from rest. `axis` is optional: the direction the tilt is counted from.
  - `flex`: it bends, like a hose, a boot, or a cable. No axis. `to` and `also_to` are its two ends.
  - `fixed`: it never moves against what it's attached to. The default without `motion`, so write it only when that's worth knowing.
- `to`: the part or assembly it moves against. The `parent` when left out.
- **The node's origin is on the pivot, and its rotation is zero at rest.** 0 is how the part sits in the file.
- **`axis` is in the node's own axes**, one unit long, positive by the right-hand rule. For a part without a node it's in the car's axes, which is the same at rest.
- `pivot`: a fact in meters in the car's coordinates, **only while the part has no node**. After that the node's origin is the truth, and `check` refuses a `pivot`.
- **A part that moves two ways at once is two nested nodes**, one joint each. The front wheel steers in one and rolls in the other.
- **`limits.min` or `limits.max` left out means that there is no limit**: a wheel turns forever. **`null` means unknown.** `limits` itself is always there, except for `flex` and `fixed`.
- Data only. No animation, clips, or code in the models: the apps play this.

## Couplings

`parts/couplings.json` is a list. Each names joints by id. A joint has at most one coupling that sets it. Angles in `deg`, slides in `mm`.

- **`linear`**: `output = ratio × input + offset`. `ratio` and `offset` are facts (`offset` is 0 when left out). For gears, chains, belts, and a rack and pinion (then `ratio` is in mm per deg). A minus turns the other way.
- **`crank-slider`**: `input` is the crank's `turn`, `output` the piston's `slide`, `rod` (optional) the rod's `turn` around the piston pin. `crank_radius`, `rod_length` (mm), and `phase` (deg) are facts. With `a = input + phase`, `r` the radius, and `l` the rod: the pin is `r·cos a + √(l² − r²·sin² a)` from the crank's axis, `a = 0` is top dead center, and the slide is that minus its value at `input = 0`.
- **`planetary`**: `sun`, `ring`, and `carrier` are joints, `sun_teeth` and `ring_teeth` facts. Any two set the third: `sun_teeth × sun + ring_teeth × ring = (sun_teeth + ring_teeth) × carrier`. The carrier has no teeth of its own. `planet` and `planet_teeth` are optional, for drawing the small gears.
- **`table`**: `points` is a fact, a list of `[input, output]` pairs with straight lines between. For whatever isn't linear, such as the steering arms and the suspension.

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
- `undo`: the fasteners that hold it, as part ids. Their size and torque are in their own `fastener`.
- `out`: the way it comes off, in meters in the car's axes, for the car's left side when there's one on each.
- `how`: one or two sentences, in our own words.
