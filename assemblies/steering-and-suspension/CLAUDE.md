# Steering and suspension

Everything between the body and the wheels: subframe, arms, struts, bar, rack, column, drive shafts, and the rear beam with its springs and dampers. `blender/make.sh steering-and-suspension` builds `steering-and-suspension.glb` (2.1 MB, 350,000 triangles) from `build.py`.

- **Its frame** is the car's: meters, y up, front `+z`, left `+x`, and 0 is on the ground between the axles. The car stands on its wheels, with the brakes' unloaded tires.
- **`points.json` has all pivots, `linkage.mjs` solves how they move.** Changed a pivot? Run `linkage.mjs` (it shows caster, wheel angles, and bump steer beside what's published), then `linkage.mjs --write`, which puts the solved tables into `parts/couplings.json`. The test holds file, list, and pivots to each other.
- **The brakes and wheels hang on it**: `joins.json` puts `front-left` onto `front-knuckle`, and `rear-left` onto `rear-axle-arm`. An app does the same: move that node there and keep its place in the world.
- **The brake lines hang on it too**, by the same file: [brake-lines](../brake-lines/CLAUDE.md). `clash.py` takes them along.
- **Left only**: `front-left-side` and `rear-left-side`. `addRight(scene)` in `right.mjs` makes the right one, with the brakes if they were hung on before. The two drive shafts differ in length, so both are drawn on the left, and `extras.side` says which side keeps which. Without `addRight`, hide `side: 'right'`.

## What moves

- **Two inputs move the front, one the rear**: `steering-wheel-turn` (a turn to the left is positive), `front-lower-arm-swing`, and `rear-axle-arm-swing` (up is positive). For one wheel alone, give the other side its own: `front-lower-arm-swing@right`.
- **The strut hangs from its bearing**, in four nested nodes: `front-strut-rake`, `-lean`, `-turn`, and `front-strut`, which slides. Tube, knuckle, and wheel are one rigid piece. Spring and dust boot hang between the last two, as skins.
- **The strut's top stands 6 mm further out than the photos' middle value** (560 instead of 554, which is ± 22): the brake fluid's tank, placed to ± 8 by photos of this car, ran into its bearing. It still touches the spring seat by 3.5: 9 mm would clear that, but then the cowl tray sits on the mount. The caster stays at the published 6.5 degrees.
- **Travel**: front 60 mm down and 75 up at the wheel, rear 65 and 80. **Estimates.** A used strut hanging free is 58 mm longer than ours.

## How sure it is

- **What the linkage proves**: caster 6.5 degrees went in, to turn the knuckle. Everything else came out: 39.7 and 32.5 degrees at full lock, where the published turns, ratio, and turning circle give 41 and 30 ± 3. The steering axis leans 12.3 degrees inward, and the wheel steers by less than half a degree over its whole way. The last one rests on the rack's height, which was chosen for it.
- **What it doesn't prove**: the rack's travel (74 mm each way) follows from the published ratio, and the ratio near the middle comes out as 18.1 rather than 16.5. The turning circle is 5.2 m by the outer wheel, against 5.5.
- **Published**: springs, bushings, boots, bearing, link, bar's thickness, ball joint's cone, joints of the drive shafts.
- **Fitted** to eight photos of knuckles, eleven of other parts, and the crash lab's two from below: the holes and pivots of knuckle, arm, subframe, and beam. 10 to 20 mm in the car, 2 to 7 within a part. The crash lab's car is the American one: these parts are the same.
- **Measured beside a ruler**: the strut's tube and lengths, the left drive shaft.
- **Read off straightened photos** (`frame/straight.mjs`, ± 8 mm): both sheets of the subframe, the spring's pan and the arm of the rear beam. Each sheet is a `field.Relief`: outline, fields, beads, and holes in the car's millimeters, so a correction is one number.
- **By eye**: how deep those sheets are pressed, the knuckle between its holes, the bar's bends, the rear damper.
- **The cross member, its rails, and the bar below the engine** have their outline and holes from NHTSA's photo from below (± 8 mm). Their heights are what's left between the radiator's feet and the engine cover. The right rail is the left one's mirror, though some holes differ.
- **The rear springs' length** follows from the weight they carry (`node blender/balance.mjs`), and so does the height of their upper seat.
- **Guessed**: the column's slant (21 degrees) and joints, the pinion's place, how long the bolts are, the size of the steering wheel, the rack's housing (no photo of one), and the clamp over the bar's bushing.
- **Left out**: that universal joints turn unevenly, that rubber gives way, toe and camber at rest (both 0).

## Checked for collisions

Lock to lock at three heights, and both axles over their whole way (`CYCLES` in `build.py`, `make.sh steering-and-suspension --cycles 1`). No wheel touches anything. What's left: 1 to 2 mm at the ball joint and the rack's boot. The bar clears the subframe because its channel is open below and the post's arm rises over it.

**Against the transaxle**: put `"transaxle": {}` into `joins.json` for a run of `--clash`. The left inner joint is 5 mm in the case's boss, and one case bolt 3 mm in the subframe, both less than their places are sure. The right drive shaft shows up too, only because it's drawn on the left.
