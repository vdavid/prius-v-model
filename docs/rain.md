# Where rain goes

Made by `node blender/rain.mjs`, never by hand. Water falls, spreads, fills hollows, and spills. Places are in the car's millimeters: left, up, front. What it can't see: [modeling.md](modeling.md), "Where does rain go?".

## Front left door: rain that runs down the glass into the door

`front-door-slot`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the room between film and lining.

**Stays dry**: the cabin.

**Runs out below** at 2 places: (825, 263, 350), 26 × 1100 mm; (801, 263, 872), 30 × 68 mm

- Slots in the door's lowest edge (US 7,115,322 and photos of doors: drain holes in the lower fold): 3 holes, 36 mm at (807, 327, -68), 32 mm at (815, 303, 380), 26 mm at (815, 301, 819). Else its edge is shut

## Rear left door: rain that runs down the glass into the door

`rear-door-slot`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the cabin.

**Runs out below** at 2 places: (791, 285, -525), 26 × 874 mm; (821, 285, -496), 18 × 816 mm

- Slots in the door's lowest edge (as in the front door): 2 holes, 34 mm at (805, 329, -789), 28 mm at (807, 319, -498). Else its edge is shut

## Rain on the closed left side, from the roof down

`closed-doors`, cubes of 4 mm.

**Stands in 3 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 106 ml, up to 32 mm deep. Lowest at (773, 299, 633), on `body-shell` and `sill-plate-outside-front-left`. Spills at (753, 331, 285)
- 100 ml, up to 12 mm deep. Lowest at (725, 375, -523), on `sill-plate-rear-left`. Spills at (741, 387, -275)
- 56 ml, up to 12 mm deep. Lowest at (729, 375, -395), on `sill-plate-rear-left` and `rear-door-lining-left`. Spills at (741, 387, -275)

**Stays dry**: the cabin at the front door.

**Stays dry**: the cabin at the rear door.

**Runs out below** at 4 places: (867, 251, -163), 72 × 2316 mm; (731, 251, -497), 152 × 1512 mm; (765, 251, 917), 124 × 156 mm; (821, 251, -151), 4 × 12 mm

## Rain on the windshield and the cowl

`cowl`, cubes of 2.5 mm.

Stands nowhere.

**Stays dry**: the cabin, behind the front wall.

**Stays dry**: the cabin air's inlet.

**Gets into above the engine** in 1 way:

- through a gap of about 2.5 mm between `hood-seal` and `hood`, at (-397, 996, 1448)

**Runs out below** at 10 places: (-317, 801, 1312), 808 × 350 mm; (563, 801, 1253), 318 × 388 mm; (432, 801, 1128), 490 × 138 mm; (-695, 801, 1245), 5 × 220 mm; (27, 801, 1108), 290 × 23 mm; (-564, 801, 1082), 228 × 45 mm

- The tray's two ends (it has to run off sideways, since the engine is in front and the cabin behind): water runs out there

## Rain on the closed tailgate

`tailgate`, cubes of 3 mm.

**Stands in 3 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 620 ml, up to 36 mm deep. Lowest at (517, 1386, -1873), on `tailgate-inner-frame` and `rear-window-glue`. Spills at (148, 1422, -1882)
- 108 ml, up to 27 mm deep. Lowest at (439, 759, -2119), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (250, 786, -2119)
- 97 ml, up to 27 mm deep. Lowest at (-437, 759, -2119), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (-248, 786, -2119)

**Stays dry**: the luggage room.

**Runs out below** at 8 places: (1, 600, -2275), 1443 × 111 mm; (1, 600, -2136), 1443 × 264 mm; (0, 600, -2170), 996 × 27 mm; (-692, 600, -1827), 21 × 180 mm; (691, 600, -1827), 21 × 180 mm; (478, 600, -1749), 9 × 12 mm

- Holes in the tailgate's lowest edge (as in the doors): 5 holes, 33 mm at (-467, 669, -2203), 30 mm at (-213, 666, -2218), 27 mm at (1, 666, -2218), 27 mm at (214, 660, -2230), 30 mm at (468, 666, -2215). Else its edge is shut

## Water that the evaporator takes out of the air

`condensate`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the carpet.

**Runs out below** at 1 place: (-241, 262, 1003), 2 × 10 mm

- The drain hose through the floor (it has a part number and a photo): water runs out there

## Rain on the whole closed car

`car`, cubes of 8 mm.

**Stands in 14 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 4.9 l, up to 16 mm deep. Lowest at (691, 264, 7), on `body-shell`. Spills at (691, 280, -73)
- 490 ml, up to 32 mm deep. Lowest at (523, 1392, -1873), on `tailgate-inner-frame` and `rear-window-glue`. Spills at (499, 1424, -1913)
- 208 ml, up to 24 mm deep. Lowest at (-789, 320, 783), on `front-door-inner-frame-right` and `front-door-seal-right`. Spills at (-805, 344, 855)
- 49 ml, up to 40 mm deep. Lowest at (555, 672, -2185), on `tailgate-inner-frame` and `tailgate`. Spills at (531, 712, -2193)
- 49 ml, up to 40 mm deep. Lowest at (-557, 672, -2185), on `tailgate` and `tailgate-inner-frame`. Spills at (-533, 712, -2193)
- 34 ml, up to 16 mm deep. Lowest at (475, 464, 1199), on `body-shell`. Spills at (499, 480, 1231)
- 34 ml, up to 16 mm deep. Lowest at (-477, 464, 1199), on `body-shell`. Spills at (-501, 480, 1231)
- 28 ml, up to 16 mm deep. Lowest at (147, 552, 1519), on `transaxle-housing` and `generator-stator`. Spills at (155, 568, 1495)

**Stays dry**: the front of the cabin.

**Stays dry**: the rear of the cabin.

**Runs out below** at 69 places: (3, 176, -1), 1928 × 4680 mm; (-1, 176, 935), 832 × 808 mm; (-1, 176, -2097), 1392 × 296 mm; (-181, 176, 1431), 168 × 184 mm; (123, 176, 1443), 248 × 192 mm; (295, 176, 1783), 192 × 136 mm
