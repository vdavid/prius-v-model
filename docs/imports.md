# Borrowed shapes

CAD files and scans by others, how they get into the model, and how the repo stays fit to publish.

## The rule (David, 2026-12-30)

- **This is for private use, so any shape we can get may be used**: also non-commercial ones, ones that may not be passed on, and ones without a clear license. Each has a record of its license, so that we know what to replace or ask for if the project is ever published.
- **A borrowed shape is a reference, and our own version is the goal.** Where a part matters, we build it again in full detail with our own `build.py`, from its dimensions and features. Never copy a mesh or trace it. `status` counts the parts that still need this.
- **Clean, and never thin out.** No triangle budget for these.

## Where things are

- **`private/imports/<source>-<name>/`**: others' files. **`private/models/<model>.glb`**: our models with borrowed shapes in them. Neither goes into git, since the history would be published along with the repo. **The exception**: a shape whose license lets everybody pass it on (`may_share: yes`, such as CC BY). It may be in our models, with credit in [CREDITS.md](../CREDITS.md).
- **What we fuse from sellers' photos and our own holes and sizes is ours, and in git**: `hybrid/made/` ([hybrid.md](hybrid.md)). Only the photos and the AI models' raw output stay in `private/`.
- **`imports/files.json`**, in git: a record per file: link, author, license as stated, whether it may be passed on (`yes`, `no`, `unclear`), whom to ask, dates, hash, what it shows, and why it isn't used.
- **`imports/shapes.json`**, in git: which node takes which piece, its `turn` and `move` (file's millimeters to the frame of the node in `in`), material, grade, what it was checked against, and `ours`: our own version is `none`, `simple`, or `full`.
- `go run ./cmd/parts check` compares both with the parts list, and refuses a committed .glb with a borrowed shape in it that may not be passed on, or that CREDITS.md doesn't name. A part whose only shape is borrowed has no `nodes` and stays `none` in `parts/`: the list says what's ours.

## Bringing one in

1. **Look at the site's terms first**, also about automated use. Download by hand, a file at a time, into its own new folder. Never run anything from it. Write its record.
2. **STEP**: `imports/step.sh <file.stp> <folder>` cuts it into pieces as STL, and lists each one's box and the diameters of its cylinders. Diameters and spacings are the quickest check against a known size.
3. **Check it before you believe it**: which part number is it, and is that ours? A known size, a photo of a used part with our number, and a second source for the scale. Being CAD says nothing: grade it by [format.md](format.md).
4. **Place it.** From sizes, when the file has clear axes. A scan goes onto another scan with `imports/fit.py`. It settles wrong when the target shows only one side: match a few bolts by hand and give that as `--start`. The engine bay's scan has its pose in `private/imports/bay-pose.json`.
5. **Add it to `shapes.json`**, then `imports/build.sh <model>`. The node keeps its name, pivot, joints, children, and place. `node --test blender/swap.test.mjs` holds that.
6. `check`, look at the result, commit the records.

`make.sh` builds ours, hybrid parts included. An app that wants the borrowed ones loads `private/models/` when it's there, and our own .glb when not.

**The STEP reader** is Open CASCADE, through CadQuery's `cadquery-ocp`. `step.sh` fetches a pinned version with `uv`, and nothing gets installed. FreeCAD would do too, but it's a whole app. `occt-import-js` had no release since 2024.

## What we have

- **Inverter**: a laser scan by Anders, `sized`. Not used as a shape anymore: [assemblies/inverter](../assemblies/inverter/CLAUDE.md) is our own full version, drawn from sizes and places read off it. The scanned one is G9200-47140, ours G9200-29015. Six photos of a used 29015 show the same casting. In the engine bay's scan it meets 11 bolts within 2 mm on average (the worst 3.5), and the two scales agree within 0.03%. So it also gives the inverter's height and place: [inverter.md](measurements/inverter.md).
- **Lower oil pan**: from TOYAR's Corolla, `sized`. The same part number as ours, and a shop's sizes agree within 0.2 mm in length and width. It has no bolt holes.
- **Head, block, lower crankcase, timing cover**: from the same file, `rough`. Our own full versions are in `assemblies/engine-core` now. They're the sibling engine's, so ours may differ in places. Their numbers are in [engine.md](measurements/engine.md). Closed on the inside.
- **More in that file, not used**: head cover (ours follows photos of our own number), intake manifold, alternator, compressor, pumps with a belt, manual gearbox. The hybrid has others, or none.

- **A whole Prius v of 2012**, from Sketchfab: the surface between our photos' lines, and the car in the app. CC BY 4.0, so what's made from it is in git, with credit in [CREDITS.md](../CREDITS.md). The file itself (49 MB) is in `private/imports/`. How it's used: [the body](../assemblies/body/CLAUDE.md).

## Shapes made from photos

**Alone they aren't a part, but fused with ours they beat what we drew**: [hybrid.md](hybrid.md) says how, and has the tools. These are the numbers of the first test, with nothing fused. Three parts, on the M1, at one known length each. Pictures: `private/compare/ai-shapes/`. Results and scripts: `private/imports/ai-trellis/` and `ai-triposg/`.

- **Inverter, against the laser scan** (mean distance from the scan to the shape, outsides only): ours 4.7 mm, with 74% within 5 mm. TRELLIS from five photos: 7.3, 8.2, and 9.5 mm in three runs, 32 to 39% within 5 mm. One run put the big connector on the wrong end, though a photo showed it. TripoSG from one photo: 15.4 mm, 18% within 5 mm, since what it made up sticks out and spoils the scale. With the best scale it's still 8.6.
- **Throttle, against its maker's 82 × 125 × 149 mm**, scaled to 149: TRELLIS 100 × 134, and it merged two views into a throttle with two motor covers. TripoSG 118 × 142.
- **Front caliper**: nothing exact to compare with. TRELLIS melted it, and in a second run laid it out differently. TripoSG's photographed side looks better than ours, with the bracket's steps and bosses at the right places. Behind it there's no claw, but a second cylinder.
- **The mesh**: one lump per part, so nothing moves or comes off. 0.7 to 4.2 million triangles, and 400 to 1,000 loose crumbs. Edges are round, bolts are knobs, flat faces wave. TripoSG's are crisp where the photo shows them.
- **Time**: 3.5 to 4.5 minutes a run for TRELLIS, 5 to 8 for TripoSG. Lining a result up with a reference and checking it takes longer than that.
- **Not ruled out**: nobody has compared the Mac port of TRELLIS with the original on CUDA, so part of the melting may be the port's.

**What it's good for**: the free surface of a cast or molded part, on sides that a photo shows straight on. Never take a size from it, or a side that no photo shows.

**The models**: TRELLIS-image-large (MIT, takes several photos) and TripoSG (MIT, one photo) have weights as safetensors on their makers' pages and need only DINOv2 (Apache). Left out:

- **TRELLIS.2, Pixal3D, BLIP-3D**: newer and likely better, but they need Meta's DINOv3, which is behind a license that David would have to accept at [its page](https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m). BLIP-3D is also non-commercial. **If anyone tries this again, try Pixal3D's multi-view model** (MIT): it takes each photo's camera, and we have fitted cameras for many. `raven38/pixal3d.cpp` says that it runs it on Metal.
- **Hunyuan3D-2mv**: its license excludes the EU, results too.
- **SAM 3D Objects**: behind a gate too. **Direct3D-S2**: pickled weights, one photo. **Step1X-3D**: one photo, about 27 GB of CUDA memory.

**Cutting a part out of its photo works well** without any download: macOS's own model, `hybrid/cut.swift`. It took 15 of 16 photos cleanly.

## Looked at, and left

- **[BoltWiki](https://boltwiki.com/3d)** (483 parts of a "2011 Corolla 2ZR-FE"): **generated, don't use.** Its own page says that outsides nobody measured are "CAD envelopes" that mate with 0.00 mm. Bores are 87.5 mm apart, as they should be, since what a manual states is right. The rest is made up: the fuel tank is 293 x 195 x 310 mm, so 18 liters at most, in a car that has 50. It also blocks fetchers.
- **GrabCAD** ([terms](https://grabcad.com/terms) don't forbid automated use, and allow only private, non-commercial use): ignition coils 90919-02239 and -02240 are 154 and 148 mm long, ours is 176. The "eCVT" and the damper are of the 2004 to 2009 Prius, and SolidWorks only. An air flow sensor never got past "archive being created". TOYAR's Prius answers 404. Nothing for 2ZR, P410, or Aisin.
- **TraceParts**: nothing downloaded. It has standard bearings and seals, and we don't know the maker's number of a single bearing in this car. The seals we have sizes for come from our own generator.
- **Sketchfab**: other whole cars from games, and the engine bay's scan. Its 1ZZ-FE is the previous engine family.
- **Printables, Thingiverse**: accessories and trims for the third-generation Prius, no scans of parts.
- **3dengine.shop** sells engine scans, none of a ZR.
