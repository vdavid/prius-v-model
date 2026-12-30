# The brake lines

What runs from the booster to the four corners: tubes, joints, clips, and hoses, the pump that feeds the booster, the parking brake's two rear cables, and the speed sensors with their cables. `blender/make.sh brake-lines` builds `brake-lines.glb` (440 KB, 66,000 triangles) from `build.py`, in the car's millimeters. **`node assemblies/brake-lines/system.mjs` draws the whole brake system** with suspension, booster, and pedals: [renders/brake-system.webp](../../renders/brake-system.webp).

- **It hangs on the suspension**: [its `joins.json`](../steering-and-suspension/joins.json) puts `front-line-knuckle` onto the knuckle and `rear-line-arm` onto the axle's arm. Hoses and cables between them and the body are `flex` skins, so they follow by themselves when a wheel steers or moves.
- **Tubes are drawn for both sides**, since they differ. The corners (`front-left-lines`, `rear-left-lines`) are the left ones: the suspension's `right.mjs` mirrors them along, and the one here does it when the lines stand alone. The two rear cables have their own lengths, so both are drawn on the left, with `extras.side`.
- **The front hose is in two files**: from the caliper to the strut in [brakes-and-wheels](../brakes-and-wheels/CLAUDE.md), since it follows the caliper, and from there up here. Its place on the strut is in that folder's `layout.json`, and both read it.
- **The parking brake**: `parking-pedal-turn` pulls the equalizer ([pedals](../pedals/CLAUDE.md)), that pulls `parking-brake-rear-wire` on both sides, and each its lever.

## How sure it is

- **`lines.json` is the good part**: the tubes under the floor and both rear cables, read off the crash lab's photos from below. Across and along the car ± 15 to 30, in height ± 25. **The cables' tubes come out as 1,668 and 1,619 mm, and Triscan publishes 1,677 and 1,618.** That also says which cable is which: the longer one is the left one.
- **What carries over from the American five-seater** in those photos: the axle's end surely, since the beam is the same part. The floor probably: the seven-seater has its hybrid battery between the front seats. Whether the American car's cables have the same numbers isn't looked up, but Triscan's lengths are for ours, and they fit the way in the photos.
- **The braided steel hoses and blue fittings in photo P024 are the crash lab's**, for stopping the car. They're not brake lines.
- **In the engine bay, all is a guess** between known ends: the line diagram says what connects to what and with which clip, and nothing says where.
- **The pump** lies across the car under the booster: block on the engine's side with the fuel tubes beside it, both cans and their studs to the left. That's sure, by Toyota's drawings (`toyota-d0h`). Where exactly is ± 50: it's what the drive motor's cable, the strut tower, and the booster leave free. It's drawn with its cans to the front, and `PLACE` turns it. Where its bracket is bolted on is a guess
- **Hoses**: the front one's length is published, and its hold on strut and wheel house is a guess that clears spring, strut, and wheel in 39 poses. At full lock it touches the strut by 2 mm, and with the wheel hanging also the stabilizer link by 4. The parking cable touches the axle's arm by 6 mm when the wheel hangs.
- **Left out**: the sensor in the rear hub, the plugs' wiring, 44521-47010, and the third nut of the pump's bracket.
- **The three clips that hold brake and fuel tubes together under the floor** (77298) belong to the fuel lines.
- **The body shell's plain floor is at 205 to 212**, so it hides the tubes, which are at 222. The real one is higher there.
- **Tubes and hoses are hollow**, and the build writes their middles to `ways.json`. The leak test follows them from the booster to the left calipers, and on the right to the union and the axle: the right corner's hoses are the left ones mirrored.
