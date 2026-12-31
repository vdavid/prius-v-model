# The load floor

Deck boards, the boxes and tools under them, trim over the wheel arches with cup holders and lamp lids, sill plate, hooks, the luggage cover, and the cabin's carpet with its pads and mats. `blender/make.sh load-floor` draws it with all three rows (`joins.json`), and `--clash` checks all of them, the 12 V battery, and the body against each other.

- **What fits in the car**: `node assemblies/load-floor/space.mjs` measures the free space in the built models, and `… space.mjs 1700x900x600` says whether a level box fits, and where. It takes joints too, so any mix of seats can be tried. Belts are left out: they hang aside.
- **Its frame** is the car's. The left side is drawn, and mirrored: behind each arch a wall faces the tailgate, as in two photos. The right side board hides the 12 V battery.
- **The arch's box leans back at its front end** (`leaned`), so the second row's backs recline beside it without touching.
- **What moves**: `deck-board` lifts at its rear, the rings of the hooks fold up, and the luggage cover goes from its place below the floor (`luggage-cover-hang`) to behind the second row, turns its flap to the headrests, and rolls out to the brackets by the tailgate (`luggage-cover-pull`, which turns the roller too). Its way up is a straight line in the model: lift the boards first.
- **Where the tools are**: the center box goes 345 deep only in its front half. Behind that, the hollow of the body is free, and there lies the holder of foam, a half moon as in the manual's drawing (p494). Drawn as deep all over, the box had left no room for it.
- **The carpet** is a height over x and z (`ground`), and mats, clips, and hooks lie on it. `THROUGH` has what stands through it: the hybrid battery and the grille of its fan. Moved one of those? Change it there.

## How sure it is

Free space, ours against Toyota's: length 340, 960, and 1,790 mm with seven, five, and two seats (375, 985, and about 1,830). We count between 25 and 85 mm above the floor, where the backs have already leaned in. Between the wheel arches 980 (995), behind them 1,580 (1,580). The volumes to the roof are 270, 752, and 1,535 l, where 232, 784, and 1,750 are published. Toyota counts them in blocks of one liter. We count wherever such a block's smallest side gets in, which is still more. **Lengths and widths went into the model, so only the volumes are a real test.**

- **Height**: to the headlining of [cabin-trim](../cabin-trim/CLAUDE.md), 724 with seven seats and 795 with five, where Toyota says 730 and 775.
- **By eye**: the trim's height over the arches, its shape beside the battery, boards' outlines, side box, hooks, tools, and the cover's size and holders.
- **The tray is 345 deep, by Toyota**, counted from the load floor's upper face. That's our reading. Its deep part is 524 wide by eye, since the silencer and the filler pipe hang beside it, and 129 long.
- **Between the folded third row and the board is a gap of about 5 cm.** The real seat has a flap there, or a longer carpet. No photo shows it.
- **The carpet's height**: 312 in the front footwell, ± 15 (`FOOT`), by Toyota's 1,220 mm from floor to lining. The accelerator's foot, the ducts beside the tunnel, and the pads over the sheet at 256 fit with that. Under the front seats and in the second row's footwell it's 350, an estimate, ± 40. Under the second row it's 479 (`DECK`), just below the cushions, and the rails run in slots (`RAILS`), by Toyota UK's photo from the side.
- **It's 14 mm thick with its felt**, and 5.5 over bolts and ducts (`thick`). By drawing 584481D it's one piece, with openings for the front seats' feet (`FEET`), stamped fields under the second row, and it climbs the front wall where neither pedals nor the heater are in the way.
- **Eight pads lie below it** (`pads`): each fills what's left between `sheet_below` and the carpet, inside an outline by eye off the drawing. The felt mantle over the battery's nose is much smaller than Toyota's, which also covers its sides.
- **The rest for the left foot** is a ribbed pad on the carpet. By eye: no photo shows it.
