# The brakes and wheels

The left front and left rear corner: wheel, brake, hub, and the parking brake. `blender/make.sh brakes-and-wheels` builds `brakes-and-wheels.glb` (1.1 MB, 62 and 74 draws) from `build.py`. With one set of wheels shown, a corner has about 50,000 triangles.

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`. The origin is on the ground, midway between the axles. Track and wheelbase are the published ones, and the tires are round and unloaded, so the axles are 1 to 2 cm higher than in the parked car.
- **`front-left`, `rear-left`**: each has a `<corner>-hub` that turns, with all that turns along: disc, wheel, studs, nuts. Beside it: `<corner>-caliper` (slides, and carries piston, pins, hose, and bleeder), its bracket, and both pads. The rear has `parking-brake` too.
- **Two sets of wheels are in it, so hide one**: `wheel-summer-*` or `wheel-winter-*` (`extras.season`).
- **The right corners**: `addRight(scene)` in `right.mjs`. It mirrors, and turns `extras.same` nodes around instead, since hubs, discs, wheels, and nuts have one number for both sides. Copied nodes end in `@right`. Positive angles and slides mean the same there: rolling forward, unscrewing, wearing.
- **Three frames in `build.py`**, explained at its top. `layout.json` says where the corners are, for `build.py` and `photos.mjs`.
- `extras.out` is for exploded views only. The real order is `removal` in the parts list.

## How sure it is

- **Published**: discs, pads, front piston, hubs' diameters, summer tire, rim, nuts, and the bolts that the catalog prints a size for.
- **Fitted to photos**: both calipers and brackets, to four photos each, of used ones sold by this car's part numbers. The points miss by 12 px (front) and 7 px (rear) of 1,600. Sizes across are good to 3 to 6 mm, and sizes along the view to 6 to 10. The calipers were then slid along their pins to where new pads hold them.
- **The summer wheel** follows two photos of the American car's, which looks like the catalog's drawing for this one. Its outline lies on the first photo within a few mm. The second shows that the hub is level with the rim's lip, or a bit further out (51 ± 5 mm in front of the disc, drawn 46).
- **By a photo or a drawing, by eye**: cover, treads, shields, parking brake. The levers' and springs' places are only plausible.
- **Guessed**: hat thickness (7 and 6.5 mm), which sets where the hubs are; the number of cooling fins and tread blocks; the rear piston's and pins' length; the winter wheel, except that it has five wide silver spokes.
- **Which way the calipers face**: the front one is in front of its axle, the rear one behind it. Their bleeders would point down otherwise, and the shields' openings in the drawings agree. The rear one's 25 degrees above level are read off a drawing: ± 10.
- **The pads' linings don't get thinner** when a pose wears them: they sink into the disc. The front wear indicators touch the disc before that, as they should.
- **Not here**: knuckle, axle beam, drive shaft, and the rest of the hoses. So the hub's and brackets' bolts end in the air.
