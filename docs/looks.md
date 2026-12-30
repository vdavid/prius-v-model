# How real a part looks

A part can have the right size and still look like a toy: a cable without ribs, a box without a draft, a cover without clips. This page is about that, and only that. For sizes there's `accuracy` ([format.md](format.md), "Grades").

**The rule: details that every real part of its kind has belong to the first version, and they come from the library.** They cost one line each. Shaping by eye until it looks right is still a waste of time: get the kind right, take its details, compare once with a photo, and go on.

## While you build

1. **Give the part its `kind`** in the parts list, one of the 20 families of [factory.md](factory.md). `factory/kinds.json` says in words, and as a list, what every real part of that kind has.
2. **Look at [the board](../renders/details.webp)**, and take the details from `blender/details.py`:
   - cables: `loom` (ribbed sleeve; `near=False` for meters of it), `taped`, `wires`, `tie`, `flag` (a paper tag), `plug`
   - hoses: `hose` with its `clamps='spring' | 'worm' | 'ear'`, or `None` when they're parts of their own; `pipe`, `boot`
   - cast: `housing` for a whole box on its flange. For a free shape `kit.cast` or `loft`, plus `boss`, `rib`, `ribs`, `fins`, `seam_line`, `pins`, `raised` (letters)
   - molded: `molded` for a whole cover or box, or your own `loft` plus `clip`, `ribs`, `raised`, `seam_line`
   - pressed: `pressed` with `beads`, bolt `seats`, `holes`, a `flange`, and `spots`; `spot_welds`, `spot_line`, `weld`
   - on all: `bolt` (Toyota's marks for its strength, a nut on a stud, a worker's paint `dab`), `sticker` ('warning', 'code', 'number', 'text')
3. **Something real is missing in the library? Ask if a second part would have it.** If so, it goes into `details.py`, with a sample in `assemblies/details/build.py`. If not, draw it in your `build.py`, and note it with `has(geo, 'clips')`.
4. `blender/make.sh <assembly>`, then **`go run ./cmd/parts looks <assembly>`** lists which of your parts lack something. Before you finish, it's empty, or `-set <part> -without 'clips=held by two bolts, photo x'` says why.

**Geometry where it shows in the outline, a texture where it doesn't.** Ribs of a sleeve near the eye are geometry, tape is a texture, and so are the ribs of a sleeve in the far corner. Equal pieces share one mesh (`mesh_of`), and all parts share one copy of each texture.

**Sizes of details** are on top of `details.py`: from standards and makers where there are any, or counted in photos.
