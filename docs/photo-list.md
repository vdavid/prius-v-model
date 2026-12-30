# Photos that would help

All optional: nothing in the plan waits for these. They're for when something is open anyway. No measuring needed.

**How:** print [marker-sheet.pdf](marker-sheet.pdf) at 100%, and lay it flat beside the part. Take three or more photos with the phone's main camera at 1x, from 1 to 2 m: from the left, from the right, and from above. Keep the whole sheet in view, away from the picture's edges, and leave it where it is between photos. Stay clear from under a car that's only on its jack.

## A front wheel is off

1. **The whole wheel arch, from straight ahead, left, and right.** Settles where the strut, lower arm, and ball joint are, and the brake caliper's shape.
2. **The same view three times: steering straight, full left, full right.** Settles how far the rack moves, and the steering arm's length. This is the best one on the page.
3. **The wheel arch with the car on its wheels, then lifted, before the wheel comes off.** Same spot, sheet standing against the sill. Settles how far the suspension hangs down.

## A rear wheel is off

4. **The arch from the rear, the side, and below the bumper.** Settles the beam's pivot, the spring, and the shock absorber.
5. **Lifted and standing**, as in 3.

## The wiper area is off, for the spark plugs

6. **The whole engine bay from above, from the front, and from each side**, sheet on top of the engine. Settles where engine, inverter, and strut towers are to each other.
7. **The four ignition coils, straight from above.** Settles the bore spacing (we expect 87.5 mm) and which way the engine leans.
8. **An old spark plug lying on the sheet.** Settles its length, and shows how exact the method is.

## Whenever

9. **The engine bay with only the hood open**, as in 6.
10. **Hood and tailgate fully open, from the side.** Settles their opening angles.

If a plate is in the picture, that's fine: photos stay in the private folder.

## For agents: using the sheet

- `blender/photos.mjs` takes it as it is. Add the sheet's place to `SIZES` (for one lying on a known level: `sheetX`, `sheetY`, and `sheetTurn` in degrees), and give its corners as points that are computed from those. Tried on made-up photos: three cameras found the sizes of a 640 × 410 × 260 mm box within 4 to 20 mm, and one of six missed by 2.6 times its stated error.
- In `marker-sheet.svg`, a unit is 1 mm. The squares' outer corners are at x 15 and 195, y 15 and 282.
- **Two changes would make it better**, neither of them made yet: a `sheet()` helper for those points, also for a sheet that stands or leans, and finding the corners by software (they're ArUco markers, 4x4_50, ids 0 to 3). In the trial, exact corners halved the errors.
