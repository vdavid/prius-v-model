# This car

Which Prius Plus we're building: what its papers, photos, and orders say. Private numbers, dates, and mileage are in `private/car.json` under `identity`, `history`, and `papers`.

**How sure**: *settled* (a paper of this car, a photo of it, or its owner says so), *likely* (follows from Toyota Sweden's brochure for that time, `toyota-se-prius-plus-2018-09`, and nothing contradicts it), *open*.

## Identity

- **Settled: built in Japan**, model code ZVW40L-AWXEBW. The chassis number's prefix is the one that the catalog gives for it.
- **Likely: spring 2019, at Toyota's Takaoka plant.** The month was copied into the owner's log from a vehicle register, and the serial number fits the catalog's order of changes. The plant comes from the chassis number's plant letter: the US vehicle agency's decoder names Takaoka for that letter on the American Prius v.
- **Sold new in Sweden**, and a taxi for its first four years. Grade "Active", the only one sold there.
- **Open: where the engine was built.** A chassis number from Japan says nothing about it: the catalog has engines from the UK for this model until 2020-08, in cars that were all built in Japan. No paper has the engine number.
  - It's stamped on the front of the block, below the intake manifold, at the end away from the transaxle (`toyota-us-prius-v-my17` p556 shows where).
  - The catalog also splits the engines into (J) and (L), and doesn't explain them. A photo of the whole number may settle that too.

## Outside

- **Settled: plain black, without sparkle**, as its owner sees it. **Paint code assumed: 218, Attitude Black.** It's the only black in Toyota Sweden's brochure, which counts it as metallic. The older British brochure has the solid 202, Astral Black (`toyota-uk-prius-plus-2013` p11). The label on the driver's door pillar settles it.
- **Settled** (photos of the car): the look from after the 2015 facelift, LED headlights with one round lens, front fog lamps, dark rear windows, mirrors with turn signals, short antenna on the roof, and no parking sensors in the front bumper.
- **Settled: 16-inch version.** The tax decision's CO2 figure, 106 g/km, is the brochure's for 16 inches. 17 inches have 112.
- **Likely: metal roof.** Sweden sold the glass one only together with 17-inch wheels.
- **Open**: rear parking sensors. They were a dealer's extra, and no photo shows the rear bumper up close.
- Stone chips on the hood and the front edge of the roof.

## Inside

- **Settled**: black seats with light stitching, leather steering wheel with four spokes, 6.1-inch radio without navigation, reversing camera, seat heating, and an engine block heater with a socket inside.
- **Likely: seats in dark gray synthetic leather, trim LB22**, with a power driver's seat. The ad says "full leather". Swedish cars had synthetic leather from the factory, so real leather would be a later cover.
- **Likely**: adaptive cruise control, so with a radar behind the emblem, and the camera behind the windshield (a photo shows its housing). No spare wheel, but a repair kit.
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

## Catalog conditions this settles

For whoever extends the note rules in `internal/catalog/applies.go`. The words are the start or a piece of a note. Tried on the 315 open notes that were on disk: 83 become `no`, 67 `yes`. Most of the rest hangs on the engine.

- **no**: `PRE-COLLISION SYSTEM-WITHOUT` (also misspelled `PRE-COLLISIONSYSTEM-WITHOUT`), `W/O(MILLIMETER WAVE RADAR SENSOR)`, `REUNION` (the island), `PANORAMIC ROOF-WITH`, `SPARE TIRE-TEMPORARY`, `INTELLIGENT PARKING ASSIST`, `URETHANE` (the steering wheel is leather).
- **yes**: `CRUISE CONTROL-WITH(MICRO WAVE TYPE)`, `4-SPOKE`.
- **Trim**: `TRIM1#` is **no**, `TRIM2#` is **yes**. We read them as the trim codes that end in 10 to 19 (light gray, FB19 and LB19) and 20 to 29 (black, FB22 and LB22). It fits every color beside them.
  - `TRIM1#,2#` means both, so it's **yes**. The rules split notes at commas, so look for this pair first, or its first half turns the line into a `no`.
  - Beside a trim, the color's name and `DRIVER SIDE` or `PASSENGER SIDE` only describe the part. So do `RH`, `LH`, and `NO.1:REFER ILLUST.`
- **Leave open**:
  - `EU ENTRY GRADE`, `EU MID-HIGH GRADE`, `EU HIGH GRADE`: which one Sweden's single grade is. Entry is unlikely, since that one has the plastic steering wheel.
  - `COLD AREA SPEC`: likely for Sweden. It has more insulation and an exhaust that warms the coolant. A look under the car, at the exhaust's front pipe, settles it.
  - `MADE IN UK`, `(J)`, `(L)`, and the footnotes `*119` and `*149`: the engine number.
  - `LABEL=422136-082*`: the radiator's label. The radiator isn't the original one anyway.

## What would settle the most

1. **The label on the driver's door pillar**: paint, trim, and model code in one photo.
2. **The engine number**, with a phone held down in front of the engine.
