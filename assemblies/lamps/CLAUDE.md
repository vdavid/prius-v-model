# Lamps

Headlamps, fog lamps, running lights, tail lamps, stop lamp, reflectors, and plate lamps. The mirrors' lamps are in [door-mirrors](../door-mirrors/CLAUDE.md), with their insides. `blender/make.sh lamps`. Covers are cut from the body's skin ([shape.py](../body/shape.py)).

- **`pixels(photo, skin, points, start)` puts what a photo shows onto the skin**, through its fitted camera. That's how lens, light strip, and the tail lamp's fields got their places: they're right from the front and from behind. **How deep they sit is by eye.**
- **A clear thing behind a clear cover isn't drawn** by three.js, so the headlamp's lens is shiny black in a chrome ring, reflectors are satin metal, and the tail lamp's red fields are cut out of its clear cover.
- **The lowest field of the tail lamps differs**: `rear-fog-lamp` on the left, `reversing-lamp` on the right. All else is mirrored below `lamps-right`.
- **The headlamp's inside and the running light are off a photo of David's own car**, field by field, in that photo's pixels. The running light in the bumper is one frosted block, gray while it's off. The stop lamp in the spoiler is clear. Toyota's photos show a dearer version.
- Nothing glows. Which piece lights up for what is in the parts' names.
- `lamps-on-tailgate` hangs on the body by its `joins.json`.
