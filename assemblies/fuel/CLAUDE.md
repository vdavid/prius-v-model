# Fuel system

Tank with pump, level sender, and vapor canister inside, bands, heat shield, filler with its cap, lines to the engine, and the lid's lock. `blender/make.sh fuel`.

- **Its frame** is the car's: meters, y up, front `+z`, left `+x`. `build.py` draws in the car's millimeters. The lid itself is in `assemblies/body`.
- **`tank.py` is the tank's shape**: an outline and heights over it. It also counts the liters.
- **What moves**: the pump lifts out after its ring is unscrewed, the float swings (0 is half full), the cap screws off, and the lever in the footwell pulls the lid's pin (coupled).

## How sure it is

- **The tank's outline: ± 15 mm.** Used Prius Plus tanks and the American one have the same, and the same heat shield number.
- **Fuel and vapor run through it** (`node blender/leaks.mjs fuel fuel-vapor`): from the neck into the tank, through the pump and its filter to all four injectors, and from the canister to the manifold. The lines' middles go into `ways.json` for that. The way inside of pump, filter, lid, and canister is plausible, not known.
- **The tank's height isn't settled.** 173 mm is chosen so that it holds the published 45 l and 15% of air, so the volume proves nothing. A fit of three photos (`photos.mjs`) says 235 ± 28. Likely both are half right: a taller tank that's hollowed out more than ours. One measured number would settle it.
- **The canister is likely inside the tank**, under the pump's lid. The catalog has no canister of its own for Europe, but a hose called "canister outlet" that starts at that lid. American cars have a big one behind the axle: we left it out.
- **Bands, line holders, shield clips**: ± 15 mm across and along, from photos. Heights ± 30.
- **By eye**: all inside the tank (from a drawing), the filler between axle and lid, lines up behind the engine, cable and lever of the lid (± 100).
- **Touching**: the trim of the load space (`load-floor`) by 4 to 15 mm along the filler. Both are guesses there.
