# Exhaust

Manifold, front pipe with catalysts and heat recovery, tail pipe with silencer, sprung joints, hangers, and shields. `blender/make.sh exhaust`.

- **Its frame** is the car's: meters, y up, front `+z`, left `+x`. The manifold hangs on the engine's place in `blender/engine.py`.
- **This car has the heat recovery** (lookup by chassis number). **The catalysts are in the front pipe**, not in the manifold.
- **Nothing turns by itself**: bolts and nuts unscrew. How the actuator moves its flap isn't known, so it stands still.

## How sure it is

- **From the heat recovery to the tail: ± 12 mm across and along**, by three photos of American cars whose front and tail pipe have our numbers. `node blender/photos.mjs exhaust --draw` lays the model over them.
- **Heights ± 35 mm.** What limits them: 145 mm of published ground clearance, the beam's travel, and the silencer as seen from behind.
- **By eye**: the manifold's pipes (from a drawing, within a dealer's box size), where it meets the front pipe (± 40), the first can, and all shields.
- **Its weight** is by number, 17 kg: every version of the front pipe is listed with 5.5 to 5.7. The manifold is drawn 2.3 kg heavier than its 3.3: its pipes have walls of 4 mm here, and nobody says how thick the real ones are.
- **Unknown**: whether the big can holds a second catalyst.
- **Left out**: the two oxygen sensors and the coolant hoses (catalog 8404 and 8716), and the shields on the floor.
- **Checked** against axles over their travel, engine, transaxle, oil filter, and floor: nothing deeper than 3 mm.
- **Gas and water run through it** (`--leaks`): from the head's ports to the tailpipe's end, back through the exhaust gas cooler, and the heater's water through the heat recovery. Outsides are by photos. **Plausible only**: wall thicknesses, and the heat recovery's inside (one flat box of water in the gas). **Not drawn**: the ceramics in both catalysts, the silencers' chambers, and the heat recovery's flap.
