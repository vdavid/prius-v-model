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

## Headlamps

[headlamp.py](headlamp.py), from the inside out. **What holds what**: five legs with three bolts > housing > carrier on two joints, which the leveling motor's rod tips (`headlamp-tilt`) > lens with LED and cooler. Lid, motor, and the turn signal's socket each sit in an opening of their own.

- **Which pieces, openings, and legs there are** is off 817181D. Its sketch from behind gives their places, scaled by the cover's width: ± 25 mm. Five different legs, each with the drawing's shape. The parts list had their names mixed up: 81194 is the upper outer one.
- **What a back like that looks like** is off photos of used ones from before 2014 (81185-47610, 81145-47610). **No photo of this car's lamp (81070-47680) from behind turned up.**
- **In front**, all is off David's photo from the front, in that photo's pixels. The turn signal's bulb looks into its mirror, whose field is off the photo, too.
- **Guessed**: all depths (the back's by what stands behind it: fuse box, radiator support, hood), the carrier, the cooler, what the legs are bolted to, and how far it tilts.

## Fog lamps

[fog.py](fog.py): by four photos of a used one with this car's number (81211-47010). Silver can, yoke with four ears, elbow plug, and the aiming screw's white gear. The scale comes from the bumper's opening, ± 4 mm. What its ears hook into isn't in the bumper yet.

## The rest

- **The running light in the bumper** is one frosted block, gray while it's off. The stop lamp lies flush in the spoiler's lower panel, 246 mm wide: a clear cover with a round-cornered end and a screw at each side, and ribs before eight LEDs, all off David's photos of 2025. Its place comes from `body_spoiler.py`, and what's behind the cover is by eye.
- **Plate lamps**: a wedge below the garnish's edge. The bulb lies on its side, since only 15 mm are left before the painted skin.
