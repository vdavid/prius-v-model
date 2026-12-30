# Lamps

Headlamps, fog lamps, running lights, tail lamps, stop lamp, reflectors, mirror and plate lamps, with their insides. `blender/make.sh lamps`. Covers are cut from the body's skin ([shape.py](../body/shape.py)).

- **`pixels(photo, skin, points, start)` puts what a photo shows onto the skin**, through its fitted camera. That's how lens, light strip, and the tail lamp's fields got their places: they're right from the front and from behind. **How deep they sit is by eye.**
- **A clear thing behind a clear cover isn't drawn** by three.js, so the headlamp's lens is shiny black in a chrome ring, reflectors are satin metal, and the tail lamp's red fields are cut out of its clear cover.
- **The lowest field of the tail lamps differs**: `rear-fog-lamp` on the left, `reversing-lamp` on the right. All else is mirrored below `lamps-right`.
- **The headlamp's inside is off a photo of David's own car**, whose reflectors are bright, and whose running light in the bumper is one frosted block. Toyota's photos show a dearer version.
- Nothing glows. Which piece lights up for what is in the parts' names.
- `lamps-on-tailgate` and `lamps-on-mirror-…` hang on the body by its `joins.json`.
