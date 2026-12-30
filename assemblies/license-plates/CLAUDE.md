# License plates

Both plates with their holders, as on David's car. `blender/make.sh license-plates` builds `license-plates.glb` and draws [renders/license-plates.webp](../../renders/license-plates.webp).

- **Nodes**: `plate-holder-front` > `license-plate-front`, and `plates-on-tailgate` (hangs on `tailgate`) > `plate-holder-rear` > `license-plate-rear`. The frame is the car's.
- **The picture is a label**, `labels/license-plate.svg`, and its raised letters are shapes: `letters.json` has both the black tops and where the slopes end. `uv run assemblies/license-plates/trace.py` writes both files from two photos (`photos.json` has how each lies flat), so they always fit. Then `node blender/labels.mjs plate`, then build.
- **Another plate number needs other letters**: only O, R, A, 1, 2, and D are traced. Sweden publishes no font, and the free ones (Tratex) are for road signs.

## How sure

- 520 x 110 mm is the law's. The photos agree: the ring of stars comes out 30 to 31 mm across, and the EU's rule says 30. On a plate of 480 mm it would be 28.
- Letters 75.7 mm high, ± 1. Edges lie within about 0.2 mm of the photos.
- **Estimated**: how far letters and rim stand out (1.3 mm), the sheet (1 mm), the holder's depth, and how far it stands off the car. Holder's outline ± 3 mm.
- **The sheet isn't bent**: photos from different sides fit on one flat plane, in front too. Its lower edge only looks curved.
- The stars are white in all photos, though the agency's own picture has them yellow.
- The rear placement copies the tailgate's hollow from the body's build (`recess`). When that changes, change it here.
- **Not here**: screws, and the pale security marks in the film.
