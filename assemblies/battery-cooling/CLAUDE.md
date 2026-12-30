# What cools the hybrid battery

The grille under the right front seat, the fan below it on its bracket, and the long flat duct to the battery's rear right corner. `blender/make.sh battery-cooling`.

- **Its frame** is the car's. The two ducts behind the battery, and the channels beside the cells, are in [hybrid-battery](../hybrid-battery/CLAUDE.md). Both builds read the battery's place from `frame/points.json`, but `FOOT` and `WAY` here are numbers in the car: moved the battery? Move them too. The test holds them together.
- **What moves**: `battery-blower-wheel`, clockwise from above.
- **The air's way is tested**: `node blender/leaks.mjs battery-air` goes from the grille through all 54 gaps between the cells to the slots of the left duct.
- **From the catalog's drawing 828292A**: every shape, that the grille looks to the front, and that the duct first goes to the car's left, then to the rear. **From a mechanic's film** (`private/photos/hybrid-battery/14-fan-video-frames.jpg`): the wheel with its five spokes, the bracket's pressed ring, and that all of it is under the front right seat, near the sill.
- **Guessed**: all sizes but the wheel's and the mouth's, the exact place (± 60 mm), and the bracket's feet: in the car it's bolted to a cross member, which the shell doesn't have.
- **There's no filter in the catalog for this car**, only the grille's grid.
