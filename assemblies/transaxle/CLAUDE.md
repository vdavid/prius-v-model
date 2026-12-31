# The transaxle

P410 with drive motor 5JM: damper, both motors, the power split, the motor's reduction, counter shaft, final drive with the differential, oil pump, parking arm, and the case. `blender/make.sh transaxle` builds `transaxle.glb` (2.9 MB, 563,000 triangles) from `build.py`.

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`. It hangs on the engine by `blender/engine.py`: the crank's axis, where the block ends. So it moves along when the engine does.
- **`build.py` draws in its own frame**: x up and y to the front from the input shaft, z to the car's left from the engine's face. All shafts run along z, and angles count from up toward the front.
- `layout.json` has the teeth, the shaft distances, and where the differential lies seen from the side.

## What turns

Turn any shaft, and `blender/couplings.mjs` turns the rest: `node blender/couplings.mjs --rpm '{ "differential-turn": 420, "crankshaft-turn": 0 }'` is 50 km/h with the engine off.

- **On the engine's side of the power split**: `input-damper`, `power-split-carrier` with its four planets, `oil-pump-shaft`.
- **On the generator's**: `power-split-sun`, with the rotor below it.
- **On the wheels'**: `ring-gear`, one piece with both ring gears and the counter drive gear, then `counter-gear`, `differential`, and the two `side-gear-`s, which the drive shafts and wheels follow. `motor-sun`, with the drive motor's rotor below it, turns 2.636 times the ring gear, backward.
- `reduction-carrier` stands still. Its planets turn in place.

## The teeth

`blender/gears.py` draws true involutes. A module isn't published, so each pair takes a standard one along the tooth, and the helix that makes it fill the shaft distance:

- Counter gears 54 and 55 at 165 mm: 2.75 mm, 24.7 degrees. Final gears 22 and 80 at 136 mm: 2.5 mm, 20.4 degrees.
- Power split 30, 23, 78 with the planets 32 mm from the middle: 1.125 mm, 18.3 degrees. 30 + 2 × 23 isn't 78, so sun and ring have shifted profiles, as they must have in the real one.
- Reduction 22, 18, 58 at 35 mm: 1.625 mm, 21.8 degrees.

**What that proves, and what not.** Along whole teeth, no pair cuts into another by 0.05 mm, planets fit in evenly (108 / 4 and 80 / 5 are whole), and the ring gears come out at 92.4 and 101.5 mm where Toyota's section shows 92 and 102. So teeth, distances, and section fit together. But with a free helix, many modules would fill 165 and 136 mm: it doesn't make the distances more exact than ± 3, and it doesn't prove 22 and 80.

## How sure it is

- **Published**: teeth of both planetary gears and the counter gears, both motors' sizes, magnets, slots, and the length of the case.
- **Read off the section in Toyota's paper, ± 2 mm**: every place along the shafts, gear widths, bearings, wall positions, damper.
- **First to third shaft: 198 mm, 23 degrees below**, by two ways that don't know of each other: 197 ± 3 by eight photos (`photos.mjs`), and 200 by the catalog's drawing 390218H, once its scale comes from the 13 holes of the plate that somebody bolted onto that face (they fit within 3 mm). **In the car, the far photo from below (101 in `frame/below.mjs`) agrees**: it has the right inner joint at z 1,398 and the shaft at 1,388, and we have 1,387; the oil pan's front and rear at 1,709 and 1,519, and we have 1,723 and 1,519. The near photo (24) says 1,362 for the joint, but it has the pan 37 to 69 mm too far to the front as well, so in the middle its camera isn't to be trusted along the car. Both overlaps of the left drive shaft are gone with 198.
- **The case's outlines are measured** (`BELL`, `SEAM`, `COVER_RIM` in `build.py`): the bell and the cover in it off photo c-1, ± 4, the 16 bolts of the seam off that drawing, and 8 of them off the photo too, which agree within 8. **Along the shafts, walls and steps follow Toyota's section**: 4 to 6 mm thick, all around the gears.
- **The rear cover isn't round** (`LOBE`, `REAR_BOLTS`, `REAR_RIBS`): off photo c-3 through a camera fitted to 14 points, 2 px off, ± 4. It reaches 185 mm to the rear, over the room where the drive motor's cable is screwed on. The bracket on its middle, for the left mount, isn't drawn.
- **The generator's room is closed by a cover of its own** (`transaxle-generator-cover`), with 13 bolts inside the bell. It holds the input shaft's seal and the first bearing.
- **Checks that nobody tuned**: 3.4 liters, Toyota's fill, stand as high as the filler plug (343 mm above the ground). The hybrid's coolant loop holds 2.7 liters, as published.
- **Guessed inside**: the window that the counter gear throws oil through into the tank, the hole that drains the drive motor's room, the bosses of strainer and pawl, and the sump's outline toward the front.
- **Inferred**: 22 and 80 teeth of the final drive, from Toyota's 3.703.
- **Guessed**: teeth of the differential (14 and 10), of the parking gear (18), and lobes of the oil pump, the parking arm's place, five of the rear cover's twelve bolts, all ribs, and all windings, which only look like wire.
- **`photos.mjs` places what's on the outside**: 119 points in eight photos of used ones, 2.8 px off on average, with the scale from a plate that somebody bolted onto that face (`maguire-gen3`). It gives the parking motor, both front covers with their pipes and bolts, the front mount's holes, and the drive motor's cable, ± 4 to 10. `node blender/photos.mjs transaxle --draw` lays the case over all eight.
- **The coolant's rooms**: three covers and the four pipes on them. The drawings 390218H, 390521A, and 84B989D say which pipe takes which hose, and that the drain plug is in the lower cover. The front ones are by `photos.mjs`. NHTSA's photo from below gives the lower cover and its plug, ± 20, and a loose one on a table their height: nothing reaches below the seam's flange, ± 10. `layout.json` has the pipes, for `assemblies/cooling` too.
- **The front mount's three lugs** are off the same photos, and `assemblies/engine-mounts` bolts its bracket there.
- **The drawing 390218H has two more bolts of the seam from the other side**, above it at the tank. They aren't drawn: our tank is there.
- **`transaxle_small.py` has the small parts**: the parking lock's linkage, strainer, magnet, shims, rings, plugs, and the bolts to the engine.
- **The parking lock works like this**: `parking-lock-lever-turn` from 0 to -22 pushes `parking-rod` 9 mm toward the car's right, its cone gets under `parking-pawl`, and the arm's tooth drops between two teeth of the gear. The motor's place is measured, so the lever turns in front of the drive motor's wall and the rod runs along it. How that room looks is a guess. **The arm always drops in**: a real one waits on its spring when a tooth is in the way, so an app should only play it with `ring-gear-turn` at a multiple of 20.
- **The drive motor's cable comes in at the rear**, half as high as the generator's, which comes in on top (`motorCable` in `layout.json`). The shoe itself belongs to the cable, in `assemblies/inverter`.
- **Left out**: resolvers and their wires, and splines for the drive shafts.

## Tests

`transaxle.test.mjs` holds the drawn ring gears to Toyota's section, the differential's place to a photo of an opened case, the drawn teeth to the list's ratios, and those to known states: engine off at 50 km/h, 1,500 rpm standing still, and the motor just below its limit at the car's top speed. `make.sh transaxle --cycles 0.05` turns each pair through a whole tooth (one minute).
- **The coolant's rooms** (`WATER`, `BULGE`): as deep as the walls around the stators let them, and the front covers bulge by 10 mm. Plausible, not known. Behind the motor's cover there's little room in the casting, so most of the water is in the cover.
