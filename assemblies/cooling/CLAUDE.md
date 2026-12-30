# Cooling

Both loops of coolant: the engine's (radiator, two fans, tank, electric pump, thermostat, hoses) and the hybrid system's (small radiator, electric pump, drain plug, hoses). The hybrid system's tank is in [inverter](../inverter/CLAUDE.md). `blender/make.sh cooling` builds `cooling.glb` (760 KB, 114,000 triangles).

- **Its frame** is the car's, like all bay assemblies. Pump and thermostat are drawn in the engine's axes, so they follow its lean.
- **What moves**: both fans, both impellers, the thermostat's plate, both caps, the drain cock, and the drain plug.
- **`ROUTES` in `build.py` has every hose** with its way, width, clamp, and how sure it is. Change a way there, and its clamps follow.

## Which hose goes where

From the drawings for this car. Read them again before you change it: the dashed lines cross.

- Engine: head > short hose > steel pipe > upper hose > radiator's left tank. Radiator's right tank, low > lower hose > thermostat > pump > block. Thermostat's small pipe > exhaust gas cooler.
- Its tank: from low in front to the top of the radiator's right tank. From high in front, along the front, to a branch: one hose to the radiator's left tank, one to the steel pipe. They let the air out.
- Hybrid: tank > pump > transaxle > small radiator's right end. Its left end > inverter's right port. Inverter's left port > tank.

## How sure it is

- **Sizes**: both cores are published, the big one for the regular Prius' number. Frame and fans are scaled from that in two photos, ± 10 mm. Nothing is published for the pumps.
- **Places seen in photos**, ± 8: the engine's tank and cap, the hose along the front with its branch, and the hose from the inverter's left to its tank.
- **Places by reasoning**: radiator and all that hangs on it ± 40, pump and thermostat ± 25, hybrid pump ± 60, drain plug ± 40.
- **Hoses whose way is only a guess between two ends** are marked `ends` in `ROUTES`, and `rough` in the parts list. That's nine of thirteen.
- **Left out**: the condenser of the air conditioning in front, the seals of foam, the two hoses that warm the throttle, and the heater's hoses.
