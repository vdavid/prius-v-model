# The modeling tools

`blender/make.sh hybrid-battery` builds an assembly, runs its test, and draws it. Needs Blender 5.3.1 (`$BLENDER` or Homebrew's), Node, pnpm, and Playwright's headless Chromium. How to work with them: [docs/modeling.md](../docs/modeling.md).

- **`kit.py`**: what `build.py` files draw with. Frame: millimeters, X to the car's rear, Y to its right, Z up. `begin(place)` empties Blender and says which place becomes the file's origin; `finish(path)` lists the triangles, exports, packs, and ends Blender with an honest exit code.
    - `size(value, grade, note)`: every size, `published`, `measured`, or `guessed`.
    - `Geo` collects triangles by material. These add to one: `box` (beveled), `slab` (flat outline with holes and a thickness), `sheet` (pressed steel), `lathe`, `bolt`, `tube` (cable; `ridge` makes it corrugated), `loft` (hose or duct through outlines). `put` copies one shape into another, moved or mirrored.
    - `cast`: melts overlapping closed shapes into one casting with soft corners. `revolve`: a closed outline turned around z, hollow or partial, with a material per edge (disc, rim, tire). `drilled`: a round plate with real holes, also stepped or chamfered, to close a `revolve` that leaves an edge open with None. `fastener`: a hex bolt by its real sizes.
    - `sheet` takes `Press` fields (pressed in or out, with a slope), a `Profile` (the bends, seen from the edge), holes, and `rolls` (round edges). A press's corner radius must be at least its slope.
    - `rect`, `circle`, `fillet`: outlines. `frame(origin, a, b)`: a matrix that lays an outline's x and y along `a` and `b`.
    - `mesh_of` for a mesh that several nodes share, and `node(name, parent, at, geo or mesh, **extras)`. `standard(name, parent, at, shape, way)`: a bolt from the shared library.
    - **Materials go by name**, from [materials/materials.json](../materials/materials.json): `box(geo, 'steel-bare', …)`. A wrong name fails and says which are close. `turned(geo, center, axis)` lets the grooves of turned metal run around an axis; `lathe` does it by itself. Everything else gets its texture coordinates in `mesh_of`.
- **`materials.mjs`**: writes the material libraries, and repaints all assemblies after a change. `node blender/materials.mjs orange` searches. **`textures.mjs`** computes the grain, **`board.mjs`** draws the board, **`cost.mjs`** times full against light. How to work with them: [materials/CLAUDE.md](../materials/CLAUDE.md).
- **`clash.py`**, or `make.sh <assembly> --clash`: which parts poke through each other, at rest and at both ends of each joint, with linear couplings followed. `MEANT` in a `build.py` names what's on purpose. It misses a small part that's wholly inside another.
- **`pack.mjs`**: Blender's raw export to a small .glb (meshopt), with the light materials filled in, and tangents for turned metal, so that its reflections are round. **It moves and scales nodes that hold a mesh**: only ever add to their position.
- **`stills.mjs`**: draws `shots.mjs` with three.js. One picture of all goes to `renders/<assembly>.webp`, in git; single ones to `.out/`. It uses the full materials, a studio, and a live shadow. Per shot: `takeOff: [parts]` (in the real order, from the parts list), `right: [corners]`, `place: 'outdoor'`, `light: true` for the phone's materials, `ground: false`.
- **`photos.mjs`**: fits sizes and cameras to points on photos, and lays the model over them. With `looks` (places in the photo's pixels, one of them `white`), `--draw` also prints the photo's color beside the model's. `sheet()` makes the points of the [marker sheet](../docs/photo-list.md). Test: `node --test blender/photos.test.mjs`.
- **`motions.mjs`**: the parts and joints from the parts list, and what has to come off first, for poses in `shots.mjs` and for the tests.
- **`load.mjs`**: how big, and how fast to load and draw, here or on a phone (`--serve`).
- **`gltf.mjs`**: reads a .glb for the tests. **`browser.mjs`**: the headless browser.
- The assemblies have no packages of their own: what they need from npm goes through here.
