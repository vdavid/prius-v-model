# Hybrid parts

A cast or molded part whose free surface comes from a photo, by an image-to-3D model, and whose holes, bores, flat faces, sizes, and places are ours. David picked this over purely drawn castings on 2026-12-30.

**The finished parts are in git, and every build has them** (David, 2026-12-30): `hybrid/made/<part>.glb`, and the recipe that made it, `hybrid/parts/<part>.json`. `blender/pack.mjs` puts them in the place of what `build.py` drew, so there's one model, and an assembly's builder needs to do nothing. **The photos, their cutouts, and what the AI models made of them stay in `private/`.** No seller's name or logo in a tracked file or on a shape.

**`build.py` still draws the part**, and it stays worth keeping right: the recipe takes holes, turned faces, and zones from it, and clashes are measured against it. What it drew is in `blender/.out/drawn/<assembly>.glb` after each `make.sh`. A part whose drawing beats its hybrid gets no `hybrid/made/` file, and that's all it takes.

## Making one

1. **Pick the photo.** It decides everything. **Straight onto a side, with the part alone and sharp, gives a nearly right shape. A slanted one gives a warped one**, and its inside is made up. Several straight photos of different sides beat one good slanted one.
2. `hybrid/generate.sh add <part> <photo>…` cuts it free (macOS's own model, offline) and queues it on the M1, 5 to 8 minutes each. `hybrid/generate.sh fetch` brings back what's done, as `<part>.<folder>-<photo>`.
3. `hybrid/sides.py <that name> a.png` draws it from six sides with rulers, and `hybrid/sides.py <model.glb>:<node> b.png` does it for ours. Look at both.
4. **Write the recipe.** `fit` pairs four to six landmarks: a point on the made shape, and where it is in our part, in mm from the node's origin. Holes and pins that we measured are best. A point is `[x, y, z]`, or `["+z", right, up]` to take what one sees there from that side, with a fourth number for the ring around a hole.
5. `hybrid/fuse.py <recipe> --fit` prints how far each landmark is off, and draws both beside each other. Under 3 mm is good. A landmark that's far off alone is a wrong pair.
6. `hybrid/fuse.py <recipe>` (15 seconds) makes it, `node hybrid/build.mjs <part>` writes `hybrid/made/<part>.glb`, `blender/make.sh <assembly>` puts it into the model, and `node hybrid/compare.mjs <part>` shows photo, hybrid, and ours.
7. **`node blender/cross.mjs --only <assembly>`** (15 seconds) finds what it runs into in the whole car, without a list of neighbors, and with `--pose` while it moves. What may touch, such as a bolt in its hole, is listed when the hybrid goes 1 mm deeper than ours. `--ours` leaves the hybrids out, to see whose fault it is.

## Several photos of one part: Pixal3D

**The better way when there are three to five photos all around it.** One photo per side gives a shape in the car's own mm, with every feature on its right side. Tested on the inverter against its laser scan: 5.8 mm off on average, where TripoSG from one photo was 15.4, TRELLIS 7.3 to 9.5, and our own drawing 4.7. Its edges are softer than TripoSG's on a straight photo. Picture: `private/compare/ai-shapes/inverter-pixal3d.jpg`.

1. **Cut the photos free**: `hybrid/generate.sh` does, into `private/imports/ai-triposg/cut/`.
2. **Write `hybrid/views/<name>.json`**: `middle` and `across` of the part in mm (across its longest side, plus a tenth), and per photo six or more points, a pixel and its place in mm. Bolts and holes that we measured are best. Not all in one plane. Or a `camera` that `node hybrid/cameras.mjs <assembly> <photo>…` prints, when photos.mjs has fitted it.
3. `hybrid/views.py hybrid/views/<name>.json` solves the cameras, and says how many pixels each point is off. Under 5 of 640 is good. A point that's far off alone is a mix-up.
4. Send `private/imports/ai-pixal3d/views/<name>` to `~/ai3d/views/` on the M1, run `p3run.sh <name>` there detached (9 minutes, 5 GB), and fetch `out/p3.<name>.glb` into `private/imports/ai-pixal3d/raw/<name>.glb`.
5. `hybrid/solid.py <name>` closes it: what a camera sees past is outside, all else is solid.
6. In the recipe, a view is `{"solid": "<name>"}`, with no `fit`. `only`, `not`, and `shift` (mm) work. **Two parts in one photo**, such as a caliper and its bracket: `apart: ["<the other node>"]` keeps what's nearer to ours than to that one.

## A recipe

- **All millimeters count along the axes of the first node** (or of `about`), which are the car's unless something turns it. A recipe with `"axes": "car"` counts along the car's instead: the front knuckle's node leans with its strut. So a part that gets turned in `build.py` takes its hybrid along.
- `from`: mm from the first node's pivot to where the recipe counts from, when that isn't the pivot. **Take places from `blender/.out/drawn/`, never from the packed model**: packing moves the origin of a node that has a mesh of its own. Two brackets were 31 mm off that way.
- `model`, `nodes`: ours. The first node gets the new look. `exact`: our materials that go in unchanged, such as `iron-machined` for turned faces.
- `views`: each with its `shape`, `fit`, and `seen`, the direction of its camera in the made shape's own axes. It only counts where that camera saw it.
    - `everywhere: 1` counts its unseen surface too. For a shape that is good all around, or together with `only`.
    - `only`, `not`: zones where it counts, or doesn't. A zone is `{"box": [[low], [high]]}` or `{"rod": [[from], [to], radius]}`.
    - `stiff`: how hard it resists being stretched to the landmarks. Its depth is a guess of the model, so 0.002 is fine with landmarks at two depths.
    - `solid_behind: true`: what the camera saw is a skin, and all behind it, within `only`, is solid. For covers, which the model leaves open at the back.
- `ours`: how much ours counts everywhere, 0.03 when left out. Near 0 when ours is only rough. `ours_in`: zones that are ours alone. `ours_too`: zones where ours is joined onto the rest, such as the root of an arm that the photo flattened.
- `room`: neighbors, and how many mm stay free around each: `node` in the same model, `assembly:node` in another. A neighbor's own hybrid counts, where it has one. `near`: neighbors in other models that `hybrid/clash.py <part>` looks at too, for a quick look while you work.
- `tidy`: what's thinner than twice this many mm goes, such as pad clips and whiskers.
- `close`: pits and cracks narrower than twice this many mm get filled. For the holes that thin covers come with.
- `gone`: boxes `[[low], [high]]` without anything in them, such as arms of the photo's part that ours has elsewhere. Unlike a cut in `then`, it leaves a hollow part closed.
- `hollow`: a wall this many mm thick, and room behind it, for tanks. Bore the pipes in `then`.
- `inset`: the shape this many mm further in: for the fluid in a tank, with the tank's views and a wall's thickness more than `hollow`. Cut it off at its level in `then`.
- `flat`: faces to make flat: `at`, `way`, `radius`. `then`: exact solids to `add` and `cut`, in order: `[[from], [to], radius]` is a rod, with a second radius a ring, and `[[low], [high]]` a box.
- `paint`: where another material starts. `voxel`, `triangles`, `seam` (mm over which zones blend), `look` (photos and their `view`, for the comparison).

## What there is

- **In the models**: `front-caliper`, `front-caliper-bracket`, `front-knuckle`, `throttle-body`, `water-pump`, `engine-mount-front`, `washer-tank` with its `washer-fluid` (TripoSG), `rear-caliper`, `rear-caliper-bracket` (Pixal3D, the bracket's flange only). They clear their neighbors at rest, and those at the front wheels also at full steering lock with the wheel all the way up and down. The fluids that run through them find no leak.
- **Stays ours, and why**:
    - Inverter: 4.7 mm from the scan, and sharper. Engine cover: its ribs are counted, and a made shape softens them.
    - Air box lid: from straight above it comes out as a flat plate. Inverter pump: turned and regular, and the made one has melted pipes.
    - Front lower arm: the made one lost its holes and its pressed depth. Ours was graded good.
    - Engine coolant tank: its side photo is slanted, so the shape came out sheared, and the one from above has no depth. It showed the arch below, which is in our drawing now. Inverter coolant tank: ours lies on this car's photo within 5 mm now, and the made one adds only rounder shoulders.
    - Head cover: 13 photos, and the one from straight above came out as a thin sheet with terraces and holes. Its ribs are drawn.
    - Brake booster: from one slanted photo its upper cylinder leans over by 40 degrees. It takes Pixal3D and three fitted cameras, and `booster-a-1` to `-3` would do, but we have hardly a measured point on it.
    - EGR cooler: its lean isn't known.
    - Left engine mount: thin sheets came out molten. Right one: the photos are of the 2010 Prius' mount, with other legs. Rear one: no photo by our number, only of 12371-37200.
    - Transaxle case: 36 photos in `private/photos/by-number/30900-47060`, `-47073`, and `-47084`, but its cables hide parts of it in most, and it's hollow with a lot inside.
- **Next**: EGR valve (`egr-valve.intake-egrvalve-a-2` is made, and rich in detail). **Don't fuse it onto today's drawing: turn the cooler's flange first.** By the published gasket (34 mm hole) it's 170 mm to a unit, and then: the motor is 34 to 40 mm thick where we draw 48, and the outlet's flange looks 28 degrees down from straight ahead. Its two studs stand in line with the outlet's arm (26 mm to the left for 50 down), and ours lie across it, 90 degrees around. So either the arm, or the ears of valve, gasket, and cooler are turned wrong here, and the photos of the cooler (`private/photos/intake/egrcooler-*`) have to say which. Points on the made shape: the flange's opening [0.11, -0.17, 0.165], studs [-0.03, -0.10, 0.27] and [0.265, -0.22, 0.17], the motor's end [0.05, 0.225, -0.31], the outlet's flange [-0.42, 0, 0.03]. `private/photos/engine-bay/this-car-engine-bay-from-above-2026-12-30.jpg` is this very car, straight from above.

## What we learned

- **What gains most**: a cast or pressed part with one straight photo, whose drawing is blocky. The water pump took 20 minutes, and one sees it at once. Thin sheets, covers from above, and turned parts gain nothing.
- **Look at our own proportions first.** A made shape has the photo's proportions, so a known size on it says whether ours is right. The front mount was a third too small, by the two holes that makers publish.
- **A part with bolts**: take the photo's shape, cut its ears off, and join ours at the bolts' places. When the photo shows the holes elsewhere, the bolts are wrong, and that's worth fixing first.
- **What's drawn in a tank has to follow**: give its fluid a recipe with `inset`.
- **After each fuse: `cross.mjs`, then `leaks.mjs` for the fluids inside.** A bore that ends a bit too far out opened the washer tank beside its pump.

- **Which model**: TripoSG for a part with one straight, sharp photo of its main side: crisper. Pixal3D when it takes several sides, and the cameras are within about 10 of 640 pixels. The front caliper's were off by up to 30, and its window and ridges came out wrong. The rear one's were off by up to 20, and it still beat ours.

- **Take one shape as the main one, and ours in zones.** Patching ours with pieces of a slanted view left scars on the first caliper.
- **Zones end where the part ends, or in a plane face.** A zone's edge along an outline leaves slivers of the other shape.
- **A shape also shows mistakes in ours**: the throttle's shaft runs into its motor cover, and ours ran along it.
- Its grid needs 512 steps. With 256, thin shells come out striped.
- Red caps, seals, and labels in the photo become part of the shape. Cut them off in `then`.

## The setup on the M1

`~/ai3d` there, described in infra's `m1mbp/CLAUDE.md`. To make it again:

1. `uv venv --python 3.12 venv`, then torch, torchvision, transformers, diffusers, accelerate, trimesh, scikit-image, fast-simplification, einops, opencv-python-headless, jaxtyping, typeguard, peft, omegaconf, and scipy.
2. TripoSG's code, `VAST-AI-Research/TripoSG` at a2fce33, in `triposg/`. In `triposg/inference_utils.py`, `cuda` becomes `mps` in three places.
3. Its weights from `VAST-AI/TripoSG` on Hugging Face in `weights/triposg`, and empty folders `queue` and `out`. `generate.sh` brings the scripts from `hybrid/m1/` along.
4. **Pixal3D**: `raven38/pixal3d.cpp` at 1421050, built with cmake and Metal in `pixal3d.cpp/`. Weights from their makers' pages: `TencentARC/Pixal3D` (MIT, the `_mv` files and the decoders), NAF from `valeoai/NAF`'s release, and DINOv3 from `facebook/dinov3-vitl16-pretrain-lvd1689m`, whose license David accepted on 2026-12-30. `p3go.sh` there renames DINOv3's tensors for the port and converts all to `weights/pixal3d-gguf`. After that, the 22 GB in `weights/pixal3d` can go.

**The M1 is shared**: Cmdr's builds and the family's photo search run there. Both scripts wait until its load is under 25. Once it got so busy that nobody could log in for ten minutes.
