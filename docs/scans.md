# Measuring in a phone scan

A phone scan of a car, even of a sibling, gives dozens of positions at ±5 mm in an hour. `cmd/scan` draws it with a ruler, puts it into our axes, and picks points. The first one: [engine-bay.md](measurements/engine-bay.md).

**Someone else's scan stays in `private/`, with every picture of it and every shape made from it.** What may be used, and how its license is recorded: [imports.md](imports.md). This page is about measuring. For a scan that's sharp enough to be the shape itself, use `imports/fit.py`. The tool draws only there. `scans/<id>.json` has numbers that we picked, and those are fine in git.

## Steps

1. **Unpack into `private/sources/<id>/`**, and note it in [sources.md](sources.md). It has to be an OBJ, with one texture or none. It's a stranger's file: the tool reads points, triangles, and the one picture you name, and follows no link in it.
2. **Copy `scans/prius-under-bonnet.json`**: paths, `unit_mm` (1000 for meters), `scale` 1, empty `rules`, `known_lengths`, `raw_points`, and no `photos`. If the car looks to another side, turn it with `start_degrees`.
3. **`go run ./cmd/scan view <id>`**, then `-view front` and `-view left`. Say which car it is before you measure.
4. **Pick five to eight things that exist left and right**, far apart: `scan pick <id> -640,31 723,-84`, with the numbers off the picture's ruler. Copy the `raw` ones into `raw_points`, and make a `pair` rule of each two. That gives the middle, and shows how bent the scan is.
5. **Fix the rest**: z by the axle (`circle` through the wheel arch), y by the tire's top. Points that no picture shows, such as an arch's middle, get their raw numbers from `circle`.
6. **`scan align`**: everything under two sigmas? A bad pair is nearly always a misread one: look with `view -marks`.
7. **`scan scale`** with lengths that a source gives. **The longest one decides**: on 160 mm, two picks of 3 mm are already 2.7%. Then write `scale` yourself, and say why in `scale_note`.
8. **Measure**: `view` with `-box` and `-mm 0.5` for sizes, `pick` for heights, a thin box for a section (`-view left -box=-30:30,,`).
9. **`scan compare <id> <photo>`, when the scan is of another car**: name points in a photo of the right body, and say which hold the camera. It lists what sits elsewhere. This is the best evidence for "does it carry over", and it took ten minutes.

## Good to know

- `-box=x0:x1,y0:y1,z0:z1` cuts away what's in the way, such as an open hood: `-box=,:905,`. With a minus in front, it needs the `=`.
- `-shade` shows shapes that a black part's photo hides.
- **Pairs don't fix the pitch.** The tool holds the scan's own "up" to 2 degrees, since a phone knows it. Without that, pitch drifted by 8 degrees and all pairs still fit.
- A pick marked "on an edge" can be tens of millimeters too deep. Move it by 4 mm and compare: one bolt was 57 mm off that way.
- A phone fills holes with invented surface. What looks smeared in the picture isn't there.
- Body width is a good length to know: every spec sheet has it.
- `compare` can't tell a moved part from a misread point. Leave out what you can't recognize for sure.
