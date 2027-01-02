# The wiring

20 harnesses with 129 runs, 55 m in all, with their channels, connector holders, and grommets. The thick cable under the car is `floor-cable`. `blender/make.sh wiring`.

- **Up the windshield's pillars, the lines are drawn by hand** (`BY_HAND` in `harness_ways.py`), between steel and cover: `room.py`'s grid finds no way there and goes through the cabin, where one sees it. It also works on what `node blender/room.mjs` last wrote, so run that first after a neighbor changed. Those places are numbers: when the pillars move, move them by what the glass's edge and the door opening's flange moved there, or the cable shows beside the cover.
- **`harness_ways.py` says where each run goes**, how thick it is, and which plug is at its end. A branch starts at a share of its trunk. After a change there, or in a neighbor:

      node blender/room.mjs --without wiring
      uv run blender/room.py routes assemblies/wiring/harness_ways.py --again      # 25 seconds. Writes routes.json, which build.py draws
      blender/make.sh wiring

- **How sure it is**: floor, roof, and tailgate follow the catalog's drawings through a fitted camera, ± 60 mm at their given places. Under the hood the drawing is read by eye, ± 100. Behind the dashboard and in the doors, only what's connected is known, and the way is the shortest with room. **Between its given places every way is a guess**, and what each branch leads to is by reason, not by a wiring diagram.
- **Both floor harnesses run below the rear doors' step and up beside the seats' hinges onto the wheel houses**: closer to the middle, a reclined second row cuts through them.
- **Channels** are pieces of a run, from and to a share of its length: `TROUGHS` (with a lid of its own) and `SINGLE`. Which number belongs where comes from the drawing's letters.
- **Don't move yet**: the harnesses in the doors and the tailgate end at the hinge.
- **Not drawn**: single wires, all plugs that the drawings show and nothing in our model takes, and the holes in walls and film (`blender/overlaps.json`).
