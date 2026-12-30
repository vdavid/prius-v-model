# The modeling tools

`blender/make.sh hybrid-battery` builds an assembly, runs its test, and draws it. Needs Blender 5.3.1 (`$BLENDER` or Homebrew's), Node, pnpm, and Playwright's headless Chromium. How to work with them: [docs/modeling.md](../docs/modeling.md).

- **`kit.py`**: what `build.py` files draw with. Frame: millimeters, X to the car's rear, Y to its right, Z up. `begin(place)` empties Blender and says which place becomes the file's origin; `finish(path)` lists the triangles, exports, packs, and ends Blender with an honest exit code.
    - `size(value, grade, note)`: every size, `published`, `measured`, or `guessed`.
    - `Geo` collects triangles by material. These add to one: `box` (beveled), `slab` (flat outline with holes and a thickness), `sheet` (pressed steel), `lathe`, `bolt`, `tube` (cable; `ridge` makes it corrugated), `loft` (hose or duct through outlines). `put` copies one shape into another, moved or mirrored.
    - `sheet` takes `Press` fields (pressed in or out, with a slope), a `Profile` (the bends, seen from the edge), holes, and `rolls` (round edges). A press's corner radius must be at least its slope.
    - `rect`, `circle`, `fillet`: outlines. `frame(origin, a, b)`: a matrix that lays an outline's x and y along `a` and `b`.
    - `mesh_of` for a mesh that several nodes share, and `node(name, parent, at, geo or mesh, **extras)`.
    - `LOOKS`: one palette for the whole car. A material that only one assembly has is added there: `LOOKS['cell'] = …`.
- **`pack.mjs`**: Blender's raw export to a small .glb (meshopt). **It moves and scales nodes that hold a mesh**: only ever add to their position.
- **`stills.mjs`**: draws `shots.mjs` with three.js. One picture of all goes to `renders/<assembly>.webp`, in git; single ones to `.out/`.
- **`photos.mjs`**: fits sizes and cameras to points on photos, and lays the model over them. `sheet()` makes the points of the [marker sheet](../docs/photo-list.md). Test: `node --test blender/photos.test.mjs`.
- **`motions.mjs`**: the joints from the parts list, for poses in `shots.mjs` and for the tests.
- **`gltf.mjs`**: reads a .glb for the tests. **`browser.mjs`**: the headless browser.
- The assemblies have no packages of their own: what they need from npm goes through here.
