# The 12 V battery

In the boot, behind the right rear wheel: battery, tray, hold-down bracket, both cables, the fuse block on plus, and the hose for its gas. `blender/make.sh battery-12v` builds `battery-12v.glb` (111 KB, 16,000 triangles).

- **`BAT` in `build.py`** is the battery's own frame: x along its length to the front, z up, turned by 12 degrees.
- **Minus comes off first.** The parts list has that order, and the pictures and the test follow it.

## How sure it is

- **The battery's size is published**, 238 x 129 x 227 mm. Its posts are thin ones (T3) by a shop's data for this battery. Another page on it says T1.
- **The lookup by chassis number names another number**, 28800-37092, for which nobody publishes sizes.
- **Its place comes from Toyota's rescue sheet**, where it's a symbol: ± 80. **Its height is settled**: a photo through the tailgate (`load-floor/de-boot.jpg`) shows a level board over this corner, as on the left, so the battery and the hood on plus fit between the floor (y 441 to 456) and that board's underside (699). That leaves 10 mm. Which way around it stands is a guess.
- **The plug of its gas hose goes through the floor**, 5 mm into the sheet, whose hole isn't cut there yet.
- **All the rest is by eye** from the drawings, built around the battery's size.
