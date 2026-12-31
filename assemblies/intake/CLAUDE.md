# Intake

The way of the air: inlet with its big silencer, air box with filter and air flow sensor, elbow, small silencer, lower hose, throttle, and manifold. Also what leads exhaust gas back: valve, cooler, and pipe. `blender/make.sh intake` builds `intake.glb` (485 KB, 83,000 triangles).

- **`AIR` in `build.py`** is the air box's own frame, tilted forward by 16 degrees.
- **The big black box on the car's right is the inlet's silencer**, and not the intake manifold. The manifold is below the air box, and one doesn't see it from above.
- **This car's inlet is smooth.** Cars until 2012 have a corrugated hose, which both photos of a bay show.
- **What moves**: both clips, the lid around its rear edge, the throttle's plate, and the exhaust gas valve: its rotor's turn (`egr-valve-rotor-turn`, 0 to 360) pushes the plunger open. The box and lid have inner walls, since one looks in with the filter out.

## How sure it is

- **Air box, elbow, and both silencers from above**: ± 6, by the scan, and one photo of a Prius v agrees. The funnel below by photos of used ones, ± 15.
- **Filter**: published. **Sensor, valve, cooler**: from photos of used ones without a scale, about 10%.
- **Exhaust gas valve**: its motor looks to the front, straight across from the cooler, and its outlet hangs below: the drawing 250482E and photos of three used ones agree, and one screw of the motor shows beside the engine's cover in this car's photo, ± 8. Along the car ± 15. The cooler hangs on it, and its rear end is ± 40.
- **Throttle and manifold**: nothing shows them in the car, but the manifold's ports have a place ([spark-plug-area](../spark-plug-area/CLAUDE.md)), and `node blender/photos.mjs intake` finds the rest from there, by four photos of a used one: the throttle's flange ± 16, the arm's bottom ± 6, bolts ± 1. Three things that the fit doesn't use agree: the elbow's hose comes down right above the flange, the upright water nozzle stands in the gap between two pipes, and a used head has the same bolts.
- **The throttle hangs below `mount-throttle`**, whose axes are the ones it's drawn in, with its cover to the front. In the car, the cover looks to the right and the nozzle to the left (drawing 223038F), and it leans forward by 18 degrees. The fit says 29 ± 5. **After a change here, make its hybrid again**: `hybrid/fuse.py hybrid/parts/throttle-body.json && node hybrid/build.mjs throttle-body && blender/make.sh intake`.
- **Fuel rail, injectors, vapor valve, and the hoses that warm the throttle** are in [engine-outside](../engine-outside/CLAUDE.md).
- **Exhaust gas path, which way around**: the bolts between valve and cooler stand slanted (26 to the left for 50 down), in line with the valve's lower arm, by the drawing and photos of three used valves. The two at the exhaust manifold stand one above the other, by the drawing. The cooler's wide faces lean to the left at the top by 28 ± 12 degrees, since the slats in two owners' photos cross the bolts' line at 50 to 60 degrees.
- **Its inside**: photos through the flange show about six flat gas ways with fins. Ours has four, so that gas and water get through on the leak test's cubes. The plunger opens toward the cooler, away from its motor, as owners describe it. **Guessed**: the hole (22 mm), the stroke (5 mm), and all inside the motor.
- **In the manifold the gas splits in two, twice**, by what owners write about the newer one (17120-37054, or 17120-0T050 on engines built in the UK: the catalog gives this car one of the two). Where these ways lie is ours. `node blender/leaks.mjs exhaust-gas-back` runs all of it with the valve open, and `exhaust` tests that it shuts. The same way as a line is in `blender/gas-way.mjs`, for the film (`node blender/egr-film.mjs`, under a minute) and the site's lesson: **move it there too when you move a part here**.
- **Air runs from the inlet's mouth to the valves** (`--leaks`). The manifold is one hollow piece on the head's flange. Outsides are by photos and the scan. Plausible only: wall thicknesses, the neck between inlet and silencer box, and the box beside the small silencer.
- **Which way around**: seen from its motor cover, the throttle has motor and plug on the left and its bore on the right, by four photos of two used ones (it was drawn mirrored once). The manifold's exhaust gas pipe is on the car's left with the big room below the ports, by three photos.
