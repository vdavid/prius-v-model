# Engine: 2ZR-FXE

The same engine type is in the 2010 to 2015 Prius (ZVW30) and in this car, so numbers for that Prius are **likely** here. The 2016 Prius (ZVW50) has a changed version: don't take its numbers. Never take the ordinary 2ZR-FE's cams or timing: the hybrid closes its intake valves much later on purpose.

## Published

- Bore 80.5 mm, stroke 88.3 mm (`toyota-uk-prius-plus-2020` p1, Prius+): **yes**. So the crank radius is 44.15 mm.
- Displacement 1,798 cm³, compression ratio 13.0, 73 kW at 5,200 rpm, 142 Nm at 4,000 rpm (same page): **yes**
- Wall between two bores: 7 mm (`toyota-club-zr`, ZR family): **likely**, one block for the family
- **Crankshaft 8 mm behind the bores' centers, toward the exhaust** (`toyota-club-zr`: the number in its text, the side in Toyota's own section of the block, which it shows, and where it measures 7.9). **Likely**, one block for the family. That's also the side that makes sense: the crank pin swings to the front while the piston is pushed down, so the rod stands straighter. `epa-2016` says "intake side", which has to be a slip.
- Connecting rod: **146.6 mm** between its holes, 47 and 20 mm wide, big end 19.8 (`maxpeedingrods-2zr`, for the 2ZR-FE): **likely**. Crank, rod, and piston then end within 0.1 mm of the sibling's block, with the crown 30.5 above the pin
- Main bearings: 48 mm shaft, 52 mm hole, at most 17.2 wide (`taiho-2zr-main`, which names the 2ZR-FXE): **yes**
- Valves: 32.0 × 109.3 mm in, 27.5 × 108.2 mm out, stems 5.5 (`magengines-2zr-valves`, which names the 2ZR-FXE and Toyota's 13711-37020 and 13715-37030; search excerpt): **yes**
- Timing chain: 140 links. Oil pump's chain: 52 (`asumi-2zr-chain`, by both numbers of ours): **yes**
- Firing order 1, 3, 4, 2 (`motorreviewer-2zr`, search excerpt): **yes**
- Cams of a 2010 Prius, by an owner's caliper: intake 41.9 mm high on a base of 36.9, exhaust 43.4 on 38.5 (`priuschat-cams`). The Corolla's are 1 mm higher each: **likely**
- The crankshaft has eight balance weights (`toyota-club-zr`): **likely**
- Timing chain: roller chain with 8 mm pitch (`toyota-club-zr`): **likely**
- Intake camshaft timing can move, exhaust timing is fixed (`toyota-club-zr`): **likely**
- How far the intake timing moves: 62 degrees of the crank (`toyota-club-zr`), or 41 degrees in the excerpt of Toyota's paper SAE 2009-01-1061 that search engines show. **Unknown** which. Maybe the 41 is only the range in use.
- Spark plug DENSO SC16HR11, gap 1.1 mm (`toyota-us-prius-v-my17` p559, which also allows the older SC20HR11): **yes**, the catalog has the SC16HR11 for the time this car was built. The valve clearance adjusts itself (p556).

## Derived

- **Bore spacing 87.5 mm**: 80.5 + 7. So cylinders 1 to 4 span 262.5 mm between centers.
- Cylinder volume 449.4 cm³, and 37.5 cm³ above the piston at the top. **A flat piston under the roof of the section below leaves just that: 12.97 against Toyota's 13.0.** So roof, rod, and block fit together
- **Valve lift 8.4 mm in, 8.2 out**: the owner's cams times the rocker's ratio of 1.65 to 1.7 in the section. The same way, the 2ZR-FE's cam gives its published 9.9
- **From Toyota's section of the ZR head, as `toyota-club-zr` shows it, ± 1.5 mm.** Above the block's face, and away from the bores' middle: roof's ridge 11; valves lean 14 degrees each, their faces 15.8 aside; rocker's ball 104.5 and 71 to 74; roller 113.6 and 55.5, 17 across; camshafts 140.6 and 62
- **Sprockets 18 and 36 teeth**: about 19 show on a bit more than half of the big one (`engine-photos`)
- The plug wells lean against the bores: 18 mm behind them at the head cover's rim (CAD against the block's section), about 13 in a photo of an open head. So by 4 to 7 degrees

## Outside, from the sibling engine

From TOYAR's CAD of a 2009 to 2013 Corolla's ZR engine (`corolla-engine-cad`; 1.6 or 1.8 isn't stated). The hybrid's block and head are castings of their own, so: **likely**. What speaks for the file: its plug wells are 87.3 mm apart (we expect 87.5), and its lower oil pan, which has our part number, is within 0.2 mm of a shop's length and width.

- Along the cylinders, from the crank's axis: block's lower face −8.0, **deck +221.1**, head's top +385.0, lower crankcase's bottom −167, oil pan's bottom −210
- So the head is 164 mm high, and the lower crankcase 159
- Lower oil pan 12102-37010: 284.8 × 208.2 × 43.0 mm: **yes**
- **The CAD's wells aren't the bores.** Its block matches Toyota's section within 2 mm on both sides when the bores are 18 mm in front of the wells. The crank's axis is then 8 behind the bores

## The lean

**13.7 degrees, top to the rear, ± 2.**

- The Corolla's CAD leans so. The lowest strip of its oil pan's bottom is level only then, and the pan has our part number
- NHTSA's photo of a Prius v from below (`frame/underbody.mjs`): the pan's middle is 252 mm in front of the differential. The model gives 240 with 13.7 degrees, and 224 with 8
- The scan's oil cap alone gave 8 ± 4: it's 60 mm across, so 1 mm of slope is a degree

## What it means for the motion

- The crank's offset makes the piston's motion slightly uneven: up to about 3 mm from the plain formula halfway up or down (calculated for rods of 135 to 150 mm). It's `crank_offset` in [format.md](../format.md)'s `crank-slider`.

## Missing

- **When the valves open and close, and for how long.** Drawn: intake 270 degrees of the crank, shut 102 past the bottom at the latest, and 61 with the shift of 41. The 61 is a forum's word (`priuschat-ivc`), and the rest is a guess. Exhaust: 234, as in the 2ZR-FE
- Which shift is right, 41 or 62
- Rod's beam, crank's weights, piston's crown in detail, ring thickness
- The chain's slack side: with these places and 140 links it bows by 58 mm. A photo shows about 45, so a camshaft or the crank may be some mm off
- Teeth of the oil pump's sprockets
- Whether the hybrid's block and head are as big as the sibling's
- Mounting positions
