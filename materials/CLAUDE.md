# Materials and light

`materials.json` holds every material of the car, once. Parts name one. [The board](../renders/materials.webp) shows them all: in the studio, outdoors, and in the light version.

- `full.glb` (157 KB, all textures in it) and `light.glb` (7 KB) are made from it by `node blender/materials.mjs`. Never edit them.
- `dress.mjs` (gives a model the full materials) and `lights.mjs` (two places) are for apps too. They need only three.js.

## Pick one

1. Search: `node blender/materials.mjs bracket` finds names and uses. Or look at the board.
2. Name it in `build.py`: `slab(geo, 'aluminum-cast', …)`.
3. **Nothing fits?** Take the closest, and compare with a photo before you add one. A new color is worth a material; a slightly different gray isn't.

Raw casting and machined face on one part are two materials: a brake disc is `iron-cast` with `iron-machined` rings. Each costs a draw.

## Add or change one

1. Edit `materials.json`. **Colors are linear**, as published tables give them, and not what a color picker shows. `light` holds what differs in the light version. `sure` is `published`, `photos` (compared with photos), or `guessed`, for the color and for the surface.
2. `node blender/board.mjs <part of its name>` draws it bigger. Without a name it draws the board that's in git.
3. **It already reached every part**: both commands write the libraries and repaint every assembly's .glb, without Blender and without touching shapes. A new texture or anisotropy is the exception: the mesh may lack coordinates, so run `make.sh` for the assemblies that use it.
4. `node --test blender/materials.test.mjs`, then commit the json, both libraries, the board, and the repainted files.

**Metals: take the color from [physicallybased.info](https://physicallybased.info)** (CC0, has an API at `api.physicallybased.info`). They're for clean, flat metal, `metalness` 1. Roughness is never published, since it depends on the finish. **Check what a number was measured on**: its cast iron is blacker than black plastic, so we don't use it.

## Compare with a photo

- Add `looks` to a photo in the assembly's `photos.mjs`: `white` on a white label, and names for places on flat areas. `photos.mjs <assembly> --draw` prints both colors, taking the label as 0.8.
- **Use several photos.** One battery case is greenish in one and blue in another, and twice as bright. On metal you compare the surroundings, so only tint and blur say something about the material. Matte plastic is better, but phones oversaturate orange: green was 6 to 24% of red, by photo.
- The renderer shows a gray of 0.18, facing the camera, as 0.17 in the studio and 0.20 outdoors. **Keep it so when you change a light**: draw `label-gray` and read the disc.

## On a phone

- **A .glb holds the light materials**: only color, metalness, and roughness, so any viewer shows it well. An app that wants more loads `full.glb` once and calls `dress(model, full)`. All parts then share one copy of the textures.
- **Budgets**, held by the test: `full.glb` under 200 KB, `light.glb` under 15 KB. Ten textures of 256 x 256: about 3.5 MB of graphics memory in all, however many parts use them.
- **Cloth on the site** has its hairs without `full.glb`: `web/src/car/nap.ts` draws the same ones (`hairs` in `blender/textures.mjs`) into `fabric-gray` and `carpet-black`, with one look at one small picture per pixel. So a change of `nap` needs both looks checked.
- **Texture coordinates aren't in the files**, except for turned metal, whose grooves run around an axis, and for what follows a cable: sleeves and tape (`ownUv`). `dress` lays the others from the side that each triangle faces, once per shape. In the files they were a third of the size.
- **Full against light, in drawing time per pixel** (`node blender/cost.mjs`, on a Mac; not measured on a phone):
    - glass and lamps: 4.4 times, and all else is drawn a second time for them. **Use light ones on a phone.** They reflect weakly, since fading the glass fades its reflections.
    - turned metal: 1.6. Its light version loses the light streaks around the axis.
    - car paint: 1.4. Light has one gloss instead of a clear coat over a base.
    - anything with a texture: 1.1 to 1.3. The rest: the same.
- Only what three.js reads: clearcoat, anisotropy, transmission, ior, texture transform, and WebP pictures. All of it goes through the .glb: the board is drawn from `full.glb`.
- **Tone mapping: `NeutralToneMapping`.** ACES, which many examples use, shifts orange and dulls bright colors.

## Light

`light(THREE, renderer, 'studio' | 'outdoor')` computes an environment when it's called: 5 KB of code, and nothing to download. The studio is only grays, for judging colors. Outdoors, metal turns blue from the sky, as it does in reality.

**Judge black paint outdoors only**: it's nothing but what it mirrors, so on a white background it looks matte whatever its material says. Both places take `{ size }`, the pixels of each side of the mirrored world: 256 for a phone, 1024 in `stills.mjs`. At 256, clouds and leaves in the paint blur, which looks like a dull clear coat.

Neither is a photo of a place. A real one (Poly Haven has CC0 ones) would have finer reflections in chrome, for about 1 MB.

## Shadows

**Not baked. A live one from the sun does the work** (`stills.mjs`, `castShadow`), and follows what moves and comes off. It costs drawing everything once more, from the light.

We tried baking in Blender, on the battery's left side and its computer (0.9 s each, 512 x 512):

- **With the neighbors**, the shadow of a part stays painted on after it comes off. Out of the question here.
- **Each part by itself** stays right when it moves. But it takes a texture per mesh: 16 and 32 KB for those two, so about 500 KB for the battery's 22, more than the whole model, and about 30 MB of graphics memory. What it adds is faint: corners of pressed fields and rings around bolts.
- **In the corners of the mesh**, for free: impossible, since flat steel has no points near a bolt.

What's missing without it: gaps between parts look a bit too bright.

## What doesn't look real

- **Lamps**: a real one is a reflector, a lens, and a bulb behind the cover. The cover alone looks like colored glass. Nothing glows yet.
- **Metallic paint**: no flakes, so no sparkle, and no change of color with the angle. Flakes are 0.1 to 0.4 mm: smaller than a pixel from 1 m away. Only close up they'd show.
- **Car paint is plain black**, as the owner sees it. The paint code is 218, a black with fine mica, so close up in the sun it may sparkle a little. We don't draw that. More in [this-car.md](../docs/this-car.md).
- **Glass** doesn't bend what's behind it, and full glass doesn't show other glass behind it.
- **Parts don't reflect each other**, only the place around them. Chrome shows it most.
- **All is new**: no rust, dust, scratches, or grease. Real ones have them, so a photo always looks rougher. A layer for that is an [idea for later](../docs/ideas.md).
- **From afar grain disappears** and the surface looks smoother than it is.
- **Screens**: a phone's setting (vivid colors, night light) changes more than what we can tune here. Orange suffers most.

## Licenses

The textures and both places are our own code. The published numbers are CC0 (Physically Based, by Anton Palmqvist). Nothing else goes in here without its license written down in this section.
