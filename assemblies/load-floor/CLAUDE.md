# The load floor

Deck boards, the tray under them, trim over the wheel arches, sill plate, hooks, the rolled-up cover, and the cabin's carpet. `blender/make.sh load-floor` draws it with all three rows (`joins.json`), and `--clash` checks all of them, the 12 V battery, and the body against each other.

- **What fits in the car**: `node assemblies/load-floor/space.mjs` measures the free space in the built models, and `… space.mjs 1700x900x600` says whether a level box fits, and where. It takes joints too, so any mix of seats can be tried. Belts are left out: they hang aside.
- **Its frame** is the car's. The left side is drawn, and mirrored.
- **What moves**: `deck-board` lifts at its rear, and the rings of the hooks fold up.

## How sure it is

Free space, ours against Toyota's: length 340, 960, and 1,790 mm with seven, five, and two seats (375, 985, and about 1,830). We count between 25 and 85 mm above the floor, where the backs have already leaned in. Between the wheel arches 980 (995), behind them 1,580 (1,580). The volumes to the roof are 266, 763, and 1,583 l, where 232, 784, and 1,750 are published. Toyota counts them in blocks of one liter, which leave corners empty, and we pour. **Lengths and widths went into the model, so only the volumes are a real test.**

- **Height**: to the headlining of [cabin-trim](../cabin-trim/CLAUDE.md), 724 with seven seats and 795 with five, where Toyota says 730 and 775.
- **By eye**: the trim's height over the arches, its shape beside the battery, boards' outlines, side box, hooks, and the cover's size. How the cover hangs when it's in use isn't modeled.
- **The tray is 345 deep, by Toyota**, counted from the load floor's upper face. That's our reading. Its deep part is 524 wide by eye, since the silencer and the filler pipe hang beside it.
- **Between the folded third row and the board is a gap of about 5 cm.** The real seat has a flap there, or a longer carpet. No photo shows it.
- **The carpet is one plain sheet** without the footwells' slopes. Its height follows from 1,220 mm between floor and lining.
