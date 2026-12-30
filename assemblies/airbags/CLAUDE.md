# The airbags, open

`open.bin`: how each of the seven bags unfolds, fills, and goes limp, as 20 pictures of a cloth. Not a .glb, since no part list or test of shapes needs it: the folded ones are parts of the dashboard, the steering wheel, the seats, and the roof's lining (`blender/airbags.py`). Everything about them, with sources: [docs/airbags.md](../../docs/airbags.md).

- **`node blender/airbags-open.mjs`** makes it anew, in a minute and a half: after the wheel, the dashboard, the windshield, the front seats, or the pillars' covers moved. `node --test assemblies/airbags/airbags.test.mjs` says whether it has to.
- **`blender/airbag-cloth.mjs`** draws it with three.js, and tears the covers from the parts' own shapes, for the film and the site alike.
- **`node blender/airbag-film.mjs`** films it, and `--look front front 30` draws one moment.
- **The left side only**: the right side's bag and curtain are its mirror.
