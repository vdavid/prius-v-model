# Where rain goes

Made by `node blender/rain.mjs`, never by hand. Water falls, spreads, fills hollows, and spills. Places are in the car's millimeters: left, up, front. What it can't see: [modeling.md](modeling.md), "Where does rain go?".

## Front left door: rain that runs down the glass into the door

`front-door-slot`, cubes of 2 mm.

Stands nowhere.

**Gets into the room between film and lining** in 1 way:

- through a gap of about 2 mm between `front-door-inner-frame-left` and `front-door-lock-cable-left`, at (739, 857, 425)

**Stays dry**: the cabin.

**Runs out below** at 2 places: (825, 263, 350), 26 × 1100 mm; (801, 263, 877), 30 × 74 mm

- Slots in the door's lowest edge (US 7,115,322 and photos of doors: drain holes in the lower fold): 3 holes, 36 mm at (807, 327, -68), 32 mm at (815, 303, 380), 26 mm at (815, 301, 819). Else its edge is shut

## Rear left door: rain that runs down the glass into the door

`rear-door-slot`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the cabin.

**Runs out below** at 2 places: (779, 285, -525), 50 × 874 mm; (822, 285, -505), 20 × 834 mm

- Slots in the door's lowest edge (as in the front door): 2 holes, 34 mm at (805, 329, -789), 28 mm at (807, 319, -498). Else its edge is shut

## Rain on the closed left side, from the roof down

`closed-doors`, cubes of 4 mm.

**Stands in 1 place**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 37 ml, up to 8 mm deep. Lowest at (725, 387, -523), on `rear-door-lining-left` and `rear-door-inner-frame-left`. Spills at (745, 395, -271)

**Gets into the cabin at the front door** in 1 way:

- through a gap of about 4 mm between `front-door-lining-left` and `front-door-armrest-plate-left`, at (689, 779, 237)

**Stays dry**: the cabin at the rear door.

**Runs out below** at 5 places: (865, 251, -163), 76 × 2316 mm; (639, 251, -189), 320 × 2192 mm; (807, 251, 893), 40 × 108 mm; (739, 251, 957), 72 × 76 mm; (821, 251, -151), 4 × 12 mm

## Rain on the windshield and the cowl

`cowl`, cubes of 2.5 mm.

Stands nowhere.

**Stays dry**: the cabin, behind the front wall.

**Stays dry**: the cabin air's inlet.

**Gets into above the engine** in 1 way:

- through a gap of about 2.5 mm between `hood-seal` and `hood`, at (-397, 996, 1448)

**Runs out below** at 7 places: (-317, 801, 1273), 808 × 428 mm; (455, 801, 1253), 535 × 388 mm; (27, 801, 1108), 290 × 23 mm; (-405, 801, 1233), 35 × 53 mm; (-175, 801, 1107), 80 × 20 mm; (405, 801, 1212), 40 × 10 mm

- The tray's two ends (it has to run off sideways, since the engine is in front and the cabin behind): water runs out there

## Rain on the closed tailgate

`tailgate`, cubes of 3 mm.

**Stands in 2 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 108 ml, up to 27 mm deep. Lowest at (439, 759, -2119), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (250, 786, -2119)
- 97 ml, up to 27 mm deep. Lowest at (-437, 759, -2119), on `tailgate-lining` and `tailgate-inner-frame`. Spills at (-251, 786, -2119)

**Stays dry**: the luggage room.

**Runs out below** at 9 places: (1, 600, -2275), 1443 × 111 mm; (1, 600, -2077), 1443 × 381 mm; (0, 600, -2170), 996 × 27 mm; (705, 600, -1774), 36 × 75 mm; (-704, 600, -1774), 33 × 75 mm; (-554, 600, -1803), 21 × 78 mm

- Holes in the tailgate's lowest edge (as in the doors): 5 holes, 33 mm at (-467, 669, -2203), 30 mm at (-213, 666, -2218), 69 mm at (-2, 675, -2194), 27 mm at (214, 660, -2230), 30 mm at (468, 666, -2215). Else its edge is shut

## Water that the evaporator takes out of the air

`condensate`, cubes of 2 mm.

Stands nowhere.

**Stays dry**: the carpet.

**Runs out below** at 1 place: (-241, 262, 1003), 2 × 10 mm

- The drain hose through the floor (it has a part number and a photo): water runs out there

## Rain on the whole closed car

`car`, cubes of 8 mm.

**Stands in 12 places**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:

- 72 ml, up to 32 mm deep. Lowest at (-541, 672, 1367), on `front-strut@right`. Spills at (-525, 704, 1303)
- 55 ml, up to 144 mm deep. Lowest at (-765, 536, -1801), on `battery-12v-tray` and `body-shell`. Spills at (-773, 680, -1785)
- 52 ml, up to 40 mm deep. Lowest at (555, 672, -2185), on `tailgate-inner-frame` and `tailgate`. Spills at (531, 712, -2193)
- 51 ml, up to 112 mm deep. Lowest at (-765, 392, 839), on `body-shell` and `front-door-lining-right`. Spills at (-717, 504, 839)
- 50 ml, up to 40 mm deep. Lowest at (-557, 672, -2185), on `tailgate` and `tailgate-inner-frame`. Spills at (-533, 712, -2193)
- 44 ml, up to 104 mm deep. Lowest at (707, 928, -2041), on `deck-trim-left` and `body-shell`. Spills at (731, 1032, -1969)
- 43 ml, up to 104 mm deep. Lowest at (-701, 928, -2057), on `deck-trim-right` and `tail-lamp-inside-right`. Spills at (-733, 1032, -1969)
- 28 ml, up to 16 mm deep. Lowest at (147, 552, 1519), on `transaxle-housing` and `generator-stator`. Spills at (155, 568, 1495)

**Stays dry**: the front of the cabin.

**Stays dry**: the rear of the cabin.

**Runs out below** at 74 places: (3, 176, -1), 1928 × 4680 mm; (-181, 176, 1431), 168 × 184 mm; (123, 176, 1443), 248 × 192 mm; (3, 176, -1037), 1112 × 208 mm; (7, 176, -1425), 944 × 424 mm; (295, 176, 1783), 192 × 136 mm
