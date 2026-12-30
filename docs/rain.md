# Where rain goes

Made by `node blender/rain.mjs`, never by hand. Water falls, spreads, fills hollows, and spills. Places are in the car's millimeters: left, up, front. What it can't see: [modeling.md](modeling.md), "Where does rain go?".

## Front left door: rain that runs down the glass into the door

`front-door-slot`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 24 ml, up to 6 mm deep. Lowest at (817, 303, 203), on `sill-plate-outside-front-left` and `front-door-left`. Spills at (819, 309, -135)

**Stays dry**: the room between film and lining.

**Stays dry**: the cabin.

**Runs out below** at 3 places: (826, 263, 361), 28 × 1122 mm; (807, 263, 880), 30 × 84 mm; (795, 263, 917), 6 × 22 mm

- Slots in the door's lowest edge (US 7,115,322 and photos of doors: drain holes in the lower fold): **an open seam 1122 mm long** instead of them. The real edge is shut, apart from its holes

## Rear left door: rain that runs down the glass into the door

`rear-door-slot`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 6.5 l, up to 148 mm deep. Lowest at (811, 307, -649), on `rear-door-left` and `rear-door-inner-frame-left`. Spills at (739, 455, -291)

**Stays dry**: the cabin.

**Runs out below** at 5 places: (746, 285, -666), 96 × 592 mm; (818, 285, -348), 8 × 520 mm; (699, 285, -226), 2 × 276 mm; (822, 285, -800), 16 × 208 mm; (802, 285, -151), 4 × 10 mm

- Slots in the door's lowest edge (as in the front door): **missing or closed**. 6.5 l stand there. With a hole of 10 mm in each lowest place, 0 ml are left

## Rain on the closed left side, from the roof down

`closed-doors`, cubes of 4 mm.

**Stands in 6 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 9.9 l, up to 160 mm deep. Lowest at (813, 303, -63), on `front-door-left` and `front-door-inner-frame-left`. Spills at (753, 463, 809)
- 6.6 l, up to 152 mm deep. Lowest at (809, 307, -479), on `sill-plate-outside-rear-left` and `rear-door-left`. Spills at (749, 459, -255)
- 74 ml, up to 8 mm deep. Lowest at (713, 367, -379), on `sill-plate-rear-left`. Spills at (717, 375, -315)
- 53 ml, up to 24 mm deep. Lowest at (757, 359, 801), on `front-door-lining-left` and `front-door-inner-frame-left`. Spills at (765, 383, 809)
- 46 ml, up to 16 mm deep. Lowest at (809, 311, -891), on `sill-plate-outside-rear-left` and `rear-door-left`. Spills at (833, 327, -931)
- 28 ml, up to 152 mm deep. Lowest at (797, 367, -111), on `front-door-inner-frame-left` and `body-shell`. Spills at (773, 519, -87)

**Gets into the cabin at the front door** in 3 ways:

- through a gap of about 12 mm between `windshield` and `roof`, at (577, 1411, 457), (521, 1415, 465)
- through a gap of about 4 mm between `side-panel-left` and `windshield`, at (617, 1319, 653), (625, 1295, 705)
- through a gap of about 4 mm between `headlining`, at (489, 1387, 465)

**Stays dry**: the cabin at the rear door.

**Runs out below** at 6 places: (867, 251, -163), 72 × 2316 mm; (687, 251, -697), 280 × 648 mm; (795, 251, -155), 8 × 364 mm; (565, 251, -1179), 4 × 284 mm; (805, 251, 879), 28 × 80 mm; (781, 251, 951), 36 × 88 mm

## Rain on the windshield and the cowl

`cowl`, cubes of 2.5 mm.

**Stands in 4 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 2.4 l, up to 18 mm deep. Lowest at (258, 878, 1243), on `cowl-tray` and `cowl-tray-insulator`. Spills at (8, 896, 1168)
- 59 ml, up to 8 mm deep. Lowest at (-62, 1071, 1213), on `dash-pad`. Spills at (-64, 1078, 1186)
- 22 ml, up to 8 mm deep. Lowest at (-562, 901, 1293), on `body-shell`. Spills at (-567, 908, 1236)
- 22 ml, up to 8 mm deep. Lowest at (528, 901, 1341), on `body-shell`. Spills at (463, 908, 1341)

**Gets into the cabin, behind the front wall** in 3 ways:

- through a gap of about 5 mm between `windshield` and `side-panel-left`, at (668, 1141, 1061)
- through a gap of about 5 mm between `windshield` and `side-panel-right`, at (-669, 1141, 1061)
- through a gap of about 2.5 mm between `dash-pad` and `dash-speaker-lid-left`, at (663, 1086, 1078)

**Stays dry**: the cabin air's inlet.

**Gets into above the engine** in 1 way:

- through a gap of about 2.5 mm between `hood-seal` and `hood`, at (-397, 996, 1448)

**Runs out below** at 8 places: (1, 801, 1187), 1148 × 180 mm; (-249, 801, 1462), 673 × 200 mm; (450, 801, 1311), 525 × 503 mm; (-580, 801, 1311), 265 × 503 mm; (463, 801, 1417), 248 × 290 mm; (377, 801, 1370), 10 × 10 mm

- The tray's two ends (it has to run off sideways, since the engine is in front and the cabin behind): **missing or closed**. 2.4 l stand there. With a hole of 10 mm in each lowest place, 0 ml are left

## Rain on the closed tailgate

`tailgate`, cubes of 3 mm.

**Stands in 7 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 657 ml, up to 39 mm deep. Lowest at (-140, 666, -2221), on `tailgate-inner-frame` and `tailgate`. Spills at (-47, 705, -2194)
- 364 ml, up to 102 mm deep. Lowest at (-113, 702, -2167), on `tailgate-lining` and `body-shell`. Spills at (-377, 804, -2164)
- 358 ml, up to 102 mm deep. Lowest at (112, 702, -2167), on `tailgate-lining` and `body-shell`. Spills at (256, 804, -2152)
- 67 ml, up to 30 mm deep. Lowest at (409, 1053, -2131), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (508, 1083, -2095)
- 66 ml, up to 30 mm deep. Lowest at (-401, 1053, -2134), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (-509, 1083, -2095)
- 21 ml, up to 30 mm deep. Lowest at (109, 714, -2170), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (307, 744, -2182)
- 21 ml, up to 30 mm deep. Lowest at (-110, 714, -2170), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (-308, 744, -2182)

**Gets into the luggage room** in at least 2 ways:

- through a gap of about 39 mm between `spoiler`, at (-500, 1488, -1804), (499, 1488, -1804), (-452, 1500, -1801), and 2 more
- through a gap of about 30 mm between `spoiler` and `roof`, at (-284, 1500, -1801)

**Runs out below** at 11 places: (1, 600, -2253), 1443 × 156 mm; (1, 600, -2082), 1443 × 258 mm; (-348, 600, -1968), 498 × 372 mm; (352, 600, -1969), 489 × 369 mm; (-185, 600, -2143), 297 × 27 mm; (-455, 600, -2059), 165 × 129 mm

- Holes in the tailgate's lowest edge (as in the doors): **missing or closed**. 1.4 l stand there. With a hole of 10 mm in each lowest place, 41 ml are left

## Water that the evaporator takes out of the air

`condensate`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 3.9 l, up to 78 mm deep. Lowest at (-123, 508, 1013), on `heater-box`. Spills at (-281, 586, 1037)

**Stays dry**: the carpet.

**Nothing runs out below.**

- The drain hose through the floor (it has a part number and a photo): **missing or closed**. 3.9 l stand there. With a hole of 10 mm in each lowest place, 250 ml are left

## Rain on the whole closed car

`car`, cubes of 8 mm.

**Stands in 33 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 24.3 l, up to 352 mm deep. Lowest at (819, 312, 543), on `sill-plate-outside-front-left` and `front-door-left`. Spills at (755, 664, 695)
- 23.7 l, up to 352 mm deep. Lowest at (-821, 312, 543), on `sill-plate-outside-front-right` and `front-door-right`. Spills at (-757, 664, 695)
- 17.2 l, up to 32 mm deep. Lowest at (-677, 264, 911), on `body-shell`. Spills at (-709, 296, 991)
- 17.1 l, up to 32 mm deep. Lowest at (691, 264, -209), on `body-shell`. Spills at (715, 296, 991)
- 7.0 l, up to 136 mm deep. Lowest at (-517, 696, 695), on `glove-door-lower`. Spills at (-205, 832, 639)
- 6.4 l, up to 152 mm deep. Lowest at (-813, 312, -281), on `rear-door-right` and `sill-plate-outside-rear-right`. Spills at (-781, 464, -241)
- 6.4 l, up to 152 mm deep. Lowest at (811, 312, -369), on `rear-door-left` and `rear-door-inner-frame-left`. Spills at (779, 464, -241)
- 6.0 l, up to 104 mm deep. Lowest at (-37, 352, -353), on `body-shell` and `cabin-carpet`. Spills at (-109, 456, -361)

**Gets into the front of the cabin** in at least 1 way:

- through a gap of about 16 mm between `windshield` and `roof`, at (-429, 1416, 479), (395, 1416, 479), (-389, 1416, 487), and 1 more

**Gets into the rear of the cabin** in at least 2 ways:

- through a gap of about 8 mm between `quarter-trim-left` and `body-shell`, at (619, 1264, -1153)
- through a gap of about 72 mm between `roof` and `spoiler`, at (-437, 1496, -1793), (419, 1496, -1793), (-389, 1496, -1793)

**Runs out below** at 42 places: (3, 176, -1), 1928 × 4680 mm; (-1, 176, -757), 1616 × 768 mm; (-181, 176, 1431), 168 × 184 mm; (123, 176, 1443), 248 × 192 mm; (-141, 176, -1985), 1304 × 456 mm; (555, 176, -1793), 472 × 696 mm
