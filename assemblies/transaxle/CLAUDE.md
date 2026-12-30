# The transaxle

P410 with drive motor 5JM: damper, both motors, the power split, the motor's reduction, counter shaft, final drive with the differential, oil pump, parking arm, and the case. `blender/make.sh transaxle` builds `transaxle.glb` (2.4 MB, 477,000 triangles) from `build.py`.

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
- **From the catalog's drawing of the case, seen from the engine**: the differential lies 23 degrees below the horizontal behind the input shaft, and the counter shaft above both. The 205 mm between first and third shaft were ± 10 there. **It's drawn with 216**: NHTSA's photo from below has the drive shaft that much farther behind the oil pan.
- **Inferred**: 22 and 80 teeth of the final drive, from Toyota's 3.703.
- **Guessed**: teeth of the differential (14 and 10), of the parking gear (18), and lobes of the oil pump, the parking arm's place, the case's outline from the side with its ribs and bolts, and all windings, which only look like wire.
- **The coolant's rooms**: three covers and the four pipes on them. The drawings 390218H, 390521A, and 84B989D say which pipe takes which hose, how the pipes sit to each other, and that the drain plug is in the lower cover. NHTSA's photo from below gives the place of the lower cover, its plug, and the pipes across and along, ± 20. Their heights are ± 40. `layout.json` has the pipes, for `assemblies/cooling` too.
- **`transaxle_small.py` has the small parts**: the parking lock's linkage, strainer, magnet, shims, rings, plugs, and the bolts to the engine.
- **The parking lock works like this**: `parking-lock-lever-turn` from 0 to -22 pushes `parking-rod` 9 mm toward the car's right, and its cone gets under the arm. The arm itself isn't coupled, since the size of its swing is a guess.
- **Two things that photos of used transaxles show otherwise** (`private/photos/by-number/30900-47060`, `-47073`): the parking motor is about 75 mm further to the car's left, 70 lower, and twice as wide, and the drive motor's cable goes in at the rear, half as high. Our case has no metal at the first place, and the brake pump stands at the second.
- **Left out**: resolvers and their wires, and splines for the drive shafts.

## Tests

`transaxle.test.mjs` holds the drawn ring gears to Toyota's section, the differential's place to a photo of an opened case, the drawn teeth to the list's ratios, and those to known states: engine off at 50 km/h, 1,500 rpm standing still, and the motor just below its limit at the car's top speed. `make.sh transaxle --cycles 0.05` turns each pair through a whole tooth (one minute).
- **The coolant's rooms** (`WATER`, `BULGE`): as deep as the walls around the stators let them, and the front covers bulge by 10 mm. Plausible, not known. Behind the motor's cover there's little room in the casting, so most of the water is in the cover.
