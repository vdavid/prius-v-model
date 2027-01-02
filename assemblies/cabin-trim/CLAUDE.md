# What lines the cabin

Headlining, covers of the pillars and around the rear side windows, sill plates, kick panels, sun visors, grab handles, lamps, mirror, camera, and curtain airbags. `blender/make.sh cabin-trim`. The carpet and the load space's trim are in [load-floor](../load-floor/CLAUDE.md), and the doors' linings and the seals around the openings in `assemblies/doors`.

- **It follows the body**: `opening()` finds the flange around each door opening from `assemblies/body/shape.py`, and the headlining hangs below the roof's skin. When the body's fit changes, build it again.
- **The headlining's height: 56 mm below the roof's outer skin, in the middle.** At the map lamp two photos give 55 (± 16), at the room lamp one photo gives 58 (± 20). It wasn't fitted to the published load space, and still leaves 724 and 795 mm there, where Toyota says 730 and 775. So it's good to about ± 15. Toward the sides it goes down to the door openings, by eye.
- **In front it wraps down over the windshield pillar's cover** and ends in a joint across it (`SEAM`), read off `cabin/uk-1-big.jpg` through its fitted camera, ± 20. **What's an edge here lies over its neighbor**: each pillar's cover goes up behind the headlining. Where two only met, one saw steel, wires, and the folded airbag through the gap. After a change, look from each seat with `wiring` in the picture too: wires that `room.py` found no way for run through the cabin.
- **Mirror, camera, and their cover hang on the glass** (`BACK`, and `shape.under_glass` for the camera in `sensors`): all go along with the camera's window in the print.
- **Look at the corners from `[0.3, 1.2, 0.1]` toward `[0.6, 1.36, 0.4]`, too**, with `wiring` and `body-shell`: from there one saw a cable beside the pillar's cover, and bare steel over the door's seal, that the driver's seat hid.
- **Cloth or plastic**: headlining and visors are napped cloth (`fabric-gray`). All pillars' covers, rails, handles, and lamps are smooth molded plastic (`plastic-trim-gray`). `uk-1-big.jpg` shows both side by side at that joint.
- **The mirror** is 87810-0WW30, which dims by itself: outline off a photo that looks straight at it, rear and foot off photos of that very number (`private/photos/by-number/87810-0WW30`). Guessed: its depth (33), and how far to the front it hangs (± 45). `web/src/drive/view/mirrors.ts` takes the glass from `look-inner-mirror`: the only `chrome` in there has to be the glass.
- **The camera's cover** (86466-47040) is as wide as the black field on the glass. The real one has a notch for the mirror's foot and a second small cover behind it, for which there's no photo.
- **Inside height**: Toyota's 1,220 mm from floor to lining puts the front carpet at about 310 mm. `load-floor` has it at 312 in front of the seats since the accelerator's foot needs that too, and at 350 under them, where the rails stand.
- **The photo from the side** (`private/photos/cabin/lhd-13.jpg`) was fitted with the right rear window's corners. It shows the rear door's handle near z −485, where `assemblies/doors` has it at −311.
- **What moves**: visors (they flip down, then swing to the side window), grab handles, the box for glasses, lamp lenses, the room lamp's switch, and the mirror on its ball.
- A visor that swings to the side runs into the front grab handle unless it's flipped down.
- **The step at the rear doors** has the wave of the real one (`rear_step`), off `cabin/uk-13-big.jpg`, ± 25 mm. Its wall can't stand closer to the seat than x 712, since our floor's rail lies there.
- **By eye**: all covers' bulges, the visors' outline, the airbags' way behind the lining, and the camera's shape. The cover beside the windshield is two parts here, and one on the car, and its foot is wider there, with a fold across it (`uk-1-big.jpg`, `uk-2-big.jpg`).
- **Over the photos, with the whole cabin**: `node blender/photos.mjs cabin-trim --draw`.

## The cabin beside photos: what's left

`node blender/cabin.mjs` and look. By how much one sees of it:

- **Headrests and seat backs** are thinner and more pointed than the real ones (`lhd-13`), and the front backs' rears lack their pockets' depth.
- **The third row's backs leave a slit between them, and one before the deck board**. The real carpet runs on (`de-boot`).
- **The front carpet ends at z 1000**, so painted steel shows between it and the cover below the glove box.
- **The lamp unit behind the mirror** hangs lower and is wider in front (266 mm by the photos, ours 226), with a rounded cloth-like rim.
- **Bare steel shows** between the cover beside the third row and the tailgate's seal, up to 60 mm wide, and a few white brackets of the curtain airbag along the front doors' seal.
- **Silver trim looks too bright** beside the photos in our light.
- **The front door's seal and frame have a square lower rear corner**, the real ones a round one.
- **Touching by up to 5 mm, and why**: the battery's gas hose in a floor without its hole; the third row's frame and the fuel filler's holders (2 mm); the 12 V battery's lower edge and the floor's slope (2 mm, both by eye); the rear carpet and the 12 V cable, where it comes out of it (4 mm).
- **Weight**: linings, carpets, and load floor lack about 23 kg of what a Venza has. Not drawn: sound mats on the sheets, felt behind the linings, and the thick pad on the wall to the engine.
