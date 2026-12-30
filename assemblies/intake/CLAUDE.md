# Intake

The way of the air: inlet with its big silencer, air box with filter and air flow sensor, elbow, small silencer, lower hose, throttle, and manifold. Also what leads exhaust gas back: valve, cooler, and pipe. `blender/make.sh intake` builds `intake.glb` (485 KB, 83,000 triangles).

- **`AIR` in `build.py`** is the air box's own frame, tilted forward by 16 degrees.
- **The big black box on the car's right is the inlet's silencer**, and not the intake manifold. The manifold is below the air box, and one doesn't see it from above.
- **This car's inlet is smooth.** Cars until 2012 have a corrugated hose, which both photos of a bay show.
- **What moves**: both clips, the lid around its rear edge, and the throttle's plate. The box and lid have inner walls, since one looks in with the filter out.

## How sure it is

- **Air box, elbow, and both silencers from above**: ± 6, by the scan, and one photo of a Prius v agrees. The funnel below by photos of used ones, ± 15.
- **Filter**: published. **Sensor, valve, cooler**: from photos of used ones without a scale, about 10%.
- **Exhaust gas valve**: its motor looks to the front, straight across from the cooler, and its outlet hangs below: the drawing 250482E and photos of three used ones agree, and one screw of the motor shows beside the engine's cover in this car's photo, ± 8. Along the car ± 15. The cooler hangs on it, and its rear end is ± 40.
- **Throttle and manifold**: nothing shows them in the car, but the manifold's ports have a place ([spark-plug-area](../spark-plug-area/CLAUDE.md)), and `node blender/photos.mjs intake` finds the rest from there, by four photos of a used one: the throttle's flange ± 16, the arm's bottom ± 6, bolts ± 1. Three things that the fit doesn't use agree: the elbow's hose comes down right above the flange, the upright water nozzle stands in the gap between two pipes, and a used head has the same bolts.
- **The throttle hangs below `mount-throttle`**, whose axes are the ones it's drawn in, with its cover to the front. In the car, the cover looks to the right and the nozzle to the left (drawing 223038F), and it leans forward by 18 degrees. The fit says 29 ± 5. **After a change here, make its hybrid again**: `hybrid/fuse.py hybrid/parts/throttle-body.json && node hybrid/build.mjs throttle-body && blender/make.sh intake`.
- **Fuel rail, injectors, vapor valve, and the hoses that warm the throttle** are in [engine-outside](../engine-outside/CLAUDE.md).
- **The exhaust gas cooler has ten tubes for the gas and water around them**, as such coolers are built. No photo shows it open.
- **Air runs from the inlet's mouth to the valves** (`--leaks`). The manifold is one hollow piece on the head's flange. Outsides are by photos and the scan. Plausible only: wall thicknesses, the neck between inlet and silencer box, the box beside the small silencer, and the way that spreads exhaust gas over the four pipes (`GAS`).
- **Which way around**: seen from its motor cover, the throttle has motor and plug on the left and its bore on the right, by four photos of two used ones (it was drawn mirrored once). The manifold's exhaust gas pipe is on the car's left with the big room below the ports, by three photos.
