# What we know about the whole

The big picture: how much there is, what it takes, and what's out of reach. Technical documents are in [sources.md](sources.md).

## How many parts

- A car has about 30,000, counting every screw ([Toyota](https://toyota.co.jp/en/kids/faq/d/01/04)).
- The European catalog for this model has 2,192 named parts, 9,246 lines, and 4,904 different numbers, over all years and versions. For this car: `go run ./cmd/parts status`.
- Our guess: 5,000 to 8,000 pieces once every screw and clip is placed. The rest is inside things that are only sold whole: computers, motors, the radio.

## How exact it can get

- Screws, bearings, plugs: near exact, from standards.
- Brake discs, pads, filters, tires: 1 mm, since makers of replacement parts publish their sizes.
- Big castings and housings: 2 to 10 mm, from photos.
- Where things sit in the car: 1 to 3 cm today, a few mm with Toyota's body dimensions.
- Insides of sealed units: only for show.

## What things cost

- Toyota's own manuals, [toyota-tech.eu](https://toyota-tech.eu/OnlineSubscriptions.aspx): 8 EUR for two hours, 20 for a day. Repair manual, body dimensions, wiring. The last resort, with a list of questions ready.
- Hobby 3D scanners that suit car parts: about 420 to 2,000 USD. They promise 0.02 to 0.1 mm, and struggle with black and shiny parts.
- Professional teardown databases (A2Mac1, Caresoft) have cars scanned part by part, for the industry. No public price.

## About this car

- **ZVW40**, code ZVW40L-AWXEBW, for Europe with the wheel on the left. ZVW41 is the Japanese five-seater with a nickel battery, though some shops put both under "Prius Plus".
- **The American Prius v is a different car in places**: five seats, a nickel battery in the back, and smaller front brake discs (275 × 25 against 296 × 28). Same engine, transaxle, and body.
- **It was built after several late changes**, so older guides are wrong about it: the screw-on oil filter (from 2017-09) and the rear calipers and pads (from 2018-12).
- **Where the engine was made isn't known.** The catalog has other numbers for engines from the UK than for those from Japan. That's most of what's `unknown` about the engine. The number stamped on the block would settle it.
- Equipment, wheels, and replaced parts of this very car: [this-car.md](this-car.md).
