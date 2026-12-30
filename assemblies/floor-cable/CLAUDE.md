# The thick cable under the car

One part number, 82164-47161: orange from the inverter to the hybrid battery between the seats, and black from there to the 12 V battery. `blender/make.sh floor-cable`.

- **`plan.py` holds its way** as the places that a source gives. `uv run blender/room.py routes assemblies/floor-cable/plan.py` finds the way between them and writes `routes.json`, which `build.py` draws. After another assembly changed: `node blender/room.mjs --without floor-cable` first.
- **Where the places come from**: the catalog's drawing 827441C through a camera fitted to the car (`blender/drawing.py`), ± 50 mm across the view. Three things agree without having been told: its front end lands 60 mm from the inverter's socket, its floor part lies on the line of the sister car's cable in NHTSA's photo from below (x −315), and its rear end stands at the 12 V battery.
- **The upper 40 cm at the inverter are in `inverter`**, as `high-voltage-cable`.
- **Guesses**: all heights, the way behind the engine, the branch to the jump terminal, where the black cable comes into the cabin, and that it lies under the carpet.
- **Shapes** follow photos of three used ones with this number.
- **The floor has no holes for it**: both openings are in `blender/overlaps.json`.
