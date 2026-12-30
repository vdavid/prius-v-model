# Climate, under the hood

Electric compressor with its orange cable, condenser with receiver, refrigerant lines with both service ports and the pressure sensor, and the heater's hoses. `blender/make.sh climate-bay`. What's behind the dashboard is in [climate-cabin](../climate-cabin/CLAUDE.md).

- **Its frame** is the car's own millimeters (`with bay.in_car()`), from the ground in the middle between the axles.
- **`ROUTES`** has every heater hose, and `LIQUID_*`, `SUCTION_*`, and `DISCHARGE*` the refrigerant's lines. `PORTS` says what each ends on, for `blender/cross.mjs`.

## Which line goes where

- **Refrigerant**: compressor's right end (label, high side) > muffler > condenser, upper port low on its right > receiver on its left > lower port > thin pipe > block with sensor and high side's port > expansion valve. Back: valve > cold pipe with the low side's port > hose > compressor's left end (orange plug).
- **Heater, with cold area equipment**: head > heater > steel pipes at the firewall. There it splits: one branch to the exhaust gas cooler, one down to the exhaust's heat recovery, which comes back up the second pipe, through the joint with the temperature sensor, to the exhaust gas cooler.
- **No heater pump**: the catalog has none for this car. The engine's own pump is electric, so it pushes the coolant through with the engine off.

## How sure it is

- **Which way the compressor lies** follows from three things that agree: a photo from below (its long eyes point to the block, the orange cable arrives at the car's left end), and photos of used ones (the orange socket is on the end without the label).
- **By two photos of this car whose cameras we know** (`node blender/our-bay.mjs at`, 5 to 9 mm apart): the union of the cold line, both service ports, the block with the sensor, which lies askew, and both pipes beside the coolant tank. The cold pipe dives down in its foam right behind its service port. The rest of each line's way is the shortest that clears its neighbors, and `cross.mjs` finds nothing in it.
- **Guesses**: the compressor's height, the condenser's place along the car, the orange cable's end, and all that's only in the drawing (steel pipes, joint, clips).
- **Open for the engine**: the head has no port for `heater-hose-in` yet. It ends at (62, 690, 1430), pointing to the car's left.
- **Leak test**: `node blender/leaks.mjs heater-coolant` and `refrigerant`. The evaporator's and heater core's tubes are 1 mm wide inside, so they have their own finer look (`narrow` in `leak-systems.mjs`).
