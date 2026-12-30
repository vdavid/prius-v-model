# The plan for a whole car

Written on 2026-12-30, with 81 of 1,883 named parts placed and 62 with only a shape. How a part gets made: [factory.md](factory.md). What a run does: [workflow.md](workflow.md).

**A run** is one agent on one assembly, from listing to commit. Estimates rest on two finished assemblies only, so expect them to be off by half. **They're runs, never hours.**

## What we aim for

- **About 1,680 of the 1,883 named parts, from about 1,300 shapes**, since right-hand parts are mirrored, plus the drawn fasteners where they're needed. Left out: 26 kits and tools, and most of the 204 welded sheets, which become one body shell with a few pieces that matter for maintenance.
- **Maintenance first**: 323 named parts are in sections that an owner opens. They come before everything that's only seen.
- **Grades by David's rule**: published sizes at once, one quick version for the rest, and no polishing. So most of the car ends up `rough` or `shaped`, and small standard parts `sized`.

## The order

1. **The frame (1 run, before all else).** One page with the hard points, in the car's axes, each with its error: hubs, strut tops, subframe, engine, transaxle, inverter, tank, seat rails, hinges. Every assembly starts from it, or else parallel agents build things that don't meet. The brakes and [engine-bay.md](measurements/engine-bay.md) give about half of it today.
2. **Tools that serve many parts (5 runs, in parallel)**: an app that loads by assembly, and a first test on the phone; a generator for boxes with plugs and feet (about 100 sealed units); connectors and springs; brackets from a short description; more clip and special bolt sizes from makers' lists.
3. **Maintenance (about 14 runs)**: coolant, oil and filter, intake, spark plugs, 12 V battery, inverter cooling, cabin filter, wipers and washers, lamps, under covers, brake lines and pedal.
4. **What moves (about 12)**: suspension, steering, drive shafts, engine inside, transaxle, doors, hood, tailgate, seats.
5. **What one sees (about 17)**: body panels and glass first, as one trial panel. Then bumpers, dashboard, console, trim, seats.
6. **The rest (about 12)**: exhaust, fuel, climate, wiring, computers, labels.

That's about 61 runs, and 15 for reviews and repairs.

## By system

- **engine**: 195 named parts, 13 assemblies, 9 runs
- **interior**: 360, 8 assemblies, 9 runs. Many are the same seat twice.
- **body**: 338, of which about 180 become the shell: 6 runs
- **electrics**: 200, 9 assemblies, 6 runs, once the box generator exists
- **doors**: 190, 5 assemblies, 4 runs. Front and rear share most kinds.
- **steering-and-suspension**: 104, 4 runs
- **drivetrain**: 113, 4 runs
- **climate**: 58, 3 runs
- **brakes-and-wheels**: 145, 73 placed. 2 runs for lines, pedal, and the skid control
- **fuel** 51, **lights** 54, **wipers-and-washers** 45: 2 runs each
- **hybrid-battery**: 17 (8 placed), and **labels-and-tools**: 1 run each

With the frame (1) and the tools (5), that's 61.

## Who can work at the same time

- **One agent per system**, since `parts/<system>.json` is one file. So at most 14 at once, and about six are sensible: more would ask the same shops and wait for each other.
- **A good first six, after the frame**: engine (coolant, oil, intake), drivetrain (inverter cooling, drive shafts), steering-and-suspension, wipers-and-washers, lights, electrics (12 V battery).
- **Shared files**: in `parts/sources.json` and `materials.json`, only add. `parts/couplings.json`, `blender/kit.py`, and `factory/facts.json` have one owner at a time: the lead. Others send what they need, or put a helper into their own `build.py` first.
- **Where two assemblies meet, the frame decides.** Whoever needs another point adds it there, with its source.
- One `import` at a time, and one `make.sh` per assembly.

## What raises accuracy the most

Best first, by how many parts it reaches. Prices were read on 2026-12-30.

1. **A day at Toyota's own site, 20 EUR** ([toyota-tech.eu](https://toyota-tech.eu/OnlineSubscriptions.aspx), eight for two hours). Body dimensions put the frame's points from centimeters to a few millimeters, so **every place in the car gets better**, and the 204 body parts get a source. Also torques and removal steps for all assemblies, and connector views. Do it once the frame's page exists, so the list of questions is complete.
2. **toyotaepc.com's offline catalog of this car, 19 USD once** ([pricing](https://toyotaepc.com/pricing)). By chassis number: quantities, and which parts fit. It would settle the 166 named parts that are open, and which of the 460 drawn fasteners this car has. **It has no sizes**, so no grade gets better. Whether its terms let agents read the file isn't checked.
3. **toyotaepc.com's repair manual for this car, 29 USD a year** (19 for a close match). Torques and steps, like in 1, without body dimensions as far as its page says. Only if 1 doesn't work out.
4. **Free: makers' lists.** Three shops' lists of clips gave 24 shapes in this run. Still open: 59 special bolts (90119), 49 (90105), 34 clips, and 29 nuts (90179), whose numbers give at most a diameter.
5. **Free: CAD files.** No source for Toyota's own parts. For standard ones, artxengr.com and whole-spec.com say that they need no account (search excerpts; licenses not read). Bearings are at TraceParts, which needs an account. They'd add real threads and corners to parts that are `sized` today: good looks, few parts, so not first.
6. **Free: photos of used parts by part number**, as for the brake calipers. That's what makes castings `shaped`.

## Questions for the day at Toyota's site

Add to this list while you work. Answers go into `measurements/`, in our own words, and nothing else is copied.

- Body dimensions: strut tops, front and rear subframe bolts, engine mounts, rear axle pivots and spring seats, seat rails, door hinges and strikers, hood and tailgate hinges, tank straps
- Suspension: travel, alignment, spring lengths. Steering: the rack's travel in mm
- Engine: rod length, valve sizes, chain and sprocket teeth, how far it leans
- Transaxle: final drive teeth. Inverter: height and mounting bolts
- Torques and one-time bolts for all assemblies in "Maintenance"
- Where the wiring runs, and which connector is where

## Risks

- **Parts that nobody can check.** `rough` at a guessed place looks as real as the rest. Apps have to show the grade.
- **`applies` is worked out**, and it changes: from 1,761 to 1,883 named parts in one day. So compare counts, never only percentages.
- **Estimates from two assemblies.** After the first six runs, correct this page.
