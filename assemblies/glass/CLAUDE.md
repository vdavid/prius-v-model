# Glass

Windshield, rear window, door windows, and the four fixed panes at the sides. `blender/make.sh glass`. Outlines and curves come from the body's skins ([shape.py](../body/shape.py)), so change those, and rebuild both.

- **`glass-on-front-door-left`** and the like are empty nodes at the body's pivots, and `assemblies/body/joins.json` hangs them on its doors and tailgate.
- **The door windows are pieces of a drum**: the nearest one to the skin that also stays 14 mm or more inside the door on its way down (`Drum`). They slide down in their own curve. `mount-…` turns so that its x is the drum's axis, and positive angles lower the pane.
- **The rear window's print and its twelve wires** are read off a photo of a bare tailgate, lit from behind: `fit.py` writes `rear-print.json`. ± 6 mm to the glass's edge. The print has a sharp edge and no dots. By eye: the bars at the wires' ends, which hide behind the print, and the wires' width.
- **The broad black band below the spoiler in photos is the spoiler's mirror image, and no print**: it runs on over the paint, shows the stop lamp a second time, and lies within 35 px of 4,080 of where our spoiler would be mirrored. The renderers mirror only the surroundings, never the car in itself, so ours lacks it. Don't paint one.
- **The windshield's print** (`CLEAR`) is some 30 mm wide at the sides and has round corners, off Toyota's press photo from straight ahead. Its inner edge is where the pillar's cover ends inside, by a photo of the cabin (± 5), so from the seat only a thin line of it shows.
- **When the glass changes, print that was read off a photo has to move, too**: its places are where that photo's rays meet the glass. Send rays from the photo's camera through the old places, and take where they meet the new one (`Skin.seen`). With the glass of 2027 that alone made the upper edge straight and even, 17 mm wide.
- **The windshield's field around the camera** has a clear window for it, off two photos of this car, ± 15. Beside it hangs a field of fine dots (`DOTS`), drawn as a gray veil (`glass-dots`).
- **The small front window's print** (`TIP_CLEAR`) leaves a triangle with round corners, ± 6.
- **Guessed**: thickness, how far each window opens, the lower edge of the windshield's print, the quarter windows' print, and how much windshield and rear window are arched in their middle (± 15 mm).
- **`windshield-molding`** is the rubber around the windshield, with the glue in one piece.
- Outlines are as sure as the body's. The windshield's lower edge is ± 10 mm, off photos of the cowl.
