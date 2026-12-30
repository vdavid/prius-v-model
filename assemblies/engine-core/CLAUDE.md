# The engine from the inside

2ZR-FXE: block, crankshaft, rods, pistons, head, camshafts, 16 valves with springs, rockers, and lash adjusters, both chains with their guides, timing cover, lower crankcase, oil pan, oil pump with its relief valve, pulley, and flywheel. `blender/make.sh engine-core` builds `engine-core.glb` (2.6 MB, 713,000 triangles) from `build.py`. Head cover, coils, and plugs are in [spark-plug-area](../spark-plug-area/CLAUDE.md), and `with: ['spark-plug-area']` or `['transaxle']` in a shot adds them.

- **Its frame** is the car's. Everything hangs on `mount-engine`, which leans with the engine: there, x runs along the cylinders from number 1, y up along them from the head cover's rim, and z to the front. The place comes from `blender/engine.py`.
- **`layout.json` has the numbers that move**, and **`train.py` works out what follows**: where pistons, rockers, and camshafts are, the cams' shape, and both chains' lines. `python3 assemblies/engine-core/train.py` prints lift, compression, and the room between valves and pistons.
- **Changed `layout.json`?** Run `train.py --write`, then `go run ./cmd/parts fmt` on `parts/engine.json` and `parts/couplings.json`. That puts curves and lines into the parts list. The test holds them together.

## What moves

Turn `crankshaft-turn`, and `blender/couplings.mjs` moves the rest. 0 is cylinder 1 at the top of its working stroke. Two turns are one cycle, and it fires 1, 3, 4, 2.

- **Pistons** slide, and each **rod** hangs on its piston's pin. A rod's node never turns at rest, so its look leans instead.
- **Chains**: a node per link, moved along a line by the joint `path`. One tooth of a sprocket takes one link.
- **`camshaft-timing-gear`** turns with the chain. **`camshaft-intake-shift`** turns the intake camshaft ahead of it, by up to 20.5 degrees: 0 is as late as it gets, as for the start.
- **Valves**: a table per side, shared by the four cylinders with a phase each. Below each valve hang two more couplings: its rocker, and its spring, which gets shorter (`shrink`). Both valves of a cylinder are one joint.
- **`mount-valves-intake`** and **`-exhaust`** lean by 14 degrees each, so that valves and springs move along their own y.
- **At rest some valves should be open**, but the file has all of them closed, since 0 is "closed" for their joints. Pose it with `follow({ 'crankshaft-turn': 0 })`. Until then four rockers cut 1 mm into their cams.

## The cams are made, not drawn

`train.py` takes the rocker's three points, says how far it turns at each angle, and draws what the roller leaves on its way around the camshaft. So cam and roller touch at every angle, and valve lift is a result: 8.4 mm in, 8.2 out, from the cam heights that an owner measured.

## Tested

- `make.sh engine-core --cycles 0.2` (two minutes): two whole turns in steps of 10 degrees, with the intake late and early. **No valve meets a piston, no crank web, rod, or cap meets the block, a piston, or the other cam's parts, and the chains run through guides, cover, and sprockets, all within 0.2 mm.** Four rockers of cylinders 2 and 3 are only sure within 1.3 mm, since they already cut in at rest.
- **Least room between a valve and the flat crown**: 3.2 mm with a late intake, 1.7 with an early one, 3.7 for the exhaust. That rests on guessed timing.
- **Compression 12.97**, from the drawn roof and a flat piston. Toyota says 13.0.
- The rest is in `engine-core.test.mjs`: rods keep their length, a full stroke is 88.3 mm, valves are shut when a cylinder fires, links stay on their line.

## How sure it is

- **Published**: bore, stroke, rod, bearings, valves, both chains' lengths and the main one's pitch, front seal.
- **Read off Toyota's section of the head, ± 1.5 mm**: everything in the valve train.
- **Outside of block, crankcase, cover, and pan**: numbers from the sibling's CAD, ± 5 mm where it matters. Ribs, bosses, and brackets are by eye.
- **By eye, from photos of open engines**: crank webs, guides, sprocket wheels, caps, pulley, flywheel, cooling water's moat, wells, and ports.
- **The block is about 9 kg too heavy, and why**: the webs that carry the crank are 21 mm thick from the bearing up to the coolant's moat, all across the block, and between the moat's bottom and the crank's room lies a band of metal 40 mm high. Real webs are thinner above the bearing (17 mm wide there), with windows, and the barrels stand free. No source of ours says how thin, so it isn't changed: Toyota's section (`club-mech02.png`) looks along the crank. A photo into an empty 2ZR block from below would settle it.
- **Guessed, ± 25**: the water pump's housing on the timing cover (drawing 165705C has it in front of the block), and the pad for the oil filter's bracket.
- **Guessed**: when the valves open and close, spring wire, ring thickness, teeth of the oil pump's sprockets, and where the cover's bolts are.
- **Left out**: the pump's rotors, the tensioner's housing, and holes for the pan's bolts.
- **`engine_small.py` has the small parts**: seats, guides, dowels, shells, oil jets, both position sensors, plugs, and covers at the flange. Dowels have their sizes from the catalog's notes. Their places come from the drawings 119257D, 119267D, and 119268, by the block's own size (1.8 mm per pixel), ± 6.
- **What repeats per valve shares one mesh, which is drawn around 0**: `moves(…, key)` places it. Drawn at its place, it lands twice as far out.
- **The crank's sensor is a compromise**: the drawing has it lower, where our oil way and filter bracket are.
- Our model beside photos of open engines: `private/compare/engine-core/compare.mjs`.
- **Water and oil run through it** (`--leaks`). Known: cylinders, chambers, ports, and valves. **Plausible only, since nobody shows them for this engine**: the head's water room (`head_water`: all that's left between chambers, ports, guides, plugs, and bolts), the ten holes from the moat up into it, the pump's way into the block (`INLET_AT`), and all oil ways (`GALLERY`, `RISE`, `RING_LOW`, `RING_HIGH`): pump > timing cover > filter bracket > timing cover > rear side of the block > five bearings, and up to the camshafts.
- **Castings are joined by beads of liquid gasket**, drawn with one of the two. They go some mm into both, and `blender/overlaps.json` says so.
- **A wall under 5 mm gets lost in `cast`** at these voxels. Every hole in the first leak test was one: look there first when you move a cut.
- **After a rebuild, run `leaks.mjs engine-oil`**: a build of the same `build.py` once left a slit of 1 mm between head and block at (-0.327, 0.616, 1.430), with Blender's warning that the head's mesh isn't valid. The file in git is tight.
