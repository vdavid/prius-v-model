# Climate, behind the dashboard

The heater box with evaporator, heater core, electric heater, four flaps, and two servo motors, and beside it, on the passenger's side, the blower case with fan, cabin filter, and the flap for fresh or recirculated air. `blender/make.sh climate-cabin`. The ducts are in [climate-ducts](../climate-ducts/CLAUDE.md), the rest under the hood in [climate-bay](../climate-bay/CLAUDE.md).

- **`plan.py`** has the openings of both cases, for the ducts too. Change them there.
- **Walls are lines seen from the side** (`strip`, `wall`), extruded across the car, so the air's way is a real room. A new wall is one line of points.
- **What moves what** is in `parts/couplings.json`. `temperature-servo-gear-turn` 0 to 22.5 goes from cold to warm. `mode-servo-gear-turn` 0 to 156 goes face, face and feet, feet, feet and windshield, windshield. `intake-servo-lever-turn` 0 to 126.8 goes from fresh to recirculated. At rest it blows cold, fresh air to the face.
- **The cabin filter comes out in the real order**: lower glove box door, the lid in it, `cabin-filter-lid`, `cabin-filter`, straight to the rear.

## How sure it is

- **Published**: heater core, cabin filter. **By photos**: fan, electric heater, climate computer, the shapes of all three servo motors.
- **The box's outside** follows our drawing and a photo of a regular Prius without its dashboard, ± 30 mm. **Its inside is how such boxes work**, and nobody shows this one: grade `show`. So are the flaps' number, their pivots, and the grooved wheel, whose link to the flaps' arms isn't drawn.
- Which of the two servo motors on the driver's side does what is a guess by their gears.
- **The electric heater is in this car**: Toyota's lookup by chassis number has it, for cold area equipment. 495 W, by its label.
- **The body's wall has two openings for it** (assemblies/body-shell), around the heater's pipes and the expansion valve. The drain's hole in the floor isn't drawn.
- **The evaporator's upper tank is one room here.** In a real one a wall splits it, or the refrigerant would take the short way.
