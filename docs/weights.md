# What it weighs

Made by `node blender/weigh.mjs`, never by hand. Volume times density for what is closed, area times a usual wall for open sheets. How sure that is: [modeling.md](modeling.md), "Does it weigh what it should?". Densities, walls, and published weights with their sources: `blender/weights.json`.

## The car

- As drawn: **1404 kg**. The real one: 1,495 to 1,565 kg.
- Best guess of what's modeled: **1272 kg, 83% of the car**. For that, parts have their published weight if there is one, what's drawn solid gets the usual wall of its material, and fluids are in. The rest isn't modeled, or its walls are thicker in the real car.
- 325 kg of what's drawn are open sheets, whose wall we chose: ± 30%.
- **Most of what's missing is the body's frame**: ours is a simplified one of a few bars. The bare body of a Toyota Venza, which is 200 kg heavier than this car, weighs 386 kg (EPA's study by FEV, P100EW1M).

By assembly, as drawn and as our best guess, in kg:

- `fluids`: 0.00, 50
- `outside-fittings`: 68, 25
- `dashboard`: 45, 22
- `engine-core`: 95, 76
- `front-seats`: 57, 40
- `transaxle`: 92, 80
- `computers`: 15, 3.8
- `middle-row`: 57, 48
- `exhaust`: 24, 17
- `rear-row`: 24, 17
- `steering-and-suspension`: 156, 150
- `battery-12v`: 7.7, 14
- `hybrid-battery`: 39, 33
- `engine-mounts`: 14, 8.5
- `bay-electrics-and-fluids`: 16, 12
- `brake-lines`: 8.4, 4.6
- `cabin-trim`: 13, 17
- `doors`: 67, 64
- `inverter`: 18, 15
- `cooling`: 17, 15
- `spark-plug-area`: 17, 15
- `brakes-and-wheels`: 174, 172
- `load-floor`: 17, 15
- `steering-wheel`: 2.7, 1.5
- `body`: 85, 86
- `climate-cabin`: 11, 10
- `fuel`: 12, 12
- `pedals`: 4.3, 4.0
- `climate-ducts`: 3.7, 3.4
- `sensors`: 1.9, 1.6
- `intake`: 7.4, 7.1
- `console`: 3.5, 3.2
- `rear-wiper`: 1.4, 1.1
- `small-lamps`: 0.78, 0.52
- `wiring`: 18, 18
- `tailgate`: 16, 16
- `floor-cable`: 3.5, 3.4
- `engine-outside`: 2.1, 2.1
- `climate-bay`: 12, 12
- `lamps`: 4.4, 4.4
- `oil`: 1.4, 1.4
- `washer-lines`: 0.37, 0.37
- `battery-cooling`: 1.3, 1.3
- `body-shell`: 94, 94
- `door-labels`: 0.00, 0.00
- `glass`: 70, 70
- `license-plates`: 1.0, 1.0
- `under-covers`: 4.8, 4.8

## Off from a published weight: 26 of 51

By how much of the car it is. Shops may weigh the box too.

**Too heavy: solid, or walls too thick**

- `engine-core + oil + spark-plug-area + intake`: 119 kg, published 97 (motorreviewer.com). One website's number for the whole 2ZR family, without saying what's on it. Weak. **+22 kg**
- `passenger-airbag`: 20 kg, published 3.6 (toyotapartsdeal). 73960-47090, another number of the same place. **+17 kg**
- `motor-stator`: 21 kg, published 16 (ornl-2010-prius). Oak Ridge took a 2010 Prius's apart. **+5.3 kg**
- `front-pipe`: 10 kg, published 5.5 to 5.7 (toyotapartsdeal). 17410-37550 and -37551, which this car's -37553 replaces. **+4.7 kg**
- `inverter`: 16 kg, published 13 (docs/measurements/inverter.md). The unit without its tray, tank, pump, and hoses. **+2.7 kg**
- `front-strut + front-strut-rod`: 6.8 kg, published 4.9 to 5.7 (toyotapartsdeal). Each of 2. Two other numbers of this car family. **+2.3 kg**
- `exhaust-manifold`: 5.6 kg, published 3.3 (toyotapartsdeal). **+2.3 kg**
- `rear-damper`: 3.5 kg, published 2.8 to 2.9 (toyotapartsdeal). Each of 2. Two other numbers of this car family. **+1.2 kg**
- `heater-core`: 2.1 kg, published 0.57 to 0.90 (febi mahle valeo). **+1.2 kg**
- `knee-airbag`: 5.0 kg, published 3.7 to 4.0 (toyotapartsdeal). **+0.98 kg**
- `water-pump`: 2.3 kg, published 1.7 (febi). **+0.60 kg**
- `radiator`: 2.9 kg, published 2.4 (toyotapartsdeal). 16400-37260, the number before this one, without coolant. **+0.54 kg**
- `ignition-coil`: 0.36 kg, published 0.19 to 0.24 (motorad skv febest). Each of 4. **+0.50 kg**
- `front-dust-shield`: 0.39 kg, published 0.20 to 0.27 (febi nk skv). Each of 2. **+0.24 kg**
- `radiator-fan-shroud`: 1.3 kg, published 1.1 (toyotapartsdeal). **+0.23 kg**
- `throttle-body`: 1.1 kg, published 0.85 (febi blue-print). **+0.23 kg**

**Too light: something inside isn't drawn, or walls are too thin**

- `battery-12v`: 6.6 kg, published 13 (ws-autoteile yuasa-s46b24r). **-6.1 kg**
- `curtain-airbag`: 2.1 kg, published 5.1 to 5.4 (toyotapartsdeal). Each of 2. 62170-47040 and 62180-47040. **-6.1 kg**
- `generator-stator`: 5.6 kg, published 8.6 (ornl-2010-prius). **-3.0 kg**
- `wheel-cover`: 0.77 kg, published 1.4 (toyotapartsdeal). Each of 4. **-2.7 kg**
- `rear-hub`: 2.1 kg, published 3.2 to 3.4 (febi blue-print nk febest). Each of 2. **-2.1 kg**
- `roof-spoiler`: 1.2 kg, published 2.9 to 3.1 (toyotapartsdeal). All colors of 76085-47911. **-1.7 kg**
- `radiator-top-bar`: 0.38 kg, published 1.7 (toyotapartsdeal). **-1.3 kg**
- `blower-motor`: 0.33 kg, published 1.4 (febi blue-print). **-1.1 kg**
- `front-stabilizer-link`: 0.31 kg, published 0.63 (febest). Each of 2. **-0.62 kg**
- `rear-axle-bushing`: 0.58 kg, published 0.78 (febest). Each of 2. **-0.40 kg**

## Within 20% of a published weight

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
- `front-strut-mount`: 1.1 kg, published 1.1 (febi blue-print). Each of 2
- `front-tie-rod-end`: 0.81 kg, published 0.80 (febest). Each of 2
- `steering-gear-housing + steering-rack + steering-pinion + front-tie-rod + steering-rack-boot`: 7.2 kg, published 7.3 (toyotapartsdeal). The whole gear
- `drive-shaft-left`: 5.9 kg, published 5.6 (toyotapartsdeal)
- `compressor`: 4.6 kg, published 5.6 to 7.0 (denso airstal)
- `condenser`: 4.2 kg, published 1.4 to 3.6 (denso koyorad valeo)
- `inverter-radiator`: 0.87 kg, published 0.73 to 1.9 (koyorad denso)
- `front-door-lifter`: 1.4 kg, published 1.6 to 1.7 (valeo toyotapartsdeal). Each of 2
- `wheel-summer (its rim)`: 8.7 kg, published 7.2 to 8.0 (toyotapartsdeal). Each of 4. 42611-47250, another 16-inch wheel of the Prius v: 7.48
- `egr-valve`: 0.64 kg, published 0.59 to 0.73 (elstock febi toyotapartsdeal)
- `spark-plug`: 0.02 kg, published 0.04 (denso-plug). Each of 4
- `hybrid-battery`: 39 kg, published 32 to 34 (toyota-ersg-2012 toyota-uk-prius-plus-release-2020)
- `transaxle`: 92 kg, published 85 to 89 (toyota-evs24-p410 weber-p410). 88 and 92 kg with 3 kg of fluid
- `motor-rotor`: 6.4 kg, published 6.7 (ornl-2010-prius). Oak Ridge took a 2010 Prius's apart
- `generator-rotor`: 3.4 kg, published 3.9 (ornl-2010-prius)

## Drawn solid: 82 parts

Closed bodies with a wall that nobody makes of that material. In brackets: what it would weigh with the usual wall. Some are blocks on purpose, since nobody opens them (motors, computers). Those need a comment and no change.

- `front-bumper-beam` (outside-fittings): 24 kg (1.8), 21 mm thick on average, steel-galvanized
- `rear-bumper-beam` (outside-fittings): 23 kg (1.8), 20 mm thick on average, steel-galvanized
- `passenger-airbag` (dashboard): 20 kg (1.9), 21 mm thick on average, steel-galvanized. Also above
- `transaxle-housing` (transaxle): 18 kg (8.3), 15 mm thick on average, aluminum-cast
- `cylinder-block` (engine-core): 22 kg (13), 10 mm thick on average, aluminum-cast. Also above
- `steering-computer` (computers): 7.8 kg (1.2), 14 mm thick on average, steel-galvanized
- `third-seat-base` (rear-row): 13 kg (6.9), 8 mm thick on average, paint-black
- `transaxle-case` (transaxle): 12 kg (6.2), 14 mm thick on average, aluminum-cast
- `battery-12v` (battery-12v): 6.6 kg (0.79), 33 mm thick on average, plastic-gray. Also above
- `front-subframe` (steering-and-suspension): 23 kg (17), 4 mm thick on average, paint-black
- `cylinder-head` (engine-core): 13 kg (7.0), 10 mm thick on average, aluminum-cast. Also above
- `engine-mount-front` (engine-mounts): 6.7 kg (1.4), 17 mm thick on average, paint-black
- `front-seat-left` (front-seats): 5.8 kg (1.6), 13 mm thick on average, paint-black
- `front-seat-right` (front-seats): 5.8 kg (1.6), 13 mm thick on average, paint-black
- `brake-booster` (bay-electrics-and-fluids): 6.4 kg (2.5), 17 mm thick on average, aluminum-cast
- `knee-airbag` (dashboard): 5.0 kg (1.1), 7 mm thick on average, steel-galvanized. Also above
- `crankcase-lower` (engine-core): 8.1 kg (4.3), 13 mm thick on average, aluminum-cast. Also above
- `brake-pump` (brake-lines): 4.7 kg (0.90), 21 mm thick on average, paint-black
- `front-strut` (steering-and-suspension): 5.8 kg (2.9), 6 mm thick on average, paint-black. Also above
- `front-strut@right` (steering-and-suspension): 5.8 kg (2.9), 6 mm thick on average, paint-black. Also above
- `dash-radio` (dashboard): 3.0 kg (0.43), 25 mm thick on average, plastic-black
- `compressor` (climate-bay): 4.6 kg (2.1), 13 mm thick on average, aluminum-cast
- `rear-damper` (steering-and-suspension): 3.2 kg (0.77), 15 mm thick on average, paint-black. Also above
- `rear-damper@right` (steering-and-suspension): 3.2 kg (0.77), 15 mm thick on average, paint-black. Also above
- `front-seat-left-cushion` (front-seats): 6.1 kg (3.9), 45 mm thick on average, paint-black
- `front-seat-right-cushion` (front-seats): 6.1 kg (3.9), 45 mm thick on average, paint-black
- `middle-seat-center` (middle-row): 6.4 kg (4.3), 49 mm thick on average, paint-black
- `middle-seat-right` (middle-row): 6.6 kg (4.5), 51 mm thick on average, paint-black
- `middle-seat-left` (middle-row): 6.6 kg (4.5), 51 mm thick on average, paint-black
- `water-pump` (cooling): 2.3 kg (0.68), 22 mm thick on average, aluminum-cast. Also above
- `windshield-camera` (cabin-trim): 1.9 kg (0.28), 30 mm thick on average, plastic-black
- `radiator-fan-motor-2` (cooling): 1.5 kg (0.16), 14 mm thick on average, steel-galvanized
- `radiator-fan-motor-1` (cooling): 1.5 kg (0.16), 14 mm thick on average, steel-galvanized
- `curtain-airbag-left` (cabin-trim): 2.1 kg (0.80), 10 mm thick on average, steel-galvanized. Also above
- `curtain-airbag-right` (cabin-trim): 2.1 kg (0.80), 10 mm thick on average, steel-galvanized. Also above
- `front-seat-left-back-frame` (front-seats): 3.6 kg (2.4), 5 mm thick on average, paint-black
- `front-seat-right-back-frame` (front-seats): 3.6 kg (2.4), 5 mm thick on average, paint-black
- `wiper-link-frame` (spark-plug-area): 2.0 kg (0.77), 7 mm thick on average, steel-galvanized. Also above
- `dash-meter` (dashboard): 1.3 kg (0.31), 14 mm thick on average, plastic-black
- `junction-block` (computers): 1.2 kg (0.26), 19 mm thick on average, plastic-gray
- `steering-column` (steering-and-suspension): 2.8 kg (1.9), 8 mm thick on average, aluminum-cast
- `wheel-airbag` (steering-wheel): 1.6 kg (0.66), 14 mm thick on average, steel-galvanized
- `tire-repair-compressor` (load-floor): 1.1 kg (0.17), 25 mm thick on average, plastic-black
- `front-lower-grille` (body): 1.9 kg (1.1), 10 mm thick on average, plastic-black-grained
- `map-lamp` (cabin-trim): 1.1 kg (0.29), 15 mm thick on average, plastic-trim-gray
- `hybrid-computer` (computers): 1.1 kg (0.29), 18 mm thick on average, plastic-black
- `driving-support-computer` (computers): 0.84 kg (0.25), 16 mm thick on average, plastic-black
- `middle-seat-right-hinge-cover` (middle-row): 1.1 kg (0.55), 10 mm thick on average, plastic-black-grained
- `middle-seat-left-hinge-cover` (middle-row): 1.1 kg (0.55), 10 mm thick on average, plastic-black-grained
- `airbag-computer` (computers): 1.0 kg (0.51), 11 mm thick on average, aluminum-cast
- `body-computer` (computers): 0.70 kg (0.24), 14 mm thick on average, plastic-black
- `fuel-filter` (fuel): 0.46 kg (0.07), 26 mm thick on average, plastic-white
- `dash-climate-panel` (dashboard): 0.57 kg (0.20), 10 mm thick on average, plastic-black
- `inverter-power-module` (inverter): 0.64 kg (0.27), 8 mm thick on average, plastic-white. Also above
- `shift-unit` (dashboard): 0.50 kg (0.15), 14 mm thick on average, plastic-black
- `air-duct-side-right` (climate-ducts): 0.94 kg (0.60), 7 mm thick on average, plastic-black
- `wiper-motor` (spark-plug-area): 0.98 kg (0.65), 12 mm thick on average, aluminum-cast. Also above
- `smart-key-computer` (computers): 0.49 kg (0.17), 14 mm thick on average, plastic-black
- `motor-cable` (inverter): 1.3 kg (1.00), 5 mm thick on average, aluminum-cast. Also above
- `tire-sealant` (load-floor): 0.39 kg (0.08), 22 mm thick on average, plastic-white

## Drawn inside out

Their volume is below 0: `parking-brake-hold-pin-front`, `parking-brake-hold-pin-front@right`, `parking-brake-hold-pin-rear`, `parking-brake-hold-pin-rear@right`
