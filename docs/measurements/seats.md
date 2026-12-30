# Seats and load space

What the seats and the load floor are built from. **The numbers that everything reads are in `blender/seats.json`**: change them there, then rebuild. Places are the car's own mm, up from the ground and to the front from the middle between the axles, as in [the frame](../../frame/CLAUDE.md).

## Published

- **Rows**: first to second 965, first to third 1,635. Each sits 45 higher than the one in front (`toyota-eu-prius-plus-interior`). **yes**
- **Front**: slides 260, rises 60, lies flat (`toyota-uk-prius-plus-release-2020` p3, `toyota-eu-om47821e` p104). **yes**
- **Middle**: slides 180 outside and 165 in the middle, reclines "up to 35 degrees", folds "fully flat". **yes**
- **Third**: doesn't slide, reclines "up to 33 degrees", folds "flat and level with the loadspace floor". **yes**
- **Load space**: floor 700 above the ground (713 here, see the frame), 375 long behind the third row, 985 with it folded, 730 or 775 high, 1,580 wide at most (`toyota-uk-prius-plus-2020` p2). An older sheet says 1,230 wide (`toyota-uk-prius-plus-2013` p13), without saying where. **yes**
- **Between the wheel arches 995, and 1,830 long to the front seats** (`carblo-prius-alpha`, for the seven-seat Prius α). A shop's site says 1,010 and 1,780 (`kofferraum.org`), measured somehow. The same page has 810 for the height, and other Japanese ones 190 for the length behind the third row: Japan measures differently. **likely**
- Volumes, VDA to the roof: 232, 784, and 1,750 l. ADAC measures 320 to the cover, 650 to the roof, and 685 with the second row folded, only to the windows: it counts by its own rule. Its sill is 710 high (`adac-prius-plus-2015` p3, p4).
- The tray under the floor is 345 deep, 60 l. Tailgate opening 1,105 x 730.

## Where the rows are

**The rescue sheet draws all seven seats, from the side and from above.** With the wheels as the scale (1 pt = 10.63 mm, heights ÷ 1.035, widths ÷ 1.02), in mm:

- Where back and cushion meet: front (507, −100), middle (594, −920), third (614, −1620), each ± 45.
- Leans: about 20 degrees for all. Shoulders at 1,100, 1,090, and 1,130. Headrests end at 1,335, 1,300, and 1,345.
- Widths: front seat 115 to 630 from the middle of the car. Middle row 225 to 670 outside, and ± 205 for the seat between. Third 5 to 497.

**What we build with moves them within their errors, until the published lengths come out**: front (550, −25), middle (585, −1000), third (640, −1649). Then the rows are 975 and 1,624 apart, against 965 and 1,635. The middle row's 0 is 30 mm in front of its rear end. **The two can't both be met exactly**, since Toyota measures between hips and we between hinges.

## How they fold

From the manual (p107 to 116), the catalog's drawings, and photos:

- **Middle, outside**: a lever at the shoulder or below lets the back tip forward and stop halfway. A button beside its foot lets it fold on, flat. So we give it two hinges, 80 mm apart along the back. **That there are two is a guess** from those two steps. The seat between folds in one go.
- **The headrest hangs over the cushion's front edge** when folded. Photos show that. Lower it first, or it hits the front seat.
- **Third**: one lever, and the back lies flat with its carpet up. **The cushion sinks out of its way**: its frame has two ears at the rear that hang on the back, and an arm at the front on the floor frame (drawing 717838G). Four bars, solved in `assemblies/rear-row/linkage.mjs`.
- **With the middle row all the way back, the folded third row touches it.** The manual warns of that, and ours do it too, in the last few cm.

## Photos, in private/photos/seats

- `uk-12` to `uk-18` (Toyota UK, 2015, black with blue stitching): the best. 13: middle row from the side, with its covers and levers. 14: two of its seats folded. 16, 17, 18: the boot with all rows up, third folded, and the middle seat folded too. **All three from one place.**
- `us-five-11`, `us-five-12`, `us-front-a` (American Prius v with leather, 2012): the front seats from the front, which no European photo shows. Same outline and seams as in this car's ad photo.
- `../load-floor/de-boot.jpg` (DrivingElectric): the boot from behind, with the third row folded.
- `rj-330862` (response.jp, 2011): middle row folded, third up, belts, and side trim.

## Not known

- Where the rails and feet are bolted down. The floor's height under the seats is reasoned: 1,220 published from floor to roof lining, and the body's tunnel and tank below it.
- How far each back tips forward, headrests move, and cushions are thick. By eye.
- Whether "35 degrees" counts from upright or from the first notch. We take it from upright.
