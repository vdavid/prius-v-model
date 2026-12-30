# Does it hold water?

Made by `node blender/leaks.mjs`, never by hand. It fills each system with small cubes of fluid and sees where they get. Places are in the car's meters. What it can't see: [modeling.md](modeling.md), "Does it hold water?".

## Engine coolant

22 of 22 steps of its way are open. Its closed rooms hold 6.9 l. Published: 6.9 l (Toyota's European manual, with the exhaust heat recovery system, which this car has. It includes the heater). Cubes of 2.5 mm, and 40 joints looked at with 0.5 mm.

**Leaks**, the widest first:

- A hole 5.3 mm wide at (0.049, 0.674, 1.439), in `cylinder-head`. It leaves from: filler.

**Its tubes**: 37 narrow ways, looked at with cubes of 0.4 mm. Open and tight, all of them.

Poured in through its filler, 2.1 l of its room keep air, since they have no way up to it.

## Hybrid coolant

17 of 17 steps of its way are open. Its closed rooms hold 2.9 l. Published: 2.7 l (Toyota's American manual). Cubes of 2.5 mm, and 40 joints looked at with 0.5 mm.

No leaks in the rooms that are closed.

**Its tubes**: 11 narrow ways, looked at with cubes of 0.4 mm. Open and tight, all of them.

Poured in through its filler, 0.3 l of its room keep air, since they have no way up to it.

## Engine oil

13 of 13 steps of its way are open. Its closed rooms hold 25.0 l. Published: 4.2 l (Toyota's American manual, with the filter. It fills only a part of the room: the rest is air). Cubes of 2.5 mm, and 40 joints looked at with 0.5 mm.

No leaks in the rooms that are closed.

**The dipstick's tube, without the stick**: looked at with cubes of 0.5 mm. Open and tight.

Poured in through its filler, 2.0 l of its room keep air, since they have no way up to it.

4.2 l stand 337 mm above the ground.

## Brake fluid

7 of 7 steps of its way are open. Its closed rooms hold 1.0 l. No published volume in our documents. Cubes of 1.25 mm, and 40 joints looked at with 0.25 mm.

No leaks in the rooms that are closed.

Poured in through its filler, 14 ml of its room keep air, since they have no way up to it.

## Brake fluid, from the booster to the wheels

7 of 7 steps of its way are open. Its closed rooms hold 0.2 l. No published volume in our documents. Cubes of 4 mm, and 4 joints looked at with 0.5 mm.

No leaks in the rooms that are closed.

**Way to the front-left wheel**: looked at with cubes of 0.4 mm. Open and tight.

**Way to the front-right wheel**: looked at with cubes of 0.4 mm. Open and tight.

**Way to the rear-left wheel**: looked at with cubes of 0.4 mm. Open and tight.

**Way to the rear-right wheel**: looked at with cubes of 0.4 mm. Open and tight.

**Way to the pump**: looked at with cubes of 0.4 mm. Open and tight.

Poured in through its filler, 0.1 l of its room keep air, since they have no way up to it.

## Washer fluid

5 of 6 steps of its way are open. Its closed rooms hold 3.9 l. No published volume in our documents. Cubes of 1.25 mm, and 40 joints looked at with 0.25 mm.

**Has to be hollow or connected**, in order of use:

1. front window's pump > hoses and nozzles: not built yet

No leaks in the rooms that are closed.

Poured in through its filler, 0.3 l of its room keep air, since they have no way up to it.

## Air, from the inlet to the valves

3 of 19 steps of its way are open. Its closed rooms hold 5.6 l. No published volume in our documents. Cubes of 2.5 mm, and 131 joints looked at with 0.5 mm.

**Has to be hollow or connected**, in order of use:

1. inlet pipe > silencer beside the inlet: blocked by `air-inlet` (113 mm), 23 mm of open air, first at (-0.331, 0.801, 1.835)
2. inlet pipe > air box below the filter: blocked by `air-box-case` (5 mm), first at (-0.061, 0.704, 1.815)
3. air box below the filter > air box above the filter: blocked by `air-box-case` (13 mm), first at (0.024, 0.764, 1.793)
4. air box above the filter > outlet with the flow sensor: blocked by `air-box-lid` (5 mm), first at (-0.046, 0.811, 1.758)
5. outlet with the flow sensor > elbow: blocked by `air-box-lid` (40 mm), `air-box-case` (15 mm), `air-hose-elbow` (8 mm), 3 mm of open air, first at (-0.091, 0.809, 1.740)
6. elbow > small silencer: blocked by 3 mm of open air, `air-hose-elbow` (8 mm), first at (-0.179, 0.854, 1.715)
7. throttle > arm of the manifold: blocked by `intake-manifold` (33 mm), first at (-0.169, 0.581, 1.780)
8. arm of the manifold > manifold's big room: blocked by `intake-manifold` (80 mm), `throttle-body` (30 mm), first at (-0.131, 0.636, 1.760)
9. manifold's big room > pipe to cylinder 1: blocked by `intake-manifold` (238 mm), first at (-0.249, 0.636, 1.723)
10. pipe to cylinder 1 > intake port 1: blocked by `intake-manifold` (95 mm), 30 mm of open air, first at (-0.269, 0.714, 1.675)
11. manifold's big room > pipe to cylinder 2: blocked by `intake-manifold` (150 mm), first at (-0.181, 0.661, 1.723)
12. pipe to cylinder 2 > intake port 2: blocked by `intake-manifold` (95 mm), 30 mm of open air, first at (-0.181, 0.714, 1.675)
13. manifold's big room > pipe to cylinder 3: blocked by `intake-manifold` (138 mm), first at (-0.094, 0.666, 1.723)
14. pipe to cylinder 3 > intake port 3: blocked by `intake-manifold` (95 mm), 30 mm of open air, first at (-0.094, 0.714, 1.675)
15. manifold's big room > pipe to cylinder 4: blocked by `intake-manifold` (225 mm), first at (-0.019, 0.636, 1.723)
16. pipe to cylinder 4 > intake port 4: blocked by `intake-manifold` (95 mm), 30 mm of open air, first at (-0.006, 0.714, 1.675)

**Leaks**, the widest first:

- A hole 3 mm wide at (-0.156, 0.806, 1.815), between `air-silencer-small` and `air-hose-elbow`, the widest of 3 spots up to 3 mm apart. It leaves from: small silencer.
- A slit 1 mm wide at (-0.194, 0.650, 1.813), between `throttle-body` and `air-hose-lower`, the widest of 4 spots up to 62 mm apart. It leaves from: small silencer.

Poured in through its filler, 0.7 l of its room keep air, since they have no way up to it.

**Drawn inside out**, so apps show their far inner side: `air-hose-elbow`, `air-hose-lower`.

## Coolant in the heater

11 of 11 steps of its way are open. Its closed rooms hold 0.8 l. No published volume in our documents. Cubes of 1.25 mm, and 68 joints looked at with 0.25 mm.

**Leaks**, the widest first:

- A hole 2.5 mm wide at (0.093, 0.600, 0.919), in `heater-core`, the widest of 16 spots up to 189 mm apart. It leaves from: hose from the engine.
- A slit 0.5 mm wide at (0.122, 0.754, 1.201), in `heater-hose-egr-rear`. It leaves from: hose from the engine.

**The core's tubes**: 24 narrow ways, looked at with cubes of 0.4 mm. Open and tight, all of them.

Poured in through its filler, 0.3 l of its room keep air, since they have no way up to it.

## Refrigerant

15 of 15 steps of its way are open. Its closed rooms hold 2.0 l. No published volume in our documents. Cubes of 1.6 mm, and 40 joints looked at with 0.32 mm.

**Leaks**, the widest first:

- A slit 2.3 mm wide at (-0.508, 0.810, 1.441), in `liquid-pipe`. It leaves from: compressor.
- A hole 1.9 mm wide at (0.086, 0.732, 1.052), in `evaporator`, the widest of 24 spots up to 210 mm apart. It leaves from: compressor.
- A slit 0.6 mm wide at (-0.513, 0.798, 1.572), in `suction-hose`. It leaves from: compressor.
- A slit 0.6 mm wide at (-0.497, 0.812, 1.552), between `suction-pipe` and `suction-hose`, the widest of 2 spots up to 27 mm apart. It leaves from: compressor.

**The evaporator's tubes**: 30 narrow ways, looked at with cubes of 0.4 mm. Open and tight, all of them.

**The condenser's tubes**: 36 narrow ways, looked at with cubes of 0.4 mm. Open and tight, all of them.

Poured in through its filler, 1.2 l of its room keep air, since they have no way up to it.

## Air for the cabin, half warm, to the feet

13 of 13 steps of its way are open. Its closed rooms hold 47.2 l. No published volume in our documents. Cubes of 2.5 mm, and 40 joints looked at with 0.5 mm.

No leaks in the rooms that are closed.

Poured in through its filler, 18.5 l of its room keep air, since they have no way up to it.

## Cylinders over two turns of the crank

288 poses. Each is closed when both its valves are, opens to the right port when they lift, and never to the crankcase.

- Cylinder 1: intake open at 420 to 590, exhaust at 170 to 320, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 2: intake open at 240 to 410, exhaust at 0 to 140 and 710 to 710, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 3: intake open at 0 to 50 and 600 to 710, exhaust at 350 to 500, closed for 38 of 72 poses, holding 469 to 36 cm³
- Cylinder 4: intake open at 60 to 230, exhaust at 530 to 680, closed for 38 of 72 poses, holding 469 to 36 cm³

## Not tested yet

- Exhaust, from the valves to the tailpipe: being built now. Then it gets a system of its own here
- Transaxle fluid (3.4 l) and fuel (45 l): no system here yet
