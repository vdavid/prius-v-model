# What holds, seals, and finishes the outside

113 small and hidden parts of the body and the doors: both bumper beams with foam and arms, trays, air guides, hood hinge, lock, and cable, wheel liners, sill covers, black door trims, moldings, and all their clips. `blender/make.sh outside-fittings`.

- **`fittings_plan.py` is the list**: name, kind, catalog groups, number, how many, and what for. `build.py` draws each, and fails when one is missing. `write.py` puts new ones into `parts/` and writes `why/body/outside-fittings.md`.
- **It hangs on the body** by `assemblies/body/joins.json`: what's on hood, tailgate, and doors moves with them.
- **What lies on a panel follows the skins** ([shape.py](../body/shape.py)): `on_skin` for strips, `patch` for sheets behind a panel. So rebuild it after each change there (`assemblies/body/all.sh`).
- **The wheel liners and the lock's beam are drawn by [body-shell](../body-shell/CLAUDE.md)'s functions**, but as parts of their own: both are bolted, not welded.
- **What one sees with the hood open is measured**, and lives in `fittings_front.py`: the cover over the radiators with its two labels, its rubber, the hood's stops, its lock, and its mat. Off three photos of this car with fitted cameras (`node blender/our-bay.mjs`), 5 mm in the middle and 12 at the cover's ends. **Check there before you move one.**
- **How sure, for the rest**: which parts there are, and what each is fixed to, is the catalog's. Shapes are its drawings by eye, depths are where there's room, and counts of clips are by eye. No photo of any of these numbers yet, so all are `rough`.
- **One node never stands for two catalog parts that differ.** What's still missing on the car: `go run ./cmd/parts status -missing body`.
