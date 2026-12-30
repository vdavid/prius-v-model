# Hybrid parts

A cast or molded part whose free surface comes from a photo, by an image-to-3D model, and whose holes, bores, flat faces, sizes, and places are ours. David picked this over purely drawn castings on 2026-12-30.

**Everything made from the photos stays in `private/`** ([imports.md](imports.md)). In git are only the tools and the recipes, `hybrid/parts/<part>.json`, which say what comes from where.

## Making one

1. **Pick the photo.** It decides everything. **Straight onto a side, with the part alone and sharp, gives a nearly right shape. A slanted one gives a warped one**, and its inside is made up. Several straight photos of different sides beat one good slanted one.
2. `hybrid/generate.sh add <part> <photo>…` cuts it free (macOS's own model, offline) and queues it on the M1, 5 to 8 minutes each. `hybrid/generate.sh fetch` brings back what's done, as `<part>.<folder>-<photo>`.
3. `hybrid/sides.py <that name> a.png` draws it from six sides with rulers, and `hybrid/sides.py <model.glb>:<node> b.png` does it for ours. Look at both.
4. **Write the recipe.** `fit` pairs four to six landmarks: a point on the made shape, and where it is in our part, in mm from the node's origin. Holes and pins that we measured are best. A point is `[x, y, z]`, or `["+z", right, up]` to take what one sees there from that side, with a fourth number for the ring around a hole.
5. `hybrid/fuse.py <recipe> --fit` prints how far each landmark is off, and draws both beside each other. Under 3 mm is good. A landmark that's far off alone is a wrong pair.
6. `hybrid/fuse.py <recipe>` (15 seconds) makes it, `node hybrid/build.mjs` puts all of them into `private/models/<model>.glb`, and `node hybrid/compare.mjs <part>` shows photo, hybrid, and ours.

## A recipe

- `model`, `nodes`: ours. The first node gets the new look. `exact`: our materials that go in unchanged, such as `iron-machined` for turned faces.
- `views`: each with its `shape`, `fit`, and `seen`, the direction of its camera in the made shape's own axes. It only counts where that camera saw it.
    - `everywhere: 1` counts its unseen surface too. For a shape that is good all around, or together with `only`.
    - `only`, `not`: zones where it counts, or doesn't. A zone is `{"box": [[low], [high]]}` or `{"rod": [[from], [to], radius]}`.
    - `stiff`: how hard it resists being stretched to the landmarks. Its depth is a guess of the model, so 0.002 is fine with landmarks at two depths.
    - `solid_behind: true`: what the camera saw is a skin, and all behind it, within `only`, is solid. For covers, which the model leaves open at the back.
- `ours`: how much ours counts everywhere, 0.03 when left out. Near 0 when ours is only rough. `ours_in`: zones that are ours alone. `ours_too`: zones where ours is joined onto the rest, such as the root of an arm that the photo flattened.
- `room`: neighbors, and how many mm stay free around each: `node` in the same model, `assembly:node` in another. A neighbor's own hybrid counts, where it has one. `near`: neighbors in other models that `hybrid/clash.py <part>` looks at too. **`blender/cross.mjs` doesn't see hybrids**, so name them all here.
- `flat`: faces to make flat: `at`, `way`, `radius`. `then`: exact solids to `add` and `cut`, in order: `[[from], [to], radius]` is a rod, with a second radius a ring, and `[[low], [high]]` a box.
- `paint`: where another material starts. `voxel`, `triangles`, `seam` (mm over which zones blend), `look` (photos and their `view`, for the comparison).

## What we learned

- **Take one shape as the main one, and ours in zones.** Patching ours with pieces of a slanted view left scars on the first caliper.
- **Zones end where the part ends, or in a plane face.** A zone's edge along an outline leaves slivers of the other shape.
- **A shape also shows mistakes in ours**: the throttle's shaft runs into its motor cover, and ours ran along it.
- Its grid needs 512 steps. With 256, thin shells come out striped.
- Red caps, seals, and labels in the photo become part of the shape. Cut them off in `then`.

## The setup on the M1

`~/ai3d` there, described in infra's `m1mbp/CLAUDE.md`. To make it again:

1. `uv venv --python 3.12 venv`, then torch, torchvision, transformers, diffusers, accelerate, trimesh, scikit-image, fast-simplification, einops, opencv-python-headless, jaxtyping, typeguard, peft, omegaconf, and scipy.
2. TripoSG's code, `VAST-AI-Research/TripoSG` at a2fce33, in `triposg/`. In `triposg/inference_utils.py`, `cuda` becomes `mps` in three places.
3. Its weights from `VAST-AI/TripoSG` on Hugging Face in `weights/triposg`, and empty folders `queue` and `out`. `generate.sh` brings `worker.py` along.
