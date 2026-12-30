# The brakes and wheels

The left front and left rear corner: wheel, brake, hub, and the parking brake. `blender/make.sh brakes-and-wheels` builds `brakes-and-wheels.glb` (759 KB, 53 and 71 draws, and the shared bolts) from `build.py`. With one set of wheels shown, a corner has about 55,000 triangles. Its caliper bolts and the front hub's and bracket's come from the shared library, by `factory/attach.mjs`.

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`. The origin is on the ground, midway between the axles. Track and wheelbase are the published ones, and the tires are round and unloaded, so the axles are 1 to 2 cm higher than in the parked car.
- **`front-left`, `rear-left`**: each has a `<corner>-hub` that turns, with all that turns along: disc, wheel, studs, nuts. Beside it: `<corner>-caliper` (slides, and carries piston, pins, hose, and bleeder), its bracket, and both pads. The rear has `parking-brake` too.
- **Two sets of wheels are in it, so hide one**: `wheel-summer-*` or `wheel-winter-*` (`extras.season`).
- **The right corners**: `addRight(scene)` in `right.mjs`, which is `blender/right.mjs`. It mirrors, and turns `extras.same` nodes around instead, since hubs, discs, wheels, and nuts have one number for both sides. Copied nodes end in `@right`. Positive angles and slides mean the same there: rolling forward, unscrewing, wearing.
- **Three frames in `build.py`**, explained at its top. `layout.json` says where the corners are, for `build.py` and `photos.mjs`.
- **The rest of the brakes** is in [brake-lines](../brake-lines/CLAUDE.md) (tubes, hoses up from the strut, the parking brake's cables, speed sensors) and [pedals](../pedals/CLAUDE.md). `hose` in `layout.json` is the hoses' way from the caliper to their next hold, for both files.
- **The parking brake's lever ends below the hub**, so that the cable's wire passes under it, between the hub's bolts and the adjuster. Its reach (127 mm from the pin) sets how far the pedal has to pull.
- `extras.out` is for exploded views only. The real order is `removal` in the parts list.

## How sure it is

- **Published**: discs, pads, front piston, hubs' diameters, summer tire, rim, nuts, and the bolts that the catalog prints a size for.
- **Discs**: by Brembo's drawings, with real holes, fins, chamfers, and grooves. What has no printed size was measured in them, within 0.4 mm. **The rear one is the disc on this car**, and only the depth of the step in its adjuster hole (2.8 ± 0.6 mm) keeps it from `exact`. The front one is Brembo's for the same number, and probably not the one on the car.
- **Fitted to photos**: both calipers and brackets, to four photos each, of used ones sold by this car's part numbers. The points miss by 12 px (front) and 7 px (rear) of 1,600. Sizes across are good to 3 to 6 mm, and sizes along the view to 6 to 10. The calipers were then slid along their pins to where new pads hold them.
- **The summer wheel** follows two photos of the American car's, which looks like the catalog's drawing for this one. Its outline lies on the first photo within a few mm. The second shows that the hub is level with the rim's lip, or a bit further out (51 ± 5 mm in front of the disc, drawn 46).
- **By a photo or a drawing, by eye**: cover, treads, shields, parking brake. The levers' and springs' places are only plausible.
- **Guessed**: the number of tread blocks; how deep the parking shoes sit (in the middle of the drum's turned part); the rear piston's and pins' length; the winter wheel, except that it has five wide silver spokes.
- **Which way the calipers face**: the front one is in front of its axle, the rear one behind it. Their bleeders would point down otherwise, and the shields' openings in the drawings agree. The rear one's 25 degrees above level are read off a drawing: ± 10.
- **The pedal closes the brakes**: `brake-pedal-turn` pushes the booster's rod, whose fluid moves all pistons until the linings touch (`press.mjs`, which writes the couplings). Caliper, piston, and pads each have a `…-press` node for that around the node that wear moves, so a worn brake works too. **Published are only the pistons' diameters.** The released gap (0.2 mm), the rod's free way, and the piston at the rod are guesses. The real car puts a computer and a pump in between, and brakes with its motor first: `press.mjs` says what's left out.
- **The pads' linings get thinner** by what their pad has moved (`shrink` in the parts list), so they always just touch the disc. Set both joints, or follow the couplings. The front wear indicators reach the disc before the lining is gone, as they should.
- **The front caliper sits 11.3 degrees above its axle**, and the hub's four bolts lie on a circle of 58.5 mm at uneven angles: from eight photos of knuckles (`frame/knuckle.mjs`), good to 1 mm and 2 degrees. Where the knuckle's face lies along the axle (62 mm behind the wheel's seat) is good to 5.
- **Not here**: knuckle, axle beam, drive shaft, and what else carries the corners. That's [steering-and-suspension](../steering-and-suspension/CLAUDE.md), and these corners hang on it.
- **The calipers' cylinders are open to the fluid**: hose, hollow bolt, port, and a square ring around the piston. The ways inside the castings are plausible, not known. `ways.json` has the hoses' middles, written by the build.
