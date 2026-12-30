# The rear wiper

Motor, rubber, arm, and blade on the tailgate. `blender/make.sh rear-wiper`. It hangs on the body's `tailgate`, by `joins.json`.

- **Its own axes**, seen from behind the car: u to the car's right, v up along the glass, w out along the shaft, from where that comes through the glass. `glass.json` leads out.
- **The blade lies on the glass wherever it is**: `node assemblies/rear-wiper/glass.mjs` measures the rear window and writes `glass.json` and four tables. Changed the glass? Run it, then build. It uses the front wipers' `blades.mjs`.
- **Where the shaft is**: `SPOT` in `glass.mjs`, off photos. How deep and how slanted follows from the glass, so a body that was fitted again takes the wiper along.
- **What moves**: `rear-wiper-turn` (0 is parked, to the car's left), and by itself the arm's spring, the blade, and both halves of its rubber.
- **By photos** of three used motors and three arms with this car's numbers: which way the motor lies, its three feet, the star of ribs, the black box, the arm's shape. **By the drawing only**: the blade.
- **Guessed**: how deep the motor sits (± 10), how far it sweeps, and all sizes, with a rubber foot taken as 20 mm.
