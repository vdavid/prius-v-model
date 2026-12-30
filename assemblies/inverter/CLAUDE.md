# The inverter

The inverter with everything bolted onto it: guard, lid, control socket, three orange cables, 12 V output, wire bundle, tray, and the hybrid system's coolant tank. `blender/make.sh inverter` builds `inverter.glb` (585 KB, 100,000 triangles) from `build.py`.

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`. All bay assemblies share that, and [blender/bay.py](../../blender/bay.py).
- **`INV` in `build.py`** is the inverter's own frame, tilted forward by 18 degrees. All its numbers are in there, as read off the views of the scan.
- **Bolts stand under `mount-<name>` nodes**, so each turns around its own y.
- **The coolant** is a node of its own (`inverter-coolant`), inside a tank that one can see through. An app can hide it, or lower it.

## How sure it is

- **The scanned inverter is G9200-47140, ours G9200-29015.** This car's number is 29015, by a lookup with its chassis number (one number for 2014-11 to 2021-09). The label on the used unit that a seller lists as 29015 reads G9200-28030, so that's what the photos in `private/photos/inverter` show: the label may name the unit inside the assembly. Photos of a used 29015 show the same casting, plus the plastic guard, which is here. No surface of the scan is in the model: bolts, ports, feet, and openings were read as places and diameters, good to 1 mm, and the shapes between them are drawn.
- **Tank**: rim, roof, cap, bolt, and both hoses' ends by two photos of this car with known cameras, which meet within 4 mm. So it's 105 wide and 92 deep. Photos of used ones had said 108 deep, and that was the wrong one. Its bottom and the arm below by those, ± 8.
- **Harness and guard**: by the same photos, ± 6 and ± 3. The harness is 19 mm thick. Guessed: its two ends, and how deep the guard's post is.
- **Orange cables**: the upper 20 cm from a photo of this car and the scan, ± 8. The generator's ends in a shoe on the transaxle's top, and the drive motor's in a long one on its rear side, both by photos of used ones. The way between is a guess. Which one goes to which motor is a guess.
- **The tray is `rough`**: one photo of a used one, and its foot points. Its beam touches the feet's webs by up to 6 mm.
- **What's inside is in `inverter_inside.py`** and only shows how such an inverter is built: power module, current sensors, the motors' board, and a fuse. By three drawings of the catalog. Capacitors and the coil below are missing.
- **Left out**: the wires' clips, and the plug of the air conditioning's cable, whose round hole on the right is open here.
- **The coolant's way is open** from port to port: a plate with ribs in the floor of the upper casting (`WATER`). Nobody shows it open, so it's plausible, not known.
