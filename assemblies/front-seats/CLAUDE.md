# The front seats

Both seats on their rails, with height arms, headrests, belts, and buckles. `blender/make.sh front-seats`. Drawing tools: `blender/seats.py`. Numbers: `blender/seats.json`. Sources: [seats.md](../../docs/measurements/seats.md).

- **Its frame** is the car's. Only the left seat is drawn: `front-seats-mirror` holds the same meshes once more. Joints mean the same on both sides.
- **Chain**: `front-seat-left` (slides) > `-arm-rear` (lifts) > `-cushion` (turns back, so it stays level) > `-back` (reclines) > `mount-front-headrest-left` > `front-headrest-left`. Turn only `front-seat-left-height`: the front arm and the cushion follow.
- **The driver's seat is electric and rises. The passenger's has a lever and a bar**, and no height: that's from the catalog's drawings and the lookup.
- **There are no armrests on the seats**: the catalog has none for this car. The lid of the console is the armrest, and that's another assembly.
- **Guesses**: rails and feet, arms, thickness, how far the backs fold forward, the belts' path in the pillar. Belts are drawn stowed. The side airbag sits inside the back and isn't drawn.
- **Known overlap**: back and cushion touch by 6 mm, and by 15 with the back flat, where foam gives way.
