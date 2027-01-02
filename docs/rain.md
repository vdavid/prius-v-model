# Where rain goes

Made by `node blender/rain.mjs`, never by hand. Water falls, spreads, fills hollows, and spills. Places are in the car's millimeters: left, up, front. What it can't see: [modeling.md](modeling.md), "Where does rain go?".

## Front left door: rain that runs down the glass into the door

`front-door-slot`, cubes of 2 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 64 ml, up to 20 mm deep. Lowest at (777, 293, 827), on `body-shell`. Spills at (759, 313, -61)

**Stays dry**: the room between film and lining.

**Stays dry**: the cabin.

**Runs out below** at 8 places: (630, 263, 644), 140 × 548 mm; (829, 263, 358), 14 × 1116 mm; (782, 263, 241), 8 × 882 mm; (663, 263, 145), 74 × 294 mm; (801, 263, 876), 34 × 80 mm; (664, 263, -139), 72 × 122 mm

- Slots in the door's lowest edge (US 7,115,322 and photos of doors: drain holes in the lower fold): 3 holes, 32 mm at (813, 321, -70), 34 mm at (815, 309, 381), 28 mm at (823, 297, 822). Else its edge is shut

## Rear left door: rain that runs down the glass into the door

`rear-door-slot`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the cabin.

**Runs out below** at 3 places: (783, 285, -525), 46 × 874 mm; (720, 285, -525), 44 × 874 mm; (821, 285, -504), 10 × 832 mm

- Slots in the door's lowest edge (as in the front door): 2 holes, 28 mm at (809, 325, -788), 28 mm at (815, 315, -498). Else its edge is shut

## Rain on the closed left side, from the roof down

`closed-doors`, cubes of 4 mm.

**Stands in 2 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 99 ml, up to 12 mm deep. Lowest at (729, 375, -527), on `sill-plate-rear-left` and `rear-door-lining-left`. Spills at (729, 387, -399)
- 88 ml, up to 20 mm deep. Lowest at (773, 299, 833), on `body-shell` and `sill-plate-outside-front-left`. Spills at (765, 319, 825)

**Stays dry**: the cabin at the front door.

**Stays dry**: the cabin at the rear door.

**Runs out below** at 7 places: (873, 251, -163), 60 × 2316 mm; (743, 251, -437), 176 × 1608 mm; (805, 251, 901), 44 × 124 mm; (729, 251, 989), 52 × 12 mm; (833, 251, 821), 4 × 28 mm; (825, 251, -153), 4 × 16 mm

## Rain on the windshield and the cowl

`cowl`, cubes of 2.5 mm.

Stands nowhere.

**Stays dry**: the cabin, behind the front wall.

**Stays dry**: the cabin air's inlet.

**Stays dry**: above the engine.

**Runs out below** at 8 places: (581, 801, 1251), 283 × 383 mm; (-559, 801, 1303), 323 × 333 mm; (-695, 801, 1245), 5 × 220 mm; (-405, 801, 1233), 35 × 53 mm; (405, 801, 1212), 40 × 10 mm; (695, 801, 1462), 5 × 30 mm

- The tray's two ends (it has to run off sideways, since the engine is in front and the cabin behind): water runs out there

## Rain on the closed tailgate

`tailgate`, cubes of 3 mm.

**Stands in 3 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 286 ml, up to 39 mm deep. Lowest at (295, 756, -2119), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (244, 795, -2119)
- 31 ml, up to 9 mm deep. Lowest at (322, 699, -2167), on `tailgate-seal` and `body-shell`. Spills at (283, 708, -2125)
- 31 ml, up to 9 mm deep. Lowest at (-320, 699, -2167), on `tailgate-seal` and `body-shell`. Spills at (-269, 708, -2125)

**Stays dry**: the luggage room.

**Runs out below** at 8 places: (1, 600, -2274), 1443 × 114 mm; (1, 600, -2092), 1443 × 165 mm; (0, 600, -2181), 978 × 48 mm; (705, 600, -1768), 36 × 27 mm; (-704, 600, -1768), 33 × 27 mm; (477, 600, -1752), 12 × 18 mm

- Holes in the tailgate's lowest edge (as in the doors): 8 holes, 33 mm at (-470, 672, -2185), 99 mm at (-248, 678, -2194), 27 mm at (-131, 666, -2224), 39 mm at (-50, 678, -2212), 81 mm at (28, 666, -2230), 33 mm at (127, 678, -2209), 99 mm at (247, 660, -2230), 33 mm at (469, 672, -2188). Else its edge is **open**

## Water that the evaporator takes out of the air

`condensate`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the carpet.

**Runs out below** at 1 place: (-241, 262, 1003), 2 × 10 mm

- The drain hose through the floor (it has a part number and a photo): water runs out there

## Rain on the whole closed car

`car`, cubes of 8 mm.

**Stands in 12 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 4.9 l, up to 16 mm deep. Lowest at (691, 264, 7), on `body-shell`. Spills at (691, 280, -73)
- 402 ml, up to 48 mm deep. Lowest at (-437, 1392, -1865), on `tailgate-seal` and `body-shell`. Spills at (-237, 1440, -1865)
- 89 ml, up to 16 mm deep. Lowest at (-693, 304, 479), on `cabin-carpet` and `body-shell`. Spills at (-693, 320, 399)
- 34 ml, up to 16 mm deep. Lowest at (475, 464, 1199), on `body-shell`. Spills at (499, 480, 1231)
- 34 ml, up to 16 mm deep. Lowest at (-477, 464, 1199), on `body-shell`. Spills at (-501, 480, 1231)
- 28 ml, up to 16 mm deep. Lowest at (147, 552, 1519), on `transaxle-housing` and `generator-stator`. Spills at (155, 568, 1495)
- 26 ml, up to 16 mm deep. Lowest at (155, 552, 1607), on `transaxle-housing` and `generator-stator`. Spills at (155, 568, 1639)
- 24 ml, up to 40 mm deep. Lowest at (-549, 1360, -1897), on `tailgate-inner-frame` and `rear-window-glue`. Spills at (-565, 1400, -1913)

**Stays dry**: the front of the cabin.

**Stays dry**: the rear of the cabin.

**Runs out below** at 62 places: (3, 176, -1), 1928 × 4680 mm; (-1, 176, 935), 832 × 808 mm; (51, 176, -1737), 1512 × 1016 mm; (-693, 176, -817), 184 × 952 mm; (-181, 176, 1431), 168 × 184 mm; (123, 176, 1443), 248 × 192 mm
