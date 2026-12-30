# Computers, fuses, and relays

What thinks and switches in the cabin, and the big fuses at both ends of the 12 V cable. `blender/make.sh computers`.

- **All boxes come from `blender/electrics.py`** (`unit`, `relay`, `socket`, `ear`). Their sizes are in `SIZES`, by eye from photos of used ones: `private/photos/by-number/`.
- **What sits on what** is the catalog's drawing 84D231G for left-hand drive: the junction block with the body computer on its back at the driver's knees, the steering computer over the column, and the cage behind the glove box with the computers for hybrid, driving support, gears, and gateway.
- **The exact places are where the model has room**: `uv run blender/room.py free`. Take ± 60.
- **Guessed without a drawing**: smart key and immobilizer computers.
- **The rescue sheet disagrees** about the airbag computer: it puts it 13 cm farther to the front, where our orange cable comes through the floor. One of the two is off.
- The fuse box's own relays are in `bay-electrics-and-fluids`.
