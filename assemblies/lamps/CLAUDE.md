# Lamps

Headlamps, fog lamps, running lights, tail lamps, stop lamp, reflectors, and plate lamps. The mirrors' lamps are in [door-mirrors](../door-mirrors/CLAUDE.md), with their insides, and small lamps and their bulbs in [small-lamps](../small-lamps/CLAUDE.md). `blender/make.sh lamps`. Covers are cut from the body's skin ([shape.py](../body/shape.py)).

- **`node assemblies/lamps/compare.mjs`** puts all four big lamps beside David's own photos, from each photo's camera. Look at it after any change.
- **`pixels(photo, skin, points, start)` puts what a photo shows onto the skin**, through its fitted camera. **How deep it sits is by eye**, or by what's around it.
- **A clear thing behind a clear cover isn't drawn** by three.js, so the headlamp's lens is shiny black in a chrome ring, reflectors are satin metal, and the tail lamp's red fields are cut out of its clear cover.
- **`panel` makes a hole smaller by half its gap**, so the field in it and the frame around it flicker where they overlap. `wider` in tail.py is the way out.
- **Which node lights up for what**: the site's drive goes by names, so keep them: `tail-lamp-red-cover-*` (tail and stop), `tail-lamp-clear-cover-*` (turn signal's window only), `reversing-lamp`, `rear-fog-lamp`, `high-stop-lamp`, `front-turn-signal-*`, `headlamp-projector-*`, `headlamp-light-guide-*`, `daytime-lamp-*`. The test holds each bulb behind its field.
- `lamps-on-tailgate` hangs on the body by its `joins.json`.

## Tail lamps

[tail.py](tail.py), from the body outward. **What holds what**: three nuts from inside the boot > studs of the gray housing > bowls, chrome frame, LED strips > cover. The foam seal is glued to the housing's flat back, around both sockets, which one turns out by hand through the lid in the boot's wall. The front edge has two pins that snap into the body.

- **[tail_shape.py](tail_shape.py) is shared by three builds**: the housing's back, the body's panel behind it (`strut_channels` in body-shell), and the boot's trim before that (`room` in load-floor). Changed it? Build all three, and run `cross.mjs --only lamps,small-lamps,body-shell,load-floor,wiring`.
- **Fields**: off David's photo from the rear left. In that from the rear right, which they weren't told, five of their corners lie 0.7 to 7.6 mm off, 4 on average.
- **Seal, sockets, and studs**: how far along the lamp is off a photo of a used one from before the facelift (81551-47200, `private/photos/by-number/`). The drawing 817211B serves both, and seal and body panel kept their numbers. ± 15 mm.
- **Guessed**: how deep the flat back lies (± 15, by the frame of the tailgate's opening and its seal), the bowls' mirrors, how many LEDs, and where the lead runs.
- **Fog lamp left, reversing lamp right.** All else is mirrored below `lamps-right`.

## In front

- **The headlamp's inside and the running light are off a photo of David's own car**, field by field, in that photo's pixels. The running light in the bumper is one frosted block, gray while it's off. The stop lamp in the spoiler is clear. Toyota's photos show a dearer version.
