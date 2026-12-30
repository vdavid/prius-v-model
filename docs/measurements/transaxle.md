# Transaxle: P410

## Which one this car has

- **P410 with drive motor 5JM.** Toyota Japan lists the motor as 5JM for the ZVW40W and ZVW41W (`toyota-jp-prius-alpha-2016` p1). `toyota-club-hybrid-trans` puts P410 with 5JM in the Prius+, and P410 with 3JM in the 2010 to 2015 Prius.
- Both motors have the same published output: 60 kW, 207 Nm, 650 V (same sources, and `toyota-uk-prius-plus-2020` p1).
- **What carries over from the 2010 Prius**: layout, planetary gears, and motors **likely** (same transaxle type, same motor output). **The final drive doesn't**: it's 3.703 here and 3.267 there.
- One outside difference: the Prius v has an extra plate with two coolant hoses on the case, where the 2010 Prius has open passages (`weber-p410` at 2:35; US Prius v): **likely**.

## Ratios

- Final drive, all of it after the ring gears: **3.703** (`toyota-uk-prius-plus-2020` p1; `toyota-jp-prius-alpha-2016` p1): **yes**
- Motor reduction: **2.636** (`toyota-evs24-p410` p2; `ornl-2010-prius` p50; 2010 Prius): **likely**. Toyota GB prints 2.683 for the Prius+ (`toyota-uk-prius-plus-2020` p1): no teeth that we know of give that. Probably two digits swapped. Keep 2.636, and don't call it certain.

## Teeth

2010 Prius, counted by ORNL (`ornl-2010-prius` p49 to 51).

- **Toyota's own count of the motor reduction: 22, 18, and 58** (`toyota-ttr57-prius` p15).
- Power split: sun 30, planets 4 × 23, ring 78: **likely**
- Motor reduction: sun 22, planets 5 × 18, ring 58. Its carrier is fixed to the case: **likely**
- Counter gears: drive 54, driven 55: **likely**. `openinverter-p410` has them the other way around, but only ORNL's order gives Toyota's 3.267: 55/54 × 77/24.
- Final gears: 24 and 77: **no**, they belong to the 3.267.
- **Derived for this car: 22 and 80.** 55/54 × 80/22 is 3.7037. It's the only pair with about the same sum of teeth (102, against 101) that fits, and the shafts are the same distance apart in the same case. The nearest other, 22 and 83, rounds to 3.704. Nobody has published a count.

## How it turns

- The engine turns the power split's carrier, MG1 its sun. MG2 turns the reduction's sun. Both rings, the counter drive gear, and the parking gear are one piece (`toyota-evs24-p410` p2).
- In the terms of [format.md](../format.md): `30 × MG1 + 78 × ring = 108 × engine`. MG2 turns -58/22 = -2.636 times the ring.
- The wheels' mean turns 1/3.703 of the ring, in the same direction: two pairs of gears outside each other.
- Top speed of MG2: 13,900 rpm (`toyota-evs24-p410` p2), or 13,500 (`ornl-2010-prius`; `openinverter-p410`)

## Order along the first shaft

From the engine: damper with torque limiter, MG1, power split, motor reduction, MG2, oil pump. Second shaft: the counter gear and the final drive gear. Third: the differential (`toyota-evs24-p410` p2). The engine is on the car's right, MG2 on the left.

## Sizes

- Overall length 372.0 mm, 88 kg with fluid (`toyota-evs24-p410` p2, 2009 Prius): **likely**. The section shows about 410 mm with the oil pump, so 372 probably leaves the pump out. `weber-p410` (at 49:26) says 202.8 lb, which is 92 kg.
- Motor casing: 302 mm across, 161 mm long (`ornl-2010-prius` p55): **likely**

MG2, the motor (`ornl-2010-prius` p54 and 55, 2010 Prius): **likely**

- Stator 264 mm across outside, 161.9 mm inside, 50.8 mm long, 48 slots, 30.9 mm deep
- Rotor 160.4 mm across, 51 mm hole, 50.2 mm long, 8 poles (`toyota-evs24-p410` p3). Air gap 0.73 mm.
- 16 magnets of 49.3 × 17.9 × 7.2 mm, in a V. Sheets 0.305 mm thick. Rotor 6.7 kg, stator 16.0 kg.

MG1, the generator (`ornl-2010-prius` p54 and 57, 2010 Prius): **likely**

- Stator 246 mm across outside, 152.7 mm inside, 27 mm long, 12 teeth with a coil each
- Rotor 151.3 mm across, 90 mm hole. Rotor 3.9 kg, stator 8.6 kg.
- One slip in the report: it calls the magnet pieces 0.691 mm long. Four make 27.64 mm, so they're 6.91 mm.

## Where the shafts are (derived)

Read off the cross section in Toyota's paper (`toyota-evs24-p410` p2, 2009 Prius). The picture is stretched about 9% sideways, so up and down it's 1.98 pixels per mm at 400 dpi, and sideways 2.17. That fits both motors' measured diameters and lengths within 3%. **Likely**, ±3 mm.

- First to second shaft: **165 mm**. Second to third: **136 mm**.
- The teeth agree: 82 mm for the counter drive gear's radius, 83 for the driven one, 32 and 103 for the final gears of the 2009 Prius.
- Ring gears' tooth circles: 92 mm across in the power split, 102 mm in the reduction. Planets sit 32 mm and 35 mm from the axis.
- For 22 and 80 teeth over the same 136 mm: radii of about 29 and 107 mm.
- **From the side**: the catalog's drawing of the case, seen from the engine (390218H), has the differential behind the input shaft and 23 degrees below it. Another drawing (390521A) has the counter shaft's bearing above both. **First to third shaft by that drawing: 200 mm** and 23 degrees, with its scale and its turn (6.4 degrees) from the plate's 13 holes below, which fit within 3 mm on average. Photos give 197 ± 3. The model has 198, so the differential is at z 1,387. NHTSA's photo from below puts it at 1,368 ± 20.
- **Before that, the triangle wasn't known**: the section unfolds it. In a photo in `maguire-gen3`, the output is behind the first shaft and lower, by roughly 200 mm in all, ±20.

## The face that meets the engine

Its license is GPL-3.0, which matters if we publish: `maguire-gen3` in `imports/files.json`.

From CAD of a plate that was made and bolted on (`maguire-gen3`, a third-generation Prius transaxle): **likely**. In mm from the input shaft, x to the car's front, y up as the transaxle sat on the bench. The angle in the car is unknown.

- 13.5 mm holes: (59, 150), (91, 153), (-97, 151), (-120, 156)
- 12 mm holes: (80, -136), (9, -158), (-71, -141), (-119, -97), (-143, 54)
- 10 mm holes: (146, 68), (152, -39), (140, -55), (105, -118)
- Outline: 369 mm wide, 363 mm high
- These are the holes in the maker's plate. The threads in the case aren't stated.

## The outside, by photos of used ones

Fitted by `assemblies/transaxle/photos.mjs`, in mm to the front, to the left from the engine's face, and up from the input shaft. ± 4 to 6.

- Parking motor: middle at 252 left and 79 down, its front at 219. Bolts at (219 left, -48), (297, -73), (232, -128). Its can is 84 across
- Cover over the drive motor's water: its face at 139 to the front. Bolts at (212 left, 96 up), (274, 105), (334, 93), (210, 27), (247, 11), (271, -25), (328, -25). Pipes at (247, 83) and (295, 26)
- Cover over the generator's water: pipes at (115 left, -52) and (90, -118), whose ends are at 188 and 194
- Drive motor's cable: enters the case at 185 to the rear, 288 left (± 13), 64 up. Its shoe ends at 263
- First to third shaft: 197 ± 3, with the third 23 degrees below the first
- The front mount's lugs: (15 left, 21 up), (58, 21), and (12, -51), their face at 193 ± 8
- Bolts of the seam between both castings, by the drawing 390218H, front and up: 50 mm long at (-131, 161), (-210, 145), (-262, 89), (-275, 36), (-305, -48), (-298, -129), (-228, -193), (-135, -190), and 35 mm at (102, 144), (167, 77), (184, -13), (169, -74), (162, -150), (116, -166), (-15, -183), (-55, -183)
- The plate's drawing above is turned by 5 degrees against the car: what's in front goes up

## What the teeth say about the distances

- 109 teeth on 165 mm and 102 on 136 mm need 3.03 and 2.67 mm per tooth across the axis. Standard modules of 2.75 and 2.5 mm do that with helixes of 24.7 and 20.4 degrees, both usual. But with a free helix other modules fit too, so it's no proof
- The planetary gears are stricter: planets 32 and 35 mm from the axis give ring gears of 92.4 and 101.5 mm, and the section shows 92 and 102
- At the car's 165 km/h, the motor turns 13,560 rpm with these teeth, just below its 13,900

## Missing

- A counted final drive for the 3.703
- Teeth and pawl of the parking gear
- Helix angles, gear widths
- Mounts
