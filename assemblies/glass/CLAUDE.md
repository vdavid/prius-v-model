# Glass

Windshield, rear window, door windows, and the four fixed panes at the sides. `blender/make.sh glass`. Outlines and curves come from the body's skins ([shape.py](../body/shape.py)), so change those, and rebuild both.

- **`glass-on-front-door-left`** and the like are empty nodes at the body's pivots, and `assemblies/body/joins.json` hangs them on its doors and tailgate.
- **The door windows are pieces of a drum**: the nearest one to the skin that also stays 14 mm or more inside the door on its way down (`Drum`). They slide down in their own curve. `mount-…` turns so that its x is the drum's axis, and positive angles lower the pane.
- **Guessed**: thickness, how far each window opens, the black print's inner edge, and how much windshield and rear window are arched in their middle (± 15 mm).
- **`windshield-molding`** is the rubber around the windshield, with the glue in one piece.
- Outlines are as sure as the body's. The windshield's lower edge is ± 10 mm, off photos of the cowl.
