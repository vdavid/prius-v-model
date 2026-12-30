# The hybrid battery

The lithium-ion pack between the front seats: 56 cells, 201.6 V. `blender/make.sh hybrid-battery` builds `battery.glb` from `build.py`. Its fan and the duct from there are in [battery-cooling](../battery-cooling/CLAUDE.md).

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`. The origin is on the floor, in the middle of the 830 mm long case. In `build.py`, X counts from the case's front.
- **`block-1`** … `block-8` hold `cell-<block>-1` … `-7` and `spacers-<block>`. **All 56 cells share one mesh and one material**: clone the material before coloring one, and lower its `metalness` (0.2), or the color looks dull. The material's name is `aluminum-machined`, which other parts of the car have too.
- **Which block is where is assumed.** No public source says. The table is `BLOCKS` in `build.py`, and in the file `extras.blocks` of the node `battery`, beside `blocksAssumed`. An app has to say so.
- **`case`** holds `case-top`, `case-front`, `case-sides` (`case-side-left`, `-right`, `case-nose-left`, `-right`), and `case-base`. Beside it: `frame` (end plates, straps, rails), `busbars` (with `busbar-lid`), `wiring`, `ecu`, `relays` (with the plug's socket), `service-plug`, `plug-cover`, `temperature-sensors`, `air-channels` (they hide the cells from the side), and `ducts`.
- **Its place in the car** is `hybrid-battery-floor` in `frame/points.json`, ± 45 mm along the car. `blender/scene.mjs` and `cross.mjs` put it there.
- **Air**: in through `duct-right`, whose foot hangs below the floor, along `air-channel-right`, between the cells, `air-channel-left`, and out of the slots in `duct-left`. `node blender/leaks.mjs battery-air` tests it. The channels need their foam, or the air goes around the cells.
- **What moves**: `service-plug-handle`, on its two pins, around x: the joint `service-plug-lever-turn` in `parts/hybrid-battery.json`. The plug itself pulls straight up. The real one also slides a bit forward first, which isn't modeled.
- A part with several materials becomes a group in three.js, so `traverse` it to fade or color it. Steel and black sheets are two-sided, since one looks into them.
- No baked shadows: see [materials/CLAUDE.md](../../materials/CLAUDE.md), "Shadows".

## How sure it is

- **Published** by Toyota: 830 × 220 × 370 mm over all, the cell's 111 × 112 × 14, and seven cells per monitoring chip.
- **Measured** off photos, good to about 10 mm. The fit of three photos (`photos.mjs`) puts the lid at 342 ± 10 (drawn: 336), the box's half width at 88 ± 5 (92), and its front at 232 ± 7 (236).
- **Guessed**: the look of a bare cell and of its spacers, the inner end plates, the lower half of the wiring, where the small relay, resistor, and current sensor sit in the junction block, the three temperature sensors, how deep the channels and rear ducts are, the guides' places, the plug's plastic cover, and the lever's 95 degrees.
- **The 370 mm of height** fit from the guides' pins below the floor to the nuts on the lid. The lid's brackets are only 18 mm high, by two photos.
- **Colors**, compared with three photos (`looks` in `photos.mjs`): the case's sides come out between half and twice as bright as in a photo, with no side to it, since metal shows its surroundings. The photos disagree as much with each other: greenish in one garage, blue in another yard. The ducts match. The real case also has scratches, stains, and paint marks, which aren't drawn.
- **Its looks**, part by part beside photos: `node blender/look.mjs hybrid-battery`. The service plug follows eight photos of three used ones, `private/photos/by-number/G3834-48010/`.
