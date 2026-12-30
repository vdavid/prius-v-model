# Cooling

Both loops of coolant: the engine's (radiator, two fans, tank, electric pump, thermostat, hoses) and the hybrid system's (small radiator, electric pump, drain plug, hoses). The hybrid system's tank is in [inverter](../inverter/CLAUDE.md). `blender/make.sh cooling` builds `cooling.glb` (760 KB, 114,000 triangles).

- **Its frame** is the car's, like all bay assemblies. Pump and thermostat are drawn in the engine's axes, so they follow its lean.
- **What moves**: both fans, both impellers, the thermostat's plate, both caps, the drain cock, and the drain plug.
- **`ROUTES` in `build.py` has every hose** with its way, width, clamp, and how sure it is. Change a way there, and its clamps follow. `PORTS` names what each one is pushed onto. **`node blender/route.mjs` finds a way** around everything else, and `node blender/cross.mjs --only cooling` tells what a hose runs through, and whether it reaches both its ports.

## Which hose goes where

From the drawings for this car. Read them again before you change it: the dashed lines cross.

- Engine: head > short hose > steel pipe > upper hose > radiator's left tank. Radiator's right tank, low > lower hose > thermostat > pump > block. Thermostat's small pipe > exhaust gas cooler.
- Its tank: from low in front to the top of the radiator's right tank. From high in front, along the front, to a branch: one hose to the radiator's left tank, one to the steel pipe. They let the air out.
- Hybrid: tank > pump > the generator's room in the transaxle > hose 4 > the motor's room > small radiator's right end. Its left end > inverter's right port. Inverter's left port > tank. Which of the transaxle's four pipes takes which hose: [transaxle](../transaxle/CLAUDE.md).

## How sure it is

- **Sizes**: both cores are published. Frame and fans are scaled from that in two photos, ± 10 mm. Nothing is published for the pumps.
- **Places seen in photos**, ± 8: the engine's tank and cap, the hose along the front with its branch, and the hose from the inverter's left to its tank.
- **Seen from below**, in NHTSA's photo (`frame/underbody.mjs`), so across and along the car ± 15, and in height a guess, ± 50: the radiator by its frame's two bolts, the hybrid pump, the drain plug, and three hoses: both of the radiator's, and hose 4 between the transaxle's two rooms.
- **The transaxle's four pipes** are measured ([photos.mjs](../transaxle/photos.mjs)), so hoses 3, 4, and 5 start and end at the right height. Hose 4 passes in front of the parking motor, as on a used one from a Prius Plus.
- **The engine pump's wheel** turns in the middle of its housing's round part, by two straight photos. The housing sits 20 mm lower for that.
- **The branch of the bleed hoses and its black clip** in front of the air inlet: by two photos of this car, ± 5.
- **The thermostat's housing sits right behind the pump**, by photos of a used pump with it still on: ± 10 across the car. It was 60 mm too far left, where the throttle is.
- **By reasoning only**: engine pump and thermostat ± 25 in height and along the car. A photo from below shows the lower hose arriving where the thermostat is here.
- **Hoses whose way is only a guess between two ends** are marked `ends` in `ROUTES`, and `rough` in the parts list: seven of fourteen. They keep 3 mm from all else, which says that such a way exists, and not that it's the real one.
- **Left out**: the condenser of the air conditioning in front, and the heater's hoses. Foam strips and the throttle's hoses are in [engine-outside](../engine-outside/CLAUDE.md).
- **Fluids run through it**: radiators, tanks, pumps, housings, and hoses are hollow, with real walls (`blender/make.sh cooling --leaks`). No photo shows the electric pump's room, the thermostat housing's inside, or the wall thicknesses: those are plausible, not known.
