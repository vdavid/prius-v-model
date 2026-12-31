# The washers' lines

Hoses, joints, valve, nozzles, rubbers, and clips from the two washer pumps to the windshield and the rear window, and the rain sensor. `blender/make.sh washer-lines`. The tank and its pumps are in [bay-electrics-and-fluids](../bay-electrics-and-fluids/CLAUDE.md).

- **Its frame** is the car's. What's on the hood and tailgate hangs on them (`joins.json`), and a bending hose crosses each hinge.
- **`plan.py` holds the ways**, `routes.json` is what `blender/room.py` finds, and the build smooths it. A neighbor moved? `node blender/room.mjs`, `uv run blender/room.py routes assemblies/washer-lines/plan.py`, then build.
- **What's known**: which piece connects to what, the number of each, and how long Toyota cuts it (catalog 852869F, 852870). **Both front nozzles are measured** in a photo of this car's open hood, whose camera was fitted to the hood's own corners (they miss by 6 px of 4,080): a plate 366 mm from the middle (± 6) on the hood's inner sheet, 35 mm in front of its edge, and a flat head that reaches out below the edge. The hood is a thin hem there, so nothing stands in the jets' way. The same photo shows the hose that enters the hood at its right hinge. That the rear hose runs along the right side follows from the drawing's perspective.
- **What came out by itself**: laid around everything, seven of ten pieces are within 90 mm of their real length, the sill's within 70 of 2,950.
- **What doesn't**: the one up the rear pillar is half a meter too short, so it must make a loop that we don't know.
- **The test runs through all three ways**, from pump to nozzle: nothing shuts them, and nothing is open to a side. `ways.json`, written by the build, is their middle.
- **The site's lab runs them live** (`web/prepare/washers.ts` reads `ways.json` and the .glb). By it, all three jets land on their glass. Of the front ones, all of the driver's lands where a wiper sweeps, and some 70% of the passenger's.
- **Guessed**: how thick the hoses are, the shape of joints and valve, the front jets' aim (`AIM`: lower hits the resting wipers, higher misses the passenger's sweep), where the rear nozzle and the rain sensor sit, and all clips' places.
