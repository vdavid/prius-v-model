# The outside of the car

Outer panels, bumpers, grille, moldings, handles, spoiler, emblems, and blank plates. `blender/make.sh body` builds `body.glb` and draws [renders/body.webp](../../renders/body.webp) with everything that hangs on it: [glass](../glass/CLAUDE.md), [lamps](../lamps/CLAUDE.md), [body-shell](../body-shell/CLAUDE.md), wheels, and wipers (`joins.json`).

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`, from the ground midway between the axles. The scripts work in `[left, up, front]` in mm, as `frame/points.json` does.
- **Both sides are in the file.** `body` holds the left and the middle, and `right` is a node that mirrors: the same meshes hang below it, as `front-door-right`. Joints mean the same on both sides. Only the side panel has its own mesh on each side: the fuel lid is on the left.
- **`shape.py` is for every assembly that touches the outside**: `ring`, `hood`, `roof`, `glass`, `gate`, `mask` are smooth skins, `L` the lines of gaps and edges, and functions such as `door(front)` and `windshield()` give outlines. Weatherstrips, linings, and bumper supports should start from it.
- **What moves**: doors, their handles and windows, hood and its rod, tailgate, fuel lid. The mirrors on the front doors are in [door-mirrors](../door-mirrors/CLAUDE.md). `blender/sweep.py -- body` opens each in 12 steps and finds what it cuts through. `node blender/cross.mjs --only body,doors --pose '{"front-door-turn": 25}'` does it with the insides.
- **What sits on a door or lid hangs on it** (`hang` in `blender/hangs.py`, and a line in `joins.json`). The trunk's lamp and the plate lamps' sockets hung on the body, and the opening tailgate ran into them.
- **The gas struts lean in by 46 mm** toward their upper ball, and have a joint for it, `tailgate-strut-lean`. A photo says 27 ± 30. They clear shell, side panel, and lamps all the way.
- **The hood's inner sheet starts in the outer one's hem** (`hood_inside`), so its edge is 4 mm thick, as in photos. It has a shallow field for each washer nozzle, and a ledge on the cowl's rubber that keeps rain off the engine.
- **The hood opens to 66 degrees**, on a rod of 591 mm: measured in photos of this car's bay.
- **A door's edge clears its neighbor only when the hinge is 12 to 20 mm inside the skin.** Deeper in, the edge moves to the front before it moves in.
- **The doors' and the tailgate's skins fold back around the inner frame**, with slots at the bottom for the rain (`hem` of `panel`).

## Working on it without filling your context

**Two agents ended here with a full context before their last checks.** What filled it were whole pictures, whole test outputs, and sections with hundreds of lines. So:

- **Build one thing**: `assemblies/body/all.sh body-shell tailgate` builds and tests only what you name, in 5 to 10 seconds each. `all.sh` without a name is for the end.
- **What runs into what, as text**: `node blender/cross.mjs --only <what you changed> --with <its neighbors> | cut -c1-120`. It ends with a count. Write `--all` into a file in the scratchpad and `grep` your part there.
- **Doors, windows, hood, and tailgate on their way**: `node blender/open.mjs tailgate-turn`, one line per pair, with the angle. One joint takes a minute, all six take eight: run one or two per command.
- **What shows that shouldn't?** `node blender/seen.mjs --closed` lists parts of the inside that show on the closed car, with place and brightness. `--pictures` paints them pink. It found brackets through the hood, hinges through the doors, and trim through the side panel, which `cross.mjs` had let through.
- **Rain**: one test, `node blender/rain.mjs tailgate | cut -c1-200`. Never print slices of its cubes: four of them were 200 lines.
- **Pictures at 1,000 px, one piece at a time**: `node blender/stills.mjs body <shot>`, or `node assemblies/body/fit/compare.mjs this-car-rear@2100,480,1500,900`. Look at the whole contact sheet once, at the end.
- **Read functions, not files**: `grep -n "^def "`, then 30 lines, with `cut -c1-240`, since lines here are long. `small-lamps`, `outside-fittings`, and `load-floor` are long, too.
- **Commit after each step.** Several agents work around the body at once, and a build takes whatever lies on disk, also what's half done.

## Where the surface comes from

"2012 Toyota Prius V" by Nieve5677, CC BY 4.0: [CREDITS.md](../../CREDITS.md). Its doors, fenders, sides, roof, and tailgate, slid and lifted onto the lines that photos of our car show. Nose, hood, lamps, and rear bumper are our own skins, since that car is from before the facelift. Handles are its pieces, moved along (`pieces.npz`). The source file (49 MB) is in `private/imports/`, and only `form.py` needs it.

## How the shape was found: `fit/`

No panel is drawn by eye. Run these after changing what they read, in this order. Then **`assemblies/body/all.sh`** rebuilds and tests what's cut from the skins. After a change at the rear or the roof also cabin-trim, sensors, small-lamps, load-floor, and the wipers (`glass.mjs`, `blades.mjs`), whose places are numbers of their own:

1. `uv run assemblies/body/fit/cameras.py`: where nine photos were taken from, by 44 points read off them (`points.json`). A point on the car's right counts as the left one's mirror picture, so two photos of different sides help each other. They miss by 1.3 to 2.1 px of 1,600, the crash lab's and the brochure's by 4 to 5.
2. `uv run assemblies/body/fit/curves.py`: 45 lines in space (`curves.json` has what was read off, `lines.json` the result; `sure` and `guess` hold a line where photos are vague). It also reads this car's own photos, once `more.py` has placed them. **A line needs no point that's the same in two photos**, so gaps and glass edges can be read off anywhere along them.
3. `uv run assemblies/body/fit/hood.py` (2 minutes): the hood's rear edge, its corner, the fold in front of the wipers, and how high its middle is, from `hood.json`: five photos, its outline against walls, and the rubber it rests on.
4. `uv run assemblies/body/fit/form.py` (90 seconds): the skins (`skins.npz`), and the lines moved onto them (`laid.json`). `surface.py` is its library: `nose()` is the front bumper, a knot every 7 mm with its folds, `tail()` the rear bumper, and `ridge()` draws the V on the hood.
5. `uv run assemblies/body/fit/more.py`: where more photos were taken from, by the finished lines (`more.json`). David's own car is there. It's the best check for doors, glass, and lamps, since the fit only takes the bumpers' lines from them. Its cameras feed step 2, so run 2, 4, and 5 twice after changing a bumper's line.
6. `node assemblies/body/fit/compare.mjs [this-car-rear …]`: the model over each photo, in `private/compare/body/`. **`this-car-rear@2100,480,1500,900` puts one piece side by side, sharp**: it showed more in one look than whole cars did. `fit/pick.mjs` says which part is under a pixel, and `fit/tri.py` turns pixels of several photos into a place. `private/compare/duel/` has the comparison sheets.

## What went wrong the first time

- **The rear bumper's side was bent in for weeks, and every check was green.** Its edge at the wheel had been read off two photos from the side, one of them of the US car, whose bumper differs. They say nothing about how far out it is, and it was 35 mm too far in. The front bumper's foot was 30 mm in, for the same reason. **Each line needs one photo from the front or behind, and a silhouette there is a width.** The tires, whose place is known, tell such a photo's scale.
- **`node …/compare.mjs` in black shows no dents.** A zebra and a map of where the skin is hollow do: draw both before and after.
- **More lines made it lumpy**: ten lines that each miss by 3 to 10 mm fold a soft skin. Drop those that another skin rules, hold the flat part by a grid of places, and stiffen until the map is of one color.
- **`panel` moves a hole's edge inward, too**: the fuel flap had no gap. Give it an outline that's a gap wider.

**Edges within 3 mm of nine photos, and still a balloon.** Learn from it before you lay a skin through lines:

- **All photos look from nearly the same angles, so lines are sharp across and vague in depth.** The fit put the belt line 40 to 70 mm too far out on each side, the photos fitted as well as with the right place, and every check was green. Only a second source for depth showed it: with the borrowed car's depths as a weak hint (15 mm), the cameras miss by the same few pixels.
- **A stiff skin takes the average and hides what lines say.** At the bumper it ignored a step of 45 mm between the two edges of the lamp slot. Print what each line is off (`surface.py` does), and look for a pattern in the signs.
- **Draw cross sections.** One look at seven sections beside another source said more than all renders.
- **No folds, no car.** The shoulder above the handles and the fold above the sill are what one recognizes.
- **A line read too far**: the hood's rear corner was taken for where the wipers hide it. It lies 140 mm further back.

- **Photos from behind said nothing about how far back the tail is.** Lamps and rear window were 25 to 60 mm too far back, and all points fitted within 3 px. Two photos from the side settled it (`places`, `s1`, and `n1` in `curves.json`).
- **The roof's rear end was drawn by eye, 30 to 50 mm too low.** Three photos see its edge, and agree within 5 px (`SEAM` in `surface.py`).
- **An edge that all photos see edge on needs another kind of source.** The hood's rear edge was 6 to 9 cm too far back, and all photos fitted. A side photo in which the hood stands out against a wall, and the seal below it, settled it.
- **What was filled in between pieces starts at a staircase of the grid**, and shows as ripples in the paint. It's smoothed there now (`finer` in `form.py`).

## How sure it is

- **The rear bumper**: its edges lie 2 to 5 mm from what this car's photo from the left shows, 4 to 9 from the one from the right, whose camera is less sure. The black strip's lower edge is ± 15 mm in depth.
- **Edges against all photos: 3.1 mm off in half of 1,100 places, under 11 in nine of ten.** The crash lab's side photo, of a car from before the facelift: 6.5 and 22.
- **Against two photos of David's own car that the fit never saw: 3 to 11 mm for doors, gaps, and lamps**, up to 24 at the windows' upper edge.
- **The doors' gaps are right.** They lie on the gaps in the crash lab's photo of the very car it measured. Its numbers (`frame/sources.json`, nhtsa-8106) are taken at the belt and at the lower corner, and agree within 9 mm at the belt and 25 below. The source of our surface has 36 mm less, because its wheels stand 8 cm too far apart and we squeeze that.
- Length, width, and height are tested against the published ones, within 25 and 12 mm.
- **Depth**: ± 10 to 15 mm on doors, fenders, and glass. ± 25 at the tail.
- **The hood's rear edge**: ± 14 mm along the car, ± 4 at its corner. Its middle between the V's folds is a guess.
- **Read off photos of this car, ± 10 mm**: the slot and running light, the headlamp's fields.
- **The spoiler** ([body_spoiler.py](body_spoiler.py)): its own section below.
- **By eye**: how high the hood's and the front bumper's folds stand, grille bars, the letters' font. **Hinges are guesses** (doors ± 30 mm, hood ± 60), but for the tailgate's, which its struts settle.
- **This car's own**: no rod on the roof's antenna, a small fin that isn't Toyota's, PRIUS+ on the left and HYBRID on the right of the tailgate. Seen in `private/photos/this-car/outside/`.
- **The tailgate opens to 90 degrees.** Its hinge lies under the roof's end, 60 mm in front of the gap. From there the spoiler's front edge lifts over the roof and clears it by 2 mm. In the last 20 degrees its boxes, pin, and strip come up against the roof's end by 2 to 3 mm (`overlaps.json`), and how far it opens is ± 10 degrees.

## The spoiler, and the roof's end

- **One plate from the roof to the lip, a winglet at each side whose edge stands 13 mm higher, and a panel below that slants in to the glass.** Between that panel and the plate's front edge it's open, and there it sits on the painted sheet above the window (`upper_panel`), by four studs, two clips, and a pin.
- **`fit/spoiler.py` finds its edges in space**: 13 photos at once, four of the car with their known cameras, David's two of 2025 with the tailgate ajar, and seven of three loose ones with this car's number (76085-47911), whose cameras it finds along the way. `spoiler-seen.json` has what was read off. It takes two runs of a minute. **A flat part looks the same tipped either way**, so it tries five heights for each camera.
- **`fit/spoiler_check.py` says how far the drawn one is from the car's four photos**: 5 mm in half of 180 places, under 17 in nine of ten. Across and up it's ± 5, along the car ± 15: the crash lab's side photo has it 15 to 30 mm further forward than the others.
- **What was wrong until 2026-12-31**: it was 334 mm long in the middle and is 180. The roof ended 110 mm too early, and lay 20 to 30 mm too low there, with a dent beside the seam. A guess of the roof's end had been taken for measured, since all photos see that gap edge on. **The loose part's photos settled it.**
- **The roof's rear third is raised by `crown` in `fit/form.py`** after the fit. The cabin's lining still hangs below the old skin, `S['roof-low']`.
- **Guessed**: how thick it is, its boxes inside, and at which height on the tailgate it's held. **Missing**: its ribs, and the two feet that reach forward under the roof's corners.
- The antenna's foot and this car's extra fin have their outlines off David's photo, and their places are good to 13 mm.

## Not here

- Bumper beams, hood lock, liners, clips, and trims are in [outside-fittings](../outside-fittings/CLAUDE.md). This car has no glass roof, and parking sensors are open.
