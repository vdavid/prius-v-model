# What's bolted onto the engine

Fuel rail, injectors, and their hose; the vapor valve with its hoses; the crankcase's PCV valve; warm water for the throttle; sensors; a hanger; and rubber and foam bits. `blender/make.sh engine-outside` builds `engine-outside.glb`. Which part belongs to which system: [why/engine/engine-outside.md](../../why/engine/engine-outside.md).

- **Two frames**: the bay's millimeters, and the engine's axes with `under=ENGINE`. **A shape for `screwed(…, under=ENGINE)` is drawn in the engine's axes**, without `ENGINE @`: it's applied once more there.
- **`TOP` and `WAY` say how the injectors lie.** `INJECTOR` in `assemblies/engine-core/engine_small.py` has the same numbers for the holes in the head. Change both.
- **`ROUTES` has the hoses.** Their ends are at real ports, and `blender/route.mjs` found the ways between. It doesn't see other hoses, so run `cross.mjs` afterward.

## How sure it is

- **Rail and injectors**: across the car and along it ± 6, by a photo of this car's bay. The photo's camera is fitted to ten known places, 5 px off on average, with a very wide lens. How steep the injectors stand follows from that and from the port.
- **Vapor valve, PCV valve, pressure sensor, temperature sensor**: by the drawings, ± 20 to 40.
- **The engine computer's bracket**: ± 100.
- **Open**: a photo of the throttle has its rear nozzle where our manifold is. So `throttle-water-hose-1` starts beside it.
- **Closed on purpose**: nozzles on manifold, head, and exhaust gas cooler for these hoses. So neither gas nor water runs through them in the leak test.
