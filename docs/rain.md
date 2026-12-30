# Where rain goes

Made by `node blender/rain.mjs`, never by hand. Water falls, spreads, fills hollows, and spills. Places are in the car's millimeters: left, up, front. What it can't see: [modeling.md](modeling.md), "Where does rain go?".

## Front left door: rain that runs down the glass into the door

`front-door-slot`, cubes of 2 mm.

Stands nowhere.

**Gets into the room between film and lining** in at least 4 ways:

- through a gap of about 2 mm between `front-door-cable-left` and `front-door-lining-screw-left-1`, at (743, 847, 407)
- through a gap of about 6 mm between `front-door-inner-frame-left` and `front-door-film-left`, at (741, 847, 447), (739, 859, 369), (727, 881, 327)
- through a gap of about 4 mm between `front-door-lifter-rail-left`, at (757, 891, 353)
- through a gap of about 4 mm between `front-door-lifter-arm-left`, at (753, 913, 319)

**Stays dry**: the cabin.

**Runs out below** at 3 places: (825, 263, 356), 26 × 1112 mm; (801, 263, 876), 30 × 76 mm; (818, 263, 905), 4 × 14 mm

- Slots in the door's lowest edge (US 7,115,322 and photos of doors: drain holes in the lower fold): **an open seam 1112 mm long** instead of them. The real edge is shut, apart from its holes

## Rear left door: rain that runs down the glass into the door

`rear-door-slot`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the cabin.

**Runs out below** at 3 places: (821, 285, -493), 18 × 810 mm; (792, 285, -181), 28 × 70 mm; (831, 285, -155), 2 × 2 mm

- Slots in the door's lowest edge (as in the front door): **an open seam 810 mm long** instead of them. The real edge is shut, apart from its holes

## Rain on the closed left side, from the roof down

`closed-doors`, cubes of 4 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 36 ml, up to 44 mm deep. Lowest at (709, 855, 601), on `front-door-lining-left` and `front-door-inner-frame-left`. Spills at (697, 899, 85)

**Stays dry**: the cabin at the front door.

**Stays dry**: the cabin at the rear door.

**Runs out below** at 5 places: (867, 251, -163), 72 × 2316 mm; (653, 251, -373), 348 × 1896 mm; (797, 251, 893), 60 × 108 mm; (743, 251, 957), 80 × 76 mm; (821, 251, -151), 4 × 12 mm

## Rain on the windshield and the cowl

`cowl`, cubes of 2.5 mm.

**Stands in 2 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 2.4 l, up to 18 mm deep. Lowest at (-419, 878, 1206), on `cowl-tray`. Spills at (-22, 896, 1168)
- 110 ml, up to 90 mm deep. Lowest at (-512, 1048, 1223), on `windshield-molding` and `windshield`. Spills at (-634, 1138, 1066)

**Gets into the cabin, behind the front wall** in 1 way:

- through a gap of about 2.5 mm between `dash-pad` and `dash-speaker-lid-left`, at (661, 1086, 1078)

**Stays dry**: the cabin air's inlet.

**Gets into above the engine** in 1 way:

- through a gap of about 2.5 mm between `hood-seal` and `hood`, at (-397, 996, 1448)

**Runs out below** at 9 places: (1, 801, 1273), 1428 × 428 mm; (-552, 801, 1322), 68 × 75 mm; (552, 801, 1322), 65 × 75 mm; (-684, 801, 1081), 8 × 43 mm; (377, 801, 1370), 10 × 10 mm; (448, 801, 1356), 13 × 8 mm

- The tray's two ends (it has to run off sideways, since the engine is in front and the cabin behind): **missing or closed**. 2.4 l stand there. With a hole of 10 mm in each lowest place, 0 ml are left

## Rain on the closed tailgate

`tailgate`, cubes of 3 mm.

**Stands in 2 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 107 ml, up to 27 mm deep. Lowest at (439, 759, -2119), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (250, 786, -2119)
- 97 ml, up to 27 mm deep. Lowest at (-437, 759, -2119), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (-251, 786, -2119)

**Stays dry**: the luggage room.

**Runs out below** at 9 places: (1, 600, -2253), 1443 × 156 mm; (1, 600, -2077), 1443 × 243 mm; (559, 600, -1798), 57 × 123 mm; (-560, 600, -1800), 57 × 126 mm; (462, 600, -1764), 18 × 54 mm; (-462, 600, -1761), 18 × 48 mm

- Holes in the tailgate's lowest edge (as in the doors): **an open seam 1443 mm long** instead of them. The real edge is shut, apart from its holes

## Water that the evaporator takes out of the air

`condensate`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 250 ml, up to 30 mm deep. Lowest at (-123, 512, 1053), on `heater-box` and `evaporator`. Spills at (-123, 542, 1017)

**Stays dry**: the carpet.

**Runs out below** at 1 place: (-241, 262, 1003), 2 × 10 mm

- The drain hose through the floor (it has a part number and a photo): **missing or closed**. 250 ml stand there. With a hole of 10 mm in each lowest place, 0 ml are left

## Rain on the whole closed car

`car`, cubes of 8 mm.

**Stands in 24 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 1.5 l, up to 56 mm deep. Lowest at (219, 664, -2233), on `tailgate` and `tailgate-inner-frame`. Spills at (59, 720, -2113)
- 1.3 l, up to 16 mm deep. Lowest at (-373, 880, 1207), on `cowl-tray`. Spills at (-109, 896, 1167)
- 1.3 l, up to 104 mm deep. Lowest at (-709, 728, -729), on `rear-door-inner-frame-right` and `rear-door-lining-right`. Spills at (-701, 832, -1041)
- 497 ml, up to 32 mm deep. Lowest at (523, 1392, -1873), on `tailgate-inner-frame` and `rear-window-glue`. Spills at (555, 1424, -1881)
- 299 ml, up to 80 mm deep. Lowest at (-485, 280, -81), on `battery-blower-wheel` and `battery-blower-motor`. Spills at (-325, 360, -57)
- 282 ml, up to 384 mm deep. Lowest at (507, 496, -1689), on `fuel-filler-pipe` and `third-seat-left-hinge-cover`. Spills at (763, 880, -1585)
- 243 ml, up to 40 mm deep. Lowest at (-685, 896, 591), on `front-door-lining-right` and `front-door-inner-frame-right`. Spills at (-709, 936, 631)
- 206 ml, up to 32 mm deep. Lowest at (683, 904, 607), on `front-door-lining-left` and `front-door-inner-frame-left`. Spills at (707, 936, 631)

**Stays dry**: the front of the cabin.

**Gets into the rear of the cabin** in at least 4 ways:

- through a gap of about 8 mm between `headlining` and `curtain-airbag-left`, at (547, 1440, -1161)
- through a gap of about 8 mm between `body-shell` and `quarter-trim-left`, at (579, 1368, -1137)
- through a gap of about 8 mm between `quarter-rail-left`, at (547, 1392, -1153)
- through a gap of about 8 mm between `middle-belt-left` and `rear-door-opening-seal-left`, at (579, 1256, -1121)

**Runs out below** at 44 places: (3, 176, -1), 1928 × 4680 mm; (-1, 176, -1705), 1584 × 984 mm; (-181, 176, 1431), 168 × 184 mm; (123, 176, 1443), 248 × 192 mm; (295, 176, 1783), 192 × 136 mm; (779, 176, 579), 40 × 816 mm
