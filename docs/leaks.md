# Does it hold water?

Made by `node blender/leaks.mjs`, never by hand. It fills each system with small cubes of fluid and sees where they get. Places are in the car's meters. What it can't see: [modeling.md](modeling.md), "Does it hold water?".

## Engine coolant

18 of 22 steps of its way are open. Its closed rooms hold 6.2 l. Published: 6.9 l (Toyota's European manual, with the exhaust heat recovery system, which this car has. It includes the heater). Cubes of 2.5 mm, and 80 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. pump chamber > water around the cylinders: blocked by `timing-cover` (23 mm), 10 mm of open air, `cylinder-block` (185 mm), first at (-0.249, 0.469, 1.703)
2. water around the cylinders > water room of the head: blocked by `head-gasket` (3 mm), `cylinder-head` (43 mm), first at (-0.224, 0.644, 1.545)
3. water room of the head > hose at the head: blocked by `cylinder-head` (95 mm), `head-gasket` (15 mm), `cylinder-block` (30 mm), first at (0.058, 0.669, 1.558)
4. hose to the exhaust gas cooler > exhaust gas cooler: blocked by `egr-cooler` (98 mm), first at (0.128, 0.734, 1.400)

**Leaks**, the widest first:

- A hole 6 mm wide at (-0.316, 0.577, 1.528), in `cylinder-block`, the widest of 21 spots up to 86 mm apart. It leaves from: water around the cylinders.
- A slit 6 mm wide at (-0.317, 0.638, 1.536), between `head-gasket` and `cylinder-block` and `cylinder-head`. It leaves from: water around the cylinders.
- A slit 1.3 mm wide at (0.101, 0.678, 1.499), between `egr-cooler` and `coolant-hose-egr`. It leaves from: filler.
- A slit 1 mm wide at (-0.045, 0.648, 1.570), between `cylinder-block` and `head-gasket`. It leaves from: water around the cylinders.

Its tubes: 37 narrow ways, looked at with cubes of 0.4 mm. Open and tight, all of them.

Poured in through its filler, 1.0 l of its room keep air, since they have no way up to it.

## Hybrid coolant

17 of 17 steps of its way are open. Its closed rooms hold 2.9 l. Published: 2.7 l (Toyota's American manual). Cubes of 2.5 mm, and 40 joints looked at with 0.5 mm.

No leaks in the rooms that are closed.

Its tubes: 11 narrow ways, looked at with cubes of 0.4 mm. Open and tight, all of them.

Poured in through its filler, 0.3 l of its room keep air, since they have no way up to it.

## Engine oil

4 of 13 steps of its way are open. Its closed rooms hold 25.7 l. Published: 4.2 l (Toyota's American manual, with the filter. It fills only a part of the room: the rest is air). Cubes of 2.5 mm, and 40 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. filler > room of the camshafts: both in the open, or blocked by a thin wall
2. oil pan > strainer's pipe: blocked by `oil-pump` (10 mm), first at (-0.259, 0.294, 1.605)
3. strainer's pipe > oil pump: blocked by `oil-pump` (23 mm), first at (-0.329, 0.357, 1.637)
4. oil pump > way up to the filter: blocked by `oil-pump` (13 mm), `timing-cover` (40 mm), 3 mm of open air, first at (-0.324, 0.357, 1.637)
5. way up to the filter > filter: blocked by 3 mm of open air, `oil-filter-bracket` (48 mm), `oil-filter-gasket` (3 mm), `oil-filter` (83 mm), first at (-0.354, 0.322, 1.472)
6. filter > main oil way in the block: blocked by `oil-filter` (53 mm), `crankcase-lower` (33 mm), `cylinder-block` (10 mm), first at (-0.269, 0.272, 1.470)
7. main oil way in the block > first main bearing: blocked by `cylinder-block` (15 mm), `main-bearing-1` (10 mm), first at (-0.137, 0.457, 1.485)
8. main oil way in the block > oil way in the head: blocked by `cylinder-block` (10 mm), first at (-0.137, 0.457, 1.482)
9. dipstick > oil pan: blocked by `oil-dipstick-tube` (8 mm), 28 mm of open air, `cylinder-block` (63 mm), first at (-0.297, 0.564, 1.660)

**Leaks**, the widest first:

- A slit 4 mm wide at (-0.109, 0.729, 1.400), in `camshaft-housing`. It leaves from: room of the camshafts.
- A slit 3.7 mm wide at (-0.335, 0.584, 1.609), between `timing-cover` and `cylinder-block`, the widest of 2 spots up to 13 mm apart. It leaves from: room of the camshafts.
- A slit 3 mm wide at (-0.392, 0.804, 1.550), in `timing-cover`, the widest of 2 spots up to 476 mm apart. It leaves from: room of the camshafts.
- A slit 2.7 mm wide at (-0.359, 0.767, 1.367), between `timing-cover` and `head-cover`, the widest of 2 spots up to 247 mm apart. It leaves from: room of the camshafts.
- A slit 2.7 mm wide at (-0.365, 0.245, 1.550), between `oil-pan` and `crankcase-lower`, the widest of 2 spots up to 301 mm apart. It leaves from: room of the camshafts.
- A slit 1.7 mm wide at (-0.226, 0.846, 1.533), between `head-cover` and `oil-filler-cap`, the widest of 3 spots up to 55 mm apart. It leaves from: room of the camshafts.
- A slit 1.3 mm wide at (-0.335, 0.732, 1.389), between `camshaft-housing` and `timing-cover`. It leaves from: room of the camshafts.
- A slit 1 mm wide at (-0.198, 0.704, 1.412), in `cylinder-head`. It leaves from: room of the camshafts.

Not closed at all, so not measured: filler.

4.2 l stand 339 mm above the ground.

## Brake fluid

0 of 6 steps of its way are open. Its closed rooms hold 1.0 l. No published volume in our documents. Cubes of 1.25 mm, and 10 joints looked at with 0.25 mm.

**Has to be hollow or connected**, in order of use:

1. filler > tank: blocked by `brake-fluid-cap` (6 mm), 1 mm of open air, `brake-fluid-tank` (1 mm), first at (0.384, 0.933, 1.440)
2. tank > first hose: blocked by `brake-fluid-tank` (38 mm), 3 mm of open air, `brake-fluid-hose-1` (39 mm), `brake-booster` (3 mm), first at (0.393, 0.841, 1.364)
3. tank > second hose: blocked by `brake-fluid-tank` (26 mm), 3 mm of open air, `brake-fluid-hose-2` (14 mm), first at (0.428, 0.846, 1.365)
4. first hose > booster's cylinder: blocked by 1 mm of open air, `brake-booster` (68 mm), `brake-fluid-hose-1` (26 mm), first at (0.390, 0.817, 1.332)
5. second hose > booster's cylinder: blocked by 1 mm of open air, `brake-fluid-hose-2` (74 mm), `brake-booster` (84 mm), first at (0.429, 0.829, 1.357)
6. booster's cylinder > lines to the wheels: being built now by others

No leaks in the rooms that are closed.

## Washer fluid

2 of 6 steps of its way are open. Its closed rooms hold 4.1 l. No published volume in our documents. Cubes of 1.5 mm, and 18 joints looked at with 0.3 mm.

**Has to be hollow or connected**, in order of use:

1. filler pipe > tank: blocked by `washer-tank` (2 mm), first at (-0.587, 0.581, 1.945)
2. foot of the tank > front window's pump: blocked by `washer-tank` (17 mm), `washer-pump-front` (33 mm), first at (-0.590, 0.409, 1.895)
3. foot of the tank > rear window's pump: blocked by `washer-tank` (15 mm), `washer-pump-rear` (27 mm), first at (-0.635, 0.397, 1.900)
4. front window's pump > hoses and nozzles: not built yet

**Leaks**, the widest first:

- A hole 9 mm wide at (-0.473, 0.800, 1.868), between `washer-filler` and `washer-cap`, the widest of 2 spots up to 29 mm apart. It leaves from: filler.
- A hole 3.8 mm wide at (-0.461, 0.802, 1.870), in `washer-filler`, the widest of 3 spots up to 6 mm apart. It leaves from: filler.
- A slit 0.6 mm wide at (-0.544, 0.582, 1.957), in `washer-tank`. It leaves from: tank.

Poured in through its filler, 5 ml of its room keep air, since they have no way up to it.

## Air, from the inlet to the valves

3 of 19 steps of its way are open. Its closed rooms hold 5.7 l. No published volume in our documents. Cubes of 2.5 mm, and 126 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. inlet pipe > silencer beside the inlet: blocked by `air-inlet` (123 mm), 18 mm of open air, first at (-0.331, 0.796, 1.834)
2. inlet pipe > air box below the filter: blocked by `air-box-case` (5 mm), first at (-0.061, 0.704, 1.817)
3. air box below the filter > air box above the filter: blocked by `air-box-case` (13 mm), first at (0.024, 0.764, 1.794)
4. air box above the filter > outlet with the flow sensor: blocked by `air-box-lid` (5 mm), first at (-0.046, 0.839, 1.779)
5. outlet with the flow sensor > elbow: blocked by `air-box-lid` (20 mm), `air-box-case` (15 mm), `air-hose-elbow` (28 mm), 3 mm of open air, first at (-0.081, 0.809, 1.739)
6. elbow > small silencer: blocked by 3 mm of open air, `air-hose-elbow` (8 mm), first at (-0.179, 0.854, 1.714)
7. throttle > arm of the manifold: blocked by `intake-manifold` (35 mm), first at (-0.169, 0.581, 1.782)
8. arm of the manifold > manifold's big room: blocked by `intake-manifold` (83 mm), `throttle-body` (40 mm), 5 mm of open air, first at (-0.131, 0.636, 1.762)
9. manifold's big room > pipe to cylinder 1: blocked by `intake-manifold` (238 mm), first at (-0.249, 0.636, 1.722)
10. pipe to cylinder 1 > intake port 1: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.269, 0.714, 1.677)
11. manifold's big room > pipe to cylinder 2: blocked by `intake-manifold` (150 mm), first at (-0.181, 0.661, 1.722)
12. pipe to cylinder 2 > intake port 2: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.181, 0.714, 1.677)
13. manifold's big room > pipe to cylinder 3: blocked by `intake-manifold` (138 mm), first at (-0.094, 0.666, 1.722)
14. pipe to cylinder 3 > intake port 3: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.094, 0.714, 1.677)
15. manifold's big room > pipe to cylinder 4: blocked by `intake-manifold` (225 mm), first at (-0.019, 0.636, 1.722)
16. pipe to cylinder 4 > intake port 4: blocked by `intake-manifold` (93 mm), 33 mm of open air, first at (-0.006, 0.714, 1.677)

**Leaks**, the widest first:

- A hole 2.3 mm wide at (-0.029, 0.687, 1.858), in `air-box-case`. It leaves from: mouth of the inlet.
- A slit 1 mm wide at (-0.116, 0.722, 1.824), between `air-inlet` and `air-box-case`. It leaves from: mouth of the inlet.
- A slit 1 mm wide at (-0.104, 0.729, 1.895), in `air-inlet`. It leaves from: mouth of the inlet.
- A slit 1 mm wide at (-0.157, 0.808, 1.812), between `air-silencer-small` and `air-hose-elbow`, the widest of 2 spots up to 0 mm apart. It leaves from: small silencer.
- A slit 1 mm wide at (-0.153, 0.734, 1.840), between `air-silencer-small` and `air-hose-lower`. It leaves from: small silencer.
- A slit 1 mm wide at (-0.175, 0.656, 1.775), in `air-hose-lower`, the widest of 3 spots up to 51 mm apart. It leaves from: small silencer.
- A slit 1 mm wide at (-0.197, 0.656, 1.825), between `throttle-body` and `air-hose-lower`. It leaves from: small silencer.

Poured in through its filler, 0.7 l of its room keep air, since they have no way up to it.

**Drawn inside out**, so apps show their far inner side: `air-hose-elbow`, `air-hose-lower`.

## Cylinders over two turns of the crank

288 poses. Each is closed when both its valves are, opens to the right port when they lift, and never to the crankcase.

- Cylinder 1: intake open at 420 to 590, exhaust at 170 to 320, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 2: intake open at 240 to 410, exhaust at 0 to 140 and 710 to 710, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 3: intake open at 0 to 50 and 600 to 710, exhaust at 350 to 500, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 4: intake open at 60 to 230, exhaust at 530 to 680, closed for 38 of 72 poses, holding 469 to 36 cm³

## Not tested yet

- Exhaust, from the valves to the tailpipe: being built now. Then it gets a system of its own here
- Transaxle fluid (3.4 l), fuel (45 l), and the air conditioning: no system here yet
