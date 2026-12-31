# From nothing to a finished assembly

The guide for whoever builds the next one. **You make it better before you finish**: write down what worked, what wasted time, and which sources were good. Rewrite and prune, since it's a guide and never a log. Whatever you did twice becomes a tool.

## How far to go with a part

David's rule:

1. **Where a standard or published sizes exist, go for `exact` or `sized` right away.**
2. **The rest gets one version, whose sizes nobody polishes by eye.** But details that every real part of its kind has are part of that first version, and they come from the library, in one line each: ribs of a sleeve, clamps, clips, beads, welds, marked bolts. [looks.md](looks.md).
3. **Replace it only when there's a real source.** Nobody will scan or measure a part, so don't plan on it. A swapped shape keeps the part's id, node name, pivot, motion, and place.

Bolts, nuts, clips, and seals may already have a shape: `go run ./cmd/factory shapes -why`, and [factory.md](factory.md). Use it by its id, and don't draw your own.

## Steps

1. **Note the numbers**: `go run ./cmd/parts status`. You report them again at the end, **the honest one first**: how many have a shape of their own at a place with a reason. What's in the model "somewhere" comes after it, with how many are guessed, only where there was room, or share a shape.
2. **Pick the assembly** in `parts/`. `go run ./cmd/parts status -missing engine` lists a system's named parts without a place, with their numbers. One that needs no shape gets its reason in `internal/partslist/no-model.txt`. `skeleton` means that nobody wrote its parts down yet.
3. **Read why it's built the way it is**: `why/<system>/<assembly>.md`, and `go run ./cmd/parts why -missing <assembly>` for the features that our model still lacks. A new assembly gets its page now: the idea behind it, how it compares with an ordinary car, and a line per part. `check` asks for it.
4. **Get its catalog pages**: `go run ./cmd/parts import -details-for 4705 -drawings-for 4705`. The first reads the notes (options and sizes), the second puts the drawings into `private/drawings/`. Pages on disk aren't fetched again.
5. **Look at the drawings before writing anything.** They show what goes where, how many (`(4)` after a number), what's new each time (a black dot), and what changed in which month. The lists have none of that.
6. **List the parts**: `go run ./cmd/parts query -section 4705`, then write them into `parts/<system>.json` by [format.md](format.md). One entry for a left and a right part, with both `catalog_groups`. Our own names, and only parts that get modeled: no kits, no labels.
7. **Collect sizes**: by part number in [part-sizes.md](part-sizes.md), from documents in [measurements/](measurements/) and [sources.md](sources.md), and for bolts in [fasteners.md](fasteners.md). When sources disagree, keep both, and say which one you build with.
8. **Write down motion and removal**: what moves against what, around which axis, how far, and what drives it. Then what comes off first, and which bolts hold it.
9. **`go run ./cmd/parts check`**, then commit, before you model. Changed the list by script? `go run ./cmd/parts fmt parts/<system>.json` lays it out as before.
10. **Place it by [the frame](../frame/CLAUDE.md)**: `go run ./cmd/frame list <region>`. Add the points you need, and better ones that you find. Then **model it** by [modeling.md](modeling.md). Set `nodes`, an honest `accuracy`, and the `place`: how you know where it sits ([format.md](format.md), "Part"). `room`, `guess`, and `unknown` are fine answers, and don't count.
11. **How real does it look?** `go run ./cmd/parts looks <assembly>` lists what your parts lack, and `node blender/look.mjs <assembly>` puts photos beside them. [looks.md](looks.md). What to redo first on the whole car: [redo.md](redo.md).
12. **`node blender/cross.mjs`** has to end with 0. Then **`check` and `status` again**, `pnpm -C web progress` when they changed (the site shows them, and can't count by itself), commit, push, and report the numbers before and after, the honest one first.
    - **`pnpm -C web lab`** runs the rain and leak tests for the site's lab on this laptop, and `web/recorded/` goes into the commit. It takes about a minute, or a second when nothing that they depend on changed. Once at the end is enough, not for each commit: without it the site still deploys, and its lab says that the results are from an older version of the model.
    - **`pnpm -C web words`** lists the new names and reasons that have no Hungarian yet. Write them into `web/words/names.json` and `reasons.json`, by `web/words/glossary.md`, and `pnpm -C web words prune` takes out the old ones. Without it, the Hungarian site shows them in English.
    - **`node blender/leaks.mjs --changed` before each push**, whatever you moved: 40 seconds for all loops, and a moment when nothing changed. It ends with 1 when a loop leaks or is blocked, also when the part belongs to a neighbor. `check` fails when a model was committed without it, or when it found a leak. `blender/leaks-seen.json` goes into the commit.
13. **After every two or three assemblies, a second agent reviews their looks**, one that built none of them: [looks.md](looks.md), "For the one who reviews". It writes its grades with `-by review`, and until then nothing counts as finished. Builders' own `good` was too high for three of 25 parts. Then run `node blender/seen.mjs`, so that the next one starts from what people see.
14. **Pictures or films made?** `pnpm -C web gallery` puts them into David's private gallery (https://prius.veszelovszki.com/gallery), with their time and versions: whatever is in `renders/` on `main`, and in `private/videos/`, `private/compare/`, and `private/posts/`. It takes seconds when little is new. A new folder in `private/compare/` gets a line in `private/gallery/texts.mjs`, or its files go by their names.

## Pictures of what's inside

**`node blender/explode.mjs door-mirror`** draws any part with all that hangs on it, or a whole assembly of the parts list: closed, a numbered list, and apart. Into `renders/exploded/`. The numbers follow `removal.after`, and pieces move along `removal.out` or their node's `out`, so a wrong order or a missing one shows here.

- `--from 28,14`: where one looks from, in degrees around from the car's front to its left, and up. `--with mirror-turn-signal`: a part from elsewhere in the list, too.
- `--beside photo.jpg --crop x,y,w,h --flip --said '…'` puts a photo above the closed one. That goes to `private/compare/exploded/`.
- It draws the pieces of one file, and what bends (`flex`) stays at its ends.

## What to watch for

- **Ask of each notch, bend, and hole in a photo what it's for, and write the answer down in `why/` while you build**, also when it's a guess or unknown. The answer often gives the shape: a glue track has to be flat and unbroken, a drain is at the lowest point, a bead ends before a bolt's seat. A part whose features you can explain rarely looks wrong.
- **What does a drawing's front arrow say?** Find it before you read left and right off a drawing. For the oil filter it settled that the can points to the car's left, and a photo from below agreed.
- **Look at the underbody photos first** for anything below the engine (`frame/underbody.mjs`): they corrected a radiator by 5 cm, and the oil filter by its whole side.
- **Used parts by number**: `docs/sources.md`, "Photos of parts". Of 37 numbers tried for the engine bay, 27 had photos. None had: the battery with its tray and bracket, the oil filter's bracket, and the radiator by this car's own number.

- **Which side of the axle, which way up?** The bleeder of a brake caliper is always on top, and a drawing's other parts tell its direction. The list had both calipers on the wrong side of their axle.
- **Repair guides count the American car's bolts.** Around the wipers, three counts differ. The drawing for this car wins.
- **A drawing of the whole car is a photo with a known camera**: `uv run blender/drawing.py`. One height or side from another source turns its pixels into places. It put the roof antenna 35 mm from where photos have it, and the cable under the floor on NHTSA's line. A box's symbol on the rescue sheet is worse.
- **Counts**: the catalog's pages have none, but a lookup by chassis number does (`cmd/epc`, [catalog-db.md](catalog-db.md)). One question for ten parts settles them in half a minute.
- **A number from memory is wrong.** `check` compares part numbers with the catalog, and caught one that looked right on the first day.
- **Guides on the web are about the American car or an older one.** The catalog's months and drawings, and Toyota UK's sheet of 2020, settle it. See [findings.md](findings.md), "About this car".
- **Shops list several versions for one car.** Match by the Toyota number, never by the car's name.
- **Check numbers against each other before you draw.** The engine's rod, block, roof, and valves came from four sources, and the compression that follows is Toyota's to 0.03. Two numbers that disagreed (which side the crank lies on, how far the engine leans) were each settled by a third thing that hangs on both: a drawing's section, the oil pan in a photo from below.
- **A shape by others can be right as a whole, and wrong in one place.** The Corolla's CAD has the block within 2 mm, and its plug wells don't stand where the bores are.
- **Search excerpts show numbers from sites we stay out of**, such as copies of repair manuals. Exclude those hosts in the query, and don't use what still shows up. Makers of rods, bearings, and chains give the same sizes.
- **A cable's published length is a measuring tape.** Lay its way by photos, add it up from the end that you know, and it says where the other end is. The parking brake's two rear cables have different lengths and different ways, and both ended within 10 mm of the same place.
- **The catalog's line diagrams** (brake tubes, hoses) say what connects to what, in which order, and with which clip. Never where. Photos from below do, for all that's under the floor.
- **Read what a photo collection already has before you search**: the shot of a cabin without its console was filed under the rear brakes, and shows where the parking brake's cable runs.
- **A test that repeats the build's own number proves nothing.** Compare with a source that the build doesn't use: a second photo, a published size of a neighbor, a count. If there's none, test how it works (the dipstick ends in the oil), or write no test.
- **Grade by what's drawn, and not by what's in the list**: a published free length doesn't make a built-in spring `sized`, and a box's size isn't the part's.
- **An owner's photo of the bay places what no other source does.** Fit its camera to ten things that the model has (ten lines of least squares, or `photos.mjs`), then read a place where the line of sight meets a known height. A thing of known length gives the height, too: the fuel rail did. Phones use very wide lenses up close, so leave the lens free.
- **A photo of a part with its neighbors still on it** beats a loose one: a used transaxle with both mounts settled their height and distance in one look.
- **Two things want the same place? Look for the one that nobody measured.** The brake pump was a guess of ± 150 mm, and stood where eight photos have the drive motor's cable. A recall's instructions had drawings of the pump in place.
- **Photos of a loose part place its neighbors**: fit it by what's known on it (the manifold by its ports, the transaxle by its bolts), and everything else on it follows. A good sign is something that the fit wasn't told: the throttle's nozzle stands in the gap between two pipes.
- **`unknown` is a result.** Write why, so nobody looks in the same place twice.
- **The catalog's "2017-12" is only its label**: it has changes up to 2021.
- **`applies` is worked out, not printed**: from months, conditions, and notes, in `internal/catalog/applies.go`. If a kind of note turns up often, teach it there.

## Several agents at once

- **Commit by path** (`git commit -- <paths>`), since others have changes in the same folder. One agent per file in `parts/`.
- **Only some entries of a shared file are yours?** `node cmd/commit-own.mjs message.txt --entries parts/couplings.json=your-id,… -- your/paths` commits those as they are on disk, and leaves what others have changed in the same file. It also leaves what others have staged alone.
- **In `parts/sources.json`, only add.** Others refer to what's there.
- **Someone else's entries in the same list?** `node blender/commit-own.mjs message.txt --own parts/couplings.json:third-seat- <your paths>` commits only yours, and leaves the rest as it is.
- `private/catalog.sqlite` is rebuilt as a whole. Only one `import` at a time.
- **Read a shared file right before you change it, and change only your lines.** Replacing a whole function that you had read an hour before threw away another agent's edit of 50 seconds earlier. `git status` on the file first: an `M` that isn't yours means someone is in it.
- **`ls` before you name a new tool.** One with the same name and job was there already.
- **The same Toyota number on another market's car** means that its photos are about your part. The American Prius v shares this car's manifold, both exhaust pipes, and the tank's heat shield.
