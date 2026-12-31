# The second row

Three seats, each on its own rails, from the frame up: pan, foam, covers, closed side covers, hinges, belts, and buckles. `blender/make.sh middle-row`. Drawing tools: `blender/seats.py`. Numbers: `blender/seats.json`. Sources: [seats.md](../../docs/measurements/seats.md), drawings 717842D (right), 717843D (between), 717844D (left).

- **Its frame** is the car's. The left seat is drawn, `middle-row-mirror` holds it once more on the right, and the one between is narrower.
- **Chain, outside**: `middle-seat-left` (slides) > `-tilt` (lower hinge: reclines, and tips forward to halfway) > `-back` (upper hinge: folds on, flat) > headrest. **Flat is `middle-seat-left-tilt: 40` with `middle-seat-left-fold: 70`.** Turn the first one first.
- **Chain, middle**: `middle-seat-center` > `-back`, one hinge: `middle-seat-center-fold: 110`. −15 is reclined.

## What holds what

- **On the floor**: `-rails`, four bolts, two pegs, hoods over the front feet. At the rear a flat frame lies around each slot in the carpet.
- **On the rails**: `middle-seat-left`, the upper channels, with a toothed lock on each that the bar tips out. `-frame` stands on them: two tubes, a waved pan, ears at the rear. Foam and cover lie on it.
- **On the ears**: `-hinge-base`, two brackets and a thick tube, four bolts. Around that tube turns `-tilt`, the plates up to the second hinge. `-back` turns there: `-back-frame`, foam, cover, board, and the ring for a child seat's strap.
- **On the sides**: `-side-cover-1` (inside, slim) and `-2` (outside, with lever and button), closed shells with ribs. Behind each a fork-shaped `-hinge-plate`. `-collar` and `-flap` close the gaps around the upper hinge.
- **Cable**: from the shoulder's lever down inside the back. Its last piece bends between back and base (`flex`).

## Good to know

- **Belts**: as in front (`middle-belt-left-pull`), and they follow a seat that slides. A tilted or folded back changes nothing for them. The roof belt has a lower tongue that goes into its own buckle first (`middle-belt-center-hook`). The outer reels stand behind the door opening, above the wheel arch.
- **Before folding**: headrest at 0, the front seat not too far back, and the middle belt unhooked, as the manual says. Nothing in the data stops you.
- **Flat, the boards are 725 above the ground**, 12 above the load floor. Photos can't tell better than ± 40.
- **The drawings show two axes at the foot of the back's frame**, a thick tube and a hinge with a disc above it. That fits the two steps of folding.
- **Everything between cushion and carpet has 45 mm.** Pan, rails, locks, and bar share it, so the bar turns by 3.5 degrees only.
- **Off Toyota UK's photo from the side** (`cabin/uk-13-big.jpg`, brightened, with the cushion's length as the scale, ± 25 mm): the outer side cover, its lever and button, and the hoods at the rails' front ends.
- **Guesses**: all sizes of the frames, the second hinge's distance, how the locks look, the cable's way, all thicknesses, rails, feet, and both places of the middle belt in the roof.
- **Not drawn**: the locks inside the hinges, so the levers and their cable end there without freeing anything. The hooks for child seats, only their tags.
