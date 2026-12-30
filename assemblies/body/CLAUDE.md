# The outside of the car

Outer panels, bumpers, grille, moldings, mirrors, handles, spoiler, emblems, and blank plates. `blender/make.sh body` builds `body.glb` (1.4 MB, 294,000 triangles) and draws [renders/body.webp](../../renders/body.webp) with everything that hangs on it: [glass](../glass/CLAUDE.md), [lamps](../lamps/CLAUDE.md), [body-shell](../body-shell/CLAUDE.md), wheels, and wipers (`joins.json`).

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`, from the ground midway between the axles. The scripts work in `[left, up, front]` in mm, as `frame/points.json` does.
- **Both sides are in the file.** `body` holds the left and the middle, and `right` is a node that mirrors: the same meshes hang below it, as `front-door-right`. Joints mean the same on both sides. Only the side panel has its own mesh on each side: the fuel lid is on the left.
- **`shape.py` is for every assembly that touches the outside**: `ring`, `hood`, `roof`, `glass`, `gate`, `mask` are smooth skins, `L` the lines of gaps and edges, and functions such as `door(front)` and `windshield()` give outlines. Weatherstrips, linings, and bumper supports should start from it.
- **What moves**: doors, their handles and windows, hood, tailgate, fuel lid, mirrors (they fold, and their glass tilts), rear wiper. `blender/sweep.py -- body` opens each in 12 steps and finds what it cuts through: nothing, but for the handles' last 2 degrees and the rear blade on its curved window (a few mm).

## How the shape was found: `fit/`

No panel is drawn by eye. Run these after changing what they read, in this order, then build:

1. `uv run assemblies/body/fit/cameras.py`: where nine photos were taken from, by 45 points read off them (`points.json`). A point on the car's right counts as the left one's mirror picture, so two photos of different sides help each other. **They miss by 1.3 to 1.9 px of 1,600.**
2. `uv run assemblies/body/fit/curves.py`: 46 lines in space (`curves.json` has what was read off, `lines.json` the result). **A line needs no point that's the same in two photos**, so gaps and glass edges can be read off anywhere along them.
3. `uv run assemblies/body/fit/surface.py`: skins through the lines (`skins.npz`), then the lines moved onto them (`laid.json`).
4. `node assemblies/body/fit/compare.mjs`: the model over each photo, in `private/compare/body/`.

## How sure it is

- **Edges against the photos: 3.4 mm off in half of 979 places, under 12 mm in nine of ten.** The crash lab's side photo: 6 and 22.
- **Length 4,624 (published 4,645), width 1,786 (1,775), height 1,589 (1,588)**, tested within 25 and 12 mm. The rear bumper's depth hangs on the published overhang.
- **Depth is weaker than the outline**: ± 5 to 15 mm on the doors and front, ± 25 at the tail, since both photos from behind look from the same angle. One more photo from straight behind, of a facelifted car, would help most.
- **Shut lines of the doors lie 14 and 20 mm further to the front than NHTSA measured them** on a 2013 car (error ± 12). Not resolved: moving them would leave the photos.
- **Softer than the car**: the fold along the doors, and the folds beside the grille and running lights. The skins are kept stiff, since an error of 5 mm in a line shows in black paint as a dent.
- **By eye**: spoiler between its edges, mirrors, grille bars, handles' section, inner sheets. **Hinges are guesses** (doors ± 30 mm, tailgate ± 45, hood ± 60), set so that nothing collides.
- **Emblems have no letters**, on purpose.
- **car-logger's body** (pulled to this car's length as in `frame/draw.mjs`) is 11 mm from ours at the hood, 11 to 14 at the bumpers, and 18 at the fender, in the middle. Nothing here is made from it.
- **Not here**: gas struts, locks, linings, bumper supports, parking sensors, mudguards, and the roof's glass, which this car doesn't have.
