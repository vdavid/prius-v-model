# The frame: where the big things sit

`points.json` has the car's hard points: wheels, pivots, axes, and mounts. **Place every assembly by it**, so that parts built by different agents meet. The picture: [renders/frame.webp](../renders/frame.webp).

- `go run ./cmd/frame list rear-axle`: a region's points with their errors. `status` counts how many are known, and how well. `check` holds the file to its rules, and `go test ./...` runs it too.
- `node frame/draw.mjs` draws the picture. It needs car-logger beside this repo.

## How to read it

- **Millimeters in the car's axes**: `at` is [to the car's left, up, to the front], from the ground in the middle between the axles. For meters, divide by 1,000. In a `build.py`: `X = -z, Y = -x, Z = y`.
- **`error` is for each axis: nine times out of ten, the real place is within it.** About half are published, measured, or fitted to photos. The rest are estimates, and so are their errors. **`null` is unknown**, and `why` says what we do know.
- **The wheels hang where the brakes' model has them**: round, unloaded tires, axles at y 326. The parked car's are 10 to 15 mm lower, so heights from spec sheets get 13 mm more here.
- `mirror: true`: the right side has the same point at −x. `axis`: a pivot's or a bolt's direction. `also`: what another source says.
- **`links` are distances that a source gives.** They're often much surer than the places: an arm's two pivots are 297 ± 14 apart, wherever the arm is.

## What moves together

The error to the car is big, and between neighbors small. So when you build two parts of one group, take the difference between their points, and trust it.

- **Front suspension**: ball joint, arm, subframe, rack bolts, and the engine's rear mount are one chain. Its scale is the open question: the knuckle's photos put the ball joint at x 700, the photo from below at 722, and we build with 705. So the whole chain may be 3% wider, 10 mm at the subframe's bolts. **The pivots passed a test that they didn't know of**: with them, the steering gives the wheel angles that follow from the turning circle (`node assemblies/steering-and-suspension/linkage.mjs`).
- **Engine bay**: engine, inverter, and wipers come from one scan and photos laid into it. Among them ± 4 to 12 mm. **The bay's height**: the scan counts from the ground of a car whose hubs are at 301, ours are at 326. So all of them got 25 mm more than [engine-bay.md](../docs/measurements/engine-bay.md) says, good to ± 18. The rescue sheet's outline agrees: its hood is at y 1,037 ± 20 above the hood seal (z 1,501), and lifted seal plus hood make about 1,025. So does the differential, which comes out 16 mm above the hubs with the engine leaning 13.7 degrees. **And all of them sit 20 mm farther to the rear than the scan says**: in NHTSA's photo from below, the oil pan's middle is at z 1,620 and the differential near 1,368, where the scan's engine had them at 1,640 and 1,400. The scan's axle was only known to 15 to 20 mm.
- **Rear axle**: the beam's points are within 20 mm of each other. Its height at the front end is a guess.
- **Cabin and glass**: read off one drawing, good to 20 to 50 mm.

## Changing a point

- **Better source? Change it here first**, then in the assembly, and move the points of its group along. Keep the old value in `also` when the two disagree by more than their errors.
- Add the point you need, with its source and an honest error. A source goes into `parts/sources.json`, or into `sources.json` here if only the frame uses it.
- Draw the picture again, and look at it: a wrong sign shows at once.

## How the points were found

1. **A used part's photos, fitted** (`fit.mjs`, with `subframe.mjs`, `beam.mjs`, `arm.mjs`, `knuckle.mjs`): the best for pivots. Four shops' photos of the subframe agree within 4 px of 1,600, with 72 points. Sellers of used parts list by Toyota number, and every hole counts, left and right. One size sets the scale: a bushing's published diameter, or the EUR pallet (1,200 x 800 mm) that the beam lies on.
2. **Toyota Germany's rescue sheet**: a side and a top view of this very seven-seater, as vectors. 1 pt on the page is 10.63 mm, by the wheelbase. **Heights are 3.5% too big, and widths 2%**, by the published height and width. Lines (doors, glass, seats) are good to 10 to 40 mm. **The colored boxes are symbols**: tank, inverter, and hybrid battery have wrong sizes.
3. **NHTSA's crash tests**: 20 distances from the rear end, measured on a Prius v. Free, through its API. Take doors and the steering wheel: two labs agree within 10 mm on the 2010 Prius. Don't take engine and firewall: there they differ by 140 to 320 mm.
4. **NHTSA's photos from below**, P024 (front) and P026 (rear) of test 8106 (`underbody.mjs`, fitted together with the used parts, 5 px off on average). The American five-seater of 2013, on a hoist, so its wheels droop. **Front suspension, steering, subframe, engine, transaxle, and rear beam carry over. Tank, exhaust, and everything behind the axle may differ**, and its spare wheel tub does. To place something else that shows: `onHeight(camera, [x, y], height)` gives where a pixel is, and 50 mm of wrong height moves it by up to 20. Don't take the front tires' edges: the wheel arch hides them, and they made everything 7% smaller. **Between the axles of the engine bay, the near photo is up to 40 to 70 mm off along the car**: it has the oil pan and the drive shafts apart by 60 mm more than they are. Ask photo 101 there.
5. **The bay scan**, [engine-bay.md](../docs/measurements/engine-bay.md).
6. **Reasoning**, where parts touch or have to clear each other. Always `estimated`.
7. **All of the underbody from 14 to 16 m away** (`far-below.mjs`): NHTSA's tests 8108 and 8110 turned the car on its side. Fitted with P024 and P026, near and far views of one bolt give its height too, ± 30 mm, and across and along ± 10. `node frame/below.mjs '{"clip": {"26": [269, 636], "69": [1084, 674]}}'` turns pixels into places. Both cars had been crashed: 8108's floor is straight where it can be checked, and everything of 8110 in front of z -770 is bent by up to 56 mm. Don't use it there. Which places rest on what: [docs/sources.md](../docs/sources.md), `nhtsa-underbody-far`.
