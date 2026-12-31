# The second row

Three seats, each on its own rails, with belts and buckles. `blender/make.sh middle-row`. Drawing tools: `blender/seats.py`. Numbers: `blender/seats.json`. Sources: [seats.md](../../docs/measurements/seats.md).

- **Its frame** is the car's. The left seat is drawn, `middle-row-mirror` holds it once more on the right, and the one between is narrower.
- **Chain, outside**: `middle-seat-left` (slides) > `-tilt` (lower hinge: reclines, and tips forward to halfway) > `-back` (upper hinge: folds on, flat) > headrest. **Flat is `middle-seat-left-tilt: 40` with `middle-seat-left-fold: 70`.** Turn the first one first.
- **Chain, middle**: `middle-seat-center` > `-back`, one hinge: `middle-seat-center-fold: 110`. −15 is reclined.
- **Belts**: as in front (`middle-belt-left-pull`), and they follow a seat that slides. A tilted or folded back changes nothing for them. The roof belt has a lower tongue that goes into its own buckle first (`middle-belt-center-hook`). The outer reels stand behind the door opening, above the wheel arch.
- **Before folding**: headrest at 0, the front seat not too far back, and the middle belt unhooked, as the manual says. Nothing in the data stops you.
- **Flat, the backs' rear is 725 above the ground**, 12 above the load floor. Photos can't tell better than ± 40.
- **Between cushion and back is a strip of its own** (`lower_back`): it tilts, and doesn't fold.
- **The outer side cover, its lever, and the hoods at the rails' front ends** are off Toyota UK's photo from the side (`cabin/uk-13-big.jpg`), brightened, with the cushion's length as the scale, ± 25 mm.
- **Guesses**: the second hinge, all thicknesses, rails, feet, and both places of the middle belt in the roof.
