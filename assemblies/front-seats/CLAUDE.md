# The front seats

Both seats from the rails up: slides, lifting gear, frame, springs, foam, covers, headrests, belts, and buckles. `blender/make.sh front-seats`. Drawing tools: `blender/seats.py`. Numbers: `blender/seats.json`. Sources: [seats.md](../../docs/measurements/seats.md), drawings 717850F (passenger), 717852F and 717849D (driver).

- **Its frame** is the car's. Only the left seat is drawn: `front-seats-mirror` holds the same meshes once more. Joints mean the same on both sides. What only one seat has comes after that, in `controls`, `driver_drives`, `wires`, and `slide_lock`.
- **Chain**: `front-seat-left` (slides) > `-arm-rear` (lifts) > `-cushion` (turns back, so it stays level) > `-back` (reclines) > `mount-front-headrest-left` > `front-headrest-left`. Turn only `front-seat-left-height`: the front arm, the cushion, and the lift's pinion follow.

## What holds what

- **On the floor**: `-rails` (lower channel, a ring in front, a foot at the rear), four bolts, two pegs, four hoods.
- **On the rails**: `front-seat-left`, the upper channels with a plate each. Two pairs of arms stand on it. The rear pair is welded to the tube that both sides share.
- **On the arms**: `-frame`, two pressed side plates with the pan between them. The `-springs` hang from the pan's four windows to the rear tube, the foam lies on them, then heater mat and cover. The node `-cushion` moves and shows the cover, so whatever sits on the cushion hangs there.
- **On the frame's rear end**: two `-recliner`s, bolted from outside (`-hinge-bolt`). They hold `-back-frame`: side shells, bent tube, the sheet with the headrest's sockets, and the rod between both hinges. Mat and wires (`-back-springs`), foam, heater mat, and cover sit on that, and the side airbag on its outer plate.
- **On the sides**: covers on both, `-hinge-cover` half rings, and guards on the frame's sharp ends.
- **Driver**: motors for slide (between the rails, a worm box on each rail runs along a fixed screw), height (pinion on a sector that's welded to the rear tube, five to one), back, and lumbar. Its harness moves along, and a slack lead ends at the floor's plug. **Passenger**: lever, bar, and a toothed lock on each rail that the bar tips out.

## How it's drawn

- **`Pad` with `cover=` draws only the sewn cover**, open where `gone` says so. `foam` fills it, with a hollow from `floor(up, x)`, and `mat` puts the heater between. All three share one grid, so they can't run through each other. Measured from the hinge, all heights above the frame are in `SIDE_TOP`, `SPRING`, `PAN_TOP`, `SKIRT`, `BACK_SIDE`, and `BACK_MIDDLE`.
- **At the hinges cushion and back are narrower**, since the recliners stand there. The side covers hide that.
- **Clash says 11.7 mm between back foam and back frame**: that's wrong, the frame's open sheets fool its count of inside and outside. A cut (`slice.mjs x=440`) shows them apart.

## Belts

`front-belt-left-pull` brings the tongue from the pillar into the buckle, and the rest follows. The build writes `belts.json`; then run `node blender/belts.mjs`, or the test fails. How: `worn` in `seats.py`. **A moved seat takes its buckle along, and the tongue follows** (`rides`: grids over the pull and the seat's own joint), and the test tries both ends of each. What the reel gives out is still for the seat at rest.

**Moved the airbag or changed the back's shape? Run `node blender/airbags-open.mjs`** (a minute and a half), then the airbags' test.

## How sure

- **Off photos**: outline and seams of the upholstery (American car with leather, and Toyota UK's). No panel is perforated in any.
- **From the drawings**: which pieces there are, what they hang on, and their rough shape. The pan's two grooves and four windows, the ring feet, the mat with its wires, the rod, the half rings, where the lumbar motor is.
- **From other Toyotas** (a second Prius' seat opened, the frame of a 2023 one): cream foam, bent wires with white clips, ribs behind the side cover, how pan and rear tube meet.
- **Guessed**: all sizes inside, the motors for slide, height, and back (that they exist follows from the switch), teeth, slide locks, the heater's wire, where rails and feet are, how far the backs fold forward, the belts' path in the pillar.
- **The catalog has no height adjuster for this passenger's seat**, so its arms are there and nothing turns them.
- **The feet stand on the carpet's level, and no member of the body is below them**: ours lie 65 mm in front and 170 behind. Neither place has a source.
- **There are no armrests on the seats**: the lid of the console is the armrest.
