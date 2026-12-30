# The library of small parts

Bolts, nuts, screws, clips, clamps, pins, and seals of this car, each once. `go run ./cmd/factory shapes`, then `blender/make.sh hardware`, builds `hardware.glb` (407 KB, 148 shapes, about 300 triangles each) from `factory/shapes.json`. How they get their sizes and grades: [docs/factory.md](../../docs/factory.md).

- **A node's name is the shape's id**: its kind and its part number, `bolt-9155180620`. All sit at the origin, so show one at a time, or hang them on a model's nodes with `factory/attach.mjs`.
- **How each stands**, in the file's axes: y = 0 is where it presses on what it holds, `+y` points out of the metal, and the shank goes down. Rings and clamps start at 0 and go up. The test holds every shape to that, also one from a CAD file.
- **It has no places.** A shape here counts as "shape only" until an assembly puts it somewhere.
- **Not a motion**: `extras.out` only spreads them for the picture.
- **Simplified**: threads are smooth and drawn at the outer diameter, spring washers lie flat, a clip's legs are plain wedges.
