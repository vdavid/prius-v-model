# Does it hold water?

Made by `node blender/leaks.mjs`, never by hand. It fills each system with small cubes of fluid and sees where they get. Places are in the car's meters. What it can't see: [modeling.md](modeling.md), "Does it hold water?".

## Engine coolant

0 of 22 steps of its way are open. Its closed rooms hold 3.2 l. Published: 6.5 l (Toyota's European manual. 6.9 with the exhaust heat recovery system, and which one this car has is unknown). Cubes of 2.5 mm, and 52 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. filler > tank: blocked by `coolant-tank-cap` (15 mm), `coolant-tank` (35 mm), first at (-0.592, 0.856, 1.525)
2. tank > lower tank hose: blocked by `coolant-tank` (8 mm), 3 mm of open air, `coolant-tank-hose-lower` (400 mm), first at (-0.567, 0.679, 1.705)
3. lower tank hose > radiator, right tank: blocked by `coolant-tank-hose-lower` (150 mm), `radiator` (185 mm), first at (-0.349, 0.614, 1.900)
4. radiator, right tank > radiator, lower hose: blocked by `radiator` (215 mm), `radiator-hose-2` (178 mm), first at (-0.322, 0.366, 1.990)
5. radiator, lower hose > thermostat housing: blocked by `radiator-hose-2` (255 mm), `water-inlet-with-thermostat` (40 mm), first at (-0.214, 0.409, 1.855)
6. thermostat housing > pump chamber: blocked by `thermostat-valve` (28 mm), `thermostat-frame` (5 mm), 108 mm of open air, `water-pump-impeller` (18 mm), first at (-0.224, 0.479, 1.733)
7. pump chamber > water around the cylinders: blocked by 20 mm of open air, `water-pump-impeller` (28 mm), `water-pump` (60 mm), `water-pump-gasket` (5 mm), `timing-cover` (25 mm), `cylinder-block` (153 mm), first at (-0.359, 0.496, 1.650)
8. water around the cylinders > water room of the head: blocked by `head-gasket` (3 mm), `cylinder-head` (43 mm), first at (-0.224, 0.644, 1.545)
9. water room of the head > hose at the head: blocked by `cylinder-head` (85 mm), `head-gasket` (15 mm), `cylinder-block` (38 mm), 23 mm of open air, `radiator-hose-3` (80 mm), first at (0.058, 0.666, 1.565)
10. hose at the head > steel pipe: blocked by `radiator-hose-3` (65 mm), `coolant-pipe` (188 mm), first at (0.173, 0.726, 1.565)
11. steel pipe > radiator, upper hose: blocked by `coolant-pipe` (415 mm), `radiator-hose-1` (95 mm), first at (0.128, 0.586, 1.730)
12. radiator, upper hose > radiator, left tank: blocked by `radiator-hose-1` (285 mm), `radiator` (130 mm), first at (0.291, 0.409, 1.833)
13. radiator, left tank > radiator's tubes: blocked by `radiator` (350 mm), first at (0.161, 0.461, 1.990)
14. radiator's tubes > radiator, right tank: blocked by `radiator` (350 mm), first at (-0.174, 0.451, 1.988)
15. thermostat housing > hose to the exhaust gas cooler: blocked by `water-inlet-with-thermostat` (48 mm), `coolant-hose-egr` (183 mm), first at (-0.177, 0.499, 1.715)
16. hose to the exhaust gas cooler > exhaust gas cooler: blocked by `coolant-hose-egr` (20 mm), `cylinder-block` (180 mm), `cylinder-head` (120 mm), 3 mm of open air, `egr-cooler` (198 mm), first at (-0.019, 0.536, 1.715)
17. tank > upper tank hose: blocked by `coolant-tank` (23 mm), `coolant-tank-hose-upper` (168 mm), first at (-0.542, 0.784, 1.700)
18. upper tank hose > branch of the bleed hoses: blocked by `coolant-tank-hose-upper` (183 mm), `coolant-tee` (33 mm), first at (-0.409, 0.771, 1.823)
19. branch of the bleed hoses > long bleed hose: blocked by `coolant-tee` (40 mm), `coolant-bleed-hose-long` (450 mm), first at (-0.302, 0.771, 1.858)
20. long bleed hose > steel pipe: blocked by `coolant-bleed-hose-long` (325 mm), 58 mm of open air, `coolant-pipe` (248 mm), first at (0.093, 0.634, 1.920)
21. branch of the bleed hoses > radiator's bleed hose: blocked by `coolant-tee` (28 mm), `coolant-clip` (8 mm), `coolant-bleed-hose-radiator` (558 mm), first at (-0.317, 0.766, 1.860)
22. radiator's bleed hose > radiator, left tank: blocked by `coolant-bleed-hose-radiator` (348 mm), `radiator` (195 mm), first at (0.266, 0.704, 1.965)

**Leaks**, the widest first:

- A hole 15.3 mm wide at (-0.347, 0.494, 1.738), in `water-pump-impeller`. It leaves from: pump chamber.
- A hole 6 mm wide at (-0.316, 0.577, 1.528), in `cylinder-block`, the widest of 21 spots up to 86 mm apart. It leaves from: water around the cylinders.
- A slit 6 mm wide at (-0.317, 0.638, 1.536), between `head-gasket` and `cylinder-block` and `cylinder-head`. It leaves from: water around the cylinders.
- A slit 1 mm wide at (-0.217, 0.448, 1.740), between `thermostat-frame` and `water-inlet-with-thermostat`, the widest of 12 spots up to 56 mm apart. It leaves from: thermostat housing.
- A slit 1 mm wide at (-0.045, 0.648, 1.570), between `cylinder-block` and `head-gasket`. It leaves from: water around the cylinders.

**Drawn inside out**, so apps show their far inner side: `coolant-bleed-hose-long`, `coolant-bleed-hose-radiator`, `coolant-hose-egr`, `coolant-pipe`, `coolant-tank-hose-lower`, `coolant-tank-hose-upper`, `radiator-hose-1`, `radiator-hose-2`, `radiator-hose-3`.

## Hybrid coolant

0 of 15 steps of its way are open. Its closed rooms hold 1.1 l. Published: 2.7 l (Toyota's American manual). Cubes of 2.5 mm, and 23 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. filler > tank: blocked by `inverter-coolant-cap` (8 mm), `inverter-coolant-tank` (3 mm), first at (0.344, 0.890, 1.543)
2. tank > hose from the tank to the pump: blocked by `inverter-coolant-tank` (28 mm), `inverter-hose-2` (428 mm), first at (0.422, 0.743, 1.573)
3. hose from the tank to the pump > pump: blocked by `inverter-hose-2` (403 mm), `inverter-pump` (60 mm), `inverter-pump-impeller` (3 mm), first at (0.547, 0.495, 1.791)
4. pump > hose from the pump to the transaxle: blocked by `inverter-pump` (95 mm), `inverter-pump-impeller` (3 mm), `inverter-hose-3` (200 mm), first at (0.337, 0.440, 1.838)
5. hose from the pump to the transaxle > water room of the transaxle: not built: the case has no water room and no ports yet
6. water room of the transaxle > hose from the transaxle to the radiator: not built: the case has no water room and no ports yet
7. hose from the transaxle to the radiator > radiator, right tank: blocked by `inverter-hose-5` (288 mm), 335 mm of open air, `inverter-radiator` (73 mm), first at (-0.203, 0.220, 1.961)
8. radiator, right tank > radiator's tubes: blocked by `inverter-radiator` (318 mm), first at (-0.163, 0.590, 2.023)
9. radiator's tubes > radiator, left tank: blocked by `inverter-radiator` (328 mm), first at (0.159, 0.590, 2.023)
10. radiator, left tank > hose from the radiator to the inverter: blocked by `inverter-radiator` (70 mm), 85 mm of open air, `inverter-hose-1` (103 mm), first at (0.314, 0.563, 2.023)
11. hose from the radiator to the inverter > inverter, right port: blocked by `inverter-hose-1` (268 mm), `inverter-hose-connector-right` (13 mm), `inverter-port-right` (3 mm), first at (0.132, 0.563, 1.903)
12. inverter, right port > water plate of the inverter: blocked by `inverter-housing` (258 mm), first at (0.287, 0.660, 1.843)
13. water plate of the inverter > inverter, left port: blocked by `inverter-housing` (255 mm), `inverter-port-left` (5 mm), first at (0.464, 0.675, 1.781)
14. inverter, left port > hose from the inverter to the tank: blocked by `inverter-housing` (75 mm), `inverter-hose-6` (30 mm), first at (0.492, 0.713, 1.713)
15. hose from the inverter to the tank > tank: blocked by `inverter-hose-6` (108 mm), 8 mm of open air, `inverter-hose-2` (38 mm), `inverter-coolant-tank` (38 mm), first at (0.462, 0.743, 1.656)

**Leaks**, the widest first:

- A hole 2.7 mm wide at (-0.003, 0.588, 2.023), in `inverter-radiator`, the widest of 2 spots up to 0 mm apart. It leaves from: radiator's tubes.
- A slit 1 mm wide at (0.144, 0.660, 1.836), between `inverter-port-right` and `inverter-hose-connector-right`. It leaves from: inverter, right port.
- A slit 1 mm wide at (0.522, 0.705, 1.727), between `inverter-port-left` and `inverter-hose-connector-left`. It leaves from: inverter, left port.

**Drawn inside out**, so apps show their far inner side: `inverter-hose-1`, `inverter-hose-2`, `inverter-hose-3`, `inverter-hose-5`, `inverter-hose-6`.

## Engine oil

4 of 13 steps of its way are open. Its closed rooms hold 23.3 l. Published: 4.2 l (Toyota's American manual, with the filter. It fills only a part of the room: the rest is air). Cubes of 2.5 mm, and 40 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. filler > room of the camshafts: blocked by `head-cover` (30 mm), first at (-0.254, 0.822, 1.530)
2. oil pan > strainer's pipe: blocked by `oil-pump` (10 mm), first at (-0.259, 0.294, 1.605)
3. strainer's pipe > oil pump: blocked by `oil-pump` (23 mm), first at (-0.329, 0.357, 1.638)
4. oil pump > way up to the filter: blocked by `oil-pump` (13 mm), `oil-filter-bracket` (43 mm), `timing-cover` (3 mm), first at (-0.324, 0.357, 1.638)
5. way up to the filter > filter: blocked by `oil-filter-bracket` (53 mm), `oil-filter-gasket` (3 mm), `oil-filter` (83 mm), first at (-0.332, 0.322, 1.473)
6. filter > main oil way in the block: blocked by `oil-filter` (48 mm), `crankcase-lower` (38 mm), `cylinder-block` (10 mm), first at (-0.269, 0.267, 1.473)
7. main oil way in the block > first main bearing: blocked by `cylinder-block` (15 mm), `main-bearing-1` (10 mm), first at (-0.137, 0.457, 1.485)
8. main oil way in the block > oil way in the head: blocked by `cylinder-block` (10 mm), first at (-0.137, 0.459, 1.480)
9. dipstick > oil pan: blocked by `oil-dipstick` (10 mm), `oil-dipstick-tube` (18 mm), 40 mm of open air, `cylinder-block` (10 mm), first at (-0.282, 0.559, 1.660)

**Leaks**, the widest first:

- A hole 24 mm wide at (-0.327, 0.681, 1.418), between `cylinder-head` and `timing-cover`, the widest of 14 spots up to 211 mm apart. It leaves from: room of the camshafts.
- A hole 21.3 mm wide at (-0.333, 0.766, 1.602), between `camshaft-housing` and `timing-cover` and `cylinder-head`, the widest of 3 spots up to 0 mm apart. It leaves from: room of the camshafts.
- A hole 17 mm wide at (-0.333, 0.777, 1.604), between `camshaft-housing` and `timing-cover`. It leaves from: room of the camshafts.
- A hole 16 mm wide at (-0.354, 0.242, 1.533), between `crankcase-lower` and `oil-pan`, the widest of 3 spots up to 27 mm apart. It leaves from: room of the camshafts.
- A hole 14.3 mm wide at (0.026, 0.699, 1.417), in `cylinder-head`, the widest of 32 spots up to 342 mm apart. It leaves from: room of the camshafts.
- A hole 7.3 mm wide at (-0.361, 0.532, 1.633), in `timing-cover`, the widest of 6 spots up to 387 mm apart. It leaves from: room of the camshafts.
- A hole 6.7 mm wide at (-0.364, 0.314, 1.628), between `crankcase-lower` and `timing-cover`, the widest of 14 spots up to 176 mm apart. It leaves from: room of the camshafts.
- A hole 5.3 mm wide at (-0.334, 0.774, 1.595), in `camshaft-housing`. It leaves from: room of the camshafts.
- A hole 5 mm wide at (-0.336, 0.545, 1.441), between `timing-cover` and `cylinder-block`, the widest of 2 spots up to 172 mm apart. It leaves from: room of the camshafts.
- A hole 4.7 mm wide at (-0.393, 0.824, 1.597), between `head-cover` and `timing-cover`, the widest of 23 spots up to 214 mm apart. It leaves from: room of the camshafts.
- A hole 4.3 mm wide at (-0.357, 0.317, 1.643), in `crankcase-lower`, the widest of 3 spots up to 95 mm apart. It leaves from: room of the camshafts.
- A hole 3 mm wide at (-0.375, 0.405, 1.564), between `crankshaft` and `crank-front-seal`, the widest of 8 spots up to 36 mm apart. It leaves from: room of the camshafts.
- A hole 3 mm wide at (-0.387, 0.769, 1.375), in `head-cover`. It leaves from: room of the camshafts.
- A hole 2 mm wide at (-0.367, 0.417, 1.553), in `crankshaft`. It leaves from: room of the camshafts.
- A slit 1.7 mm wide at (0.042, 0.773, 1.535), between `camshaft-housing` and `camshaft-cap-5`. It leaves from: room of the camshafts.
- A slit 1 mm wide at (-0.334, 0.768, 1.363), between `camshaft-housing` and `head-cover`. It leaves from: room of the camshafts.
- A slit 1 mm wide at (-0.327, 0.281, 1.704), in `oil-pan`. It leaves from: room of the camshafts.

4.2 l stand 337 mm above the ground.

**Drawn inside out**, so apps show their far inner side: `oil-dipstick-tube`.

## Brake fluid

0 of 6 steps of its way are open. Its closed rooms hold 1.0 l. No published volume in our documents. Cubes of 1.25 mm, and 10 joints looked at with 0.25 mm.

**Has to be hollow or connected**, in order of use:

1. filler > tank: blocked by `brake-fluid-cap` (6 mm), 1 mm of open air, `brake-fluid-tank` (1 mm), first at (0.384, 0.933, 1.440)
2. tank > first hose: blocked by `brake-fluid-tank` (18 mm), 1 mm of open air, `brake-fluid-hose-1` (58 mm), first at (0.393, 0.843, 1.373)
3. tank > second hose: blocked by `brake-fluid-tank` (34 mm), `brake-fluid-hose-2` (16 mm), 1 mm of open air, first at (0.430, 0.846, 1.363)
4. first hose > booster's cylinder: blocked by `brake-fluid-hose-1` (43 mm), `brake-booster` (70 mm), first at (0.384, 0.816, 1.328)
5. second hose > booster's cylinder: blocked by `brake-fluid-hose-2` (79 mm), `brake-booster` (84 mm), first at (0.407, 0.817, 1.357)
6. booster's cylinder > lines to the wheels: being built now by others

No leaks in the rooms that are closed.

**Drawn inside out**, so apps show their far inner side: `brake-fluid-hose-1`, `brake-fluid-hose-2`.

## Washer fluid

1 of 6 steps of its way are open. Its closed rooms hold 3.9 l. No published volume in our documents. Cubes of 1.5 mm, and 11 joints looked at with 0.3 mm.

**Has to be hollow or connected**, in order of use:

1. filler > filler pipe: blocked by `washer-filler` (5 mm), first at (-0.446, 0.782, 1.886)
2. filler pipe > tank: blocked by `washer-filler` (149 mm), `washer-tank` (2 mm), first at (-0.563, 0.631, 1.925)
3. foot of the tank > front window's pump: blocked by `washer-tank` (17 mm), `washer-pump-front` (33 mm), first at (-0.590, 0.409, 1.895)
4. foot of the tank > rear window's pump: blocked by `washer-tank` (15 mm), `washer-pump-rear` (27 mm), first at (-0.635, 0.397, 1.900)
5. front window's pump > hoses and nozzles: not built yet

**Leaks**, the widest first:

- A hole 9 mm wide at (-0.473, 0.800, 1.868), between `washer-filler` and `washer-cap`, the widest of 2 spots up to 29 mm apart. It leaves from: filler.
- A hole 3.8 mm wide at (-0.461, 0.802, 1.870), in `washer-filler`, the widest of 3 spots up to 6 mm apart. It leaves from: filler.
- A slit 0.6 mm wide at (-0.544, 0.582, 1.957), in `washer-tank`. It leaves from: tank.

Poured in through its filler, 5 ml of its room keep air, since they have no way up to it.

**Drawn inside out**, so apps show their far inner side: `washer-filler`.

## Air, from the inlet to the valves

4 of 19 steps of its way are open. Its closed rooms hold 5.7 l. No published volume in our documents. Cubes of 2.5 mm, and 126 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. inlet pipe > silencer beside the inlet: blocked by `air-inlet` (125 mm), 18 mm of open air, first at (-0.331, 0.796, 1.834)
2. inlet pipe > air box below the filter: blocked by `air-box-case` (5 mm), first at (-0.061, 0.704, 1.817)
3. air box below the filter > air box above the filter: blocked by `air-box-case` (13 mm), first at (0.024, 0.764, 1.794)
4. air box above the filter > outlet with the flow sensor: blocked by `air-box-lid` (5 mm), first at (-0.046, 0.839, 1.779)
5. outlet with the flow sensor > elbow: blocked by `air-box-lid` (58 mm), first at (-0.079, 0.811, 1.754)
6. throttle > arm of the manifold: blocked by `intake-manifold` (35 mm), first at (-0.169, 0.581, 1.782)
7. arm of the manifold > manifold's big room: blocked by `intake-manifold` (83 mm), `throttle-body` (40 mm), 5 mm of open air, first at (-0.131, 0.636, 1.762)
8. manifold's big room > pipe to cylinder 1: blocked by `intake-manifold` (238 mm), first at (-0.249, 0.636, 1.722)
9. pipe to cylinder 1 > intake port 1: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.269, 0.714, 1.677)
10. manifold's big room > pipe to cylinder 2: blocked by `intake-manifold` (150 mm), first at (-0.181, 0.661, 1.722)
11. pipe to cylinder 2 > intake port 2: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.181, 0.714, 1.677)
12. manifold's big room > pipe to cylinder 3: blocked by `intake-manifold` (138 mm), first at (-0.094, 0.666, 1.722)
13. pipe to cylinder 3 > intake port 3: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.094, 0.714, 1.677)
14. manifold's big room > pipe to cylinder 4: blocked by `intake-manifold` (225 mm), first at (-0.019, 0.636, 1.722)
15. pipe to cylinder 4 > intake port 4: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.006, 0.714, 1.677)

**Leaks**, the widest first:

- A hole 17 mm wide at (-0.269, 0.708, 1.604), in `cylinder-head`. It leaves from: intake port 1.
- A hole 17 mm wide at (-0.181, 0.708, 1.604), in `cylinder-head`. It leaves from: intake port 2.
- A hole 17 mm wide at (-0.094, 0.708, 1.604), in `cylinder-head`. It leaves from: intake port 3.
- A hole 17 mm wide at (-0.006, 0.708, 1.604), in `cylinder-head`. It leaves from: intake port 4.
- A hole 2.3 mm wide at (-0.029, 0.687, 1.858), in `air-box-case`. It leaves from: mouth of the inlet.
- A slit 1 mm wide at (-0.116, 0.722, 1.824), between `air-inlet` and `air-box-case`. It leaves from: mouth of the inlet.
- A slit 1 mm wide at (-0.104, 0.729, 1.895), in `air-inlet`. It leaves from: mouth of the inlet.
- A slit 1 mm wide at (-0.157, 0.808, 1.812), between `air-hose-elbow` and `air-silencer-small`. It leaves from: elbow.
- A slit 1 mm wide at (-0.161, 0.656, 1.778), between `air-hose-lower` and `throttle-body`, the widest of 3 spots up to 56 mm apart. It leaves from: elbow.
- A slit 1 mm wide at (-0.142, 0.656, 1.785), in `air-hose-lower`. It leaves from: elbow.

Poured in through its filler, 0.7 l of its room keep air, since they have no way up to it.

**Drawn inside out**, so apps show their far inner side: `air-hose-elbow`, `air-hose-lower`, `crankcase-hose`, `egr-pipe`.

## Cylinders over two turns of the crank

288 poses. Each is closed when both its valves are, opens to the right port when they lift, and never to the crankcase.

- Cylinder 1: intake open at 420 to 590, exhaust at 170 to 320, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 2: intake open at 240 to 410, exhaust at 0 to 140 and 710 to 710, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 3: intake open at 0 to 50 and 600 to 710, exhaust at 350 to 500, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 4: intake open at 60 to 230, exhaust at 530 to 680, closed for 38 of 72 poses, holding 469 to 36 cm³

## Not tested yet

- Exhaust, from the valves to the tailpipe: being built now. Then it gets a system of its own here
- Transaxle fluid (3.4 l), fuel (45 l), and the air conditioning: no system here yet
