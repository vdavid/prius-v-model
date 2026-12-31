# What it weighs

Made by `node blender/weigh.mjs`, never by hand. Volume times density for what is closed, area times a usual wall for open sheets. How sure that is: [modeling.md](modeling.md), "Does it weigh what it should?". Densities, walls, and published weights with their sources: `blender/weights.json`.

## The car

- As drawn: **1260 kg**. The real one: 1,495 to 1,565 kg.
- Best guess of what's modeled: **1296 kg, 85% of the car**. For that, parts have their published weight if there is one, what's drawn solid gets the usual wall of its material, and fluids are in. The rest isn't modeled, or its walls are thicker in the real car.
- 232 kg of what's drawn are open sheets, whose wall we chose: ± 30%.

## The budget

By system: published, computed, and what it should weigh. What each system of a 2010 Toyota Venza weighs (1,711 kg, taken apart by FEV for the EPA; the table is in inl-14-33863, p71 to 73, the bare body in lotus-venza-slides, p49). `like` scales it to this car: 0.88, as both cars' weights without their drives, unless `expect` has something better, in kg.

- Bare body: frame, floor, roof, and sides: **176 kg**, of which 0.00 published and 176 computed. Should be 296 to 377. **Missing: about 160 kg**. This car's own frame parts by number, where the dealer says a weight, are 200 kg or so in 136 numbers, and that's without its floor pans, rear rails, sills, and quarter panels: front rails with their reinforcements 35, rails under the floor 13, wall to the engine 13, radiator support 16, center pillars 7, front pillars 7, inner quarter panels 14, inner roof sides 9, wheel houses 5, and cross members and roof bows 19. **Ours has one inner sheet and one reinforcement at most, where the real one has two or three**, and lacks gussets, torque boxes, and the cross members at the rear axle
- Linings, carpets, and load floor: **25 kg**, of which 0.00 published and 25 computed. Should be 54 to 69. **Missing: about 36 kg**. Trim 65.2, sound and heat 4.5. With pads, airbags at the roof aren't in it
- 12 V battery, wires, lamps, wipers, and small things: **53 kg**, of which 20 published and 34 computed. Should be 55 to 75. **Missing: about 12 kg**. Battery 13, wires 24, lamps 10, wipers and washers 6 in a Venza, steering wheel 3, and the brake booster
- Dashboard, console, and computers: **31 kg**, of which 6.2 published and 24 computed. Should be 34 to 43. **Missing: about 7.7 kg**
- Hood, fenders, doors, and tailgate, without glass and linings: **136 kg**, of which 16 published and 120 computed. Should be 121 to 154, fits. Venza: 143 with fenders and hinges, 8.2 for seals, and 4.9 for locks and handles. This hood is aluminum
- Bumper beams, brackets, and seals outside: **27 kg**, of which 4.6 published and 22 computed. Should be 24 to 31, fits. Bumpers 17.9, trim outside 13.4
- Glass: **42 kg**, of which 2.4 published and 39 computed. Should be 37 to 47, fits
- Seats: **99 kg**, of which 0.00 published and 99 computed. Should be 85 to 115, fits. Venza: 92.6 with five seats. This car has seven
- Climate: **23 kg**, of which 11 published and 12 computed. Should be 20 to 28, fits. Venza: 15.7 without its compressor and condenser, which weigh 5.6 and 2.5 here
- Suspension, steering, subframe, rear axle, and drive shafts: **156 kg**, of which 106 published and 50 computed. Should be 144 to 183, fits. Venza: 24.2 steering, 43.7 subframes, 32.9 front, 23.6 rear, 42.9 struts, and 18.7 half shafts
- Wheels, tires, and brakes: **163 kg**, of which 127 published and 36 computed. Should be 155 to 190, fits. Wheels and tires are published for this car: 74. Venza's brakes: 86.7
- Engine with what's on it: **125 kg**, of which 118 published and 7.7 computed. Should be 105 to 130, fits. 97 for the engine by one website, and its mounts, air filter, and covers
- Cooling: **16 kg**, of which 12 published and 4.5 computed. Should be 14 to 17, fits. Venza: 14.1, or 12.4 at this car's size, with one loop. The hybrid system's own loop comes on top: radiator 1.3, pump 0.5, six hoses 1, and bracket and clamps
- Transaxle: **89 kg**, of which 89 published and 0.00 computed. Should be 83 to 91, fits. 88 to 92 with 3 of fluid by Toyota and Weber
- Hybrid battery and inverter: **49 kg**, of which 46 published and 3.3 computed. Should be 48 to 58, fits. Both are published
- Exhaust: **17 kg**, of which 14 published and 2.5 computed. Should be 15 to 18, fits. By number: front pipe 5.5 to 5.7 (all four versions, the regular Prius' 5.3, and a copy by HottExhaust 5.4), tail pipe 5.5, and manifold 3.3, plus shields, hangers, and springs. The Venza's 26.6 is for an engine of 2.7 l and a longer car. The shields on the floor, 1 to 2 kg, belong to the floor here, and aren't drawn
- Fuel tank and lines: **13 kg**, of which 0.00 published and 13 computed. Should be 10 to 18, fits. Venza: 24.3 with a tank of steel. This one is plastic
- Covers below: **5.5 kg**, of which 2.9 published and 2.7 computed. Should be 4.5 to 7.0, fits. By number, with their boxes: the engine's 1.9 for the American car's, the front floor covers 0.6 and 1.4, those of a later Prius 0.9 and 1.0, and the subframe's 0.3
- Fluids: **50 kg**, of which 50 published and 0.00 computed. Should be 49 to 52, fits. Fuel, coolants, and oils, by their volumes

Together 1296 kg, where the systems should have 1352 to 1703, and the car 1,495 to 1,565.

## What to repair first

By how much of the car it is. Never by tuning a wall or a density: find the room, the wall, the material, or the size that is wrong. Details on each are further below.

1. **Bare body: frame, floor, roof, and sides**: **-160 kg**. The whole system has 176 kg, and should have 296 to 377
1. **Linings, carpets, and load floor**: **-36 kg**. The whole system has 25 kg, and should have 54 to 69
1. **12 V battery, wires, lamps, wipers, and small things**: **-12 kg**. The whole system has 53 kg, and should have 55 to 75
1. `cylinder-block`: **+9.2 kg**. 22 kg, about 13 with a usual wall. Drawn solid (engine-core). No published weight
1. **Dashboard, console, and computers**: **-7.7 kg**. The whole system has 31 kg, and should have 34 to 43
1. `middle-seat`: **+4.1 kg**. 6.7 kg (each of 2), about 4.7 with a usual wall. Drawn solid (middle-row). No published weight
1. `front-lower-panel`: **-3.0 kg**. 2.8 kg, should be 5.8. Likely something inside isn't drawn, or its size
1. `wheel-cover`: **-2.7 kg**. 0.77 kg (each of 4), should be 1.4. Likely something inside isn't drawn, or its size
1. `rear-damper`: **-2.5 kg**. 1.5 kg (each of 2), should be 2.8. Likely something inside isn't drawn, or its size
1. `generator-stator`: **-2.5 kg**. 6.1 kg, should be 8.6. Likely something inside isn't drawn, or its size
1. `input-damper`: **-2.3 kg**. 2.3 kg, should be 4.6. Likely something inside isn't drawn, or its size
1. `front-ball-joint`: **-2.3 kg**. 0.87 kg (each of 2), should be 2.0. Likely something inside isn't drawn, or its size
1. `exhaust-manifold`: **+2.3 kg**. 5.6 kg, should be 3.3. Likely its size, its material, or a room inside that we fill
1. `front-seat-left-cushion`: **+2.2 kg**. 6.8 kg, about 4.5 with a usual wall. Drawn solid (front-seats). No published weight
1. `front-seat-right-cushion`: **+2.2 kg**. 6.8 kg, about 4.5 with a usual wall. Drawn solid (front-seats). No published weight
1. `rear-hub`: **-2.1 kg**. 2.1 kg (each of 2), should be 3.3. Likely something inside isn't drawn, or its size
1. `middle-seat-center`: **+2.1 kg**. 6.6 kg, about 4.5 with a usual wall. Drawn solid (middle-row). No published weight
1. `front-pipe`: **+2.0 kg**. 7.7 kg, should be 5.6. Likely its size, its material, or a room inside that we fill
1. `crankcase-lower`: **+1.7 kg**. 8.1 kg, should be 6.4. Likely drawn solid
1. `roof-spoiler`: **-1.7 kg**. 1.2 kg, should be 3.0. Likely its wall, or sheets behind it that aren't drawn
1. `front-side-pane`: **-1.4 kg**. 0.50 kg (each of 2), should be 1.2. Likely its wall, or sheets behind it that aren't drawn
1. `intake-manifold`: **-1.4 kg**. 1.1 kg, should be 2.5. Likely something inside isn't drawn, or its size
1. `tailgate-strut`: **-1.3 kg**. 0.79 kg (each of 2), should be 1.4. Likely something inside isn't drawn, or its size
1. `radiator-top-bar`: **-1.3 kg**. 0.38 kg, should be 1.7. Likely something inside isn't drawn, or its size
1. `reduction-carrier`: **-1.3 kg**. 0.96 kg, should be 2.2. Likely something inside isn't drawn, or its size
1. `front-seat-left-back-frame`: **+1.3 kg**. 3.6 kg, about 2.4 with a usual wall. Drawn solid (front-seats). No published weight
1. `front-seat-right-back-frame`: **+1.3 kg**. 3.6 kg, about 2.4 with a usual wall. Drawn solid (front-seats). No published weight
1. `wiper-link-frame`: **+1.2 kg**. 2.0 kg, about 0.77 with a usual wall. Drawn solid (spark-plug-area). No published weight
1. `front-side-rail`: **-1.1 kg**. 0.52 kg (each of 2), should be 1.1. Likely something inside isn't drawn, or its size
1. `front-beam-foot`: **-1.1 kg**. 0.57 kg (each of 2), should be 1.1. Likely something inside isn't drawn, or its size
1. `head-cover`: **+1.1 kg**. 3.5 kg, should be 2.5. Likely its size, its material, or a room inside that we fill
1. `blower-motor`: **-1.1 kg**. 0.33 kg, should be 1.4. Likely something inside isn't drawn, or its size
1. `windshield-molding`: **+1.1 kg**. 1.4 kg, should be 0.32. Likely its size, its material, or a room inside that we fill
1. `tailgate-seal`: **+1.1 kg**. 2.1 kg, should be 1.1. Likely its size, its material, or a room inside that we fill
1. `passenger-airbag + passenger-airbag-bag + passenger-airbag-inflator`: **-1.0 kg**. 2.6 kg, should be 3.6. Likely something inside isn't drawn, or its size
1. `front-caliper`: **+0.96 kg**. 2.2 kg (each of 2), should be 1.7. Likely its size, its material, or a room inside that we fill
1. `front-stabilizer-bar`: **+0.95 kg**. 4.5 kg, should be 3.5. Likely its size, its material, or a room inside that we fill
1. `steering-column`: **+0.94 kg**. 2.8 kg, about 1.9 with a usual wall. Drawn solid (steering-and-suspension). No published weight
1. `steering-intermediate-shaft`: **+0.93 kg**. 2.4 kg, should be 1.4. Likely its size, its material, or a room inside that we fill
1. `tire-repair-compressor`: **+0.92 kg**. 1.1 kg, about 0.17 with a usual wall. Drawn solid (load-floor). No published weight
1. `camshaft-intake`: **+0.90 kg**. 2.9 kg, should be 1.9. Likely its size, its material, or a room inside that we fill
1. `engine-mount-rear-bracket`: **-0.87 kg**. 0.58 kg, should be 1.4. Likely something inside isn't drawn, or its size
1. `engine-mount-left`: **-0.85 kg**. 0.83 kg, should be 1.7. Likely something inside isn't drawn, or its size
1. `crank-pulley`: **+0.84 kg**. 1.9 kg, should be 1.0. Likely its size, its material, or a room inside that we fill
1. `engine-mount-right`: **-0.83 kg**. 1.2 kg, should be 2.0. Likely something inside isn't drawn, or its size
1. `tailgate-weight`: **+0.75 kg**. 1.3 kg, should be 0.59. Likely its size, its material, or a room inside that we fill
1. `middle-seat-right-hinge-cover`: **+0.74 kg**. 1.4 kg, about 0.66 with a usual wall. Drawn solid (middle-row). No published weight
1. `middle-seat-left-hinge-cover`: **+0.74 kg**. 1.4 kg, about 0.66 with a usual wall. Drawn solid (middle-row). No published weight
1. `engine-mount-right-bracket`: **-0.73 kg**. 0.86 kg, should be 1.6. Likely something inside isn't drawn, or its size
1. `engine-mount-front`: **-0.71 kg**. 0.79 kg, should be 1.5. Likely something inside isn't drawn, or its size
1. `parking-brake-plate`: **-0.71 kg**. 0.65 kg (each of 2), should be 1.0. Likely something inside isn't drawn, or its size
1. `junction-block`: **-0.69 kg**. 0.49 kg, should be 1.2. Likely something inside isn't drawn, or its size
1. `tailgate-lining`: **+0.67 kg**. 1.6 kg, should be 0.91. Likely its wall, or its size
1. `brake-fluid-tank`: **+0.66 kg**. 0.93 kg, should be 0.27. Likely its size, its material, or a room inside that we fill
1. `hood-insulator`: **-0.66 kg**. 0.61 kg, should be 1.3. Likely something inside isn't drawn, or its size
1. `floor-cover-front-left`: **-0.66 kg**. 0.70 kg, should be 1.4. Likely something inside isn't drawn, or its size
1. `map-lamp`: **+0.64 kg**. 1.1 kg, should be 0.45. Likely drawn solid
1. `front-stabilizer-link`: **-0.62 kg**. 0.31 kg (each of 2), should be 0.63. Likely something inside isn't drawn, or its size
1. `engine-mount-rear`: **-0.58 kg**. 0.92 kg, should be 1.5. Likely something inside isn't drawn, or its size
1. `water-pump`: **+0.57 kg**. 2.3 kg, should be 1.7. Likely drawn solid

By assembly, as drawn and as our best guess, in kg:

- `fluids`: 0.00, 50
- `transaxle`: 75, 89
- `engine-core`: 95, 83
- `middle-row`: 58, 49
- `steering-and-suspension`: 148, 156
- `front-seats`: 42, 34
- `hybrid-battery`: 39, 33
- `engine-mounts`: 7.9, 13
- `body`: 76, 81
- `inverter`: 19, 15
- `exhaust`: 21, 17
- `doors`: 69, 65
- `spark-plug-area`: 17, 15
- `intake`: 7.4, 9.6
- `climate-bay`: 9.6, 12
- `outside-fittings`: 22, 24
- `glass`: 40, 42
- `load-floor`: 18, 17
- `cabin-trim`: 9.4, 8.3
- `climate-cabin`: 7.4, 8.3
- `under-covers`: 4.8, 5.5
- `brakes-and-wheels`: 148, 147
- `rear-row`: 16, 16
- `battery-12v`: 14, 14
- `pedals`: 4.3, 4.0
- `climate-ducts`: 3.7, 3.4
- `brake-lines`: 8.4, 8.1
- `sensors`: 1.9, 1.6
- `console`: 3.6, 3.3
- `steering-wheel`: 1.8, 1.5
- `small-lamps`: 0.78, 0.52
- `dashboard`: 21, 21
- `tailgate`: 16, 17
- `cooling`: 16, 16
- `wiring`: 18, 18
- `rear-wiper`: 1.4, 1.3
- `floor-cable`: 3.5, 3.4
- `bay-electrics-and-fluids`: 14, 14
- `fuel`: 13, 13
- `engine-outside`: 2.0, 2.0
- `computers`: 6.2, 6.2
- `oil`: 1.5, 1.4
- `washer-lines`: 0.37, 0.37
- `battery-cooling`: 1.3, 1.3
- `body-shell`: 151, 151
- `door-labels`: 0.00, 0.00
- `door-mirrors`: 2.2, 2.2
- `lamps`: 4.4, 4.4
- `license-plates`: 1.0, 1.0

## Off from a published weight: 64

By how much of the car it is. Shops may weigh the box too.

**Too heavy: solid, or walls too thick**

- `engine-core + oil + spark-plug-area + intake`: 118 kg, published 97 (motorreviewer.com). One website's number for the whole 2ZR family, without saying what's on it. Weak. **+21 kg**
- `inverter`: 17 kg, published 13 (docs/measurements/inverter.md). The unit without its tray, tank, pump, and hoses. **+4.2 kg**
- `exhaust-manifold`: 5.6 kg, published 3.3 (toyotapartsdeal). **+2.3 kg**
- `front-pipe`: 7.7 kg, published 5.5 to 5.7 (toyotapartsdeal). 17410-37550 to -37553: 12.2 to 12.6 lb. **+2.0 kg**
- `crankcase-lower`: 8.1 kg, published 6.4 (toyotapartsdeal, 11420-37010). **+1.7 kg**
- `head-cover`: 3.5 kg, published 2.5 (toyotapartsdeal, 11201-37040). **+1.1 kg**
- `windshield-molding`: 1.4 kg, published 0.32 (toyotapartsdeal, 75533-47060). **+1.1 kg**
- `tailgate-seal`: 2.1 kg, published 1.1 (toyotapartsdeal, 67881-47040). **+1.1 kg**
- `front-caliper`: 2.2 kg, published 1.7 (toyotapartsdeal, 47750-42091). Each of 2. **+0.96 kg**
- `front-stabilizer-bar`: 4.5 kg, published 3.5 (toyotapartsdeal, 48811-12A40). **+0.95 kg**
- `steering-intermediate-shaft`: 2.4 kg, published 1.4 (toyotapartsdeal, 45260-12761). **+0.93 kg**
- `camshaft-intake`: 2.9 kg, published 1.9 (toyotapartsdeal, 13501-37030). **+0.90 kg**
- `crank-pulley`: 1.9 kg, published 1.0 (toyotapartsdeal, 13470-37060). **+0.84 kg**
- `tailgate-weight`: 1.3 kg, published 0.59 (toyotapartsdeal, 67372-47030). **+0.75 kg**
- `tailgate-lining`: 1.6 kg, published 0.91 (toyotapartsdeal, 67750-47050-C0). **+0.67 kg**
- `brake-fluid-tank`: 0.93 kg, published 0.27 (toyotapartsdeal, 47220-47080). **+0.66 kg**
- `map-lamp`: 1.1 kg, published 0.45 (toyotapartsdeal, 81260-47230-B0). **+0.64 kg**
- `water-pump`: 2.3 kg, published 1.7 (febi). **+0.57 kg**
- `radiator-fan-motor-2`: 1.5 kg, published 1.0 (toyotapartsdeal). By its neighbor 16363-37050, a motor of the same size. For its own number the shop says 6.6, which can't be. **+0.55 kg**
- `radiator-fan-motor-1`: 1.5 kg, published 1.0 (toyotapartsdeal, 16363-37050). **+0.55 kg**
- `brake-pedal-bracket`: 1.1 kg, published 0.54 (toyotapartsdeal, 47110-47090). **+0.54 kg**
- `front-wheel-liner`: 1.2 kg, published 0.95 (toyotapartsdeal, 53875-47061). Each of 2. **+0.53 kg**
- `ignition-coil`: 0.36 kg, published 0.19 to 0.24 (motorad skv febest). Each of 4. **+0.50 kg**
- `tailgate-hinge`: 0.51 kg, published 0.32 (toyotapartsdeal, 68810-21050). Each of 2. **+0.37 kg**
- `motor-sun`: 0.71 kg, published 0.41 (toyotapartsdeal, 35715-47010). **+0.30 kg**
- `dash-meter-hood`: 0.92 kg, published 0.64 (toyotapartsdeal, 55404-47040). **+0.28 kg**
- `bumper-wire`: 0.78 kg, published 0.54 (toyotapartsdeal, 82113-47280). **+0.24 kg**
- `front-dust-shield`: 0.39 kg, published 0.20 to 0.27 (febi nk skv). Each of 2. **+0.24 kg**
- `radiator-fan-shroud`: 1.3 kg, published 1.1 (toyotapartsdeal). **+0.23 kg**
- `steering-lower-shaft`: 0.68 kg, published 0.50 (toyotapartsdeal, 45221-12330). **+0.18 kg**

**Too light: something inside isn't drawn, or walls are too thin**

- `front-lower-panel`: 2.8 kg, published 5.8 (toyotapartsdeal, 53102-47180). **-3.0 kg**
- `wheel-cover`: 0.77 kg, published 1.4 (toyotapartsdeal). Each of 4. **-2.7 kg**
- `rear-damper`: 1.5 kg, published 2.8 to 2.9 (toyotapartsdeal). Each of 2. Two other numbers of this car family. **-2.5 kg**
- `generator-stator`: 6.1 kg, published 8.6 (ornl-2010-prius). **-2.5 kg**
- `input-damper`: 2.3 kg, published 4.6 (toyotapartsdeal, 31270-47060). **-2.3 kg**
- `front-ball-joint`: 0.87 kg, published 2.0 (toyotapartsdeal, 43330-19275). Each of 2. **-2.3 kg**
- `rear-hub`: 2.1 kg, published 3.2 to 3.4 (febi blue-print nk febest). Each of 2. **-2.1 kg**
- `roof-spoiler`: 1.2 kg, published 2.9 to 3.1 (toyotapartsdeal). All colors of 76085-47911. **-1.7 kg**
- `front-side-pane`: 0.50 kg, published 1.2 (toyotapartsdeal, 62120-47040). Each of 2. **-1.4 kg**
- `intake-manifold`: 1.1 kg, published 2.5 (toyotapartsdeal, 17120-37054). **-1.4 kg**
- `tailgate-strut`: 0.79 kg, published 1.4 (toyotapartsdeal, 68960-0W790). Each of 2. **-1.3 kg**
- `radiator-top-bar`: 0.38 kg, published 1.7 (toyotapartsdeal). **-1.3 kg**
- `reduction-carrier`: 0.96 kg, published 2.2 (toyotapartsdeal, 35760-47040). **-1.3 kg**
- `front-side-rail`: 0.52 kg, published 1.1 (toyotapartsdeal, 51108-12010). Each of 2. **-1.1 kg**
- `front-beam-foot`: 0.57 kg, published 1.1 (toyotapartsdeal, 57013-47030). Each of 2. **-1.1 kg**
- `blower-motor`: 0.33 kg, published 1.4 (febi blue-print). **-1.1 kg**
- `passenger-airbag + passenger-airbag-bag + passenger-airbag-inflator`: 2.6 kg, published 3.6 (toyotapartsdeal, 73960-47090). 73960-47090, another number of the same place. **-1.0 kg**
- `engine-mount-rear-bracket`: 0.58 kg, published 1.4 (toyotapartsdeal, 12321-37060). **-0.87 kg**
- `engine-mount-left`: 0.83 kg, published 1.7 (toyotapartsdeal, 12372-37200). **-0.85 kg**
- `engine-mount-right`: 1.2 kg, published 2.0 (toyotapartsdeal, 12305-37301). **-0.83 kg**
- `engine-mount-right-bracket`: 0.86 kg, published 1.6 (toyotapartsdeal, 12315-37030). **-0.73 kg**
- `engine-mount-front`: 0.79 kg, published 1.5 (toyotapartsdeal, 12361-37150). **-0.71 kg**
- `parking-brake-plate`: 0.65 kg, published 1.0 (toyotapartsdeal, 46504-47050). Each of 2. **-0.71 kg**
- `junction-block`: 0.49 kg, published 1.2 (toyotapartsdeal, 82730-47550). **-0.69 kg**
- `hood-insulator`: 0.61 kg, published 1.3 (toyotapartsdeal, 53341-47030). **-0.66 kg**
- `floor-cover-front-left`: 0.70 kg, published 1.4 (toyotapartsdeal, 58166-47020). **-0.66 kg**
- `front-stabilizer-link`: 0.31 kg, published 0.63 (febest). Each of 2. **-0.62 kg**
- `engine-mount-rear`: 0.92 kg, published 1.5 (toyotapartsdeal, 12371-37260). **-0.58 kg**
- `glove-door-lower`: 0.84 kg, published 1.4 (toyotapartsdeal, 55550-47121-C0). **-0.57 kg**
- `wiper-motor`: 0.98 kg, published 1.5 (toyotapartsdeal, 85110-47220). **-0.56 kg**
- `engine-mount-left-bracket`: 0.50 kg, published 1.0 (toyotapartsdeal, 12325-37070). **-0.54 kg**
- `air-box-case`: 0.48 kg, published 1.0 (toyotapartsdeal, 17701-37170). **-0.52 kg**
- `rear-axle-bushing`: 0.58 kg, published 0.78 (febest). Each of 2. **-0.40 kg**
- `brake-pump-bracket`: 0.73 kg, published 1.0 (toyotapartsdeal, 44590-47050). **-0.31 kg**

## A shop and we are far apart: 38

More than 2.5 times. A shop is plainly wrong now and then, so these prove nothing yet. Compare with a photo or another shop, then put the right one into `published` or fix the part.

- `curtain-airbag + curtain-airbag-bag + curtain-airbag-inflator`: 1.1 kg, published 5.1 to 5.4 (toyotapartsdeal, 62180-47040). Each of 2. In a box of 2 m, likely most of it. 62170-47040 and 62180-47040
- `rocker-molding`: 0.25 kg, published 3.7 (toyotapartsdeal, 75850-47020-C1). Each of 2
- `radiator-support-side`: 0.05 kg, published 3.4 (toyotapartsdeal, 53213-47040). Each of 2
- `radiator-fan-1`: 0.23 kg, published 6.2 (toyotapartsdeal, 16361-37010)
- `parking-motor`: 0.30 kg, published 6.2 (toyotapartsdeal, 35580-47030)
- `front-bumper-tray`: 0.53 kg, published 5.6 (toyotapartsdeal, 52618-47060)
- `fuel-tank-shield-clip`: 0.00 kg, published 1.1 (toyotapartsdeal, 77512-35140). Each of 4
- `rear-door-wire`: 0.17 kg, published 2.1 (toyotapartsdeal, 82153-47350). Each of 2
- `dash-wire-top`: 0.25 kg, published 3.9 (toyotapartsdeal, 82142-47300)
- `timing-cover`: 4.5 kg, published 1.1 (toyotapartsdeal, 11310-37062)
- `dash-lower-frame`: 1.2 kg, published 4.6 (toyotapartsdeal, 55303-47060-C1)
- `tail-lamp-guide-lower`: 0.00 kg, published 1.3 (toyotapartsdeal, 81496-52020). Each of 2
- `knee-airbag + knee-airbag-bag + knee-airbag-inflator`: 1.2 kg, published 3.7 to 4.0 (toyotapartsdeal, 73900-47040)
- `tail-lamp-guide-upper`: 0.00 kg, published 1.1 (toyotapartsdeal, 81496-21010). Each of 2
- `front-door-opening-seal`: 0.52 kg, published 1.6 (toyotapartsdeal, 62312-47040-C0). Each of 2
- `front-door-courtesy-lamp`: 0.03 kg, published 1.1 (toyotapartsdeal, 81230-30200). Each of 2
- `tailgate-lining-lid`: 0.02 kg, published 1.0 (toyotapartsdeal, 67847-47020-C0). Each of 2
- `front-air-duct`: 0.08 kg, published 1.1 (toyotapartsdeal, 52821-47020). Each of 2
- `rear-lower-panel`: 0.91 kg, published 2.8 (toyotapartsdeal, 76891-47040)
- `tailgate-wire`: 0.54 kg, published 2.3 (toyotapartsdeal, 82184-47440)
- `oil-filter-bracket`: 0.77 kg, published 2.5 (toyotapartsdeal, 15609-37060)
- `jack`: 0.87 kg, published 2.5 (toyotapartsdeal, 09111-50080)
- `park-switch`: 0.01 kg, published 1.4 (toyotapartsdeal, 84718-47041)
- `front-pipe-shield`: 0.19 kg, published 1.5 (toyotapartsdeal, 17055-37010)
- `dash-brace-cowl`: 0.03 kg, published 1.3 (toyotapartsdeal, 55343-47030)
- `glove-box-upper`: 0.25 kg, published 1.4 (toyotapartsdeal, 55440-47020-C0)
- `front-air-frame`: 0.48 kg, published 1.6 (toyotapartsdeal, 53113-47060)
- `parking-brake-pedal-bracket`: 0.65 kg, published 1.6 (toyotapartsdeal, 46200-47120)
- `deck-side-box`: 0.12 kg, published 1.1 (toyotapartsdeal, 64995-47010)
- `air-hose-elbow`: 0.13 kg, published 1.0 (toyotapartsdeal, 17881-37120)
- `parking-brake-cable-rear-right`: 0.16 kg, published 1.0 (toyotapartsdeal, 46420-47090)
- `towing-eyelet`: 0.12 kg, published 1.0 (toyotapartsdeal, 51961-47020)
- `radiator-fan-2`: 0.25 kg, published 1.0 (toyotapartsdeal, 16361-37020)
- `wheel-nut-wrench`: 0.33 kg, published 1.1 (toyotapartsdeal, 09150-40010)
- `exhaust-manifold-shield-upper`: 0.36 kg, published 1.1 (toyotapartsdeal, 17167-37080)
- `parking-brake-cable-rear-left`: 0.35 kg, published 1.0 (toyotapartsdeal, 46430-47090)
- `tailgate-garnish`: 0.36 kg, published 1.0 (toyotapartsdeal, 76801-47140-C0)
- `accelerator-body`: 0.40 kg, published 1.0 (toyotapartsdeal, 78110-47100)

## Within 20% of a published weight: 48 of 150

25% for a shop's, since it has the box in it. 501 more are lighter than a shop's weight under 1 kg, which is mostly box and says no more.

- `tire`: 9.0 kg, published 9.1 to 9.8 (tiresize-t005 check24-t005). Each of 4. Bridgestone Turanza T005 205/60R16 92H: 20 lb, and 9.823 kg
- `brake-booster`: 5.7 kg, published 5.5 to 6.0 (toyotapartsdeal). With its box, 47050-47140 and -47180 of the Prius ZVW30: the same unit with other software. A third one, -47210, is listed with 11.4, twice of that
- `engine-under-cover`: 1.4 kg, published 1.1 to 1.9 (toyotapartsdeal). 51410-12105, the American car's: 4.2 lb with its box there, and 2.4 at another shop
- `tail-pipe`: 5.3 kg, published 5.5 (toyotapartsdeal)
- `front-lower-arm`: 2.8 kg, published 1.7 to 4.9 (febest toyotapartsdeal). Each of 2. FEBEST 4.0. The shop has 1.7 for this number and 4.9 for the one before it
- `front-knuckle`: 4.3 kg, published 4.7 to 5.2 (febest toyotapartsdeal). Each of 2
- `front-hub`: 3.5 kg, published 3.4 to 3.6 (continental febi blue-print nk). Each of 2. Hub and bearing are one part number
- `front-brake-disc`: 8.9 kg, published 7.5 to 7.8 (valeo zimmermann). Each of 2
- `rear-brake-disc`: 5.1 kg, published 5.1 to 5.3 (febi blue-print textar). Each of 2. Jurid's 10.33 is a pair
- `front-brake-pad`: 0.44 kg, published 0.39 (febest textar). Each of 4. A set of four is 1.5 to 1.6
- `rear-brake-pad`: 0.22 kg, published 0.20 (textar). Each of 4. A set of four is 0.8
- `front-spring`: 2.2 kg, published 2.3 to 3.2 (kyb skf toyotapartsdeal). Each of 2
- `rear-spring`: 2.4 kg, published 2.5 to 2.7 (kyb monroe toyotapartsdeal). Each of 2
- `front-strut + front-strut-rod`: 4.4 kg, published 4.9 to 5.7 (toyotapartsdeal). Each of 2. Two other numbers of this car family
- `front-strut-mount`: 1.1 kg, published 1.1 (febi blue-print). Each of 2
- `front-tie-rod-end`: 0.81 kg, published 0.80 (febest). Each of 2
- `steering-gear-housing + steering-rack + steering-pinion + front-tie-rod + steering-rack-boot`: 7.2 kg, published 7.3 (toyotapartsdeal). The whole gear
- `drive-shaft-left`: 5.9 kg, published 5.6 (toyotapartsdeal)
- `compressor`: 4.6 kg, published 5.6 to 7.0 (denso airstal)
- `condenser`: 2.1 kg, published 1.4 to 3.6 (denso koyorad valeo)
- `heater-core`: 0.50 kg, published 0.57 to 0.90 (febi mahle valeo)
- `radiator`: 2.2 kg, published 2.4 (toyotapartsdeal). 16400-37260, the number before this one, without coolant
- `inverter-radiator`: 0.67 kg, published 0.73 to 1.9 (koyorad denso)
- `front-door-lifter`: 1.4 kg, published 1.6 to 1.7 (valeo toyotapartsdeal). Each of 2
- `wheel-summer (its rim)`: 8.7 kg, published 7.2 to 8.0 (toyotapartsdeal). Each of 4. 42611-47250, another 16-inch wheel of the Prius v: 7.48
- `throttle-body`: 0.95 kg, published 0.85 (febi blue-print)
- `egr-valve`: 0.70 kg, published 0.59 to 0.73 (elstock febi toyotapartsdeal)
- `spark-plug`: 0.02 kg, published 0.04 (denso-plug). Each of 4
- `battery-12v + battery-12v-cells`: 13 kg, published 13 (ws-autoteile yuasa-s46b24r)
- `hybrid-battery`: 39 kg, published 32 to 34 (toyota-ersg-2012 toyota-uk-prius-plus-release-2020)
- `transaxle`: 75 kg, published 85 to 89 (toyota-evs24-p410 weber-p410). 88 and 92 kg with 3 kg of fluid
- `motor-stator`: 16 kg, published 16 (ornl-2010-prius). Oak Ridge took a 2010 Prius's apart
- `motor-rotor`: 6.4 kg, published 6.7 (ornl-2010-prius). Oak Ridge took a 2010 Prius's apart
- `generator-rotor`: 3.2 kg, published 3.9 (ornl-2010-prius)
- `hood-lock-beam`: 1.1 kg, published 1.1 (toyotapartsdeal, 53208-12560)
- `brake-pump`: 4.7 kg, published 4.0 (toyotapartsdeal, 47070-12020)
- `power-split-carrier`: 1.2 kg, published 1.3 (toyotapartsdeal, 35710-47041)
- `drive-shaft-left-inner-joint`: 2.1 kg, published 2.2 (toyotapartsdeal, 43040-47030)
- `drive-shaft-left-outer-joint`: 2.0 kg, published 2.1 (toyotapartsdeal, 43470-80406)
- `drive-shaft-right-inner-joint`: 2.1 kg, published 2.1 (toyotapartsdeal, 43040-47010)
- `coolant-tank`: 1.6 kg, published 1.4 (toyotapartsdeal, 16480-28080)
- `flywheel`: 4.6 kg, published 5.8 (toyotapartsdeal, 13451-37080)
- `camshaft-exhaust`: 2.4 kg, published 2.2 (toyotapartsdeal, 13502-37080)
- `cylinder-head-casting`: 13 kg, published 13 (toyotapartsdeal, 11101-39725)
- `egr-cooler`: 1.6 kg, published 2.1 (toyotapartsdeal, 25601-37010)
- `front-subframe`: 23 kg, published 21 (toyotapartsdeal, 51201-12442)
- `front-crossmember`: 8.5 kg, published 8.9 (toyotapartsdeal, 57104-47020)
- `rear-wiper-motor`: 1.2 kg, published 1.1 (toyotapartsdeal, 85130-47080)

## Drawn solid: 54 parts

Closed bodies with a wall that nobody makes of that material. In brackets: what it would weigh with the usual wall. Some are blocks on purpose, since nobody opens them (motors, computers). Those need a comment and no change.

- `cylinder-block` (engine-core): 22 kg (13), 10 mm thick on average, aluminum-cast. Also above
- `front-subframe` (steering-and-suspension): 23 kg (17), 4 mm thick on average, paint-black
- `cylinder-head` (engine-core): 13 kg (7.0), 10 mm thick on average, aluminum-cast. Also above
- `crankcase-lower` (engine-core): 8.1 kg (4.3), 13 mm thick on average, aluminum-cast. Also above
- `brake-pump` (brake-lines): 4.7 kg (0.90), 21 mm thick on average, paint-black
- `brake-booster` (bay-electrics-and-fluids): 5.7 kg (2.4), 13 mm thick on average, aluminum-cast
- `compressor` (climate-bay): 4.6 kg (2.1), 13 mm thick on average, aluminum-cast
- `front-seat-left-cushion` (front-seats): 6.8 kg (4.5), 58 mm thick on average, leather-black
- `front-seat-right-cushion` (front-seats): 6.8 kg (4.5), 58 mm thick on average, leather-black
- `middle-seat-right` (middle-row): 6.7 kg (4.7), 56 mm thick on average, paint-black
- `middle-seat-left` (middle-row): 6.7 kg (4.7), 56 mm thick on average, paint-black
- `middle-seat-center` (middle-row): 6.6 kg (4.5), 51 mm thick on average, paint-black
- `water-pump` (cooling): 2.3 kg (0.65), 23 mm thick on average, aluminum-cast. Also above
- `radiator-fan-motor-2` (cooling): 1.5 kg (0.16), 14 mm thick on average, steel-galvanized. Also above
- `radiator-fan-motor-1` (cooling): 1.5 kg (0.16), 14 mm thick on average, steel-galvanized. Also above
- `front-seat-left-back-frame` (front-seats): 3.6 kg (2.4), 5 mm thick on average, paint-black
- `front-seat-right-back-frame` (front-seats): 3.6 kg (2.4), 5 mm thick on average, paint-black
- `wiper-link-frame` (spark-plug-area): 2.0 kg (0.77), 7 mm thick on average, steel-galvanized. Also above
- `steering-column` (steering-and-suspension): 2.8 kg (1.9), 8 mm thick on average, aluminum-cast
- `tire-repair-compressor` (load-floor): 1.1 kg (0.17), 25 mm thick on average, plastic-black
- `front-lower-grille` (body): 1.9 kg (1.1), 10 mm thick on average, plastic-black-grained. Also above
- `map-lamp` (cabin-trim): 1.1 kg (0.29), 15 mm thick on average, plastic-trim-gray. Also above
- `middle-seat-right-hinge-cover` (middle-row): 1.4 kg (0.66), 10 mm thick on average, plastic-black-grained
- `middle-seat-left-hinge-cover` (middle-row): 1.4 kg (0.66), 10 mm thick on average, plastic-black-grained
- `battery-12v` (battery-12v): 1.8 kg (1.1), 4 mm thick on average, plastic-gray
- `airbag-computer` (computers): 1.0 kg (0.51), 11 mm thick on average, aluminum-cast
- `dash-climate-panel` (dashboard): 0.57 kg (0.20), 10 mm thick on average, plastic-black
- `inverter-power-module` (inverter): 0.64 kg (0.27), 8 mm thick on average, plastic-white. Also above
- `shift-unit` (dashboard): 0.50 kg (0.15), 14 mm thick on average, plastic-black
- `air-duct-side-right` (climate-ducts): 0.94 kg (0.60), 7 mm thick on average, plastic-black
- `wiper-motor` (spark-plug-area): 0.98 kg (0.65), 12 mm thick on average, aluminum-cast. Also above
- `motor-cable` (inverter): 1.3 kg (1.00), 5 mm thick on average, aluminum-cast. Also above
- `tire-sealant` (load-floor): 0.39 kg (0.08), 22 mm thick on average, plastic-white
- `dash-lower-frame` (dashboard): 1.2 kg (0.95), 5 mm thick on average, plastic-black-grained
- `console-lid` (console): 0.55 kg (0.28), 9 mm thick on average, plastic-black-grained
- `rear-wiper-motor` (rear-wiper): 0.99 kg (0.72), 12 mm thick on average, steel-zinc-plated
- `accelerator-body` (pedals): 0.40 kg (0.17), 9 mm thick on average, plastic-black
- `climate-computer` (climate-cabin): 0.31 kg (0.09), 14 mm thick on average, plastic-black
- `front-door-armrest-plate-left` (doors): 0.43 kg (0.23), 8 mm thick on average, plastic-silver
- `front-door-armrest-plate-right` (doors): 0.43 kg (0.23), 8 mm thick on average, plastic-silver
- `front-door-hinge-upper-body-half-left` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `front-door-hinge-upper-body-half-right` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `rear-door-hinge-lower-body-half-left` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `rear-door-hinge-lower-body-half-right` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `rear-door-hinge-upper-body-half-left` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `rear-door-hinge-upper-body-half-right` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `front-door-hinge-lower-body-half-left` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `front-door-hinge-lower-body-half-right` (doors): 0.35 kg (0.15), 5 mm thick on average, paint-car
- `front-door-lock-left` (doors): 0.45 kg (0.26), 9 mm thick on average, plastic-black-grained
- `front-door-lock-right` (doors): 0.45 kg (0.26), 9 mm thick on average, plastic-black-grained
- `inverter-pump` (cooling): 0.40 kg (0.21), 7 mm thick on average, plastic-black
- `parking-motor` (transaxle): 0.30 kg (0.11), 12 mm thick on average, plastic-black
- `generator-stator` (transaxle): 6.1 kg (6.0), 4 mm thick on average, steel-bare. Also above
- `passenger-airbag-inflator` (dashboard): 0.87 kg (0.70), 5 mm thick on average, steel-bare. Also above
