# The third row

Two seats on one frame, with belts and buckles. `blender/make.sh rear-row`. Drawing tools: `blender/seats.py`. Numbers: `blender/seats.json`. Sources: [seats.md](../../docs/measurements/seats.md).

- **Its frame** is the car's. The left seat is drawn, `rear-row-mirror` holds it once more on the right.
- **Turn only `third-seat-left-fold`** (−12 reclined, 111 flat). The cushion sinks by itself: it's a child of the back, hangs on its ears, and its front stands on `third-seat-left-arm`. `linkage.mjs` solves the four bars from the pins in `seats.json` and writes the couplings. **Moved a pin? Run it, `parts fmt`, and the test.**
- **Belts**: as in front (`third-belt-left-pull`).
- **Before folding**: headrest at 0, and both buckles stowed (`third-buckle-left-stow: 90`).
- **Folded, the carpet on the backs is level with the load floor**, 713 above the ground, and the headrest hangs in front.
- **The pins are guesses.** That there's an arm in front and an ear at the rear is from the drawing 717838G. They're set so that the cushion drops by 65 to 80 mm, which is what the flat back needs. For most pins it doesn't: the arm locks, or the front stays up.
- **Guesses too**: the frame on the floor, thicknesses, the belts' path over the wheel arch.
