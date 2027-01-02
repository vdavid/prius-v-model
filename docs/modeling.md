# Modeling an assembly

How to get from an empty folder to a checked 3D assembly, and what the first one (`assemblies/hybrid-battery`) taught us. The tools are in `blender/`, with [their own page](../blender/CLAUDE.md). What a part is, and how it moves, is in the parts list: see [format.md](format.md).

**Learned something that saves the next agent time? Change this page, and put a helper that a second assembly needs into `blender/kit.py`.** Remove what turns out wrong.

## From the inside out

**Open the catalog's drawing of a part before you draw it**: `go run ./cmd/parts query -number …` names it, and `private/drawings/<figure>.png` has it. It often is an exploded view: what's inside, what holds what, and in which order it comes off. Then:

1. **Build from what's bolted to the car outward**: base, what moves on it, frame, what the frame holds, and the covers last. Each piece sits where the one below it holds it.
2. **Where you leave the inside out, write down what holds each visible piece**, in the assembly's `CLAUDE.md`. "Nothing yet" is an answer, and a gap to list.
3. **A shell hides mistakes.** The door mirrors were housing, foot, glass, and a light pushed through a slot. The light sat wrong, the whole mirror stood 50 mm too far out, and both checks were green, since an exception said that the housing had no opening for the light. An exception like that is a sign that a neighbor lacks a piece.
4. **`node blender/gaps.mjs`** lists what touches nothing and what stands in a neighbor without an opening, with the drawing for each. `parts check` shows how many, and [redo.md](redo.md) has all.
5. **On black paint and on glass, a line may be only what it mirrors.** Look at the same part in another color before you draw a seam. A print stays in its place on the glass from photo to photo, and a mirror image moves.

## The shortest path

1. **Look up the real numbers** in [measurements/](measurements/README.md), also what's listed there as missing. **Read the parts list** for the assembly: its parts, node names, published sizes, and motions.
2. **Collect photos** into the gitignored `private/photos/<assembly>/` with `go run ./cmd/source photo` (`images` lists a page's pictures). Look at each once, at full size, and write down what it shows. See "Photos" below.
3. **Copy the battery's five files** as a pattern: `build.py`, `shots.mjs`, `photos.mjs`, `<name>.test.mjs`, `CLAUDE.md`. Start `photos.mjs` with the points you can read off at least two photos, and run `node blender/photos.mjs <assembly>`. That gives sizes with an error each, before anything is drawn.
4. **Pick materials by name** off [the board](../renders/materials.webp): [materials/CLAUDE.md](../materials/CLAUDE.md). Never a color of your own in `build.py`.
5. **Write all of `build.py` in one go**, rough where you don't know: first the sizes with their grades, then a function per part, then the tree of nodes. The battery's first full draft was right in most places, and the rest took one look to see.
6. **`blender/make.sh <assembly>`** builds, tests, and draws in about four seconds. Look at `renders/<assembly>.webp`: one picture with every view.
7. **`node blender/cross.mjs --only <assembly>`** says what your parts run through in the whole car, on both sides, and which hoses don't reach their ports. **Get it to 0 before you finish**, and run it again without `--only` at the end: your change can break a neighbor. `--with exhaust,body-shell` takes more assemblies along, and `--pose` tries it steered or sprung.
   **Without `--only` it looks at the engine bay, and not at the whole car**: a 0 there says nothing about doors or bumpers. Name your neighbors in `--only`.
8. **`blender/make.sh <assembly> --clash`** finds every pair of parts that poke through each other, at rest and at both ends of each joint, with the depth in mm. Do it before you look at pictures: it found 40 at once in the brakes, and pictures showed five.
9. **`node blender/photos.mjs <assembly> --draw`** lays the model over each photo, from the photo's own camera. Fix what doesn't line up. Repeat 6 to 9; three or four rounds are enough.
10. **Write the assembly's `CLAUDE.md`** (nodes, what's guessed), set its parts' accuracy in the parts list, and commit.

## What cost time

- **Shapes that poke through each other** were most of the first round: air channels as deep as the pressed field in front of them. Before drawing, write the layers from the middle outward with their numbers (cell 55.5, channel 59 to 82, pressed field 85, wall 92).
- **A cover and the sheet under it with the same outline** leave a slit that shows the inside. Overlap them, as the real ones do.
- **Shading facets on flat steel**: a normal that's off by a third of a degree shows on metal. Take normals from the formula, never from differences between points: Blender's vectors have single precision. `kit.sheet` does it right.
- **Measuring one photo as if it were flat** gave sizes that looked exact and weren't. Two sides that agreed within 5 mm still shared the same mistake: the box came out 8 mm too low. Fitting several photos together, with the errors, is what to trust.
- **Lens and distance trade against each other** when all points lie on one plane. The first fit found an impossible wide-angle lens, with a small miss. `photos.mjs` now pulls toward a phone's lens, and its error is honest.
- **Looking at pictures one by one.** Use the contact sheet, then `stills.mjs <assembly> <shot>` for the one that needs a closer look.

- **Name every file beside a `build.py` after its assembly.** Two builds with a `plan.py` or a `small.py` each can't be read in one run: the second gets the first one's, and `cross.mjs` fails for everybody.
- **Many small parts for a big build go into a file of their own** (`engine_small.py`): `build.py` passes itself along, so frames and helpers stay in one place.
- **Shared lists: never write them with `json.dump`.** It changes every line, and hides others' work in the diff. Add your entry as text, or use `cmd/commit-own.mjs` afterward.
- **What lies inside a neighbor that's drawn as a solid block** (a camera under its cover) gets an entry in `overlaps.json` that says so. Don't reshape the neighbor for it while its builder is at work.
- **Molded tanks, shields, and covers** are heights over an outline: `blender/field.py` meshes the outline, takes smooth normals from the height's own function, and gives the volume. A published volume is then a check.
- **Outside the engine bay**, `with bay.in_car():` lets `part`, `bolts`, `mount`, and the rest of `blender/bay.py` take the car's millimeters.
- **Castings from boxes and cylinders** look like boxes and cylinders. `kit.cast` melts overlapping rough shapes into one skin with soft corners. A caliper takes 20 lines, and 4,000 triangles.
- **Reading a maker's drawing by eye.** Measure it: convert it to a PNG, and take the middle of each dark line along a row or a column of pixels. One printed size sets the scale, and the others show how good it is: Brembo's are drawn to scale within 0.4 mm. So its unprinted chamfers, grooves, and hole places are usable too.
- **A plate with holes**: `kit.drilled` cuts real ones, also with steps and chamfers, and leaves its rim open for `revolve`. No dark dots laid on top.
- **`lathe` is open at the bottom, so `cast` can't cut with it.** Holes just don't appear. Use a closed `revolve`.
- **One failing shape at a time.** Before the first full build of a big assembly, call every drawing function once in a loop with `kit.cast` switched off, and print all that fail. That's two seconds against fifteen per try.
- **`MEANT` that's too wide hides everything.** Two names that both start with the assembly's own match each other, and `--clash` then says that all is fine. Name pairs, and look at the first run without any.
- **`cast` keeps thin walls only above three voxels**, and what's left standing between two cuts disappears without a word. Look at a cut view.
- **Guessing why `slab` fails.** It now says where a hole crosses the outline: usually the bevel made both grow into each other.

- **A sharp scan of others is best read through straight views with a grid.** Turn it into the part's own frame, draw it from six sides at 3 px per mm, and read places and diameters off the pictures: `imports/views.py`.
- **Two photos of the same place, each with a fitted camera, give a place without any fit**: `node blender/rays.mjs`. One pixel in each, and it says where they meet, and how far apart they pass. With one photo, give a plane.
- **A closed box that opens needs an inner wall**: `inside_out` in `blender/bay.py`. And shrink a polygon before you round its corners: the other way around, small radii fold over and the wall tears.
- **Assemblies that are fine alone can still run through each other.** A review found eight hoses in the radiator's fan and its frame, a coolant loop that ended 50 mm from its port, and a pump inside the block, all in assemblies whose own checks were green. What they teach:
- **Something new between things that are there? Draw a cut first**: `blender/slice.mjs`. Beam, meter, and airbag left three gaps for the air ducts, and one picture showed all of them.
- **Boxes with rooms inside, such as a heater's case**: draw each wall as a line from the side and extrude it across (`strip` in `assemblies/climate-cabin/build.py`), with two plates at the ends. Openings are gaps between two lines.
    - **An exception for "everything" hides everything.** Name what a hose is pushed onto (`PORTS`, and pairs in `MEANT`). Rules: `blender/meant.py`.
    - **Give a hose a real way**: `node blender/route.mjs` finds one from port to port. A straight guess between two ends goes through whatever is there.
    - **Cables, and boxes without a known place**: `blender/room.py`. Write a plan with the places that a source gives, and let it find the ways between them. Say that those are guesses. A tool that names what's nearest to a place saves most looks at pictures.
    - **Both ends need a port that's drawn.** No port in the neighbor's drawing? Look at the neighbor's catalog page: the transaxle's showed four pipes and a hose that nobody had.
    - **Decide by the sources which part gives way**, never by which is easier to move. A measured part stays, and one by eye moves. When both are measured, leave it, and write into `overlaps.json` by how much and why.
    - **An overlap is often a shape that's too simple**: a solid head cover around a chain, a flat tray over a strut tower, a wall without its opening. Photos of the used part settled each.
    - **Published sizes have to be in the drawing, too.** The drive shafts' seals had their bores in their part numbers, and 36 mm in the drawing.

## Photos

- **Read points off `blender/grid.sh photo.jpg left top width height out.png`**: a piece enlarged under a grid with the photo's own pixels. Good to about one pixel.
- **A fitted camera that others made** needs no points: `FIXED` in `photos.mjs` and `--draw` (see `assemblies/exhaust/photos.mjs`). It shows at a glance whether a whole assembly sits right.
- **Shops for used parts are the best source for castings**: one part, four sides, one phone, one place, listed by Toyota number. Makers' shop photos have good light, and often only one side. Forums show what's inside.
- **Photos that look along a straight line need `roll`** when the part lies on its side. Pick the frame so that no camera looks up or down its Z: a caliper's Z is its pads' long side.
- **A smooth shape without points: fit its outlines.** Loose parts in shops' photos and the part on the car, all at once, with the cameras unknown: `assemblies/door-mirrors/fit/fit.py`. An outline has to touch the skin, and the skin may not have dents, or it comes out crumpled where no outline runs. Tell it one published size, and look for one it wasn't told: the glass's proportion came out right.
- **Leave `eye` out**: `photos.mjs` finds by itself where a photo was taken from. Eight photos of a knuckle, lying every which way, took three seconds and no thinking.
- **A JPEG straight from a camera says its lens** (`magick identify -format '%[EXIF:FocalLength]'`), which fixes what a flat scene can't.
- **A circle's edge is a bad point**: chamfers move it by 2 mm. Take the middles of holes.
- **One phone, one `lens`**: give it to all its photos. Without that, distances along the view were off by 30 to 60 mm in the calipers, with a fine-looking miss of 7 px.
- **Tell it what neighbors allow**: `[guess, within]` in `SIZES`. A disc's thickness and two pads say where a caliper's plates can be, to 5 mm.
- **A part that slides may sit elsewhere in each photo.** Fit it, then move it to where its neighbors hold it, and say so.
- **Put photos of the car and photos of its loose parts into one fit.** Each has its own camera, and all share the car's coordinates. What's a few mm sure on the loose part then holds the few points that show in the car. For the wipers it took the error along the car from 40 mm to 9.
- **A straight photo of a whole door or lid needs no points of its own**: fit its camera to the body's known lines (five or six corners), then send each pixel onto the skin, as deep as you believe. `assemblies/doors/fit/places.py` read 40 places off two photos that way, ± 15 mm.
- **Check that a shop's part is this car's before you measure it**: 67002-47040 is a front door of the second Prius. The outline over the body's own lines shows it at once.
- **Published lengths can place what no photo shows.** The struts' two lengths and the balls' rough places left one spot for the tailgate's hinge. Try your guesses in a loop of ten lines before you draw.
- **Look for something to check that you didn't tell it**: left and right ends that should mirror, or a linkage that should be straight when parked. Say it in the assembly's `CLAUDE.md`.
- **Swedish shops lay a ruler marked CABAS beside the part**: its pattern repeats every 100 mm.
- **A thing lying upside down needs its own thinking**: which way does the camera look, and is left still left? The wiper linkage first came out with its motor on the wrong side.
- **Use at least three**: one from each side, and one from a corner above. The corner one gives the width and the height. How sure the battery's sizes got, in mm: one side photo: height ±15, width ±9. Two opposite sides: ±11 and ±7. All three: ±10 and ±5. (A corner photo alone: height ±37.)
- Then add ones for looks: open, from the rear, a detail. They need no points.
- **8 to 11 points per photo**, spread out, and on **different planes**: flange holes beside the wall, both edges of the lid. Hole centers and sharp corners are good; the edge of a bend is good to 10 mm at best.
- **One published size sets the scale.** Without one, all sizes are only proportions.
- Points read by eye miss by about 10 pixels of 1,600. More photos help more than more careful reading. **Look at the worst points that it prints**: a big miss is a misread point, or a shape that you understood wrong.
- Draw the size you believe, not the fitted one, when they agree within the error. Published beats measured, and measured beats guessed.
- **Only our numbers go in git.** No photo of others, no drawing of Toyota's, no tracing as a texture, no text copied from a label. Pictures that `--draw` makes contain the photos: they stay in `private/`.

- **The cabin has fitted cameras**: `uv run assemblies/dashboard/fit/place.py` turns pixels of Toyota UK's photos into places, and places into pixels. **Its trick for a car with the wheel on the other side: mirror the photo.** Press photos often keep their lens in the file, which is worth more than ten points.
- **A face with a known profile needs only one photo**: put the ray through it (`place.py '… stack'`). That gave the center stack's 40 outlines in one go.

## Molded trim

- **Black plastic in a press photo shows all its shape once it's brightened**: `magick photo.jpg -level 0,45% -gamma 1.6`. The door's lining, the seat's side cover, and the rear step came off one such photo that had looked black.
- **A panel with many fields is one height over a plane** (`Face` in `assemblies/doors/linings.py`): outlines in a photo's pixels, `ramp` for edges with small round ends, and the most that sticks out wins. A `smoothstep` edge looks melted, and a sum of steps gets bumps where two meet. Follow no metal behind it, only stay before it.
- **Which field stands before which**: let TripoSG make a shape of a straight photo, and read heights off it. Two photos of the same part disagreed by a factor of two in depth, and agreed in the order.
- **Color each part differently in one picture** to see what a gap or a light patch is. It took a minute to find four holes around the console that way.

`blender/cabin.py`, on top of `relief.py`: **draw one surface through profiles (`Surf`), and cut all panels out of it as outlines** (`panel`). They're flush, their gaps are even, and wells, holes, clips, and letters are one argument each. A surface that bends past upright needs `wraps=True`, or its sheet tears there. A better profile moves everything that lies in it. `button`, `knob`, `text`, and `stitches` sit on `face.on(x, height)`.

## Seats, belts, and cloth

`blender/seats.py`, on top of `kit.py`:

- **`Pad`: upholstery as it's sewn.** Lines for front, rear, and width, then seams along it, creases across it, bolsters, and a relief for its rear. The mesh follows the seams, so a valley is as sharp as in leather with few triangles. `double` and `dress` sew every stitch as a shape of its own. **Stitches go beside the seam along the face**: moved sideways in space they sink into the valley's flank.
- **`worn`: a belt that one pulls.** Its two lengths are skins between a guide, the tongue, and the lower end, so they reach wherever the tongue goes. A skin whose end turns bows out in its middle, by about a quarter of its length times the turn: that lays the lap belt over thighs. `node blender/belts.mjs` writes joints and couplings.
- **Mirrored skins need mirrored ends**: both sides share one mesh with its weights, so `mirrored` turns `along` around too. Without that, the left belt followed the right one's ends.
- **Joints inside a slanted `mount-` node** have its axes. Give each moving child a `mount-` of its own, with the axis as its x.
- **`cross.mjs` alone looks only at the engine bay.** For the cabin: `--only front-seats --with load-floor,console,body-shell,wiring,…`. The first run found two reels inside the rear doors.

## Blender, or our own math?

- **Let Blender do**: beveled boxes, triangulating any outline with holes, normals per corner, the tree of nodes with shared meshes, and the glTF export.
- **Our own math is better for**: pressed sheets (`sheet`: points only where the metal bends), cables, hoses, and turned parts (`tube`, `loft`, `lathe`). A subdivided mesh from Blender would spend triangles on flat steel too.
- **Inner frames, linings, and whatever follows a painted skin from behind**: `blender/relief.py`. A sheet's depth is a sum of `Step`s, each a closed outline with a slope, so a rim, a shelf, a bowl, or a bead is one line. `calm` takes the waves out of an outline that was moved far into itself.
- **Castings**: Blender's voxel remesh does what we can't, in `kit.cast`. Its edges are off by 1 to 2 mm, so draw machined faces, seats, and threads separately, with `revolve` and `fastener`.
- **Painted panels: neither. Fit a skin, then cut panels out of it.** See "Smooth panels" below.
- **Never save a .blend by hand.** The script is the model, and it must give the same bytes every time.

## Smooth panels

Black paint shows a dent of 1 mm. We tried two ways on the hood, and judged them by stripes that the surface mirrors (`zebra: true` in a shot):

- **Blender's subdivision surface** on a cage of 7 x 7 points from the panel's edges: smooth, but it rounds off corners and misses its own edges by up to 13 mm, its stripes swirl near corners, and two panels made this way don't meet in one curve.
- **A fitted skin: this one.** One B-spline surface with a knot every 14 mm, which passes near all known lines and changes its curvature as little as possible (`assemblies/body/fit/surface.py`, 3 seconds). It hits the hood's edges within 0.4 mm, and its stripes flow. Fenders, doors, and bumpers are cut out of one skin, so a reflection runs across the gaps.

**A skin that hits all its lines can still be a balloon**: photos from similar angles say nothing about depth. Get a second source for depth, draw cross sections, and read [what went wrong with the body](../assemblies/body/CLAUDE.md) first.

What makes it work:

- **Give each line its error in depth** (`depth_error`). A line that all photos see from the same side is sharp across and off by 2 cm in depth. Taken at its word, it dents the skin.
- **With a mesh to go by, no line may pull at the skin**: lines that each miss by 3 to 10 mm fold it. [The body's page](../assemblies/body/CLAUDE.md) says how it's done now, and `blender/waves.mjs` finds waves.
- **Too stiff misses the lines, too soft ripples.** Look at the zebra from two corners, and take the stiffest one whose edges still lie on the photos.
- **Then move the lines onto the skin along the cameras' view** (`laid`), or gaps shift by as much as the skin is off.
- **A fold** is a line where bending costs nothing (`crease`).
- **Normals come from the formula** (`blender/skin.py`), never from triangles, and need 12 bits in the file: 8 show as steps. `pack.mjs` does that for paint and glass.
- `panel()` in `blender/skin.py` cuts a piece with even gaps, rolled edges, and a folded hem. `press` and `dent` make bowls and recesses in it.
- **`blender/sweep.py`** opens doors and lids and finds what they cut through. Run it over all steps, never at a few poses: the tailgate's spoiler cut the roof only past 80 degrees. `clash.py` can't: a sheet has no inside. **Look at the first two degrees**: a door's edge hits its neighbor there, when its folded hem is deeper than the door has moved out.
- **Blender can't do class-A surfacing by hand, but it isn't needed**: it only draws what the fit made.

## Size: no budgets

**We build one model, in full detail, once** (David, 2026-12-30). Never cut detail, and never build a part twice, to make a file smaller. What the files weigh today, and how to test on a phone: [factory.md](factory.md), "Size".

What costs no detail, so do it:

- **Bolts from the shared library**: an empty node made by `kit.standard`, with the id of a shape in `assemblies/hardware`. The battery still has its own, merged into its parts, so no guide can have someone undo them.
- **One mesh for equal pieces** (`mesh_of`, then `node(…, mesh=…)`).
- **Merge what never comes apart and never moves**, and use few materials: each node costs one draw per material.
- **No triangles where nothing bends.** A flat sheet needs none in its middle, and nobody sees what's inside a closed casting.

## Moving parts

This should end up as a working car. So:

- **Every component that moves by itself is its own node**, and never merged into its neighbor, however small. What moves along with it is its child. What moves two ways is two nodes, one inside the other: the plug's lever turns within the plug, which pulls out.
- **The node's origin lies on the real pivot**: the hinge line, the shaft's axis, or for something that slides, a place on its guide. Not the middle of the mesh.
- **At rest it isn't rotated**, and its axis is one of its own x, y, or z. When the real axis is slanted, put a turned parent node above it, `mount-<name>`, which never moves.
- **A moving node holds no mesh.** Its shape is in the child `look-<name>`. Packing moves and scales nodes that have a mesh, which would take the origin off the pivot.
- **How it's drawn in the file is position 0.** Right hand rule: turning around +x lifts what points to the rear, and lowers what points to the front.
- **The motion itself (kind, axis, limits) is only in the parts list**, linked by the node's name. So are couplings, as entries of their own: linear, crank-slider, planetary, or a table of points. See [format.md](format.md), "Motion" and "Couplings". Not in the .glb's extras, and not in `build.py`: two places would drift apart.
- **`extras.out` is no motion.** It's the way a part goes in an exploded view, where all come apart at once. How one really comes off for maintenance is `removal` in the parts list.
- **What wears gets thinner**: a joint of the kind `shrink`, on a node of its own whose origin is on the side that stays. The brake pads' linings have it, coupled to the pads.
- **Askew axes**: `node('mount-x', …, aim=direction)` turns a parent so that its +x is the axis. Below it, places are still given in the assembly's frame.
- **What comes off when**: `takeOff: ['front-caliper']` in a shot reads `removal` in the parts list, so the pictures test that too.
- **Name only what's turned**: `joints: { 'crankshaft-turn': 90 }` in a shot moves all that's coupled to it. The rules are in `blender/couplings.mjs`.
- **Gears**: `blender/gears.py` draws involute teeth and says how the next gear has to stand to mesh. Start with the shaft distance and the teeth, take a standard module along the tooth, and let the helix fill the rest. Teeth that don't fit show up as overlaps of 1 mm and more, so a clash of 0.05 mm is a real test.
- **Cams, chains, linkages: work them out in a small file without Blender** (`assemblies/engine-core/train.py`), and let the drawing, the parts list, and the test all read it. Then a cam touches its roller by construction, and one changed number moves everything.
- **Whole cycles**: name them in the build's `CYCLES`, and run `make.sh <assembly> --cycles 0.2`. Steps of 10 degrees over two turns of the engine take two minutes.
- **A linkage with two inputs**, such as steering and a bump: put all pivots into one `points.json`, solve it with a small script, and write `grid` couplings from there. `assemblies/steering-and-suspension/linkage.mjs` does it for a strut, with Newton's method in 25 lines. **Do that before drawing**: it takes minutes, and it shows whether the pivots can be right, by numbers that are published for the whole car. Then a test carries each joint's place along both of its sides, by the poses that apps use, and they have to meet.
- **Hoses and cables between body and wheel**: `kit.flex` too, with one end on a node that `joins.json` hangs onto the knuckle or the axle. Put that node, and what the body keeps, into one group per corner, and join the group to the suspension's side node: then `addRight` mirrors both, with their skins.
- **Boots, springs, and beams**: `kit.flex` between two nodes. They're skins, so nothing has to be coupled.
- **Try whole cycles, never only the ends**: `CYCLES` in a `build.py`. The stabilizer bar went through the tie rod only at full lock with the wheel hanging.
- **A pivot from one photo is a guess about depth.** What moves there tells you: the rack's end couldn't be where we had put it, because it would have hit its own pinion at full lock.
- **Several bars that move together**: compute them from their lengths, write the angles as `table` couplings by script, and let the test hold both to each other. `assemblies/spark-plug-area/linkage.mjs` does it for four bars and a crank.
- **Things that fold: start from the folded state.** It says more than the open one: a seatback that lies level with the floor fixes its hinge's height by its thickness, and shows at once that the cushion has to get out of the way.
- **Four bars whose pins nobody publishes: search, don't guess.** Of the pins that looked right for the third row's cushion, most lock halfway or leave one end up. A loop over some thousand sets, with "never locks" and "drops enough at both ends" as the test, took a second. Say that the pins are guesses.
- **Published lengths can place a thing better than a drawing.** The rescue sheet gives seats to 45 mm, and the load space's three lengths to about 10.
- **A whole slanted unit**: turn one `mount-` node so that its y is the way out, as `mount()` in `assemblies/spark-plug-area/build.py` does. Below it all bolts, coils, and shafts have the axis `[0, 1, 0]`, and library shapes stand right.
- **Test each one**: `badJoints(nodes)` from `gltf.mjs` finds a mesh, a rotation, or a slanted axis; check the origin on its pin and the parent yourself (see the battery's test). **Draw each at both ends of its travel**, with `joints: { '<joint id>': 95 }` in `shots.mjs`, which takes the axis from the parts list, and look for parts that cut through each other.

## Left and right

- **Only the left side is in the file.** Which part is mirrored and which is the same one turned around is in the catalog: two part numbers or one.
- An app makes the right side from it, by `blender/right.mjs`: it mirrors the corner, and what carries `extras.same` flips back. So a wheel stays the same wheel, and right-hand threads stay right-handed. Its joints have states of their own, `…@right`, and parts that only one side has carry `extras.side`.

## Cut open

- `cut: [{ nodes: [...], away: [[x, y, z, d], …] }]` in a shot takes away what's in front of all those planes, and paints cut metal in one color. One plane halves it, two take out a quarter.
- **Cut metal that fills a hollow space** means a skin that looks the wrong way or isn't closed: the oil pan's inside, once.
- An assembly that needs its neighbor in the picture has a `joins.json`, and the shot says `with: ['transaxle']`.
- **An assembly can also hang itself on another one**: `joins.json` in `assemblies/doors` says `"body": { "doors-on-front-door-left": "front-door-left" }`, with its own node first. So insides can be built while someone else works on what carries them.

## Does it hold water?

`blender/make.sh <assembly> --leaks` fills the rooms that a fluid runs through with small cubes, and sees where they get. **Run it whenever you change something that holds a fluid or air**, and look for your parts in [leaks.md](leaks.md), which it writes: what's blocked, in order of use, what leaks, and how much fits in beside what Toyota says. All systems together take 40 seconds. `--changed` tests only what changed since its last run, and `parts check` asks for that.

- **Built a new room or port?** Add its place to `blender/leak-systems.mjs`, and a link from the place before it. Moved a part? The test says when a place isn't in its part any more.
- **A room needs an inner wall.** A closed skin counts as solid metal, except for see-through tanks (`plastic-tank`) and what `skins` names.
- **Draw it hollow from the start: `vessel` with `neck`s in `blender/bay.py`.** A `spout` put onto a closed tank stays shut behind its pipe end. Hoses are hollow by themselves.
- **A hose's bore must be 0.4 to 1 mm less than the pipe it's pushed onto**, or there's a slit around it: a round bore has flat sides in the model. Keep the hose straight for as long as the pipe is in it, or the pipe's end pokes through its wall.
- **Rough castings don't seal against flat covers.** The real ones have a bead of liquid gasket there, so draw it, some mm into both.
- **An open ring from `loft` around a tank** (a weld, a rib) makes the test see a solid plate across it. Close it by its first outline again.
- **Shrink an outline before you round its corners**, for a tank's inner wall too, and keep its lid flat: a bent lid is cut into other triangles outside than inside, and they cross.
- **"Connected" isn't "flows"**: two rooms can be one through the wrong end of a loop. `flow` in `blender/leak-systems.mjs` pushes the fluid out of the pump, shuts the pump's inlet with a ball (`gates`), and the test lists what's never reached. That found four blocked ways in loops whose steps were all "open".
- **A cut that comes after opens your pipe again**: the chains' room took the wall off an oil way that was cast with it. Set such a pipe in after the `cast`, with `carve`.
- **Ways narrower than the cubes** (a radiator's tubes, oil ways) go into `narrow` in `blender/leak-systems.mjs`, with a line along their middle. They're looked at with small cubes, and then opened for the rest of the test.
- **A new system's first run lists holes, not where they lead out.** Take the shortest way from the room to the air outside, and look where it crosses the wall: a dozen lines on top of `gridOf`. The transaxle's case had eight holes, found one after the other in half an hour. Then draw a cut there (`slice.mjs`).
- **Two castings need liquid gasket between them**: a bead around every room that crosses the seam, made from the same list of rooms, 5 mm wider (`case` in `assemblies/transaxle/build.py`).
- **Lines that are pushed onto each other**: cut a line in two with both ends straight (`joined` in `assemblies/fuel/build.py`). Two splines that only share a point meet at an angle, and one's wall closes the other. The builds write the middles of lines into `ways.json`, from the very points that they draw.
- **What the files have on the left only**: name it in `mirrored`, and the test and its films get the right one too.
- **It finds casting faults that no picture shows.** `cast` loses thin walls without a word, and the fluid comes out there.
- **It lists what's drawn inside out.** `loft` picks its direction by the first ring, so a hose that starts at the inside of its end looks inward all over, and apps show its far side.
- **`! A tube of 24 mm folds at …` in a build's log** means that a hose turns tighter than its own radius: its wall crosses itself there, and such places leak or not by chance. Give the bend more room. That one line finds most hose leaks before the test runs.
- **Two flanges face to face need their seal drawn**: foam between an air duct's rim and the box, a stub that reaches into both ends of a pipe union.
- **What it can't see**: a gap narrower than one of its cubes (1.25 to 2.5 mm by system). At joints of two parts it looks again with cubes a fifth as big, but only at up to 40 spots per room, so a slit under 0.5 mm stays hidden. A fluid counts as able to pass anything wider, though a real one would be held back by a seal that isn't drawn.
- **A hole's width** is good to half a cube. The place is where the way out is narrowest, so for a crack between two rooms it's in the wall, and not where one would see it drip.
- **It fills, and doesn't flow**: no pressure, no speed, no air bubbles that move. With `--fill 0.3 --tilt 10,0` it shows where the surface stands when the car's nose is up by 10 degrees. `--video` films it for people, into `private/videos/`, about ten seconds of work each, and `--public` does it with captions in Hungarian, for posts. The films of a system with a `flow` follow the fluid from its pump on.

## Where does rain go?

`node blender/rain.mjs` rains on the closed car, pours water into the doors' window slots, and lets the evaporator drip, all in 75 seconds. [rain.md](rain.md) says where water stands, gets in, and runs out. **Look there when you build a door, lid, trim around a window, or tray**: one test alone (`rain.mjs front-door-slot`) takes 7 seconds.

- **How it counts**: the leak test's cubes, with water that falls, spreads on what it lands on, fills a hollow to its rim, and spills there. It never climbs, and it never runs dry. So it says where water can get, and not how much of it.
- **Where it stands is where a drain belongs.** The test then opens a hole of 10 mm in the lowest place, and says what's left.
- **Gaps under one cube are closed** (2 to 8 mm by test). The front door's lower seam is 2 to 4 mm wide: with cubes of 2 mm it's open, and with 4 mm the door fills up.
- **What it can't see**: water that clings to an overhang, wind that blows it upward, and seals that press harder than drawn.
- **It spreads sideways on a slope** within one row of cubes, so a wet place may be a hand's width from the real one.
- **A new place**: add it to `blender/rain-systems.mjs`, with a box, what to pour onto, and boxes that have to stay dry. Moved the glass or the skin? It says when there's nothing to pour onto.

## Does it weigh what it should?

`node blender/weigh.mjs` weighs the whole car in half a minute. It writes [weights.md](weights.md) (a budget by system, what's off from a published weight, what's drawn solid) and `parts/generated/masses.json` ([format.md](format.md), "Masses"). **Look for your parts there after a build**: a muffler of 35 kg is a solid one. `--part front-hub` shows one part, body by body, and `--last --part …` the same from the last run, at once.

- **How it counts**: a closed body has a volume, and that times the density of its material is its weight. An open sheet has none, so it gets its area times a usual wall (`blender/weights.json`: 0.7 mm for painted steel, 2.2 to 2.8 mm for plastic). One with its back drawn too, even as a body of its own, gets that thickness, once. A body with one small opening counts as closed, one with two as a tube without thickness.
- **How sure**: a closed part is as good as its shape, within a few percent. An open sheet is ± 30%, since we chose its wall. Two bodies that overlap within one part count twice there.
- **What's printed or painted on a part** (letters on a tire, the black rim of a window) needs a rule in `weights.json`: `coats`, or `wall` 0. Without one, the letters of four tires weighed 54 kg.
- **`paint-black` counts as steel.** Black paint on plastic, foam, or rubber needs a rule in `parts` there, or a material of its own.
- **A published weight** comes from makers and shops by Toyota number (`published` in `blender/weights.json`). Makers agree within 5 to 10%.
- **`go run ./cmd/source weights` asks toyotapartsdeal.com for each of our numbers**: 9 of 10 pages say a weight. **It has the box in it.** Under 1 kg it only says what the part weighs at most (a valve's seat of 5 g comes as 180 g), above that it's 0 to 25% high. Some are plainly wrong (a fan of 6.2 kg, a front hub of 0.64). So where the shop and we differ more than 2.5 times, it's listed, and nobody wins.
- **Without a published weight**, `blender/sane.mjs` says what can't be right: a wall that nobody makes, a trim of steel, or far off others of its kind, material, and size. `parts check` prints the worst, and never fails over it.
- **Never thin a wall or change a density to hit a weight.** A wrong weight says to look for a room, a wall, a material, or a size that you got wrong.
- **A block that nobody opens** (a motor, a computer) may stay solid. Then its weight here means nothing, and a published one has to say it.
- **A new material needs a density** in `weights.json`. `parts check` fails without one.

## Does it balance?

`node blender/balance.mjs` (35 seconds) puts the weights where the parts are, and writes [balance.md](balance.md): the share on the front wheels, springs at rest, and whether the tailgate stays up.

- **How sure**: the wheels' share is good to 2 or 3 points, since a fifth of the car isn't modeled. The springs' lengths are good to 15 to 25 mm, since nobody says how many of their turns work. The tailgate's weight is ± 25%, and its struts' ends are ± 20 to 30 mm.
- **The struts' 555 N is what they push when stretched out.** We let them push 30% more when closed, which is usual and not published.
- **A lid's weight has to include what hangs on it**: glass, lining, and lock are in files of their own.

`node blender/small-tests.mjs` (5 seconds) writes [small-tests.md](small-tests.md): what stands in front of the radiators, and chains against their links.

`node blender/physics-films.mjs door-rain tailgate` films two of these tests for people, in English and Hungarian, into `private/videos/`, half a minute each. When a builder fixes the door's drains, that film says that its story is over.

**More tests worth having**, by what they'd find for the work:

1. Way of each seat belt, from its reel over the guide to the buckle, against a usual length of 3 to 3.5 m: a morning. Finds guides and reels in the wrong place.
2. Sight: what the driver sees through glass and mirrors, against the lines in the owner's manual: half a day. Finds seats, pillars, and mirrors that are off.
3. Hands and tools: is there room for a socket on each bolt, in the order of `removal`? A day. Finds bolts that nobody could reach, and explains many holes.
4. Heat: what's near the exhaust without a shield, by distance and sight: half a day. Explains shields. Real temperatures need a source each.
5. Air through the ducts: the narrowest place of each: half a day, on top of the leak test. Real flow is weeks of work.
6. Stiffness of a bead in a sheet: a day for one flat plate with a small solver. Explains beads well, and finds few mistakes.
7. Crash or noise: no. We don't know the steel.

## What to check in the renders

- Closed, from three corners: slits, things that poke through, edges that float.
- Straight from the side and from above: proportions, and shading that isn't even on flat metal.
- Open: is each part held by something? What's never seen can go.
- Exploded: is each part whole from all sides, and named right?
- One at a phone's size: is it clear what it is?
- Over the photos: outline first, then the bolts, then the pressed fields.
