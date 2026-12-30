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
- **Likely**: a repair kit instead of a spare wheel.
- Four small screw holes in the dashboard, right of the radio, from the taxi's card reader.

## Wheels

- **Summer: Toyota's 16 x 6.5J alloy with ten spokes**, under silver covers, offset 39 mm (`parts/brakes-and-wheels.json`). Bridgestone Turanza T005, 205/60R16 92H, since 2025. Their pressure sensors are copies of the PMV-C010 for 315 MHz, which this car can't hear.
- **Winter: silver alloy with five wide spokes, 16 inches.** Width, offset, and maker are **open**. It resembles Toyota's accessory wheel "Herena" (same brochure, p9), but the edges of the spokes differ. Continental WinterContact TS 870 P, 205/60R16 92H, since 2024. The car's original pressure sensors are in these.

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
