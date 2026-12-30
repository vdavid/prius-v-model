# Engine: 2ZR-FXE

The same engine type is in the 2010 to 2015 Prius (ZVW30) and in this car, so numbers for that Prius are **likely** here. The 2016 Prius (ZVW50) has a changed version: don't take its numbers. Never take the ordinary 2ZR-FE's cams or timing: the hybrid closes its intake valves much later on purpose.

## Published

- Bore 80.5 mm, stroke 88.3 mm (`toyota-uk-prius-plus-2020` p1, Prius+): **yes**. So the crank radius is 44.15 mm.
- Displacement 1,798 cm³, compression ratio 13.0, 73 kW at 5,200 rpm, 142 Nm at 4,000 rpm (same page): **yes**
- Wall between two bores: 7 mm (`toyota-club-zr`, ZR family): **likely**, one block for the family
- Crankshaft is 8 mm to the intake side of the bores' centers (`toyota-club-zr` for the 8 mm; `epa-2016`, 2009 to 2015 Prius, also for the side): **likely**. It matters for the pistons' motion: see "What it means for the motion".
- The crankshaft has eight balance weights (`toyota-club-zr`): **likely**
- Timing chain: roller chain with 8 mm pitch (`toyota-club-zr`): **likely**
- Intake camshaft timing can move, exhaust timing is fixed (`toyota-club-zr`): **likely**
- How far the intake timing moves: 62 degrees of the crank (`toyota-club-zr`), or 41 degrees in the excerpt of Toyota's paper SAE 2009-01-1061 that search engines show. **Unknown** which. Maybe the 41 is only the range in use.
- Spark plug DENSO SC16HR11, gap 1.1 mm (`toyota-us-prius-v-my17` p559, which also allows the older SC20HR11): **yes**, the catalog has the SC16HR11 for the time this car was built. The valve clearance adjusts itself (p556).

## Derived

- **Bore spacing 87.5 mm**: 80.5 + 7. So cylinders 1 to 4 span 262.5 mm between centers.
- Cylinder volume 449.4 cm³, and 37.5 cm³ above the piston at the top

## Outside, from the sibling engine

From TOYAR's CAD of a 2009 to 2013 Corolla's ZR engine (`corolla-engine-cad`; 1.6 or 1.8 isn't stated). The hybrid's block and head are castings of their own, so: **likely**. What speaks for the file: its plug wells are 87.3 mm apart (we expect 87.5), they pass the crank's axis by 10 mm toward the exhaust side (`toyota-club-zr`: 8 for the bores), and its lower oil pan, which has our part number, is within 0.2 mm of a shop's length and width.

- Along the cylinders, from the crank's axis: block's lower face −8.0, **deck +221.1**, head's top +385.0, lower crankcase's bottom −167, oil pan's bottom −210
- So the head is 164 mm high, and the lower crankcase 159
- Lower oil pan 12102-37010: 284.8 × 208.2 × 43.0 mm: **yes**
- Lean in the Corolla: 13.7 degrees, top to the rear. In our car 8 ± 4, from the scan's oil cap (`assemblies/spark-plug-area`). Unsettled.

## What it means for the motion

- The crank's offset makes the piston's motion slightly uneven: up to about 3 mm from the plain formula halfway up or down (calculated for rods of 135 to 150 mm). It's `crank_offset` in [format.md](../format.md)'s `crank-slider`.

## Missing

- **Connecting rod length**: the one number that the piston motion still needs
- Valves: diameter, length, stem, and the angle between them. The one source we met refuses our fetcher, so look for another.
- Valve lift and timing of the hybrid's own cams
- Firing order: same source, same reason
- Teeth on the crank and cam sprockets (the cams turn at half the crank's speed, whatever they are)
- Whether the hybrid's block and head are as big as the sibling's
- Mounting positions, and how far the engine leans in our car
