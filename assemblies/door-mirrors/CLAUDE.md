# Door mirrors

Both mirrors, from the inside out: cast foot, post, folding motor, housing, and what the housing holds. `blender/make.sh door-mirrors` draws [renders/door-mirrors.webp](../../renders/door-mirrors.webp). They hang on the body's front doors (`joins.json`), and the right side has the left one's meshes below `door-mirrors-right`, which mirrors.

## What holds what

- **On the door**: `mirror-base` with gasket, clip, three bolts from inside the door, and `mirror-foot` (a cover) around it. The body's skin and the door's inner frame have one opening below it, where the real ones have a hole each.
- **On the base**: `mirror-post` with worm wheel and spring. None of it moves.
- **Around the post**: `mirror-left`, the joint `door-mirror-fold`. It holds the motor's case, whose arm is screwed to `mirror-housing`.
- **In the housing**: adjuster (three screws) > ball (`door-mirror-glass-tilt`) > white plate (`door-mirror-glass-swing`) > holder with heater > glass. The lamp's body (two screws) > lens. The cover snaps onto the rim.
- **Wires**: through the post's middle, so that folding only twists them. `mirror-harness` stays, `mirror-wires` turns with the head. The twist isn't drawn.

## The outside

- **`fit/fit.py`** reads the head's skin off eight photos at once: two loose left mirrors of this number, each from the front and from behind, and David's four photos of the car. Its page says how. `fit/read.json` has the pixels, `fit/head.json` the result, and `mirror_head.py` turns it into lines and places for the build.
- **`uv run assemblies/door-mirrors/fit/check.py`** says how far each line is off in each photo. **`node assemblies/door-mirrors/compare.mjs`** draws ours beside each photo, from its camera.
- **Mean and worst, in mm, through each photo's fitted camera**: outline 0.6 to 1.5 (3.1). Lamp's upper edge 2.1 to 4.1 (10, in the red one, which is seen steeply from above). Lamp's lower edge 1.4 to 3.1 (10.8, at one point of its tip). Cover's lower rim 1.8 (8.4). **So single spots are off by more than 3 mm**, and three photos put the same line up to 5 mm apart.
- **The skin has no dents** because fit.py lets its bending change only slowly, and keeps the loose photos' cameras near their start. Without that, cameras and a crumpled head fit the outlines as well.
- **The whole mirror slides onto the door's skin** (`on_skin`), 4 mm inward with the body of 2027.
- **Where it stands**: through the car's own camera the left one's outline is 3 mm off, the right one's 12. The two from behind don't count: their cameras are too far off at the mirror (their fit slid them by 60 and 155 mm along the view).
- **It starts from the American car's mirror** in Nieve5677's model (CC BY 4.0, [CREDITS.md](../../CREDITS.md)), and moves away from it as the photos say.
- **Things that the fit wasn't told**: the glass's proportion came out as 1.35, and the loose glass lying in a straight photo has 1.44.
- **ADAC measured the car with both mirrors as 2,050 and 2,055 mm wide.** That's told to the fit. The mirrors before this stood 50 mm further out.
- **There's no black band below a seam.** The cover is one painted piece down to the foot and the lamp, as the red and the white one show. On black paint one sees the horizon in it. Its real fold is lower, starts at the inner rear corner, and fades out over the lamp.

## How sure

- **Off photos**: head, cover's rim, lamp, opening, and glass (± 5). The foot's flat side on the door (± 5), the rest of the foot (± 10).
- **From the drawing 87C875C**: which pieces there are, and how they stack. Three screws in the retractor, six bolts for both, the lamp's outline with ears, the triangular arm.
- **From the teardown of a sibling's** (Prius of 2009 and Wish: other numbers): Torx screws from below, one screw through the housing's floor, two for the lamp, the foam above it, the orange seal of the motor's plug, the wires' way through the post, and colors.
- **Off sellers' photos of this number**: white plate and black box of the adjuster, holder with its terminals, three threads and pins of the base, the white plug.
- **Guessed**: all depths inside, all screws' places, the arm's two screws, the pivot (± 10 mm), its limit of 62 degrees, the glass's 6, and what's in the folding motor and the adjuster (`show`). The drive has a second gear in reality, which we don't have. Whether the lamp has LEDs.
- **Functions**: heated glass (terminals in the photo), electric folding (the retractor has a number), and the lamp are sure. The catalog has no lamp for the blind spot and no camera.
- **Weight**: 1.1 kg each as drawn. A shop says 1.50 kg with its box for the mirror of the 2010 Prius (87940-47180), which doesn't fold.

## Left to do

- A graded look check by a second agent.
- The lens: its long steps and white reflector are there, and its fine cross ribs at the tip are few.
