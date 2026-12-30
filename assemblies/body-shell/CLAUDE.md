# The body under its panels

One piece, as David decided, since welded sheets never come apart (149 in the catalog, which `parts status` counts as this one): frames of the door and tailgate openings, sills, floor, wheel houses, sides of the engine bay, and roof bars. `blender/make.sh body-shell`.

- **The wheel houses start at the arches' rolled edges**, so nobody looks past them, and leave room for the front tires at full lock. Above the front wheel they end at the strut tower.
- **The openings follow the panels' own lines** ([shape.py](../body/shape.py)), so they fit the doors. All else is plain and by eye.
- The strut towers stand at the frame's points.
- **The floor is bent around what hangs below it**, with guessed heights: front pan at y 250 with a tunnel (338 under the hybrid battery, 400 and more in front of it), 440 over the tank, rear axle, silencer, and filler, 372 under the third row, and 340 under the load floor's tray (keep it at 348 or lower for |x| < 262).
- Whoever builds the interior, the bay, or the tank: change it freely where your parts need room. It clears all other assemblies now (`node blender/cross.mjs --only body-shell`), so run that after a change.
- **It's sheet, 1.6 mm thick**, and weighs about 100 kg, a third of a real one: beams, reinforcements, and double walls are missing.
- **`pan(rows, holes)`** draws a floor or a wall with holes for what passes: `HOLES`, `REAR_HOLES`, `WALL_HOLES`.
- **Gas struts stand outside of the tailgate's seal**, in a gutter (`gutter` in [shape.py](../body/shape.py)). Under the roof's end, a gutter leads rain to both sides.
- **The strut towers are around the springs of the suspension's model**, and flat where the brake fluid's tank stands.
