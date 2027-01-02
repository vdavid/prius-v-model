# Insides of the doors

What's behind the outer panels of all four side doors: inner frame, window lifter, glass channels, lock, handles, check strap, hinges, seals, lining, switches, and speaker. `blender/make.sh doors` builds `doors.glb` and draws [renders/doors.webp](../../renders/doors.webp).

- **It hangs itself on the car**: its own `joins.json` puts `doors-on-front-door-left` and the like on the body's doors, and the lifters' rails on the windows in [glass](../glass/CLAUDE.md). So `body` needs to know nothing. An app loads body, glass, and doors, and joins them by that file.
- **Nothing is placed by hand on the outside**: all follows `ring` and the outlines in [shape.py](../body/shape.py), as z, y, and a depth behind the skin. **Rebuild after each change there**: body and glass first, then `make.sh doors`, `make.sh tailgate`, and `write-motion.mjs`. The tests say when they're apart.
- **Front and rear share every function**, and the right side has the left one's meshes, below `doors-right`, which mirrors. Only the switches differ: four windows for the driver.

## What moves

- **Window**: `front-door-window-turn` leads (the glass's own joint). Its rail sits on the glass, a table gives the main arm's angle, the crossing arm turns twice as far back, and the motor's pinion follows by its teeth. The test holds the arm's end to the rail within 1.5 mm.
- **Door**: the check strap turns to point through its box, and the latch fork is turned by the striker, which stays on the body. Free after 2 degrees.
- **Handles**: the outer and the inner one both turn `…-lock-release-lever`, a grid that takes the stronger of the two, and that lifts the pawl.
- **In the lock** (`works`, `lock_case`): handle > rod or cable > `-lock-release-lever` > `-lock-link` > `-lock-pawl` lets go of `-lock-fork`. `-lock-wheel-turn: 100` (the motor, worm and all) or the inside knob swings `-lock-lever`, which tips the link aside: then neither handle lifts the pawl, and a test says so. The two don't move each other in ours, while the real knob goes along with the motor. **Outside off six photos** (black tray, white lid, foam ring, steel face), inside by how such locks work: nobody has shown one opened. The case is smaller than the real 19 cm, since glass and frame leave no more. The key's cylinder has no way to the lock yet.
- **For one door only**, name its node: `'front-door-turn/front-door-left': 58`. What's coupled follows on that side alone.
- Curves are computed in `build.py` and written to `motion.json`. The couplings in the parts list are copies of them: after a rebuild on a changed outside, run `node assemblies/doors/write-motion.mjs`, for the tailgate too.

## How sure it is

- **Rear door: off two photos of this very door from inside** (67004-47180), through a camera fitted to the body's lines (`fit/places.py`, corners miss by 4 to 35 px of 2,048). Holes, speaker, lock, handle, clips, and how low the window goes: ± 15 mm.
- **Lifter**: its arm's length and where it stands come from the same photo. Front and rear have the same number, so the front one is a copy, carried along with the glass. ± 50 mm there.
- **Linings are in `linings.py`**: one height over an upright plane, not over the leaning door. Fields have outlines in the photo's pixels (`FIELDS`), and `OUT` says how far each stands out. **Front: off a straight photo of this part** (`doors/lining-f2.jpg`), ± 10 mm. `lining-f1` is another car's. **Rear: off Toyota UK's photo across the cabin**, brightened (`-level 0,45% -gamma 1.6` shows all of the black plastic), through a plane fitted to belt, handle bowl, and speaker, ± 15 mm.
- **TripoSG made very good shapes of `lining-f2` and `-f3`** (`private/imports/ai-triposg/raw/front-door-lining.*`). Used for which field stands before which, and not as the surface: bent onto the photo by landmarks, its straight edges came out wavy. A drawn field with `ramp` edges is sharper.
- **How far the armrest stands out** is what's left between lifter (its room is a guess) and seat: 66 mm in front, where the made shape has 95.
- **The seal and the sheet have a square lower rear corner at the front door, and the real ones a round one** (`seats/rj-353795.jpg`): bare paint shows there.
- To judge its shape, draw it gray (`color` in a shot): black on black hides every edge.
- **The front inner frame's holes are off a drawing only.** Used doors that shops list as 67002-47040 are the second Prius', so don't take them.
- **The frame is as deep as glass and lifter need** (`Door.room`): 104 mm in front, 103 behind, and 16 more for the lining. Above, below, and at the dashboard the front one is thinner (`slim`). A test looks from the cabin, since the front lifter once stood 40 mm in front of its lining.
- **Guessed**: all depths, front lock's height, the front lifter's height, hinges' heights, check strap's ends (its stroke comes out at 18 mm, real ones have more), teeth, seals' sections.
- **Known overlaps, up to 8 mm**, are in `blender/overlaps.json` with their reasons: seals where they're pressed, strikers whose notch isn't cut out, and the front lifter's arms at the armrest.
- **The rear inner handle is at z −485**, by a photo across the cabin. The frame's hole at −322 is for a small speaker, which the American car has there.
- **The front lock's striker stands on the pillar's face**, and looks forward into the lock.
- **The front lock's case stands outside of the window**, 26 mm further out than its latch would have it, the run and its guide have no outer leg beside it, and the harness runs below the lifter: the lowered glass takes all other room. The latch itself moves out with the glass, where that stands less than 46 mm behind the skin.
- **The front inner handle's two cables run between frame and lifter**, and cross to the lock behind the rail's rear end. Anywhere else the rail cuts them on its way down.
- **The rear door's seal runs between hinges and window** (`front = 71`), in front of the window's rubber all the way up. By reason, no photo shows it.
- **`window_frame`** is the sheet around each window that carries the seal. Without it, rain ran past the glass into the cabin.
- **Impact beams**: only Toyota's word says that they're there. Their shape is by eye.
- **Not here**: the sunshade can't be pulled out, no wiring, no key, and the outer handle's cover isn't a piece of its own.
