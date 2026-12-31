# The washers' lines

Hoses, joints, valve, nozzles, rubbers, and clips from the two washer pumps to the windshield and the rear window, and the rain sensor. `blender/make.sh washer-lines`. The tank and its pumps are in [bay-electrics-and-fluids](../bay-electrics-and-fluids/CLAUDE.md).

- **Its frame** is the car's. What's on the hood and tailgate hangs on them (`joins.json`), and a bending hose crosses each hinge.
- **`plan.py` holds the ways**, `routes.json` is what `blender/room.py` finds, and the build smooths it. A neighbor moved? `node blender/room.mjs`, `uv run blender/room.py routes assemblies/washer-lines/plan.py`, then build.
- **What's known**: which piece connects to what, the number of each, and how long Toyota cuts it (catalog 852869F, 852870). A photo of this car shows both front nozzles below the hood's rear edge, and the hose that enters the hood at its right hinge. That the rear hose runs along the right side follows from the drawing's perspective.
- **What came out by itself**: laid around everything, seven of ten pieces are within 90 mm of their real length, the sill's within 70 of 2,950.
- **What doesn't**: the one up the rear pillar is half a meter too short, so it must make a loop that we don't know.
- **The test runs through all three ways**, from pump to nozzle: nothing shuts them, and nothing is open to a side. `ways.json`, written by the build, is their middle.
- **The site's lab runs them live** (`web/prepare/washers.ts` reads `ways.json` and the .glb). By it, the rear jet lands on the glass, and the hood's rear edge stands in the way of both front ones: docs/gaps.md.
- **Guessed**: how thick the hoses are, the shape of joints, valve, and nozzles, where the rear nozzle and the rain sensor sit, and all clips' places.
