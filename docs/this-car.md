# This car

Which Prius Plus we're building: what its papers, photos, and orders say. Private numbers, dates, and mileage are in `private/car.json` under `identity`, `history`, and `papers`.

**How sure**: *settled* (a lookup by chassis number, a paper of this car, a photo of it, or its owner says so), *likely* (follows from Toyota Sweden's brochure for that time, `toyota-se-prius-plus-2018-09`, and nothing contradicts it), *open*.

**The lookup** is `toyotaepc`: Toyota's option list for this chassis number, through toyotaepc.com. It names only the options that this car has. Ask it more with `go run ./cmd/epc` ([catalog-db.md](catalog-db.md)).

## Identity

- **Settled: built in Japan in spring 2019**, model code ZVW40L-AWXEBW (`toyotaepc`). Likely in Toyota's Takaoka plant: the US vehicle agency's decoder names it for the same plant letter on the American Prius v.
- **Settled: the engine is a 2ZR-FXE made in the UK** (`toyotaepc`). Its number should lie between U000001 and W999999.
- **Settled: mid-high grade for Europe, with cold area equipment** (`toyotaepc`). The lookup prints the grade as "EU MID: HIGH GRADE", which is the catalog's `EU MID-HIGH GRADE`, and not its `EU HIGH GRADE`. In Sweden it was sold as "Active", the only grade there.
- **Sold new in Sweden**, and a taxi for its first four years. The flap below the rear license plate still says CABONLINE.COM, a group of taxi companies.
- **Open: which engine parts were made locally, and which in Japan.** The catalog has (L) and (J) for that, also for British engines. For the head, the block, and the crankshaft it makes no difference: today's numbers are the same (`toyotaepc`).

- **Settled: the type approval is e6\*2007/46\*0347, by Toyota Motor Europe**, with 2,115 kg for the full car, 2,115 with a trailer (which leaves nothing for one), and 1,110 kg on each axle. Final drive 01A, transaxle P410 (its own plate, see below).

## Outside

- **Settled: paint 218** (`toyotaepc`), called Attitude Black. The catalog adds MC, for mica, and Toyota Sweden counts it as metallic. **Its owner sees plain black, without sparkle**, so we draw no flakes. No conflict: the mica is fine, and black hides it.
- **Settled** (photos of the car): the look from after the 2015 facelift, LED headlights with one round lens, front fog lamps, dark rear windows, mirrors with turn signals, short antenna on the roof, and no parking sensors in the front bumper.
- **Settled: 16-inch version, metal roof.** The tax decision's CO2 figure, 106 g/km, is the brochure's for 16 inches, and Sweden sold the glass roof only with 17. The lookup names neither 17-inch wheels nor a glass roof.
- **Open**: rear parking sensors. They were a dealer's extra, and no photo shows the rear bumper up close.
- Stone chips on the hood and the front edge of the roof.

## Inside

- **Settled** (`toyotaepc`): trim LB22, seats in synthetic leather, power driver's seat. Photos show them black with light stitching. The brochure calls the color dark gray, and the ad's "full leather" is this one.
- **Settled** (`toyotaepc`): cruise control with radar, and the pre-collision system, so the camera behind the windshield too. A photo shows its housing.
- **Settled** (photos, ad, and owner): leather steering wheel with four spokes, 6.1-inch radio without navigation, reversing camera, seat heating, and an engine block heater with a socket inside.
- **Settled: no head-up display.** The catalog draws the cover over its switches (55549B) only for cars without one, and the lookup lists it for this car. Toyota's lookup and the Swedish brochure name no display either.
- **Likely**: a repair kit instead of a spare wheel. The label in the door frame has both, so it doesn't settle it.
- Four small screw holes in the dashboard, right of the radio, from the taxi's card reader.

## Wheels

- **Summer: Toyota's 16 x 6.5J alloy with ten spokes**, under silver covers, offset 39 mm (`parts/brakes-and-wheels.json`). Bridgestone Turanza T005, 205/60R16 92H, since 2025. Their pressure sensors are copies of the PMV-C010 for 315 MHz, which this car can't hear.
- **Which set is on in a photo**: winter wheels in the four of 2023-06-21 (as bought), in the close one of a wheel (`outside-4`), and since 2026-11-20. Summer wheels in July 2025, July 2026, `outside-1`, and `outside-2`. `outside-5` was taken during a change: winter in front, bare summer rim behind. The swaps are in the CRM's car log.
- **Winter: silver alloy with five wide spokes, 16 inches, by Prime Wheels.** Their caps say PRIME WHEELS in three photos of 2023-06-21; by now it's worn off on some. Model, width, and offset are **open**: they're cast into the back. Continental WinterContact TS 870 P, 205/60R16 92H, since 2024. The car's original pressure sensors are in these.

- **Settled: 250 kPa (2.5 bar) in front and behind, cold, for 205/60R16 92V**, with up to seven people, says this car's own label (42661-47810). A spare wheel, T145/70D17 106M, would take 420 kPa. The owner's manual has other numbers, for other versions.

## The driver's door frame

The owner's photo of 2026-12-30, from above and in front, with the front door open: `private/photos/labels/this-car-driver-door-frame-2026-12-30.jpg`. It shows the pillar between the doors down to the sill. Sizes are off the photo, by the flange of a hinge bolt taken as 17 mm, so ± 10%. More: [door-labels](../assemblies/door-labels/CLAUDE.md).

- **Settled: the pillar's face with the labels is one flat face, 80 to 85 mm wide** beside the plate, and about 60 at the lower end of the tire label. Ours has about 85, too.
- **Settled: the maker's plate is above the tire label, 17 mm apart**, and the lower one ends about 40 mm above where the seal bends into the sill.
- **Settled: further in, the pillar steps, and a plate stands on that step that faces out of the car.** It's upright, about 75 mm high, rounded, with one screw hole in its lower half and a thick, short, cone-shaped post above that, beside the upper half of the maker's plate.
- **Open: whether that is the lock's striker.** A shop's photo of the striker by number (69410-33010, `private/photos/doors/striker-69410-33010.jpg`) has a thin loop between two screws, which looks different.
- **Settled: the rear door's hinge in the photo** has a flat arm that comes out of the pillar in a bend, an upright pin with a wide round head, and a half on the door whose bolt sits above the pin. The pin is about 110 mm further out than the plate's inner edge, about as high as the plate's lower edge. **Likely** the lower hinge, since the door's lower corner shows below it. A second bolt, on the pillar's side, is about 70 mm lower.
- **Not seen for sure**: the check strap.
- **Settled: two seals run beside each other, black**, the inner one with a light seam along it. Their ends meet on the sill. The pillar and the sill are painted black like the car.

## Replaced parts

Everything else in the log is oil, fluids, and inspections.

- **Rear discs**: Brembo 08.C931.11, coated, 290 x 12 mm, 53 mm high, 62 mm center hole. 2026.
- **Rear pads**: Bosch 0 986 495 174, 115.2 x 45.7 x 15.2 mm. 2026. The pads before them weren't Toyota's either.
- **Front wiper blades**: 700 mm hybrid type, and 400 mm with a spoiler, both without a brand (Skruvat 1731189 and 1035781). 2026.
- **Oil filter**: Biltema, the screw-on type. 2026.
- **Air filter**: Blue Print ADT322110. **Cabin filter**: Mann FP 1919. Bought in 2023, and put in by 2024.
- **Right mirror**: glued housing, and a new turn signal of the type 81730-30140, not Toyota's. 2024.
- **Brake fluid cap**: replaced in 2023. The number that was searched for is 47230-20140. Whether it's Toyota's isn't written down.
- **License plate lamps**: the bulbs from the doors. 2024.
- **Radiator**: replaced in early 2023, says the ad. Maker unknown.
- **Windshield**: a new one was part of the purchase in 2023. Maker unknown, and nothing says when it went in.
- **Spark plugs**: replaced at every third or fourth Toyota service, the last time in 2022.
- **Front brakes**: no record.

## In the catalog

The options above are rules in `internal/catalog/applies.go`, so `query` and `status` know them. They settled 595 of the 1,509 open lines, with half of the notes read. What's left, and why:

- **`(J)` and `(L)`**: part made in Japan or locally, see above. Most of what's open about the engine.
- **`O/S`**: oversize parts for repairs. **`LABEL=422136-082*`**: the original radiator, which is gone anyway.
- **Rules by reading, not by a source**: `TRIM1#` and `TRIM2#` stand for trim codes that end in 10 to 19 and in 20 to 29, since the colors beside them fit. `*119` means engines that aren't British, since it stands beside `*149` for the same part.
- **A line without a note beside one that fits by its note**: both say `yes`, and the one with the note is the likelier one. Ask `cmd/epc`.

## A question for the owner's camera

- **Settled: the air conditioning runs on R-1234yf, 470 ± 30 g, with ND-OIL 11.** The label under the hood says so in David's photo of 2023-06-08. Shops' photos of this type of compressor say HFC134a, but those come from older cars. The two don't mix: other fittings, another machine, and this one can burn.
- **The inverter in this car is labeled G9200-28030** ("INVERTER ASSY W/CONVERTER", read off David's photo of 2026-12-30, `private/photos/engine-bay/`). The parts lookup by VIN gives G9200-29015 for the same place, and a used unit sold as 29015 wears the same 28030 label. So the photos of that used unit show this car's type, and 28030 is what goes on the label.
