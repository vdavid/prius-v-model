# Air ducts

From the heater box to the center and side vents, the windshield, the front feet, and the registers under both front seats, with the sensors for the cabin's and the outside temperature. `blender/make.sh climate-ducts`.

- **`DUCTS` and `SIDE` hold every channel as cross sections**: its middle, and half its width and height as arrows. `duct` makes a hollow wall through them. `rim` covers the corners where a round duct meets a square opening.
- **Their ends are given**: the box's openings by [plan.py](../climate-cabin/plan.py), the vents by the dashboard's photo fit. In between they take the room that beam, meter, airbag, and carpet leave. `node blender/slice.mjs x=-60 --with dashboard,climate-ducts,climate-cabin --from 640,860 --to 1220,1130` shows it.
- **On the right, the side duct runs in front of the passenger's airbag.** So left and right aren't mirrored there.
- All are `rough`: only the drawing shows them. The registers' place under the seats is ± 150 mm.
