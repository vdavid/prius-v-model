# The outside of the car

Outer panels, bumpers, grille, moldings, handles, spoiler, emblems, and blank plates. `blender/make.sh body` builds `body.glb` and draws [renders/body.webp](../../renders/body.webp) with everything that hangs on it: [glass](../glass/CLAUDE.md), [lamps](../lamps/CLAUDE.md), [body-shell](../body-shell/CLAUDE.md), wheels, and wipers (`joins.json`).

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`, from the ground midway between the axles. The scripts work in `[left, up, front]` in mm, as `frame/points.json` does.
- **Both sides are in the file.** `body` holds the left and the middle, and `right` is a node that mirrors: the same meshes hang below it, as `front-door-right`. Joints mean the same on both sides. Only the side panel has its own mesh on each side: the fuel lid is on the left.
- **`shape.py` is for every assembly that touches the outside**: `ring`, `hood`, `roof`, `glass`, `gate`, `mask` are smooth skins, `L` the lines of gaps and edges, and functions such as `door(front)` and `windshield()` give outlines. Weatherstrips, linings, and bumper supports should start from it.
- **What touches the outside takes its place from `shape.py`**, so that it follows when the body is fitted again. Each of these has a number for where the skin stood when the part was drawn:
    - `rides(skin, spot, was)`: a matrix for a group that hangs on a skin, tilt included. `under_glass()` is the one for the inner mirror's foot, camera, latch, heater, lid, and cover, and the rain sensor has its own.
    - `beside(z, y, was)`: how far the side has moved out there, for sensors and switches on the pillars.
    - `behind(x, y, was)`: how far the tailgate's skin has moved to the rear, for lamps and sockets over the plate.
    - `ceiling(x, z)`: the height that headlining and the middle belt's reel hang from. `windshield_foot(x)`: the glass's lower edge, for cowl, gutter wall, and the dashboard's foam.
    - Door hinges stand so far behind the skin (`behind` in `build.py`), the mirrors slide onto it (`on_skin` in `door-mirrors/build.py`), and the front lock stands as deep as the window leaves room.
    - **Still numbers of their own**: the wires up the windshield's pillars (`_PILLAR` in `wiring/harness_ways.py`), the dashboard's ends, and what's read off photos onto the glass (`CAMERA`, `CLEAR`, `DOTS` in `glass/build.py`).
- **What moves**: doors, their handles and windows, hood and its rod, tailgate, fuel lid. The mirrors on the front doors are in [door-mirrors](../door-mirrors/CLAUDE.md). `blender/sweep.py -- body` opens each in 12 steps and finds what it cuts through. `node blender/cross.mjs --only body,doors --pose '{"front-door-turn": 25}'` does it with the insides.
- **What sits on a door or lid hangs on it** (`hang` in `blender/hangs.py`, and a line in `joins.json`). The trunk's lamp and the plate lamps' sockets hung on the body, and the opening tailgate ran into them.
- **The gas struts lean in by 46 mm** toward their upper ball, and have a joint for it, `tailgate-strut-lean`. A photo says 27 ± 30. They clear shell, side panel, and lamps all the way.
- **The hood's inner sheet starts in the outer one's hem** (`hood_inside`), so its edge is 4 mm thick, as in photos. It has a shallow field for each washer nozzle, and a ledge on the cowl's rubber that keeps rain off the engine.
- **The hood opens to 66 degrees**, on a rod of 591 mm: measured in photos of this car's bay.
- **A door's edge clears its neighbor only when the hinge is 12 to 20 mm inside the skin.** Deeper in, the edge moves to the front before it moves in. The rear door's is 13.5 inside and 42 mm behind the gap: 10 mm further to the front, and its lower corner went 1 to 3 mm into the front door. `sweep.py` names such a pair, but its length says nothing about how deep the cut is: look at a slice (`slice.mjs y=375 --pose …`).
- **The doors' and the tailgate's skins fold back around the inner frame**, with slots at the bottom for the rain (`hem` of `panel`).

## Working on it without filling your context

**Two agents ended here with a full context before their last checks.** What filled it were whole pictures, whole test outputs, and sections with hundreds of lines. So:

- **Build one thing**: `assemblies/body/all.sh body-shell tailgate` builds and tests only what you name, in 5 to 10 seconds each. `all.sh` without a name is for the end.
- **What runs into what, as text**: `node blender/cross.mjs --only <what you changed> --with <its neighbors> | cut -c1-120`. It ends with a count. Write `--all` into a file in the scratchpad and `grep` your part there.
- **Doors, windows, hood, and tailgate on their way**: `node blender/open.mjs tailgate-turn`, one line per pair, with the angle. One joint takes a minute, all six take eight: run one or two per command.
- **What shows that shouldn't?** `node blender/seen.mjs --closed` lists parts of the inside that show on the closed car, with place and brightness. `--pictures` paints them pink. It found brackets through the hood, hinges through the doors, and trim through the side panel, which `cross.mjs` had let through.
- **What sticks out through a skin?** A thin sheet is never cut deeper than its thickness, so `cross.mjs` may let a motor through that stands out by 38 mm, as the tailgate's lock did for weeks. `seen.mjs --closed` and a close look at each panel in the studio's light find it.
- **Compare with main**: `cross.mjs --only` with all assemblies but `details` and `hardware` takes three to five minutes and ends in some 60 pairs that are older than your change. Run it in the main clone, too, and look only at what's new.
- **Rain**: one test, `node blender/rain.mjs tailgate | cut -c1-200`. Never print slices of its cubes: four of them were 200 lines.
- **Pictures at 1,000 px, one piece at a time**: `node blender/stills.mjs body <shot>`, or `node assemblies/body/fit/compare.mjs this-car-rear@2100,480,1500,900`. Look at the whole contact sheet once, at the end.
- **Read functions, not files**: `grep -n "^def "`, then 30 lines, with `cut -c1-240`, since lines here are long. `small-lamps`, `outside-fittings`, and `load-floor` are long, too.
- **Commit after each step.** Several agents work around the body at once, and a build takes whatever lies on disk, also what's half done.

## Where the surface comes from

"2012 Toyota Prius V" by Nieve5677, CC BY 4.0: [CREDITS.md](../../CREDITS.md). Its doors, fenders, sides, hood, tailgate, and glass, moved as a whole to our car's size. Both bumpers, the roof, and the lamps' outlines are our own, since that car is from before the facelift and has a glass roof. Handles and mirrors are its pieces, moved along (`pieces.npz`). The source file (49 MB) is in `private/imports/`, and only `form.py` needs it. In a worktree, link the folder: `ln -s ../../../private private`.

**Smoothness beats edges** (David, 2027-01-01): an edge that's 5 to 10 mm off is fine, a dent isn't. His car is plain black and shows a wave of 1 mm. So:

- **No line pulls at the surface.** Until 2027 the source was slid and lifted onto 45 lines off photos, each off by 3 to 10 mm, and that folded it into waves of 10 to 40 cm. Now `Warp` moves the whole car by one cubic in space plus a few slow terms along it, and edges came out as good as before: 3.6 mm off in half of 1,100 places, 15 in nine of ten.
- **A skin is one spline through the source's corners and normals** (`through`). The normals count most. Where the metal turns faster than the spline likes, it gets soft there, and only across the fold.
- **`node blender/waves.mjs` measures it**: how many degrees a reflection runs back along a cut. `--rows` says where. `body.test.mjs` runs it. It misses what's narrow, such as a wrinkle beside the spoiler, so **also look at the zebra** (`stills.mjs body 'zebra, side'`), and at black paint beside a photo (`compare.mjs this-car-rear@1000,200,2600,1500`).
- **Real folds**: shoulder line, fold above the sill, rails, and wheel arches' lips come from the source. The hood's V (`V_HIGH`) and the bumpers' folds are low ridges put on a skin without them (`FOLDS` in `surface.py`, each with the photos that show it): the hip from the slot to the black panel, the fold down along the slot and running light, the valley under that light, the nose's brow and lip at the grille, and the tail's corner from lamp to reflector. Where they run is off photos, ± 10 mm. How hard they are is by eye.
- **A ridge flattens what's beside it**, so it may only be as high as the skin there is round: above about a quarter of `wide`² times the curvature, its sides go hollow. **Two ridges that end in one place make a knot**: let one run out before the other.

**The rear bumper's shelf runs on as a wall beside the tailgate** and ends at the lamp (`SHELF_EDGE` and `SHELF_FOOT` in `shape.py`), as one crease. It ended in a point there, since its front edge stopped at the tailgate's lower corner.

**Look at a line's order, too**: the lamp's inner edge ran across every photo's view at its lower corner, and its places landed in a heap. It pushed the seal 12 mm into the lamp and bent the tailgate's corner, and every test was green (`write` in `surface.py` lays a curve there now).

**Roof, rails, and windshield** stood at three wrong heights until 2027-01-02, and every check was green:

- **The source has a glass roof.** Lowering only its panel by 17 mm left its rails 20 to 30 mm above a flat roof. Now the warp brings its middle to `ROOF_MIDDLE` and its rails to `SEAM`, and `lowered` takes the last 10 mm off the rails alone. The roof stands 15 to 24 mm over its seams.
- **Six photos settled it by the sky's edge**, which no fitted line says anything about: a seam that's too high sticks out into the sky. Draw the seam and the roof's middle over photos when you touch them.
- **The pillar's edge was read off bowed**, up to 24 mm too far out. The source's own edge lies on it in four photos (`pillar`).
- **The glass is 9 to 10 mm below the pillars** (`STEP_IN`), 18 at the foot and 4 at the roof: in press-f34 and this car's front one sees that much of the far pillar over the glass. Its foot is 19 mm higher at 600 mm out than in the middle, and the engine bay's photos say 26 ± 10.
- **Pins of the warp pull at everything**: with new ones at the roof the hood rose by 20 mm. `HOOD_MIDDLE` holds it. Compare old and new skins after each change.
- **A fold askew to the knots gets ribs**, about 1 degree each, which black paint shows. `combed` smooths along the rails.

What made dents, in case they come back:

- **A mesh's corners alone** leave bumps along a fold that runs askew to the grid. `between` adds places along the edges, at a quarter of the weight.
- **Knots too far apart** draw a slanted fold as a staircase: 3 mm up, 8 along.
- **Bowls, rubber, and rolled edges** in the source pull at the sheet beside them. `RIM` and the filters in `ring` leave them out, and the spline bridges them.
- **Near the roof's seam a height over the wall is nearly level**, so a small error up is a big one across. The pillar, the fender's top, and the seam are found as a crest (`crest`, `seam`). The roof jumped up in spikes there once, and every check was green.

## How the shape was found: `fit/`

No panel is drawn by eye. Run these after changing what they read, in this order. Then **`assemblies/body/all.sh`** rebuilds and tests what's cut from the skins. After a change at the rear or the roof also cabin-trim, sensors, small-lamps, load-floor, and the wipers (`rear-wiper/glass.mjs`, `spark-plug-area/blades.mjs`, then both builds), whose places are numbers of their own:

1. `uv run assemblies/body/fit/cameras.py`: where nine photos were taken from, by 44 points read off them (`points.json`). A point on the car's right counts as the left one's mirror picture, so two photos of different sides help each other. They miss by 1.3 to 2.1 px of 1,600, the crash lab's and the brochure's by 4 to 5.
2. `uv run assemblies/body/fit/curves.py`: 45 lines in space (`curves.json` has what was read off, `lines.json` the result; `sure` and `guess` hold a line where photos are vague). It also reads this car's own photos, once `more.py` has placed them. **A line needs no point that's the same in two photos**, so gaps and glass edges can be read off anywhere along them.
3. `uv run assemblies/body/fit/hood.py` (2 minutes): the hood's rear edge, its corner, the fold in front of the wipers, and how high its middle is, from `hood.json`: five photos, its outline against walls, and the rubber it rests on.
4. `nice -n 15 uv run assemblies/body/fit/form.py` (a minute): the skins (`skins.npz`), and the lines moved onto them (`laid.json`), to where the photos still show them. `surface.py` is its library: `NOSE` and `TAIL` say how much each line leads the bumpers, and `FIRM` how stiff those are. `--where` lists the places that are furthest from the source.
5. `uv run assemblies/body/fit/more.py`: where more photos were taken from, by the finished lines (`more.json`). David's own car is there. It's the best check for doors, glass, and lamps, since the fit only takes the bumpers' lines from them. Its cameras feed step 2, so run 2, 4, and 5 twice after changing a bumper's line.
6. `node assemblies/body/fit/compare.mjs [this-car-rear …]`: the model over each photo, in `private/compare/body/`. **`this-car-rear@2100,480,1500,900` puts one piece side by side, sharp**: it showed more in one look than whole cars did. `fit/pick.mjs` says which part is under a pixel, and `fit/tri.py` turns pixels of several photos into a place. `private/compare/duel/` has the comparison sheets.

## What went wrong the first time

- **The rear bumper's side was bent in for weeks, and every check was green.** Its edge at the wheel had been read off two photos from the side, one of them of the US car, whose bumper differs. They say nothing about how far out it is, and it was 35 mm too far in. The front bumper's foot was 30 mm in, for the same reason. **Each line needs one photo from the front or behind, and a silhouette there is a width.** The tires, whose place is known, tell such a photo's scale.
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

## How sure it is

- **The rear bumper**: its edges lie 2 to 5 mm from what this car's photo from the left shows, 4 to 9 from the one from the right, whose camera is less sure. The black strip's lower edge is ± 15 mm in depth.
- **Edges against all photos: 3.6 mm off in half of 1,100 places, under 15 in nine of ten.** The crash lab's side photo, of a car from before the facelift: 6.5 and 22.
- **Against two photos of David's own car that the fit never saw: 3 to 11 mm for doors, gaps, and lamps**, up to 24 at the windows' upper edge.
- **The numbers about photos below are from before the surface was smoothed** (2027-01-01), and may be some mm worse now.
- **The doors' gaps are right.** They lie on the gaps in the crash lab's photo of the very car it measured. Its numbers (`frame/sources.json`, nhtsa-8106) are taken at the belt and at the lower corner, and agree within 9 mm at the belt and 25 below. The source of our surface has 36 mm less, because its wheels stand 8 cm too far apart and we squeeze that.
- Length, width, and height are tested against the published ones, within 25 and 12 mm.
- **Depth**: ± 10 to 15 mm on doors, fenders, and glass. ± 25 at the tail.
- **The hood's rear edge**: ± 14 mm along the car, ± 4 at its corner. Its middle is a guess. The crisp fold in front of the wipers is a soft bend in ours.
- **The windshield is the source's, tipped by 2.6 degrees** (`TIP`), since cowl and wipers are lower on our car, with its sides raised toward the pillars. ± 10 mm.
- **Read off photos of this car, ± 10 mm**: the slot and running light, the headlamp's fields.
- **The spoiler** ([body_spoiler.py](body_spoiler.py)): its own section below.
- **The grilles are open, and what's behind them is dark**: no mesh in press-front.jpg or this car's own photos. The upper one has one bar and seven thin uprights, the lower one three bars and ribbed blanks toward the fog lamps (`UPRIGHTS`, `BLANK`, ± 5 mm off that photo). Nothing here darkens what's deep inside, so the radiators' cores have a material that swallows light (`aluminum-fins`), and beam and clips behind the grilles are black. **Look at a nose with everything behind it**: `stills.mjs body` joins only a few files, so there one sees the sky through the grille.
- **By eye**: the grille bars' depth, the letters' font. **Hinges are guesses** (doors ± 30 mm, hood ± 60), but for the tailgate's, which its struts settle.
- **This car's own**: no rod on the roof's antenna, a small fin that isn't Toyota's, PRIUS+ on the left and HYBRID on the right of the tailgate. Seen in `private/photos/this-car/outside/`.
- **The tailgate opens to 90 degrees.** Its hinge lies under the roof's end, 60 mm in front of the gap. From there the spoiler's front edge lifts over the roof and clears it by 2 mm. In the last 20 degrees its boxes, pin, and strip come up against the roof's end by 2 to 3 mm (`overlaps.json`), and how far it opens is ± 10 degrees.

## The spoiler, and the roof's end

- **One plate from the roof to the lip, a winglet at each side whose edge stands 13 mm higher, and a panel below that slants in to the glass.** Between that panel and the plate's front edge it's open, and there it sits on the painted sheet above the window (`upper_panel`), by four studs, two clips, and a pin.
- **`fit/spoiler.py` finds its edges in space**: 13 photos at once, four of the car with their known cameras, David's two of 2025 with the tailgate ajar, and seven of three loose ones with this car's number (76085-47911), whose cameras it finds along the way. `spoiler-seen.json` has what was read off. It takes two runs of a minute. **A flat part looks the same tipped either way**, so it tries five heights for each camera.
- **`fit/spoiler_check.py` says how far the drawn one is from the car's four photos**: 5 mm in half of 180 places, under 17 in nine of ten. Across and up it's ± 5, along the car ± 15: the crash lab's side photo has it 15 to 30 mm further forward than the others.
- **What was wrong until 2026-12-31**: it was 334 mm long in the middle and is 180. The roof ended 110 mm too early, and lay 20 to 30 mm too low there, with a dent beside the seam. A guess of the roof's end had been taken for measured, since all photos see that gap edge on. **The loose part's photos settled it.**
- **The roof is three curves** (`roof` in `fit/form.py`): its seam, the windshield's edge, and its middle (`ROOF_MIDDLE`). The cabin's lining hangs below it by `ceiling`, which goes down to 31 mm under the skin toward the tail.
- **Guessed**: how thick it is, its boxes inside, and at which height on the tailgate it's held. **Missing**: its ribs, and the two feet that reach forward under the roof's corners.
- The antenna's foot and this car's extra fin have their outlines off David's photo, and their places are good to 13 mm.

## Not here

- Bumper beams, hood lock, liners, clips, and trims are in [outside-fittings](../outside-fittings/CLAUDE.md). This car has no glass roof, and parking sensors are open.
