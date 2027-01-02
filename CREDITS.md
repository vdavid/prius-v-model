# Credits

Whose things are in this repo, besides our own.

- **Toyota**: the names Toyota, Prius, and Hybrid Synergy Drive, the emblem, the badges, and the texts and layout of the labels in `labels/` belong to Toyota Motor Corporation. They're redrawn here so that the model says what the real car says. This project isn't Toyota's, and Toyota has nothing to do with it.
- **Makers of parts**: Denso, JTEKT, Koito, Tokico, and others own their names on the type labels.
- **Fonts** in `labels/fonts/`: Arimo, Michroma, Noto Sans JP, Noto Sans SC, and Noto Naskh Arabic, all under the SIL Open Font License, which is beside them.
- Shapes by others have their records in `imports/`, with who shared them and under what license.

## The site

`web/` ships these, and lists them on its credits page (`web/src/credits.ts`), with their licenses:

- [three.js](https://threejs.org), [Svelte](https://svelte.dev), and [meshoptimizer](https://meshoptimizer.org): MIT
- [Tabler Icons](https://tabler.io/icons): MIT
- [Hanken Grotesk](https://fonts.google.com/specimen/Hanken+Grotesk): SIL Open Font License 1.1
- [Open Sans](https://fonts.google.com/specimen/Open+Sans), version 1.10, cut down to plain letters: Apache License 2.0

## The outside of the car

["2012 Toyota Prius V"](https://sketchfab.com/3d-models/2012-toyota-prius-v-5fe40140c80a44c2a14a2c7d2028cc22) by [Nieve5677](https://sketchfab.com/niev) (also credited as iori308408), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Record: `sketchfab-prius-v`.

It's the surface of doors, fenders, side panels, hood, windshield, side windows, rear window, and tailgate, and the shape of handles, mirrors, and spoiler. So these files have it in them: `assemblies/body/fit/{skins,pieces}.npz`, and the .glb files and pictures of `body`, `glass`, `lamps`, `body-shell`, `doors`, and `tailgate`.

Changes:

- Stretched and bent as a whole to the size of the Prius Plus, by lines read off photos of it, and turned into smooth skins
- Front and rear bumper, roof, and lamps drawn anew, as the facelift of 2015 has them, and the hood drawn longer at its front and flatter at its rear
- Cut into panels along our own gaps, so that doors, hood, tailgate, and fuel lid open
- Everything inside is ours: glass that slides, frames, locks, hinges, and struts

The original stays under CC BY 4.0. Our changes to it are under this repo's [LICENSE](LICENSE), which allows no reuse without permission.
