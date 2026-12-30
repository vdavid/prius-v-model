# Engine mounts

Four mounts with their brackets and bolts: right (chain end), left (over the transaxle), front (crossmember), and rear (subframe). `blender/make.sh engine-mounts` builds `engine-mounts.glb`.

- **Its frame** is the car's, in the car's millimeters (`bay.in_car()`). The places are in [frame/points.json](../../frame/points.json) and at the top of `build.py`.
- **All bolts turn** below their `mount-` nodes. The rubber doesn't bend yet, and the engine doesn't shake.

## How sure it is

- **Right**: the arm's outline, its rear bolt, and the stud are by three photos of this car with known cameras, ± 6. The whole mount sat 55 mm too high, because one photo can't tell a height. Guessed: cup, the three legs on the body, and the bracket below. The photos also show a bolt at the arm's front corner, whose number we don't know, so there's only its hole.
- **Front bracket**: bolted to the transaxle's three lugs, which photos place within 5 mm. Its bends are ours: no photo shows it.
- **Front**: 70 mm wide, a 14 mm hole, and 95 mm between its bolts are makers' sizes. Along the car ± 40.
- **Rear**: a photo of a used transaxle with both mounts on it (`private/photos/by-number/30900-47073/b-1.jpg`, 1.32 mm per pixel by the bell) has its feet 1,122 and 1,249 from the axles' middle, and ours are at 1,128 and 1,242. Its bushing is 119 mm above the feet there, ours 112.
- **Left**: photos of the 2010 Prius' mount give the kind. The place is the only free room between transaxle and inverter, ± 50.
- **Shapes** follow photos in `private/photos/by-number/` (12305-37160, 12315-37030, 12361-37150, 12372-37110). Beads, folded edges, and welds of the real sheets are missing.
