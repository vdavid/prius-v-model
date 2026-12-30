# How real a part looks

A part can have the right size and still look like a toy: a cable without ribs, a box without a draft, a cover without clips. This page is about that, and only that. For sizes there's `accuracy` ([format.md](format.md), "Grades").

**The rule: details that every real part of its kind has belong to the first version, and they come from the library.** They cost one line each. Shaping by eye until it looks right is still a waste of time: get the kind right, take its details, compare once with a photo, and go on.

## While you build

1. **Give the part its `kind`** in the parts list, one of the 20 families of [factory.md](factory.md). `factory/kinds.json` says in words, and as a list, what every real part of that kind has.
2. **Look at [the board](../renders/details.webp)**, and take the details from `blender/details.py`:
   - cables: `loom` (ribbed sleeve; `near=False` for meters of it), `taped`, `wires`, `tie`, `flag` (a paper tag), `plug`
   - hoses: `hose` with its `clamps='spring' | 'worm' | 'ear'`, or `None` when they're parts of their own; `pipe`, `boot`
   - cast: `housing` for a whole box on its flange. For a free shape `kit.cast` or `loft`, plus `boss`, `rib`, `ribs`, `fins`, `seam_line`, `pins`, `raised` (letters)
   - molded: `molded` for a whole cover or box, or your own `loft` plus `clip`, `ribs`, `raised`, `seam_line`
   - pressed: `pressed` with `beads`, bolt `seats`, `holes`, a `flange`, and `spots`; `spot_welds`, `spot_line`, `weld`
   - on all: `bolt` (Toyota's marks for its strength, a nut on a stud, a worker's paint `dab`), `label` (a real label by name, see [labels/CLAUDE.md](../labels/CLAUDE.md); one that nobody could read is `unread-code`, `unread-tag`, or `unread-warning`)
3. **Something real is missing in the library? Ask if a second part would have it.** If so, it goes into `details.py`, with a sample in `assemblies/details/build.py`. If not, draw it in your `build.py`, and note it with `has(geo, 'clips')`.
4. `blender/make.sh <assembly>`, then **`go run ./cmd/parts looks <assembly>`** lists which of your parts lack something. Before you finish, it's empty, or `-set <part> -without 'clips=held by two bolts, photo x'` says why.

**Geometry where it shows in the outline, a texture where it doesn't.** Ribs of a sleeve near the eye are geometry, tape is a texture, and so are the ribs of a sleeve in the far corner. Equal pieces share one mesh (`mesh_of`), and all parts share one copy of each texture.

**A sheet, cover, or stamped plate: read it off a photo in the photo's own pixels.** `blender/grid.sh` shows them, `field.Relief` (`blender/field.py`) stacks fields, beads, and round seats on the sheet, and one function turns pixels into millimeters: by two known holes, or by a fit when the camera stood at an angle. `assemblies/under-covers/build.py` does it for eight covers. **Anything under the car**: `node frame/straight.mjs 24 200 -600,600 900,2100 out.png` turns NHTSA's photo from below into a plan with the car's millimeters on it.

**Sizes of details** are on top of `details.py`: from standards and makers where there are any, or counted in photos.

## Photos

1. **`go run ./cmd/source number <number or part id> …`** fetches up to three sellers' photos of the used part into `private/photos/by-number/<number>/`, with their source. It reads `autoparts-24.com`, and remembers what isn't for sale there. Hybrid parts and bare covers seldom are.
2. **Nothing there?** An image search by number, then `go run ./cmd/source photo <assembly> <name> <picture> <page>`. Photos for an assembly that we have already show most of its parts: name a `crop`. Sites that refused us are in [sources.md](sources.md), "Photos of parts".
3. **Never commit one.** Its labels' texts and logos may be used: redraw them as a file in [labels/](../labels/CLAUDE.md), and say there which photo they come from.

## The look check

`node blender/look.mjs <assembly or part>` puts each part's photo beside our model from the same angle, into `private/compare/looks/`. `--before HEAD` adds how it looked at the last commit.

- Write the photo down: `go run ./cmd/parts looks -set service-plug -photo by-number/G3834-48010/c-1.jpg -view 200,40,0`. `view` is where the photo was taken from: degrees around from the car's front to its left, degrees up, and roll. `node blender/look.mjs <part> --angles` draws 16 sides to pick from.
- **A part stands alone, without the parts that hang on it.** For a photo of the whole thing, such as a strut with its spring: `--whole`.
- **What to compare next**: `node blender/look.mjs --waiting` lists parts that have photos by their own number on disk, and no grade.
- A photo whose points or camera are in the assembly's `photos.mjs` needs no `view`.
- **Check the angle before you judge the part.** A wrong `view` makes a good part look wrong, and a photo of the whole can stand for a part of it, with a `crop`.
- `-crop left,top,width,height` cuts the part out of a photo that shows more.

## The grade

`look` in the parts list. It says nothing about size, and `parts status` counts it apart.

- **`like-photo`**: beside a photo of this part number or its twin, the shape and every detail over 1% of the part's length are there. One has to search for differences.
- **`good`**: the right shape, with all details of its kind. What differs is small, and `why` names it.
- **`plain`**: one sees what it is, but it's simpler than the real one, or a clear feature is missing or in the wrong place.
- **`wrong`**: the outline itself is off, so one wouldn't take it for the same part. A missing feature on the right outline is `plain`.
- No grade: nobody compared it.

`like-photo` and `good` need a photo. **Whoever built a part may only give a first grade (`-by builder`), never `like-photo`, and it isn't final.** `parts looks` says when a model changed after it was graded.

### For the one who reviews

You didn't build it. You look for what's wrong, and when in doubt, you take the lower grade.

1. Run `node blender/look.mjs <assembly>`, and look at each row at full size.
2. For each part, in this order: is the **outline** the same? Are its **big features** all there, in the right number and place (fields, ribs, openings, feet)? The **details of its kind** (`factory/kinds.json`)? Is each **detail the right size** beside the part, such as a bolt's head or the pitch of ribs? **Color and gloss**, aside from dirt and light?
3. Name the three clearest differences. None over 1% of its length: `like-photo`. Only small ones: `good`. One that you see at arm's length: `plain`.
4. Is the photo too blurred, from another angle, or of another part? Say so, and don't grade.
5. `go run ./cmd/parts looks -set <part> -by review -grade plain -why "the three differences"`.

## What to redo first

[redo.md](redo.md), written by `node blender/seen.mjs`: it draws the finished car from 22 views (outside, hood, doors, and boot open, driver's seat, middle row, on a lift) and counts each part's pixels, times how much one looks from there, times how plain the part is. **Take the next part from it**, and run it again with each land: it takes five seconds. It can't see that an outline is wrong, or that a part should be bigger than ours: that takes a look check.

**When you redo one**: photos first, then its kind's details, then one look check with `--before HEAD`. Id, node names, pivots, motion, and place stay. **Look at the photos before you trust the old shape**: the battery's service plug was a block, and three sellers' photos showed two sockets on a bridge.

## What the battery taught

- **The details alone did half of it.** Sleeves, plugs, marked bolts with a dab of paint, and stickers made it look real at once. The other half was shape: a field with ribs across it in place of three fields, notches that run over the edge.
- **Coarse is worse than smooth.** Its first sleeve had ribs twice as far apart as real ones and hardly any depth, so it looked like a mistake. Count ribs in a photo.
- **A grain that shows from 1 m is too strong.** Die-cast lids are nearly smooth.
- **Flat light hides details.** The studio is even and gray, a garage has dark and bright sides. So a photo always has more contrast, and that's no reason to change a color.
- **The first review by a second agent gave seven `plain` and one `wrong`**, where the builder saw a finished battery. Its list of differences was worth more than any detail: a tall tower that is a wide socket in a thin frame, five plugs that are one. So get the review early.
- What it costs: 59,000 to 180,000 triangles, and 304 to 969 KB. A quarter of that are sleeves near the eye: use `near=False` for what's long or hidden.
