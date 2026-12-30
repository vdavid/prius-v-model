# Engine: 2ZR-FXE

The same engine type is in the 2010 to 2015 Prius (ZVW30) and in this car, so numbers for that Prius are **likely** here. The 2016 Prius (ZVW50) has a changed version: don't take its numbers. The 2ZR-FE is the ordinary engine it was made from.

## Published

- Bore 80.5 mm, stroke 88.3 mm (`toyota-uk-prius-plus-2020` p1, Prius+): **yes**. So the crank radius is 44.15 mm.
- Displacement 1,798 cm³, compression ratio 13.0, 73 kW at 5,200 rpm, 142 Nm at 4,000 rpm (same page): **yes**
- Wall between two bores: 7 mm (`toyota-club-zr`, ZR family; `acr-2zr-fxe` agrees): **likely**, one block for the family
- Crankshaft is 8 mm to the intake side of the bores' centers (`toyota-club-zr`; `acr-2zr-fxe`): **likely**. It matters for the pistons' motion: see "What it means for the motion".
- Five main journals, eight balance weights (`acr-2zr-fxe`): **likely**
- Firing order 1-3-4-2 (`acr-2zr-fxe`): **likely**
- Valves: intake 31.9 mm across and 109.3 mm long, exhaust 27.4 and 108.3 mm, stems 5.5 mm. 29 degrees between intake and exhaust (`acr-2zr-fxe`): **likely**, second hand.
- Timing chain: roller chain with 8 mm pitch (`toyota-club-zr`; `acr-2zr-fxe`): **likely**
- Intake camshaft timing can move, exhaust timing is fixed (`toyota-club-zr`; `acr-2zr-fxe`): **likely**
- How far the intake timing moves: 62 degrees of the crank (`toyota-club-zr`), or 41 degrees in the excerpt of Toyota's paper SAE 2009-01-1061 that search engines show. **Unknown** which. Maybe the 41 is only the range in use.
- Spark plug DENSO SC20HR11, gap 1.1 mm (`toyota-eu-om47821e` p547, Prius+): **yes**. The valve clearance adjusts itself (p542).

## Only for the related 2ZR-FE

- Valve lift: intake 9.9 mm, exhaust 9.7 mm (`2zr-fe-excerpt`): **unknown**. The hybrid's intake cam is a different one. The exhaust side may be the same.
- Cam duration 246 degrees intake, 234 degrees exhaust. Intake opens 1 to 56 degrees before top dead center and closes 65 to 10 after bottom. Exhaust opens 51 to 11 before bottom (`2zr-fe-excerpt`): intake **no**, since the hybrid closes much later on purpose, exhaust **unknown**.

## Derived

- **Bore spacing 87.5 mm**: 80.5 + 7. So cylinders 1 to 4 span 262.5 mm between centers.
- Cylinder volume 449.4 cm³, and 37.5 cm³ above the piston at the top

## What it means for the motion

- The crank's offset makes the piston's motion slightly uneven. [format.md](../format.md)'s `crank-slider` has no offset, so it can't say this. With 8 mm, the piston is up to about 3 mm from where the plain formula puts it halfway up or down, and right at the top and bottom (calculated for rods of 135 to 150 mm). An optional `offset` would fix it.

## Missing

- **Connecting rod length**: the one number that the piston motion still needs
- Valve lift and timing of the hybrid's own cams
- Teeth on the crank and cam sprockets (the cams turn at half the crank's speed, whatever they are)
- Outside sizes of the block, head, and pan, and the height from crank to deck
- Mounting positions, and how far the engine leans
