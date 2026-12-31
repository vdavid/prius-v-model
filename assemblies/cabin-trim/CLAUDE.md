# What lines the cabin

Headlining, covers of the pillars and around the rear side windows, sill plates, kick panels, sun visors, grab handles, lamps, mirror, camera, and curtain airbags. `blender/make.sh cabin-trim`. The carpet and the load space's trim are in [load-floor](../load-floor/CLAUDE.md), and the doors' linings and the seals around the openings in `assemblies/doors`.

- **It follows the body**: `opening()` finds the flange around each door opening from `assemblies/body/shape.py`, and the headlining hangs below the roof's skin. When the body's fit changes, build it again.
- **The headlining's height: 56 mm below the roof's outer skin, in the middle.** At the map lamp two photos give 55 (± 16), at the room lamp one photo gives 58 (± 20). It wasn't fitted to the published load space, and still leaves 724 and 795 mm there, where Toyota says 730 and 775. So it's good to about ± 15. Toward the sides it goes down to the door openings, by eye.
- **Inside height**: Toyota's 1,220 mm from floor to lining puts the front carpet at about 310 mm. `load-floor` has it at 312 in front of the seats since the accelerator's foot needs that too, and at 350 under them, where the rails stand.
- **The photo from the side** (`private/photos/cabin/lhd-13.jpg`) was fitted with the right rear window's corners. It shows the rear door's handle near z −485, where `assemblies/doors` has it at −311.
- **What moves**: visors (they flip down, then swing to the side window), grab handles, the box for glasses, lamp lenses, the room lamp's switch, and the mirror on its ball.
- A visor that swings to the side runs into the front grab handle unless it's flipped down.
- **The step at the rear doors** has the wave of the real one (`rear_step`), off `cabin/uk-13-big.jpg`, ± 25 mm. Its wall can't stand closer to the seat than x 712, since our floor's rail lies there.
- **By eye**: all covers' bulges, the visors' outline, the airbags' way behind the lining, and the camera's shape. The cover beside the windshield is two parts here, and one on the car.
- **Over the photos, with the whole cabin**: `node blender/photos.mjs cabin-trim --draw`.

## The cabin beside photos: what's left

`node blender/cabin.mjs` and look. By how much one sees of it:

- **Headrests and seat backs** are thinner and more pointed than the real ones (`lhd-13`), and the front backs' rears lack their pockets' depth.
- **The third row's backs leave a slit between them, and one before the deck board**. The real carpet runs on (`de-boot`).
- **The front carpet ends at z 1000**, so painted steel shows between it and the cover below the glove box.
- **Silver trim looks too bright** beside the photos in our light.
- **The front door's seal and frame have a square lower rear corner**, the real ones a round one.
- **Touching by up to 5 mm, and why**: the battery's gas hose in a floor without its hole; the third row's frame and the fuel filler's holders (2 mm); the 12 V battery's lower edge and the floor's slope (2 mm, both by eye); the rear carpet and the 12 V cable, where it comes out of it (4 mm).
- **Weight**: linings, carpets, and load floor lack about 23 kg of what a Venza has. Not drawn: sound mats on the sheets, felt behind the linings, and the thick pad on the wall to the engine.
