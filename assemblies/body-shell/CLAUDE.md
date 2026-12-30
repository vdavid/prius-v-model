# The body under its panels

One piece, as David decided, since welded sheets never come apart (149 in the catalog, which `parts status` counts as this one): frames of the door and tailgate openings, sills, floor, wheel houses, sides of the engine bay, and roof bars. `blender/make.sh body-shell`.

- **The wheel houses start at the arches' rolled edges**, so nobody looks past them, and leave room for the front tires at full lock. Above the front wheel they end at the strut tower.
- **The openings follow the panels' own lines** ([shape.py](../body/shape.py)), so they fit the doors. All else is plain and by eye.
- The strut towers stand at the frame's points.
- **The floor is bent around what hangs below it**, with guessed heights: front pan at y 250 with a tunnel (338 under the hybrid battery, 400 and more in front of it), 440 over the tank, rear axle, silencer, and filler, 372 under the third row, and 340 under the load floor's tray (keep it at 348 or lower for |x| < 262).
- Whoever builds the interior, the bay, or the tank: change it freely where your parts need room. It clears all other assemblies now (`node blender/cross.mjs --only body-shell`), so run that after a change.
- **[members.py](members.py) has what makes it stiff**: sills, roof rails, pillars, quarter and wheel house sheets, roof bows, cross members, rails, rear wall, cowl. Which sheets there are is by the catalog's drawings of the bare body (sections 5304, 5305, 5503, 5801, 6101, 6104). **Where they stand is by eye, ± 20 mm**: between the outer skin and what else is in the car, since no source has their places.
    - `sheet(geo, rows, t, holes)` makes a closed sheet of thickness `t` through rows of places, and `hat` a channel with flanges. A new member is one function, listed in `members`.
    - The side's skin `ring` counts from the nose to the rear, not in z: `U(z)` translates.
    - **`T` has the thicknesses, guessed by kind.** Never tune them to a weight. The only number with a source is a Camry's front rail.
    - `ONLY=sills,cowl` in the environment draws only those, for a quick look.
- **It weighs 129 kg, 155 with the roof and both side panels, and should be about 300.** Still missing: second and third layers in the front rails, sills, and center pillars, gussets and torque boxes, the cross members at the rear axle, the radiator support (in outside-fittings), beads, sound-deadening mats, and spot weld flanges. Weights by part number, from a dealer, are in `private/sizes/weights/found.tsv`: a front rail is 8 kg there, ours 4.
- **After a change**: `cross.mjs --only body-shell --with <all neighbors, lamps too>`, once more with `--pose '{"steering-wheel-turn": 595}'` (the tire then still cuts 7 mm into the floor's front corner, as before the members), `open.mjs tailgate-turn`, and `rain.mjs car`. **The channel around the gas struts is the tightest place**: 5 mm there decide between strut, tail lamp, and rain.
- **`pan(rows, holes)`** draws a floor or a wall with holes for what passes: `HOLES`, `REAR_HOLES`, `WALL_HOLES`.
- **Gas struts stand outside of the tailgate's seal**, in a channel (`gutter` in [shape.py](../body/shape.py), `push` in `band`), whose front wall is `strut_channels`. Without that wall the roof's end drains into the cabin. Under the roof's end, a gutter leads rain to both sides.
- **The strut towers are around the springs of the suspension's model**, and flat where the brake fluid's tank stands.
