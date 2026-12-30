# Oil

The filter that screws on, its bracket, the drain plug, and the dipstick. The pan is in `engine-core`, the filler cap in [spark-plug-area](../spark-plug-area/CLAUDE.md). `blender/make.sh oil` builds `oil.glb` (162 KB, 28,000 triangles).

- **The filter is behind the pan, on the car's right.** It points to the car's left and about 25 degrees down. NHTSA's photo of a 2013 Prius v from below shows it (`frame/underbody.mjs`), with the older filter insert in its plastic cap. This car, built after 2017-09, has the can, on another bracket with the same bolts in the drawing.
- **`mount-` nodes** hold the slants, so filter, plug, and dipstick each move along their own y.
- **The dipstick's stick is stiff here.** The real one bends in its tube, so pulled out it looks bent.

## How sure it is

- **Filter**: size and thread published. Place ± 15 across and along, ± 20 in height.
- **Drain plug**: ± 10, laid on the pan. Its head follows the wrench size, 14 mm.
- **Bracket**: by eye from the drawing. No used one was for sale.
- **Dipstick**: the handle's place is measured in the scan. The tube's bends are by photos of used ones, and where it enters the engine is a guess.
- **Oil runs through bracket and filter**: in at the lower ring, around the thread, through the paper, and back up to the upper ring. The ways inside are plausible, by the two rings and the two blind plugs. `ways.json` has the dipstick's tube, written by the build.
