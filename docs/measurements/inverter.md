# Inverter (power control unit)

All from the 2010 Prius (`ornl-2010-prius`). For this car: **likely** for the outside, since photos show the same casting (below), and **likely** for what's inside, since voltage and motor output are the same.

- Whole unit 13.0 kg, 16.2 l (p14, p23). `weber-p410` (at 1:21:37) says about 29 lb, which agrees.
- Inside: motor inverter 3.6 kg and 5.4 l, boost converter 5.1 kg and 4.8 l, 12 V converter 1.9 kg and 2.8 l (p23)
- The boost converter's coil alone: 3.67 kg, 2.59 l (p23). Main capacitor with its housing: 2.22 kg, 2.65 l.
- Cooler: chips sit 3.8 mm above the coolant (p33)
- Cables to the transaxle: three each, about 36 inches (914 mm) for the motor and 27 inches (686 mm) for the generator (p51)
- One coolant port is below the control plug, the other at the opposite end (p14)
- Control board 154 × 143 mm on Prius units from 2012 to 2015 (openinverter.org's wiki page on the Gen3 board): **unknown** for the Prius+

## Outside, and where it sits

From a laser scan of a G9200-47140 (`inverter-scan`), laid onto the engine bay's phone scan. The phone scan was scaled by 0.988 for another reason (the body's width), and the laser scan then fits it at 0.9998, so both scales hold. Photos of a used G9200-29015, our number, show the same casting (`inverter-photos`): **yes** for the shape, **likely** for the place, as in [engine-bay.md](engine-bay.md).

- As it sits, tilted forward by 18 degrees: 416 mm wide with both hose ends, **249 high**, 298 deep with the plug at its rear
- Place, in the axes of engine-bay.md: x 125 to 541, y 554 to 803, z 251 to 548. Two thirds of the phone scan's points lie within 1 mm of it (rms), and the 11 bolts meet within 2 mm on average, the worst 3.5.
- Places of its bolts, ports, feet, and openings, in its own frame: the top of `assemblies/inverter/build.py`, which is our own full version

## Missing

- What it's bolted onto: its feet are in the scan, the car's side isn't. The upper bolts are in [engine-bay.md](engine-bay.md).
