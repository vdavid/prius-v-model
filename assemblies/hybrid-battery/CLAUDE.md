# The hybrid battery

The lithium-ion pack between the front seats: 56 cells, 201.6 V. `blender/make.sh hybrid-battery` builds `battery.glb` (954 KB, 178,821 triangles) from `build.py`.

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`. The origin is on the floor, in the middle of the 830 mm long case. In `build.py`, X counts from the case's front.
- **`block-1`** … `block-8` hold `cell-<block>-1` … `-7` and `spacers-<block>`. **All 56 cells share one mesh and one material**: clone the material before coloring one, and lower its `metalness` (0.2), or the color looks dull. The material's name is `aluminum-machined`, which other parts of the car have too.
- **Which block is where is assumed.** No public source says. The table is `BLOCKS` in `build.py`, and in the file `extras.blocks` of the node `battery`, beside `blocksAssumed`. An app has to say so.
- **`case`** holds `case-top`, `case-front`, `case-sides` (`case-side-left`, `-right`), and `case-base`. Beside it: `frame` (end plates, straps, rails), `busbars` (with `busbar-lid`), `wiring`, `ecu`, `relays` (with the plug's socket), `service-plug`, `air-channels` (they hide the cells from the side), and `ducts`.
- **What moves**: `service-plug-handle`, on its two pins, around x: the joint `service-plug-lever-turn` in `parts/hybrid-battery.json`. The plug itself pulls straight up. The real one also slides a bit forward first, which isn't modeled.
- A part with several materials becomes a group in three.js, so `traverse` it to fade or color it. Steel and black sheets are two-sided, since one looks into them.
- No baked shadows: see [materials/CLAUDE.md](../../materials/CLAUDE.md), "Shadows".

## How sure it is

- **Published** by Toyota: 830 × 220 × 370 mm over all, the cell's 111 × 112 × 14, and seven cells per monitoring chip.
- **Measured** off photos, good to about 10 mm. The fit of three photos (`photos.mjs`) puts the lid at 342 ± 10 (drawn: 336), the box's half width at 88 ± 5 (92), and its front at 232 ± 7 (236).
- **Guessed**: the look of a bare cell and of its spacers (a photo of a cutaway shows more black and less metal), the inner end plates, the lower half of the wiring, the junction block, how deep the air channels and rear ducts are, the lever's 95 degrees, and whether the 830 mm include the cables' sleeve in front.
- **Known to differ**, seen with the model laid over the photos: the brackets on the lid are flatter in reality and have side lips, the nose lacks the step around the plug's hole and the brown sensor on its bracket, and the relay block's two poles stand slanted.
- **Colors**, compared with three photos (`looks` in `photos.mjs`): the case's sides come out between half and twice as bright as in a photo, with no side to it, since metal shows its surroundings. The photos disagree as much with each other: greenish in one garage, blue in another yard. The ducts match. The real case also has scratches, stains, and paint marks, which aren't drawn.
- Labels have the real ones' colors and places, and no text. **Its looks**, part by part beside photos: `node blender/look.mjs hybrid-battery`. The service plug follows eight photos of three used ones, `private/photos/by-number/G3834-48010/`.
