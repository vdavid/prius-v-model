# Engine bay: where things are

Measured in a phone scan of **another Prius**, checked against a photo of a Prius v. Source for everything here, unless a line says otherwise: `prius-under-bonnet` in [sources.md](../sources.md). The points are in `scans/prius-under-bonnet.json`, and [scans.md](../scans.md) has the tool. Nothing here is published by Toyota. In the parts list, enter it as `estimated` with the error, or as `measured` for a part that says **yes**.

## Which car it is

- **A third-generation Prius (ZVW30) from before the 2011 facelift, right-hand drive.** Practically certain: bumper, slits beside the badge, and lamps are those of a UK-listed 2010 ZVW30, and a Prius+ has a different face. The brake fluid reservoir is on the car's right. The engine cover, the P410's inverter, and orange cables rule out the second and fourth generation.
- It has the same engine type as ours, a shorter wheelbase (2,700 mm, ours 2,780), and a narrower body (1,745 mm, ours 1,775).

## What carries over

**Tested, with the photo of a 2012 US Prius v** (left-hand drive, our body): `go run ./cmd/scan compare prius-under-bonnet prius-v-lhd`. The camera was placed by the inverter's 11 bolts alone, which fit within 3 mm. Then the photo's car has things here, against the scan:

- **Engine cover: within 4 mm**, one blurry corner 17. So engine, inverter, and the gap between them are the same in both cars.
- Air hose clamp 6 mm, inverter tank's cap 6, washer cap 5, fuse box lid's front corner 10
- **Moved**: headlamp bolts, about 30 mm. Engine coolant tank's cap, about 15 mm to the car's left and lower, or 30 if the engine cover helps to place the camera. Engine mount bolt, 38 mm, but that may be a misread point.
- One photo sees only across its line of sight. Something straight nearer or farther wouldn't show.

By part number: the engine cover (11212-37090) and the inverter's tank (G92A0-47011) are ours and are sold for both the 2010 to 2015 Prius and the Prius v. The fuse box's lid (82662-47210) is sold for the Prius v only (all `toyotapartsdeal`, search excerpts). Our inverter has another number (G9200-29015): the same outside is **likely**, not certain.

**Later, with the camera of `assemblies/spark-plug-area`** (182 points hold it, not only the inverter's bolts), the engine coolant tank's cap lies within 5 mm of the scan's place. So that tank didn't move, and the 15 to 30 mm above came from the camera.

**What the scan calls the ground is 25 mm too low for our model, and everything in it 20 mm too far to the front.** `lift` and `back` in `assemblies/spark-plug-area/layout.json` correct both, and [frame/CLAUDE.md](../../frame/CLAUDE.md) says why. The numbers here stay as measured.

Below, **yes** means the same part number, or tested in the photo. **Likely** means that it looks the same there. **No** means don't use it.

## Scale

- **The scan is 1.2% too big. Multiplied by 0.988 ± 0.006.** All numbers below have that in them.
- Body width: 1,764 mm in the scan, 1,745 in reality: 0.987 ± 0.006. It assumes that the front wheel arches are about as wide as anything on the car. This one decides.
- Front badge 75310-47010: 161.0 mm wide in the scan, 160 in reality (`e-subaru.pl`, search excerpt): 0.994 ± 0.027. Too small to decide anything, but it agrees.
- Loosely: the air box's flange comes out at 200 × 225 mm along its slope, just around its 187 × 221 mm filter ([sizes](../../internal/sizes)). The air hose is 63 mm across, and its clamps' numbers end in 62 and 65.
- Not possible: the coils, the 12 V jump terminal, and all standard plugs are under covers. So the 87.5 mm between the bores stays unchecked.

## Coordinates, and how sure

Millimeters in our axes: **x to the car's left from its middle, y up from the ground, z to the front from the front axle.** For the model, add the front axle's z.

- **Between two things in the bay: ±4 mm, plus 0.6% of the distance.** Left and right points of the body mirror each other within 5 mm, one within 8.
- x from the car's middle: ±5
- z from the axle: ±15. The axle is the middle of a circle through the right wheel arch. The left one, half seen, says 20 mm farther to the front.
- y from the ground: ±15 near the axle, ±25 at the front. From the top of the tire, and the car's tilt is only known to about 2 degrees.
- Edges in shadow or behind something: ±10, marked "about"

## Engine cover: yes

- x −393 to 173 (566 wide), z 83 to 277 (194 deep). The rear 45 mm are a lower ledge without ribs, only from x −300 to −5.
- Seen from the side at x = 0: highest y 875 from z 145 to 195, front edge at z 277, y 810, ledge at y 845
- Badge's middle x −86, z 253, y 848. Plate with the writing x −40 to 75, z 232 to 277.
- Oil cap: x −255, z 155, top at y 838, 65 ± 5 across

## Air intake: likely (the same shapes in the photo; the clamp is tested)

- Air filter box, flange: x −76 to 124, z 306 to 524. It slopes forward: y 802 at the rear, 745 at the front, so 16 degrees.
- Its lid, the raised part: x −57 to 95, z 342 to 511. Top y 853 at z 360, 794 at z 490: 24 degrees.
- Hose from the lid to the right: 63 across, top at y 856, bends down and to the rear around x −170, z 360. Clamp's screw x −118, y 820, z 392.
- Small resonator before the elbow: x −150 to −90, z 430 to 484, top y 812
- The inlet's big silencer (17750-37070), the black box on the car's right: x −493 to −191, z 350 to 479. Top y 822 at z 375, 790 at z 455. **It isn't the intake manifold**, which sits below the air box and doesn't show from above.
- Corrugated hose below it: about 58 across. Only on cars until 2012: ours has a smooth inlet (drawing `177951C`)

## Inverter: likely (its bolts are tested)

- Housing from above: x 175 to 500, z 331 to 549: **325 wide, 218 deep, with the front bracket**. How high it is can't be seen. The top slopes from y 800 at the rear to 766 at the front.
- Raised smooth cover: x 251 to 501, z 405 to 520
- Bolts (x, y, z):
    - rear row (193, 799, 361), (283, 799, 365), (381, 799, 365), (492, 800, 364)
    - second row (276, 788, 399), (375, 788, 399), (493, 791, 395)
    - right side (206, 775, 436), (238, 757, 495), and the plastic guard's (186, 780, 450)
    - front bracket (262, 766, 532), (414, 767, 532)
- Wiring harness across its rear edge: 25 across, x 200 to 520, at z 308, top y 825

## Tanks

- **Inverter coolant: yes.** x 317 to 435, front face z 205, top about y 860. The rear is hidden: at least 80 deep. Cap: x 345, z 173, top y 882, 46 across. Screw tab x 351, y 761, z 216.
- **Engine coolant: likely the same tank, at the same place.** x −662 to −541, z 36 to 331, upper face y 800. Cap x −582, y 844, z 155 here.
- **Washer: yes for the place, unknown for the tank.** Cap x −458, y 788, z 516, 69 across. The rest is hidden behind the bumper.
- **Brake fluid: no**, since here it's on the other side. **Ours**, from two photos with fitted cameras, one of this car (`engine-bay-photos`): x 318 to 452, front face z 112, top y 903, neck x 384, z 70, all ± 6. Its rear is hidden.

## Electrics

- **Ours, from the same two photos**, ± 8: fuse box lid's corners (670, 802, 316), (568, 779, 296), (538, 874, 125), (712, 830, 87). Engine computer's top edge from (473, 845, 110) to (496, 846, 307).
- Fuse box lid in the scan: x 546 to 686, z 99 to 333, top y 860 at the rear, 816 at the front. **Unknown**: the lid's number is the Prius v's own. Its front corner is within 10 mm of this.
- Control unit with two big plugs beside it: x 478 to 532, z 40 to 270, top about y 874. **Likely.**

## Cowl and wipers: no

Right-hand drive turns it around, and the windshield is another one. Ours is below. For scale only, at the car's middle: upper edge y 1,003 from z 0 to 35, front face down to y 945 at z 58. Hood seal at y 975, z 118. Right wiper's spindle x −176, y 1,003, z 0.

## Cowl, wipers, and engine top of our body: yes

Source: `spark-area-photos`, a fit of 12 photos in `assemblies/spark-plug-area/photos.mjs`, this car's own among them. In the same coordinates, `fitted`.

- **Wiper spindles, where they pass the cowl**: right one (206, 970, -36), left one (600, 977, -84), ± 9. They're 397 apart, and lean 27.5 ± 3 degrees to the front.
- **Lower edge of the windshield**: (0, 988, -80), and (±600, 1,014, -161), ± 10
- **Hood seal, its top**: (0, 972, 111), and (±600, 965, 0). Plastic cowl's front edge: (0, 925, 142), (±560, 897, 43)
- **Metal tray's bolts**: rear (±601, 891, -206), (222, 859, -195), and (-83, 854, -194), front ends (±623, 897, 32), sides (642, 886, -16) and (-659, 897, -36). Heights ± 15 in front, ± 36 at the rear.
- **Spark plugs**: cylinder 1 at x -268, then every 87.5 to the left. Middle of the well at the head cover's rim: y 774, z 92. That's in the scan's own numbers with a lean of 8 degrees. **The engine leans to the rear by 13.7 degrees**: see [engine.md](engine.md), "The lean". The scan's oil cap alone gave 8 ± 4.

## Body: no, except as a hint

- Fender bolts x ±674, y 861, z 310. Headlamp bolts x ±580, y 804, z 444, and about 30 mm elsewhere on our body.
- Clips of the cover over the radiator: x ±258, y 788, z 589, and x ±480, y 792, z 575. Not found in the photo.

## Hoses and cables: likely

- Hose from the engine coolant tank along the front: 20 across
- Orange cables at the inverter: conduits 23 across. The thick one with the rubber boot runs at x 250 to 270 from z 90 to 280.
- Inverter coolant hose at its left: about 31 across, x 575 to 595 at z 350

## From below: yes

NHTSA's photo of a 2013 Prius v (`nhtsa-underbody`), with `onHeight` of `frame/underbody.mjs`. Across and along ± 15, and heights aren't in it. In the axes above, but already moved by `back`:

- **Oil filter**: behind the pan, on the car's right. Its seat x −326, z 95. It points to the car's left and about 25 degrees down. That car has the older insert.
- **Oil drain plug**: x −184, z 191. **Radiator**: its frame's lower bolts x ±330, z 617
- **Hybrid system's pump**: x 385, z 468. Transaxle's coolant ports: x 163, z 366, and x 393, z 372
- **The air conditioning's compressor** hangs in front of the pan: x −190 to −320, z 345 to 440

## Missing

- **Strut towers**: both are under the cowl. Only sheet metal in front of the left one shows, about x 490 to 590, y 830 to 860, z −40 to 70.
- **Heights of everything below about y 720**: radiator, pumps, thermostat, hoses. And the throttle, the intake manifold, the brake booster, the washer tank, and the horns, whose places are guesses
- Whether our engine sits at the same distance from the front axle as this one. Same transaxle family, so likely, and not tested.
- One photo of our own car's bay with the [marker sheet](../photo-list.md) (number 9 on that list) would test all of this on the right car.
