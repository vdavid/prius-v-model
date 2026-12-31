# The dashboard

Pad, beam, both glove boxes, vents, instruments, radio, climate panel, switches, shift lever, airbags, and covers. `blender/make.sh dashboard`. The steering wheel's spokes, keys, and airbag are in [steering-wheel](../steering-wheel/build.py), and hang on the leather rim in [steering-and-suspension](../steering-and-suspension/CLAUDE.md).

- **Its frame** is the car's. Everything visible lies in two surfaces: `FACE`, from the windshield over the seam down to the feet, and `ST`, the center stack. Panels are outlines in them (`blender/cabin.py`), so they're flush, and moving a profile moves all of them.
- **Where things are comes from three cabin photos of Toyota UK**, mirrored, since that car is right-hand drive: `uv run assemblies/dashboard/fit/cameras.py` fits them. The files name the lenses, the radio's 6.1 inch screen sets the scale, and the door mirror and the horizon tie it to the car. Points miss by 2 px, places are good to ± 10 mm across, ± 16 up, ± 35 along the car. **`fit/place.py` turns pixels into places, and back: use it for anything in the cabin.**
- **Over the photos**: `node blender/photos.mjs dashboard --draw`. Other assemblies of the cabin can import `cabin()` from `photos.mjs`.
- **What moves**: both glove boxes, vent blades, the shift lever (left for N, up for R, down for D or B; it springs back), keys, knobs, the climate dial, the cup holder, and the socket's lid.
- **The way to the cabin filter**: open the lower glove box, take off its lid, or unhook the whole box. The filter's case is agreed with the climate's assembly: its lid is at (−330, 775, 872) and the filter pulls out to the rear.

## Not known

- **No head-up display**: the catalog draws the cover over its switches (55549B) only for cars without one, and this car has it. No photo of the car's dashboard top was looked at.
- By eye: all behind the skin, the panel around the column (hidden by the wheel in every photo), and the upper box's depth. The beam's place is what the column, the heater box, and the boxes leave.
- **What the screens and keys show is real** (`labels/screen-*`, `labels/key-*`): signs, order, and style are from this car's own cabin photo and Toyota UK's. The numbers on them are examples.
- **The instruments' three pictures are the drive's own**: `pnpm -C web displays labels` writes `screen-speed`, `-display`, and `-clock` from `web/src/drive/view`, which follows David's photos of his car. The climate panel's and the radio's are drawn.
- **A dark wall closes the hollow around the steering column**, 30 mm behind the driver's panel. By eye.
- 15 mm of the instruments' hood go into the pad: on the real one they're one piece.
