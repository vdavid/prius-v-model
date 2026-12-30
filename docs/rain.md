# Where rain goes

Made by `node blender/rain.mjs`, never by hand. Water falls, spreads, fills hollows, and spills. Places are in the car's millimeters: left, up, front. What it can't see: [modeling.md](modeling.md), "Where does rain go?".

## Front left door: rain that runs down the glass into the door

`front-door-slot`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 24 ml, up to 6 mm deep. Lowest at (817, 303, 203), on `sill-plate-outside-front-left` and `front-door-left`. Spills at (819, 309, -135)

**Stays dry**: the room between film and lining.

**Stays dry**: the cabin.

**Runs out below** at 8 places: (826, 263, 361), 28 × 1122 mm; (767, 263, 7), 2 × 254 mm; (775, 263, 367), 18 × 134 mm; (803, 263, 867), 34 × 58 mm; (767, 263, -174), 2 × 52 mm; (819, 263, 913), 6 × 18 mm

- Slots in the door's lowest edge (US 7,115,322 and photos of doors: drain holes in the lower fold): **an open seam 1122 mm long** instead of them. The real edge is shut, apart from its holes

## Rear left door: rain that runs down the glass into the door

`rear-door-slot`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 6.5 l, up to 148 mm deep. Lowest at (811, 307, -649), on `rear-door-left` and `rear-door-inner-frame-left`. Spills at (739, 455, -291)

**Stays dry**: the cabin.

**Runs out below** at 5 places: (755, 285, -555), 26 × 814 mm; (818, 285, -348), 8 × 520 mm; (822, 285, -800), 16 × 208 mm; (767, 285, -104), 2 × 32 mm; (802, 285, -152), 4 × 12 mm

- Slots in the door's lowest edge (as in the front door): **missing or closed**. 6.5 l stand there. With a hole of 10 mm in each lowest place, 15 ml are left

## Rain on the closed left side, from the roof down

`closed-doors`, cubes of 4 mm.

**Stands in 5 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 9.9 l, up to 160 mm deep. Lowest at (813, 303, -63), on `front-door-left` and `front-door-inner-frame-left`. Spills at (753, 463, 809)
- 6.6 l, up to 152 mm deep. Lowest at (809, 307, -479), on `sill-plate-outside-rear-left` and `rear-door-left`. Spills at (749, 459, -255)
- 74 ml, up to 8 mm deep. Lowest at (717, 367, -379), on `sill-plate-rear-left` and `rear-door-lining-left`. Spills at (717, 375, -315)
- 53 ml, up to 24 mm deep. Lowest at (757, 359, 801), on `front-door-lining-left` and `front-door-inner-frame-left`. Spills at (765, 383, 809)
- 30 ml, up to 8 mm deep. Lowest at (809, 311, -887), on `sill-plate-outside-rear-left` and `rear-door-left`. Spills at (789, 319, -891)

**Gets into the cabin at the front door** in at least 5 ways:

- through a gap of about 52 mm between `headlining` and `curtain-airbag-left`, at (577, 1327, 457)
- through a gap of about 12 mm between `windshield` and `roof`, at (521, 1415, 465)
- through a gap of about 4 mm between `pillar-front-left` and `curtain-airbag-left`, at (609, 1255, 581)
- through a gap of about 12 mm between `windshield` and `side-panel-left`, at (613, 1335, 621), (621, 1315, 661)
- through a gap of about 4 mm between `headlining`, at (489, 1387, 465)

**Stays dry**: the cabin at the rear door.

**Runs out below** at 8 places: (867, 251, -163), 72 × 2316 mm; (653, 251, -821), 348 × 1000 mm; (793, 251, -157), 12 × 360 mm; (649, 251, -665), 4 × 584 mm; (803, 251, 885), 32 × 92 mm; (769, 251, -301), 4 × 240 mm

## Rain on the windshield and the cowl

`cowl`, cubes of 2.5 mm.

**Stands in 2 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 2.4 l, up to 18 mm deep. Lowest at (258, 878, 1243), on `cowl-tray` and `cowl-tray-insulator`. Spills at (8, 896, 1168)
- 59 ml, up to 8 mm deep. Lowest at (-62, 1071, 1213), on `dash-pad`. Spills at (-64, 1078, 1186)

**Gets into the cabin, behind the front wall** in 3 ways:

- through a gap of about 5 mm between `windshield` and `side-panel-left`, at (668, 1141, 1061)
- through a gap of about 5 mm between `windshield` and `side-panel-right`, at (-669, 1141, 1061)
- through a gap of about 2.5 mm between `dash-pad` and `dash-speaker-lid-left`, at (663, 1086, 1078)

**Stays dry**: the cabin air's inlet.

**Gets into above the engine** in 1 way:

- through a gap of about 2.5 mm between `hood-seal` and `hood`, at (-397, 996, 1448)

**Runs out below** at 9 places: (-313, 801, 1273), 800 × 428 mm; (525, 801, 1253), 375 × 388 mm; (1, 801, 1167), 553 × 5 mm; (535, 801, 1322), 25 × 70 mm; (377, 801, 1370), 10 × 10 mm; (448, 801, 1356), 13 × 8 mm

- The tray's two ends (it has to run off sideways, since the engine is in front and the cabin behind): **missing or closed**. 2.4 l stand there. With a hole of 10 mm in each lowest place, 0 ml are left

## Rain on the closed tailgate

`tailgate`, cubes of 3 mm.

**Stands in 5 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 634 ml, up to 39 mm deep. Lowest at (-140, 666, -2221), on `tailgate-inner-frame` and `tailgate`. Spills at (-62, 705, -2194)
- 68 ml, up to 30 mm deep. Lowest at (409, 1053, -2131), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (508, 1083, -2095)
- 67 ml, up to 30 mm deep. Lowest at (-401, 1053, -2134), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (-509, 1083, -2095)
- 24 ml, up to 15 mm deep. Lowest at (-215, 723, -2173), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (-89, 738, -2173)
- 24 ml, up to 15 mm deep. Lowest at (214, 723, -2173), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (88, 738, -2173)

**Gets into the luggage room** in at least 2 ways:

- through a gap of about 39 mm between `spoiler`, at (-500, 1491, -1804), (499, 1491, -1804), (-452, 1500, -1801), and 2 more
- through a gap of about 30 mm between `spoiler` and `roof`, at (-284, 1500, -1801)

**Runs out below** at 12 places: (1, 600, -2253), 1443 × 156 mm; (678, 600, -2059), 90 × 219 mm; (-671, 600, -2062), 99 × 213 mm; (-314, 600, -1840), 501 × 117 mm; (0, 600, -2170), 1278 × 81 mm; (337, 600, -1846), 459 × 123 mm

- Holes in the tailgate's lowest edge (as in the doors): **missing or closed**. 634 ml stand there. With a hole of 10 mm in each lowest place, 0 ml are left

## Water that the evaporator takes out of the air

`condensate`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 3.9 l, up to 78 mm deep. Lowest at (-123, 508, 1013), on `heater-box`. Spills at (-281, 586, 1037)

**Stays dry**: the carpet.

**Nothing runs out below.**

- The drain hose through the floor (it has a part number and a photo): **missing or closed**. 3.9 l stand there. With a hole of 10 mm in each lowest place, 250 ml are left

## Rain on the whole closed car

`car`, cubes of 8 mm.

**Stands in 29 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 24.4 l, up to 352 mm deep. Lowest at (819, 312, 543), on `sill-plate-outside-front-left` and `front-door-left`. Spills at (755, 664, 695)
- 23.8 l, up to 352 mm deep. Lowest at (-821, 312, 543), on `sill-plate-outside-front-right` and `front-door-right`. Spills at (-757, 664, 695)
- 7.0 l, up to 136 mm deep. Lowest at (-517, 696, 695), on `glove-door-lower`. Spills at (-205, 832, 639)
- 6.4 l, up to 152 mm deep. Lowest at (-813, 312, -281), on `rear-door-right` and `sill-plate-outside-rear-right`. Spills at (-781, 464, -241)
- 6.4 l, up to 152 mm deep. Lowest at (811, 312, -369), on `rear-door-left` and `rear-door-inner-frame-left`. Spills at (779, 464, -241)
- 6.0 l, up to 104 mm deep. Lowest at (-37, 352, -353), on `cabin-carpet` and `duct-right`. Spills at (-109, 456, -377)
- 3.6 l, up to 96 mm deep. Lowest at (-421, 792, 1063), on `cabin-filter` and `blower-case`. Spills at (-437, 888, 1119)
- 1.3 l, up to 16 mm deep. Lowest at (-373, 880, 1207), on `cowl-tray`. Spills at (-109, 896, 1167)

**Gets into the front of the cabin** in at least 1 way:

- through a gap of about 16 mm between `windshield` and `roof`, at (-429, 1416, 479), (395, 1416, 479), (-389, 1416, 487), and 1 more

**Gets into the rear of the cabin** in at least 4 ways:

- through a gap of about 8 mm between `body-shell` and `quarter-rail-left`, at (595, 1376, -1113)
- through a gap of about 8 mm between `rear-door-lining-left` and `middle-belt-left`, at (651, 1112, -1121)
- through a gap of about 8 mm between `rear-door-left` and `body-shell`, at (659, 1320, -1121)
- through a gap of about 8 mm between `body-shell`, at (611, 1328, -1145)

**Runs out below** at 53 places: (3, 176, -1), 1928 × 4680 mm; (-105, 176, -1789), 1232 × 848 mm; (-181, 176, 1431), 168 × 184 mm; (123, 176, 1443), 248 × 192 mm; (163, 176, -1597), 1256 × 768 mm; (-1, 176, -1037), 1120 × 208 mm
