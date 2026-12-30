# Covers under the car

Engine cover with its louvered panel, plate under the subframe, two covers beside the engine, and four under the floor, with their clips and bolts. `blender/make.sh under-covers`.

- **Its frame** is the car's: meters, y up, front `+z`, left `+x`. Clips slide out downward, bolts unscrew.
- **Every sheet is read off a photo of the loose part, in that photo's pixels**: `Photo` and `Tilted` in `build.py` turn them into the car's millimeters, and `field.Relief` stacks fields, beads, and seats on it. To correct something, look it up in the photo and change its pixels.
- **The engine cover is fitted by its own holes** to what holds them in NHTSA's photo from below (`frame/straight.mjs`): bumper panel, crossmember, side members, subframe. 14 holes, 24 mm off at worst.
- **`engine-under-cover-flap` isn't for the oil.** It's the louvered panel below the transaxle: the cover has three holes and three slots for it around two openings. For the oil change, the cover's right rear part folds down along its slit ("FOR SERVICE" is molded there).
- **The plate under the subframe** has its front clips in the subframe's holes, within 10 mm.
- **The side covers' height is a guess** from one tilted photo: 0.57 mm per pixel. The right one is drawn as the left one's mirror, though its rear edge is rounder.
- **The rear floor covers have no photo.** They follow Toyota's drawing, with the details of the front ones.
- **Heights** are between what's above (oil pan 224, fuel lines 229) and the published ground clearance.
- **Not drawn**: the small cover with an arch (51442-12210), since nobody says which side it's on, and the second kind of clip in the subframe's plate, whose number the drawing gives as X.
- The cover's front edge belongs to `assemblies/body` (`front-lower-panel`).
