# The pedals

What the driver's feet work: brake pedal, accelerator, and the parking brake's pedal with its front cable and the equalizer on the tunnel. `blender/make.sh pedals` builds `pedals.glb` (200 KB, 28,000 triangles) from `build.py`, in the car's millimeters.

- **The brake pedal is built around the booster's rod**, which is in [bay-electrics-and-fluids](../bay-electrics-and-fluids/CLAUDE.md): `EYE` is where its pin goes through the rod's fork, and the bracket stands on the booster's four studs. Moved the booster? Change `EYE` and `WALL`. The test holds both files to each other.
- **What moves**: `brake-pedal-turn` pushes the rod, takes the stroke sensor's lever along, and closes all four brakes ([brakes-and-wheels](../brakes-and-wheels/CLAUDE.md), `press.mjs`). `parking-pedal-turn` pulls the front cable and the equalizer, and with them the rear cables ([brake-lines](../brake-lines/CLAUDE.md)) and the levers that spread the shoes ([brakes-and-wheels](../brakes-and-wheels/CLAUDE.md)). `accelerator-pedal-turn` works nothing: a sensor in its housing reads it.
- **In the parts list** these parts are in `foot-controls`, also the accelerator.

## How sure it is

- **The shape of accelerator and stroke sensor** follows photos of used ones with this car's numbers, by eye and without a scale. The brake pedal follows the catalog's drawing, and photos of the Auris hybrid's and the Prius's.
- **The parking brake's pedal** is by eye from the drawing only.
- **The equalizer's place is the best number here**, ± 30 along the car. Both rear cables' tubes were measured backward from the wheels, by their published lengths, along the way that the crash lab's photos show. Both end at the same place, though nothing told them to. A photo of a Prius v without its console shows that place under a plate between the seats.
- **All other places are guesses** in the range that `frame/points.json` gives them, ± 50 to 80. So are strokes and lever ratios: nobody published them.
