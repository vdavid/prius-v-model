# Labels

Every sticker, plate, and lasered mark of the car, redrawn as vectors with its real words. [The board](../renders/labels.webp) shows them all.

- `<id>.svg`: one label. Its `viewBox` is its size in mm, and `<metadata>` says what it is, whether it could be read, and from which photo or page (`source`), how its size is known (`size`), and what differs (`note`).
- `symbols.svg`: signs that several labels have. `label.css`: the faces. `car.json`: this car's plate, VIN, and model code, in one place: `{{plate}}`, `{{vin}}`, and `{{model}}` in a drawing.
- `made/`: the pictures, written by `node blender/labels.mjs`. Never edit them.

## Put one on a part

`D.label(geo, place, 'inverter-warning')`: its middle is at `place`, it reads along x and faces z. `wide` scales it, and `bend=radius` wraps it around a tube (`across='y'` for the other way). It adds two to sixty triangles and one material, `label:<id>`, whose picture is in the .glb. `sticker(...)` with its bars is only for what hasn't been changed yet: don't use it for anything new.

**Screens and keys are labels too**: `screen-*` for what a display shows, and `key-*` for the sign on a key (`clear`, so the key shows through). Put them on a flat face with `D.label`. On a dome, letters have to be shapes. The site's drive paints what they show now over `screen-speed`, `screen-display`, `screen-clock`, and `screen-climate` (`web/src/drive/view/screens.ts`): move something in one, and move it there too. **`screen-speed`, `-display`, and `-clock` are made from the drive's own pictures** (`pnpm -C web displays labels`): change them there.

## Draw one

1. **Look at a photo of the real one**, European if there is any: American ones say other things. Search `private/photos/` first: shops' photos of used parts show most type labels, and Toyota's owner's manual draws the inverter's and the visor's in full. New photos go into `private/photos/labels/` with `go run ./cmd/source photo`. A site that refuses is out, and so is the same picture from another server.
2. Copy a label that's close. Text is `<text>` with a `font-size` in mm. `textLength` with `lengthAdjust="spacingAndGlyphs"` squeezes a row to the length it has in the photo, which is what makes it look right.
3. **What can't be read is `<unread x y width size lines/>`**, blurred bars, and never a guess. `<code x y size/>` is a blurred square code. Numbers that belong to one single part, such as serials on a shop's photo, are left out the same way.
4. `read` in the metadata: `real` (all words are from a source), `partly`, or `unread`. Other keys: `round` (corners in mm, or `full`), `clear` (no ground, for lasered or raised letters), `metal`, `gloss`, `dark` (for the board), `sharp` (pixels per mm; the smallest letters get 15 pixels by themselves).
5. `node blender/labels.mjs` draws what changed, puts it into the .glb files that have it already, without Blender, and draws the board. A new character may be missing in our cut fonts: then it comes from the system, so cut them again (`pyftsubset`, from Google Fonts' Arimo, Noto Sans JP and SC, Noto Naskh Arabic, and Michroma).
6. `node --test blender/labels.test.mjs`.

## Letters off a photo

**Lay the photo flat first**: move the label's four corners onto a rectangle of 20 pixels per mm, and lay a grid over it. Then each row's start, end, and baseline can be read off in mm, as for the tire label and the maker's plate. A circle in the drawing tells whether the proportions are right.

The license plate's letters are traced: `assemblies/license-plates/trace.py` lays two photos flat and follows the edges. David's Immich has photos of the car by the day, and finds text in them.

## Not drawn yet

No photo or text found: child lock label (69339-33040), fuel label (74559-11030), the outlets' notes (85539-60020), the tires' and brake discs' lettering, glass stamps, belt tags, and the 12 V battery's label. **This car's own battery location label shows in `private/photos/labels/this-car-battery-location.png`**: redraw it from there. The two on the radiator's cover came from system fonts for some characters: our cut fonts lack them. The fuse box label still needs a photo by the owner.

The marks and texts belong to Toyota and the parts' makers: [CREDITS.md](../CREDITS.md).
