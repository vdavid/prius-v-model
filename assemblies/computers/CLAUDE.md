# Computers, fuses, and relays

What thinks and switches in the cabin, and the big fuses at both ends of the 12 V cable. `blender/make.sh computers`.

- **All boxes come from `blender/electrics.py`** (`unit`, `relay`, `socket`, `ear`). Their sizes are in `SIZES`, by eye from photos of used ones: `private/photos/by-number/`.
- **What sits on what** is the catalog's drawing 84D231G for left-hand drive: the junction block with the body computer on its back at the driver's knees, the steering computer over the column, and the cage behind the glove box with the computers for hybrid, driving support, gears, and gateway.
- **The exact places are where the model has room**: `uv run blender/room.py free`. Take ± 60.
- **Guessed without a drawing**: smart key and immobilizer computers.
- **The airbag computer** stands 5 cm behind where the rescue sheet has its symbol (z 832): farther in front, the fork of the rear air duct and the orange cable's plate are in its way, and both are drawn by other sources.
- The fuse box's own relays are in `bay-electrics-and-fluids`.
- **The fuse box's big fuses** (`BIG_FUSES`) sit below the engine computer, where the bay has room. That's a guess: the computer's place is by three photos, so they had to go.
