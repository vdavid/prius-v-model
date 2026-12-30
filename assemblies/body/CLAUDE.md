# The outside of the car

Outer panels, bumpers, grille, moldings, mirrors, handles, spoiler, emblems, and blank plates. `blender/make.sh body` builds `body.glb` and draws [renders/body.webp](../../renders/body.webp) with everything that hangs on it: [glass](../glass/CLAUDE.md), [lamps](../lamps/CLAUDE.md), [body-shell](../body-shell/CLAUDE.md), wheels, and wipers (`joins.json`).

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`, from the ground midway between the axles. The scripts work in `[left, up, front]` in mm, as `frame/points.json` does.
- **Both sides are in the file.** `body` holds the left and the middle, and `right` is a node that mirrors: the same meshes hang below it, as `front-door-right`. Joints mean the same on both sides. Only the side panel has its own mesh on each side: the fuel lid is on the left.
- **`shape.py` is for every assembly that touches the outside**: `ring`, `hood`, `roof`, `glass`, `gate`, `mask` are smooth skins, `L` the lines of gaps and edges, and functions such as `door(front)` and `windshield()` give outlines. Weatherstrips, linings, and bumper supports should start from it.
- **What moves**: doors, their handles and windows, hood, tailgate, fuel lid, mirrors (they fold, and their glass tilts), rear wiper. `blender/sweep.py -- body` opens each in 12 steps and finds what it cuts through. Left: the front door's lowest corner at 50 degrees (22 mm long), the handles' last 2 degrees, and the spoiler on the roof when the tailgate is fully open.

## Two builds from the same script

- **`blender/make.sh body`**: our own skins (`fit/skins.npz`). In git, and what all neighbors build on.
- **`assemblies/body/form.sh [--fit] [body glass lamps body-shell]`**: skins with a borrowed car's surface, plus its handles, mirrors, and spoiler, into `private/models/`. It looks better: real transitions around the wheel arches, fenders, and tail. **Never commit its files.** The borrowed car says CC BY 4.0, but it may not be its uploader's to license: `imports/files.json`, `sketchfab-prius-v`. Should David clear it, point `glb()` and `FIT` in `shape.py` to it, and drop our own.
- `OUTSIDE=form` picks it in `shape.py`. Both have the same names, lines, and joints, and lie within about 15 mm of each other.

## How the shape was found: `fit/`

No panel is drawn by eye. Run these after changing what they read, in this order, then build:

1. `uv run assemblies/body/fit/cameras.py`: where nine photos were taken from, by 44 points read off them (`points.json`). A point on the car's right counts as the left one's mirror picture, so two photos of different sides help each other. They miss by 1.3 to 2.1 px of 1,600, the crash lab's and the brochure's by 4 to 5.
2. `uv run assemblies/body/fit/curves.py`: 46 lines in space (`curves.json` has what was read off, `lines.json` the result). **A line needs no point that's the same in two photos**, so gaps and glass edges can be read off anywhere along them.
3. `uv run assemblies/body/fit/form.py` (90 seconds, needs the borrowed file): sees that car as heights over our skins' bases, finds its gaps, slides and lifts it smoothly until they lie on our lines, and leaves nose, lamps, and rear bumper to us, since it's the car before the facelift.
4. `uv run assemblies/body/fit/sections.py`: measures how far out the skin is at a few hundred places (`sections.json`), as with a caliper.
5. `uv run assemblies/body/fit/surface.py`: our own skins through the lines and those places (`skins.npz`), then the lines moved onto them (`laid.json`). `nose()` is the front bumper: a knot every 7 mm, and its folds.
6. `node assemblies/body/fit/compare.mjs`: the model over each photo, in `private/compare/body/`. `private/compare/duel/outside.mjs` and `sheet.sh` draw the app's car, the old one, and both of ours in the same light.

## What went wrong the first time

**Edges within 3 mm of nine photos, and still a balloon.** Learn from it before you lay a skin through lines:

- **All photos look from nearly the same angles, so lines are sharp across and vague in depth.** The fit put the belt line 40 to 70 mm too far out on each side, the photos fitted as well as with the right place, and every check was green. Only a second source for depth showed it: with the borrowed car's depths as a weak hint (15 mm), the cameras miss by the same few pixels.
- **A stiff skin takes the average and hides what lines say.** At the bumper it ignored a step of 45 mm between the two edges of the lamp slot. Print what each line is off (`surface.py` does), and look for a pattern in the signs.
- **Draw cross sections.** One look at seven sections beside another source said more than all renders.
- **No folds, no car.** The shoulder above the handles and the fold above the sill are what one recognizes.
- **A line read too far**: the hood's rear corner was taken for where the wipers hide it. It lies 140 mm further back.

## How sure it is

- **Edges against the photos: 2.9 mm off in half of 975 places, under 11 in nine of ten.** The crash lab's side photo, of a car from before the facelift: 7 and 20.
- Length, width, and height are tested against the published ones, within 25 and 12 mm.
- **Depth**: ± 10 to 15 mm on doors, fenders, and glass, by how far photos and borrowed car disagree. ± 25 at the tail.
- **The hood is up to 50 mm lower in its middle than the borrowed car's**, as the photos say. Its rear edge in the middle (z 1,400) is ± 40: photos see it edge on.
- **Shut lines of the doors lie 14 to 40 mm further to the front than NHTSA measured and the borrowed car has them.** Not resolved: moving them would leave the photos.
- **Our own skins are softer than the car**: no flared lips around the wheel arches, slight dents along the C pillar, and round corners at the tail. The form build has them right.
- **By eye**: how high the folds of the front bumper stand, spoiler between its edges, mirrors, grille bars, the letters' font. **Hinges are guesses** (doors ± 30 mm, hood ± 60), but for the tailgate's, which its struts settle.
- **Not here**: locks, linings, bumper supports, parking sensors, mudguards, the V-shaped crease on the hood, and the roof's glass, which this car doesn't have.
