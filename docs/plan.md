# The plan for a whole car

Written on 2026-12-30, with 1,191 of 1,761 named parts in the model somewhere. What it is now, and how much of it holds: `go run ./cmd/parts status`. The runs below were estimated the same morning, with 81 placed. How a part gets made: [factory.md](factory.md). What a run does: [workflow.md](workflow.md).

**A run** is one agent on one assembly, from listing to commit. Estimates rest on two finished assemblies only, so expect them to be off by half. **They're runs, never hours.**

## What we aim for

- **About 1,730 of the 1,761 named parts, from about 1,300 shapes**, since right-hand parts are mirrored, plus the drawn fasteners where they're needed. Left out: 28 kits and tools. **149 welded sheets under the skin aren't in the total**: they never come apart, so they count as one part, the body shell ([factory.md](factory.md), "Body structure").
- **Maintenance first**: 323 named parts are in sections that an owner opens. They come before everything that's only seen.
- **Grades by David's rule**: published sizes at once, one quick version for the rest, and no polishing. So most of the car ends up `rough` or `shaped`, and small standard parts `sized`.

## The order

1. **The frame: done.** [frame/](../frame/CLAUDE.md) has the hard points in the car's axes, each with its error. Every assembly starts from it, or else parallel agents build things that don't meet. Weak or empty: pedals, exhaust, fuel tank, both batteries, seat bolts, and the heights under the car.
2. **Tools that serve many parts (5 runs, in parallel)**: an app that loads by assembly, and a first test on the phone; a generator for boxes with plugs and feet (about 100 sealed units); connectors and springs; brackets from a short description; more clip and special bolt sizes from makers' lists.
3. **Maintenance (about 14 runs)**. Done: spark plugs, and the rest of the engine bay in one long run (inverter, both coolant loops, intake, oil and filter, fuse box, brake and washer tanks, horns) with the 12 V battery. Open: cabin filter, wipers and washers, lamps, under covers, brake lines and pedal.
4. **What moves (about 12)**: doors, hood, tailgate. The seats, the engine's inside, the transaxle, steering, suspension, and drive shafts are done.
5. **What one sees (about 17)**: body panels, bumpers, glass, and lamps are done, in one run instead of about six. Then dashboard, console, and trim. All three rows of seats and the load floor took one run. Weatherstrips and door linings start from [the body's lines](../assemblies/body/shape.py).
6. **The rest (about 12)**: exhaust, fuel, climate, wiring, computers, labels.

That's about 61 runs, and 15 for reviews and repairs.

## By system

- **engine**: 195 named parts, 13 assemblies, 9 runs
- **interior**: 360, 8 assemblies. Seats, belts, and load floor are done; about 5 runs are left.
- **body**: 207, with the welded shell as one: 6 runs
- **electrics**: 200, 9 assemblies, 6 runs, once the box generator exists
- **doors**: 190, 5 assemblies, 4 runs. Front and rear share most kinds.
- **steering-and-suspension**: 104, 4 runs
- **drivetrain**: 113, 4 runs
- **climate**: 58, 3 runs
- **brakes-and-wheels**: 145, 73 placed. 2 runs for lines, pedal, and the skid control
- **fuel** 51, **lights** 54: 2 runs each
- **labels-and-tools**: 1 run. **hybrid-battery** and **wipers-and-washers** have all their named parts placed; what's guessed in them is in their folders' `CLAUDE.md`

With the frame (1) and the tools (5), that's 61.

## Who can work at the same time

- **One agent per system**, since `parts/<system>.json` is one file. So at most 14 at once, and about six are sensible: more would ask the same shops and wait for each other.
- **A good first six, after the frame**: engine (coolant, oil, intake), drivetrain (inverter cooling, drive shafts), steering-and-suspension, wipers-and-washers, lights, electrics (12 V battery).
- **Shared files**: in `parts/sources.json` and `materials.json`, only add. `parts/couplings.json`, `blender/kit.py`, and `factory/facts.json` have one owner at a time: the lead. Others send what they need, or put a helper into their own `build.py` first.
- **Where two assemblies meet, the frame decides.** Whoever needs another point adds it there, with its source.
- One `import` at a time, and one `make.sh` per assembly.

## What raises accuracy the most

Best first, by how many parts it reaches. Prices were read on 2026-12-30.

1. **A day at Toyota's own site, 20 EUR** ([toyota-tech.eu](https://toyota-tech.eu/OnlineSubscriptions.aspx), eight for two hours). Body dimensions would bring about 70 of the frame's 118 points from centimeters to 5 to 20 mm, and the body shell gets a source. Also torques and removal steps for all assemblies, and connector views. The prepared list: [questions-for-toyota-tech.md](questions-for-toyota-tech.md).
2. **toyotaepc.com's offline catalog of this car, 19 USD once** ([pricing](https://toyotaepc.com/pricing)). By chassis number: quantities, and which parts fit. It would settle the 166 named parts that are open, and which of the 460 drawn fasteners this car has. **It has no sizes**, so no grade gets better. Whether its terms let agents read the file isn't checked.
3. **toyotaepc.com's repair manual for this car, 29 USD a year** (19 for a close match). Torques and steps, like in 1, without body dimensions as far as its page says. Only if 1 doesn't work out.
4. **Free: makers' lists.** Three shops' lists of clips gave 24 shapes in this run. Still open: 59 special bolts (90119), 49 (90105), 34 clips, and 29 nuts (90179), whose numbers give at most a diameter.
5. **Free: CAD files and scans by others.** For private use, any we can get may be used, whatever its license, and stays out of git with a record of it: [imports.md](imports.md). One scan of the inverter gave all of its sizes, and a Corolla's CAD the engine's castings. For standard parts, artxengr.com and whole-spec.com say that they need no account (search excerpts). Bearings are at TraceParts, which needs one. Those would add real threads and corners to parts that are `sized` today: good looks, few parts, so not first.
6. **Free: photos of used parts by part number**, as for the brake calipers. That's what makes castings `shaped`.

## Questions for the day at Toyota's site

In [questions-for-toyota-tech.md](questions-for-toyota-tech.md), ranked by what they'd place. Add yours there while you work.

## Risks

- **Parts that nobody can check.** `rough` at a guessed place looks as real as the rest. Apps have to show the grade.
- **`applies` is worked out**, and it changes: by 122 named parts in one day. So compare counts, never only percentages.
- **Estimates from two assemblies.** After the first six runs, correct this page.

## Moving the models into the tree of `why/`

`assemblies/<assembly>/` shall become `assemblies/<system>/<assembly>/`, with the same systems as in `parts/` and `why/`. `details` and `hardware` go to `assemblies/shared/`.

- **The script is ready, and waits until nobody builds**: `node cmd/move-assemblies.mjs` says what it would do, and `--run` does it. It refuses when something isn't committed, and commits nothing itself.
- It changes about 160 files: paths from the root, steps such as `../../blender`, links in the docs, and code that finds a folder by name, which then asks `blender/homes.mjs` or `blender/homes.py`.
- **Tried on a copy on 2026-12-30**: the checks and tests end as before, no link in the docs breaks, and builds give the same files. It lists what it doesn't understand and then does nothing, so new code can't break without a word.
- **After it**: run the checks named on top of the script, change the two files in `private/` that it names, commit all at once, and tell every agent. Node names, part ids, and the names given to `make.sh` stay.
