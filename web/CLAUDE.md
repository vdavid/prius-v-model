# The site

https://prius.veszelovszki.com, open to anyone with the link (search engines are asked not to list it), except `/gallery`, which is for David only: the car in 3D, the course, the films, and our progress. Svelte, TypeScript, three.js, and no server: static files on a Cloudflare Worker.

```
pnpm install
pnpm dev                    # http://127.0.0.1:23417, after making the data
pnpm build && pnpm smoke    # the whole site in headless Chromium, both sizes: errors, requests to elsewhere, frame times, pictures in .shots/. `pnpm smoke course`: only the lessons
pnpm soak                   # drives for long in a minute, both views and hours: fails when others, textures, or objects pile up. After changes to traffic or to what comes and goes
pnpm check && pnpm test     # types, and the data that the build made
pnpm words [prune]          # what of the parts, their reasons, and the course has no Hungarian yet
pnpm progress               # counts against the private catalog, into progress.json. After `parts status` changed
pnpm gallery                # fills the private gallery. After pictures were made: docs/workflow.md
pnpm films [id]             # web copies of private/videos/. Git keeps each version, so not for every small change
pnpm lab                    # runs the lab's rain and leak tests here, into recorded/. After models changed: about a minute, or a second if none did
pnpm contacts [joint]       # the lab's contacts, a few minutes each, with Blender. After doors, seats, or suspension changed
pnpm course-pictures        # the course's pictures, drawn from the model. Needs cwebp
pnpm displays               # the drive's car displays beside David's photos of his own, into private/
pnpm icons                  # after adding a name in scripts/icons.mjs
```

## Who may see it

- **The site is public, and only `/gallery` is locked**, by Cloudflare Access (infra repo, `cloudflare/access-apps.tf`, app `prius_gallery`) and by the Worker's own check. So nothing private in the static files: no others' photos, no names, places, or drives.
- **Visits** are counted by David's own Umami (`index.html`, `anal.veszelovszki.com`, site "Prius Plus"), without cookies. It's the only outside request.
- `workers_dev` and `preview_urls` in `wrangler.jsonc` stay off, since those addresses would go around it.
- After a change to either: without a login, `curl -sI` of `/gallery`, `/gallery/`, and a made-up path below it must all answer 302 to `cloudflareaccess.com`.
- **Nothing else comes from elsewhere at runtime.** The policy in `vite.config.ts` forbids it, and `pnpm smoke` fails on it.
- Only what's in git gets here. Others' photos, drawings, and borrowed shapes stay in `private/`.

## Two languages: `src/texts/`, `words/`

English at `/`, Hungarian at `/hu/`, the same addresses below. The gallery is in English only.

- **All that a page says is in `src/texts/en/<page>.ts` and `hu/<page>.ts`**, and pages use it as `T.lab.rain.dry`. A text with numbers in it is a function. The Hungarian ones have the English ones' type, so a missing text fails `pnpm check`, and `texts.test.ts` fails on one that's empty, still English, badly typeset, or typed right into a page. Lessons have their own (`src/course/<slug>/{en,hu}.ts`, `course/words.ts`).
- **The address decides the language, and it stays until the next load** (`lang`), so texts are plain values, and a browser gets one language only. `main.ts` loads them before anything else runs. A link to the other language loads the page anew (`follow` in `route.svelte.ts`).
- **Each link in a page goes through `to('/lab')`**, or a Hungarian reader lands on an English page. `route.path` has the language in it, and `plain(route.path)` doesn't. Numbers and dates: `num`, `short`, `day`, `list`, and `thousands`.
- **The switch** (`ui/Language.svelte`, `Offer.svelte`, `language.ts`) keeps path, query, and hash, and remembers the choice. The choice, or else the browser's language, only decides whether one line offers the other language. Nobody ever gets sent there.
- **`prepare/pages.ts` runs after `vite build`** and writes one small HTML file per address and language, with its `lang`, title, and `hreflang`. Cloudflare serves those, and `/hu` moves to `/hu/`. A new page gets one by its name in `texts/*/site.ts`.
- **Parts, reasons, and the course outline** are looked up by their English text in `words/{names,reasons,materials,course}.json`, so a changed English text has no Hungarian until somebody writes it, and shows in English until then. **After adding or renaming a part: `pnpm words`, then write what it lists** by `words/glossary.md`, one English word for one Hungarian word (`words/translating.md` for many at once). A part without a name fails `pnpm test` here, and only warns on GitHub. Things (`things-list.ts`) have theirs in `prepare/things-hu.ts`.
- **The search finds a part by its Hungarian and English name and its number.**
- **How a text sounds**: it says what happened, why, and what one can do, in whole, friendly sentences for somebody who's never been here. No riddles, no telegram style, no number without what it means. Labels stay short. Hungarian is written, and never translated: „te”, natural order, „így”, 3,6. Never glue a case ending to a value that changes (`${n}-ra` is wrong for half of the numbers): put it on the unit, as in `${n} km/h-ra`.
- **Memory is what an iPhone runs out of**: it closes a page that takes too much, and no error says so. `Batches` starts small and `release`s the page's own copy of the shapes once all are in graphics memory, so whoever loads a `Car` calls `car.release(hold)` after its last `add`. Without that copy, a lost graphics context can't be restored, so the page reloads (`reloadWhenLost`). `scripts/safari.swift` measures it in Safari's engine: the car page took 1.7 GB before (2026-12-31) and 0.7 GB after. The game's peak is still 2.4 GB there, mostly garbage that Safari hasn't collected yet.
- `pnpm smoke words` opens every page in both languages at both sizes and fails on cut, overflowing, or sticking-out words. Pictures: `.shots/{desktop,phone}-words-….jpg`.
- Still in English on purpose: the captions inside the films but for the EGR's and the power split's, licenses, and what the car's own displays show in the drive.

## Deploys

`.github/workflows/site.yml` runs on each push to main that changes what the site shows. About 1.5 minutes. A newer push stops the run before it, which can't leave half a deploy, since `wrangler deploy` switches over with one last request. **Nothing slow belongs in the build**: the repo is private, so its minutes count, and models change many times a day. Its `paths` have to name all that `prepare/` reads. By hand: `pnpm build && CLOUDFLARE_API_TOKEN=$(secret CLOUDFLARE_API_TOKEN) pnpm run deploy`.

## The data: `prepare/`

`pnpm build` and `pnpm dev` begin with it. It writes `public/car/` and `src/generated/`, neither in git, and takes seconds. What didn't change comes from `.cache/`.

- **`shapes.ts`**: each assembly's .glb, with up to three versions of every shape, off by at most 0.1, 1, and 4 mm. Paint and glass stay as they are, since thinning frays their reflections. Names, pivots, and extras stay. `.pack` is that file gzipped, which the page unpacks itself: so its bytes can be counted, and Cloudflare needn't know the type.
- **`facts.ts`**: parts, reasons (through `cmd/site`, the same reader as `parts why`), published weights, the course from `docs/course.md`, and progress. **Never type a fact or a number into a page.** Films, lessons, and pages have their own words here, and all else about the car comes from there.
- **`progress.json`** is a snapshot with its date, since the catalog isn't in git. The rest of that page is counted at build time.
- A new system or assembly in `parts/` needs a layer: `src/car/layers.ts`. The build stops at a system without one.
- A node that the parts list names and no file has: the build warns and goes on, since others may be in the middle of a change.

## The car: `src/car/`

Modules that know nothing of the pages, for any section to use:

- `scene.ts`: camera, light, loading, doors, driving. `CarScene` is what the car page talks to.
- `car.ts`: the whole car, without a camera, on summer or winter wheels: `add` files, `setJoints`, `shine` (lamps), `placeOf`, `setApart`, `setHidden`, `partAt`. **For another scene with the car in it, use `Car` and add its `group`**, call `choose(camera, height in pixels)` before each frame, and load with `loadPack` and `parse`.
- `season.ts`: which wheels the car wears: winter ones from November to March. `Car.setSeason` changes them.
- `batches.ts`: draws all of it, material by material.
- `motion.ts`: joints and what follows. The rules are `blender/couplings.mjs` and `motions.mjs` themselves, never a second set. `vite.config.ts` gives them a stand-in for files (`no-files.ts`).
- `pieces.ts`: what counts as one piece, for the site and the build alike.
- `apart.ts`: where pieces go when it comes apart: the whole car by layers (`way`), and one thing by itself in a row, like a parts drawing (`spread`).
- `nap.ts`: the short hairs of ceiling, visors, and carpet, for each page with the car. Judge it from the driver's seat at two pixels per point: too much `rough` there looks like concrete.
- `layers.ts`, `materials.ts`, `studio.ts` (light and floor), `pack.ts`, `gears.ts` (the lesson's power split), and `shaft-colors.ts`.

How it hangs together, as in `blender/seen.mjs`: joins.json, then `right.mjs` for the right wheels, and bolts from `hardware.glb` by `extras.shape`.

### Things: a door, a seat, the exhaust

What people call a thing, between a part and a layer. The search, the card's path, "Only this", and links use them.

- **`prepare/things-list.ts` is the list, kept by hand.** Its top says how to write a rule. `prepare/things.ts` finds the pieces, by the parts list and by what hangs on what (`tree.ts` builds that from the .glb files, joined and mirrored by the site's own rules).
- **After a model or an id changed**, a line that finds nothing makes the build warn and `pnpm test` fail. Fix the line there. A new assembly probably belongs into a thing.
- **An `id` is an address that people share.** Rename one only with its old id in `was`.
- `src/car/things.ts` answers questions about them, without three.js. A `Ref` is a string: `left-mirror`, `front-caliper`, `door-mirror-glass@left-mirror` (a part, as far as it's in a thing), or `part:hood` where a thing has the same id.
- `src/car/looking.svelte.ts`: what's picked, alone, and hidden, with undo. `src/car/address.ts`: the same as an address: `show`, `pick`, `hide`, `layers` or `without`, `apart`, `through`.
- Going to a thing and back is a step in the browser's history. All else only replaces the address.
- **Umami never learns which part somebody looks at**: `data-exclude-search` in `index.html` drops what's after the `?`, so it's one page, and `plainVisit` in `main.ts` drops the part from the title.
- Links have no preview of their own, since that needs a server.
- The keys are in `Car.svelte` (`key`) and listed for people in `Keys.svelte`. Change both.

## The drive: `src/drive/`

- **The start is one sentence and one button**, with the pedals and the steering where the thumbs are, and a hint on them for the first `HINTS` seconds. All else belongs behind the “?” (`Help.svelte`), which stops the drive: never put another control on the picture. `pnpm smoke drive` checks at four phone sizes that nothing lies on anything.
- **`tune.ts` has the numbers for how it feels**: grip, steering, camera, lean, light, and how hard it gets. Start there with any remark of David's. `real.ts` has the car's own numbers, with sources, and says which are guesses.
- **The game knows nothing of the picture**: `game.ts` (`step(dt, input)`), `road.ts`, `land.ts`, `driving.ts`, `power.ts`, and `hits.ts`. A place on the road is `s`, meters along it, and `d`, meters to the left of its middle. The same seed gives the same road.
- `view/` draws it: `scene.ts`, `world.ts` (road and ground, made ahead of the car, dropped behind it), `things.ts` (others and signs), `estate.ts` (their cars), `sky.ts`, `controls.ts`, and `sound.ts`.
- **The route** (`route.ts`) is the way to the preschool and back, 5.2 km: `new Game(seed, 'there' | 'back')`, or `drive.again(5, 'there')` in the console. `Route` is a `Road` with its own shape, heights, limits (`sections`), signs, side roads, and buildings, always the same. The seed only changes traffic, animals, and snow. `draft` lays it stretch by stretch, `grades` makes it go up and down, and both count in the way there's meters. **Both legs are one map**: `s` grows the way one drives, `d` is to its left, and only what `Route` gives out is turned around. So what's added in there has to go through `#own` or `over`. Without a leg it's the endless road.
- **Both ways of a trip have the same ground and the same lot.** `new Game(seed, leg, ground)`: `seed` is for who and what one meets, and `ground` for snow, ice, and who parks at the preschool, so the page keeps `ground` for the way back and after a crash. What lies on the road has to be asked in the way there's meters (`route.own`), never in the leg's own, and what goes on over the stop, like falling snow, by `route.since`. The parked ones are made once the lot is within sight, since the ones too far off get taken away.
- **One leaves the lot as one parked** (`Game.takes`: place, wheels, and pushed neighbors), so the way home starts backward: `leaving` in `parking.ts` says what's next, the page says it the first time or after 8 s, and `Pilot.#turns` does it. A touch below `NUDGE` in the lot, and full gas into its fence, don't end the trip. `lot.test.ts` drives out of every spot that counts as parked: run it after any change to the lot, to parking, or to steering.
- **How wide the road is depends on the place**: ask `road.half(s)`, `road.lane(s)`, and `road.deck(s, d, x, z)`, and never use `HALF` or `LANE` for something that may be on the route.
- **The motorway** has a tunnel at each end, and our road lies on top of them: `ramp(u)` has one side's strip, by meters from the tunnel's mouth, and the other side is its mirror. `strips` has all that's paved across a place. Who drives there for good is `main` in `Thing`, and `below` while in a tunnel.
- **Side roads** (`arms`) go on into the woods for 250 m. Traffic on the big road goes on into them (`through`), and brakes for a car that comes out of a corner. Nobody else is on the 30 roads.
- **No way is a dead end**: each side road and tunnel has a `Gate` (`route.gates`), where the car goes over into an endless road of its own (`Beyond` in `road.ts`), with its speed, its tires, and its petrol. `Game.here` is the `Region` where it is, `game.beyond` the one behind the gate that's near, and `game.astray` says that it's there. `scene.ts` makes that one's `World` piece by piece while one drives up to it, and lets the last picture fade over the first new one, since it isn't one map. Whoever turns around comes out where they went in.
- **`Game.back()`, `drive.back()` for the page**: back into the lane beside the car, or before the junction that one missed. The one way for any button that does this. Petrol and time stay counted, and a detour's meters don't make the average better.
- **Two roads on top of each other**: at a tunnel, the ground depends on how high the one who asks is. So ask `game.height(x, z)` or `game.under(x, z)`, or give `height` and `deck` that height, and never leave it out for something that may be in a tunnel. `sides` and `walls` keep cars off both edges.
- **`wild.test.ts` lets cars loose** from anywhere, in all directions, for a minute each. After any change to land, walls, or motion: `WILD=300 pnpm vitest run src/drive/wild`.
- **What shows the way** (`view/guide.ts`): chevrons at `route.turns`, and the mark at `route.goal`, whose rules are in `parking.ts`. One has to stand on the mark to arrive. With reduced motion, they stand still.
- **All places are made up**: no real house, street, town, or preschool may be recognizable, by look or by name. Names on signs (`view/plates.ts`) were searched for, and don't exist.
- `route.test.ts` drives both legs on six seeds in half a minute. The route's look is in `view/wayside.ts`, its buildings in `view/plants.ts`, and the low sun of the way there and the dusk of the way back in `HOURS` (`view/sky.ts`).
- **The land** (`land.ts`) is always the same for the same place and seed: forest, clearings, fields, lay-bys (`pocketAt`), and one lake or power line per 1.3 km at most (`siteAt`). Lakes and lines are laid out by `s` and `d`, so they can't meet the road. Plants come from `grows`, as a kind and a form (`FORMS`), and only those with a `stout` stop a car.
- **The forest** (`view/trees.ts`) has one shape per form, grown from cards with branches from one painted picture (`view/leaves.ts`). Beyond 54 m each is a picture of itself, taken when the drive starts. One draw per form, and one for all far ones. A new kind needs its forms in `FORMS` and its shapes in `SHAPES`, and there's room for 20 tall ones.
- **Elk** (`view/elk.ts`) are limbs that melt into one skin (`view/solid.ts`), on 19 bones. Feet are placed on the ground, and the legs follow. `BUILDS` has bulls, cows, and calves.
- **The police** (`patrol.ts`) come toward you, measure speed in a lay-by, pass with blue lights, or stop who's more than 15 km/h too fast. `patrol.word` is what the page says, in `Police.svelte`. No points or penalties. **Their lights stay below three flashes a second**, both halves together, and steady with reduced motion (`pulses` in `things.ts`).
- **Punctures** (`punctures.ts`): hedgehogs at the roadside, and now and then nails or a plank at roadworks. A wheel that meets one gets flat: `driving.ts` gives a tire without air less grip, more drag, and 7 cm less height (`flat` in `tune.ts`), and the pull to its side follows from that. **A hedgehog never gets hurt**: it rolls aside, sulks in a small picture of its own (`#closeUp` in `scene.ts`, without the woods, so it's cheap), and leaves. There's one spare (`F`), and the second puncture ends the run. Look of it all: `view/hedgehog.ts` and `view/spare.ts`.
- **The tire pressure lamp is on without blinking**, since the owner's manual has blinking for a broken system only. In the real car it stays on with the spare, which has no sensor. Here it goes out, as David wanted. And this car probably has a repair kit and no spare (`docs/this-car.md`).
- In the console, `drive.drop('hedgehog', 20)` puts one before the right wheels, and `drive.puncture(0)` skips that: front left, front right, rear left, rear right.
- **The trip** (`outing.ts`) is what the page starts with: to the preschool, and home with the kids, on little petrol. "Free drive" is the endless road. `DriveScene.begin(trip)`, `pickUp`, `goHome`, and `goOn` (after a crash, from where that stretch began) are its steps, each with a new `Game`, and `outing.board` hands the engine's warmth, the battery, and the counted petrol on. `Way.svelte` is the bar, and `Home.svelte` the end.
- **One score out of 100**, David's wish: 50 for the way there and back, and 50 for petrol, once one is home (`REALLY`: 5.7 l/100 km gives all, a usual 7.3 half). Whoever holds others up loses that share of the time from the petrol points, since 45 km/h everywhere is thriftier than honest driving, in the game as in life. No stars, badges, or levels, and being late is only a line.
- **Clock times are the player's own**: the game counts seconds of driving, and only `Way.svelte` makes clock times of them, every 5 s, and not while paused.
- **`ledger.ts` says where petrol went** by giving two more engines the same drive: one that needn't heat, and one that's warm from the start. The difference is what heating and the cold took. The rest is shared by work. The battery's charge at the end counts: a missing kWh costs more than one too many gives.
- **A winter trip has more than the free drive** (`REAL.winter`): cabin heat, a blower, stiff cold tires, and the kids' 55 kg. `outing.test.ts` drives it calm, average, hard, and crawling, and holds that against owners' winters. Run it after any change to motion, pedals, or the route.
- **The kids** are invented, have no names, and are drawn like a picture book's (`view/kids.ts`). They sit on `middle-row`, which loads after the start. When they say something is in `talk.ts`, and what in `src/texts/*/drive.ts`: seldom, never needed, and off with one switch. David found 9 lines a trip 30% too many, so `talk.test.ts` counts them: 6 to 7. `K` looks back at them, in a small picture of its own like the hedgehog's.
- In the console: `drive.auto(true, 100, 0.45)` drives calmly, `drive.stage()` says where the trip is, and `drive.again(5)` leaves it for the endless road.
- **The drivetrain is a machine** (`power.ts`): each step of 1/240 s takes the torques of engine, generator, and drive motor, the planetary gears' rule, and what all of it weighs, and out come speeds. Nothing sets a speed or moves energy by hand, so to change how it drives, change a limit, a loss, or a decision. `Driving` calls `turn` with N at the road and gets N back through two half shafts, `ledger.ts` lets two more machines `follow`, and `step` is for tests that know kW only. `books` adds up all energy, and `drivetrain.test.ts` fails when 0.05% is missing.
- **`machines.ts` has what each part can do and loses**, with what's published (teeth, limits, ORNL's motor map, Toyota's engine chart), fitted, and guessed. **`real.ts` has what the car's computer decides** by: when the engine rests (`water`, `battery.lets`, `waits`), and up to how many kW the battery drives alone (`battery.alone`). Those and the engine's line of turns (`LINE`) are measured in David's own car, 2027-01, in the cold. Its battery drives alone for less than Argonne's 2010 Prius did, so the engine joins as soon as one pulls away in earnest.
- **Checked against reality** by `drivetrain.test.ts` (0 to 100 km/h, the old test cycle, turns at steady speeds) and by a real car's log, which stays private: only rounded numbers from it are in `real.ts`. Replaying that car's four drives of 2027-01 (4 to 34 km, 2 to 3 °C) on flat ground, the game's engine rests for 22% of the time on the move, and the real one's did for 19%. What's left: the real one took some 10 to 25% more petrol, by its air flow. The app stores a value only when it changes, so hold each until the next one, and never draw a line between two, or a resting engine seems to turn. Hills, wind, and the cold battery aren't in the replay.
- **The brakes** (`brakes.ts`): pedal, pressure per wheel, piston, pads, disc and its heat. The motor brakes first, as far as battery and front tires take it. ABS and stability control only change pressures.
- **What turns inside** (`view/machine.ts`, key `G`, `Machinery.svelte` for its words): the car's own parts in a second `Car` with a scene of its own, loaded the first time (some 7 MB, most of it cached by then), and drawn into the corner of the large display. All angles are the drivetrain's, slowed by `SLOWER`, so a new part that turns only needs its name in `WHO` and its coupling in `parts/couplings.json`. Orange burns petrol, blue pushes with electricity, green makes some. Some 2 ms a frame.
- **The car's voice** (`view/voice.ts`) is made sample by sample from the same speeds and torques, in an audio worklet: a smooth hum of the engine's firing, tires by what they roll on, wind, and the brakes' last bit. **Motors, inverter, and gears are in `view/motors.ts`**: a buzz that stays at 5 kHz and a rough hum of many lines, by torque. One clean tone that glides with the speed is a UFO, as David said, so never add one: `voice.test.ts` fails when a single line stands out. `heard.ts` says what it gets, and `voice.test.ts` listens by numbers: frequencies, levels, clicks, and silence once the engine stands. **In the cabin, the balance is measured** in David's car, 2027-01 (the top of `voice.ts` has what was found, and “in the cabin” in `voice.test.ts` holds it): a deep road hum covers nearly all, the engine is little more than its firing, and the motor is silent. Small speakers can't play that firing at 40 to 70 Hz, so there the engine seems fainter than on headphones. Outside, how loud each is is a guess: turn those numbers after David's remarks. Skids, sirens, thuds, and airbags stay in `sound.ts`. Nobody of us hears it, so compare spectra before and after: white noise through one `Band` falls by only 6 dB per octave and sounds like a radio's static, so follow it with a second one's `low`. **The engine is only three pure lines** (`ORDERS`): its firing, twice and three times that. Pulses per burn with a long row of multiples, noise in time with them, and resonances that the revs sweep through sounded like a broken exhaust to David, and injector and intake noise like high static, so never add those back. The output bends only its loudest peaks, since bending all lets the road's hum shake the engine's.
- `REAL.rolling` is tires only, since gears and motor drag by themselves (`dragAt`).
- **What it burns** is in `power.ts` (engine, battery, warming up), and `trip.ts` counts the average, the current number, and minutes. `trip.test.ts` holds both against what owners log, and prints the numbers with `pnpm vitest run src/drive --disable-console-intercept`. Calm driving has to give 5 to 6 l/100 km, and early braking has to pay off: run it after any change to motion or pedals. No badges of ours, only honest numbers.
- **With no foot on the pedals the car charges its battery**, and that holds it back by `REAL.eases`: 190 N in D, and 690 in B (key B, `drive.shift()`), where the engine turns without fuel and takes what the battery doesn't. So does a full battery. The first 6% of the pedal take it away. `drive.test.ts` holds the seconds from 80 to 20 km/h against the real car's. The US authority's road load for the Prius v is what `air` and `rolling` come from.
- **`energy.ts` decides once who drives and who charges.** The overlay's words, its light (`PowerFlow.svelte` and `power-picture.ts`, from David's phone app), and the arrows on the car's display follow it.
- **The car's own displays** (`view/screens.ts`) are painted over the pictures of the labels `screen-speed`, `screen-clock`, `screen-climate`, and `screen-display`. When one of those gets another drawing, its places there have to follow. `view/display.ts` draws the color display's five pages, and says at its top what's from David's photos, from the manual, and guessed. **`pnpm displays` puts his photos beside ours**, in the main clone's `private/photos/dash-display/compare/sheet.jpg`: run it after any change there. They're drawn 20 times a second at most, and only when something on them changed.
- **The limit that the car shows is `game.posted`**, the last sign that the front axle passed, on its display and in the page's bar alike, and `speeding` (`limit.ts`) turns both red at once. `game.limit(s)` is the rule by stretch, for traffic and the police, and begins some 12 m before the sign. Whatever puts the car somewhere has to call `remember`.
- **The eco score** (`eco.ts`) is the car's own, and not the trip's. What it rates is known, how much each counts is estimated.
- **The odometer** starts at the real car's km (`ODOMETER` in `trip.ts`, a constant) and goes on in the browser (`view/odometer.ts`).
- **Nothing of the page may lie on the wheel, the car's displays, or the mirrors** in the driver's seat: `pnpm smoke drive` checks it at six sizes, in some four minutes (`SEATS`, `covered`). Only a phone held upright has its pedals on the wheel's rim. Words that come up in the picture get the class `note`, whose places in the seat are in `Drive.svelte`.
- **Dirty windows, wipers, and washers**: `src/washing/` is shared with the lab and knows neither page. `washers.ts` has the flow in the real hoses, `wash.ts` the lever, both pumps, and the tank, `pane.ts` how dirty each centimeter of a window is, and `sweep.ts` when the model's own blades pass there, learned once from the car's joints. `weather.ts` says how fast it gets dirty, and `view/windows.ts` draws it.
  - **The lever is the European manual's** (OM47821E, p. 268 to 270), and not the American one's: AUTO, slow, and fast, AUTO wipes once when it's chosen and sees water only, and a wash brings the wipers along. How fast dirt comes, the rear wiper's pause, and its look are guesses, set so that each way has one or two washes in it.
  - **Never more than a veil from the seat** (`HIDES`), and one tap has to clear it: `wash.test.ts` checks that. Drops exist only in the shader, so nothing here counts them.
  - The front wipers come with `spark-plug-area`, after the start, without what's below the cowl (`SEEN` in `scene.ts`).
  - In the console: `drive.soil(1)` makes both windows filthy, `drive.soil(0.4, 0.6)` wet, `drive.spray('front')` washes until `drive.spray()`, and `drive.windowed(false)` hides the dirt, to see what it costs.
- **Mirrors** (`view/mirrors.ts`): the inner one and the left door mirror are windows for an eye behind them, each with a camera there that never moves in the car, so distances and angles are the real ones. The driver's turn of each glass follows from the eye and from what it should show (`at` in `LOOKS`). They get new pictures in turns, 30 a second each, or 15 on a phone, for some 2 ms a frame on an M-series laptop at 1728 × 1000 @2x. A slow device gets them less often, then loses some sharpness, and then loses them (`#pace`). Simplified: the door glass bulges the same everywhere (1.4 m), the rear window is far clearer than our model's, no snowflakes, and the right one has none, since it's 60 degrees to the side. The door glass turns 9 degrees for it, where the parts list guesses a limit of 6.
- **The reversing camera** (`reverse.ts` has the lens and Toyota's fixed guide lines, with what's known and guessed at its top, and `view/reverse.ts` draws it): this car has one. In reverse, its picture is on the center screen (`screen-radio`), and over the view from behind. One flat picture per two frames, which a shader bends like the lens, for some 1 to 2 ms a frame at 1728 × 1000 @2x. It goes where mirrors go at the lower `LEVELS`. `drive.reversed(0)` turns it off, to see what it costs. The reversing lamp's light is a soft spot on the ground, like the stop lamps', since one more real light would cost each material something all the time.
- **A mirror's picture is an `isXRRenderTarget`**, so that three.js uses the page's own shaders for it. Without that, every material would need a second one, and the first look would stand still for seconds.
- **The driver's eyes never go with the steering** (`seat` in `tune.ts`): they look the same way in the car, and take a third of the body's lean on its springs, slowly, and all of the ground's slope. `drive.gaze()` says where they look, and `pnpm smoke drive` checks it.
- **The cabin gets its light by the windows only** (`view/cabin.ts`, and `cabin` in `HOURS`): nothing throws a shadow here, so sky and sun once shone through the roof, and the whole inside glowed. It goes by place in the car, and the paint counts as inside only low down, for the bare floor.
- **The driver's view** (`SEES`) is wide enough for both mirrors. Upright they don't fit: it looks straight ahead all the same, with the eyes 16 cm further back, so that half of each shows (David's wish). The kids are too low for the inner mirror, as in the real car, so they keep their own picture.
- **Back to the road**: `game.lost` is true once the car has been beside the road for two seconds and doesn't get on, and then the page has a button, and `R`. `back()` is the one way back, from there and from other roads: it looks for a spot where nobody is, nor comes too fast to stop.
- **Every way through has to stay fair**: `pilot.ts` drives by itself, and the tests fail when it hits something. On GitHub it drives one short road, since those machines are five times slower: run `pnpm test` here before a push. In the console, `drive.auto(true)` lets it drive, `drive.run(60)` skips a minute, and `drive.again(5)` starts road number 5.
- **Whatever adds others to the road needs a limit that doesn't depend on where the car is.** Who comes up behind a slow car (`#hurry` in `game.ts`) was once only counted in the car's own lane, so in the other one a new car came each step: thousands on one spot, which glowed white, and three pictures a second until a reload. `pushed.test.ts` and `pnpm soak` watch it.
- **Time** (`clock.ts`): one long gap is a pause, and the car doesn't jump. Late frames in a row are a slow device, and the drive goes on in real time down to two pictures a second, unless the moves themselves take too long to work out. `Pace` lowers the picture's quality by the same rule.
- **`driving.ts` is a body in space on four springs and four tires**, in fixed steps of 1/240 s (`space.ts` has its math). Nothing in it says "slide" or "tip over": both follow from the weight's height, the track, and the grip. So change numbers in `tune.ts` or `real.ts`, and never add a rule for one situation. Tests hold what has to stay true: no speed from nothing, stopping distances, and upright on flat snow.
- **`surface.ts` says where tarmac, packed snow, and ice are**, and both the tires and the road's shader (`world.ts`) ask it. `land.ts` has the bank and the ditch, whose far side trips the car.
- **`Game.onhit` tells each hit once**, at the first touch: with what, how fast, how much speed it costs, from which side, and how hard from 0 to 1 (`Hit` in `hits.ts`). The page gets it as `onhit` in `Told`. The airbags wait for it. A new kind of thing on the road needs its weight in `MASS` (`game.ts`).
- **Airbags**: `airbags.ts` decides which open, by the owner's manual ([docs/airbags.md](../docs/airbags.md)), and which words the end card has. `view/airbags.ts` plays how: `blender/airbag-cloth.mjs` with `assemblies/airbags/open.bin`, 250 kB, which was worked out before. Folded ones cost nothing. **Time passes 14 times slower while they fill** (`airbags` in `tune.ts`), since they'd be full within two pictures, and the view goes to the front windows. With reduced motion, neither.
- **The look around the car** (`orbit.ts` has the rules, `around.ts` what's in the way, `view/look.ts` moves the camera): up to 5 km/h, or while the drive stands still for any reason, a drag turns the view, and from 6.5 km/h on it flies back, around the car and never through it. Each frame `scene.ts` first puts the camera where it usually is, and `Look.step` then takes it elsewhere, so the usual view needs to know nothing of it. From the seat, it only turns the head.
- **On the picture, a finger steers.** It turns the view only while the car stands and no pedal is down, and two fingers always do (`view/controls.ts`). With a mouse, slow is enough, since keys steer. Any new gesture has to leave the steering alone: `pnpm smoke drive` tries it with real touches.
- **After a crash the camera goes around by itself** (`plan` and `Tour` in `orbit.ts`): the side that was hit, the airbags through the glass, and then the widest arc from which nothing stands before the car. It rates places by what's between, so a new big thing on the road needs its height in `HIGH`. With reduced motion, it's one still view. The end's card lies at the lower end, and `setCovered` moves the picture up by it.
- **`drive.crash('front')` in the console** hits a truck: also `'left'`, `'right'`, `'rear'`, `'roll'`, and with a speed, `drive.crash('front', 20)`. By driving: into any tree or truck with more than some 30 km/h, or sideways into one. An elk is too light for them.
- Made up for the drive: that the doors unlock and the hazard lights start (the manual doesn't say), and which place the airbag's lamp has.
- `drive.follow('police', 20)` in the console puts one behind the car, for a look into the mirrors: also `'car'` and `'lorry'`. `drive.mirrored(0)` turns the mirrors off, to see what they cost.
- `drive.put(140, -2.5, 3, -18)` in the console puts the car at 140 m, 2.5 m right of the middle, with 3 m/s forward and 18 to the right: into the ditch. Then `drive.run(3, { gas: 0, brake: 0, steer: 0 })`.
- The wheels stay on the ground while the body leans, by the suspension's own joints. `pnpm smoke` checks their height.
- Simplified: wheels have no weight of their own, ABS holds a tire at its best instead of pulsing, cars that get hit slide on without tipping, nothing dents, tree trunks never break, two real lights (the headlights, and blue ones), and no shadows from them.

## The lab: `src/lab/`, `src/pages/lab/`

The project's own tests to play with. Each view says what it is (`View.svelte`): **live, simplified** is computed in the browser, **recorded** is a test's result played back, with one line on what it leaves out. Never let a live view claim to be a result.

- **`pnpm lab`** (`prepare/record.ts`) runs `blender/rain.mjs` and `blender/leaks.mjs` on the laptop, and only those whose inputs changed. Their cubes go to `recorded/`, which is in git, with a day and a hash of the inputs per test in `lab.json`. It needs `pnpm install` in `blender/` once. A test that fails keeps its last result.
- **The build never runs a test** (`prepare/lab.ts`). It compares the hashes, and when one doesn't fit, it deploys anyway, and the lab says that this result is from an older version of the model, with its day. What a test depends on is in `prepare/lab-tests.ts`: **a test that reads another file needs it there, and in the workflow's `paths`**.
- **`recorded/` stays small**, about 1.1 MB, since git keeps each version. `pnpm lab` and `pnpm test` fail above 2 MB.
- `prepare/lab.ts` also reads what the tests found from `docs/{rain,leaks,balance}.md`: **another sentence there needs another pattern here**. Until then the view goes without, and the build warns.
- **`water.ts`** (in `rain.worker.ts`): drops of a fixed size that fall, run to the nearest edge, fill hollows, and spill, by the rules of `blender/flow.mjs`. Doors and lids are walls of their own in the whole car's pack, once shut and once open.
- **`loop.ts`**: a loop's rooms cube by cube: filling from the pump, and what a missing hose lets out, by heights alone. `loops.ts` lists them. Add one there, and its look and words in `Fluids.svelte`.
- **The washers** (`src/washing/`, which the drive uses too, `washer-view.ts`, and `Washers.svelte` inside of `Fluids.svelte`): `prepare/washers.ts` reads hoses, bores, nozzles, glass, and blades off the model at each build, so they're never older than it, and nothing about them is typed in. `washers.ts` computes the flow, `spray.ts` the drops. **All guesses are in `GUESS` and `SPREAD`**, and the page names them. If a body part ever stands in a front jet's way again, the page says so by itself.
- **`contacts.json`** is recorded with Blender, which CI doesn't have, so it's in git with its day.
- **`balance.ts`**: axles, springs, and the tailgate, from `docs/balance.md`.
- **`stage.ts`** is the lab's own scene around `Car`. `inside` is drawn over the car, so it shows through. `pnpm smoke lab` goes through all views alone.
- The processor is fast enough for all of it: 80,000 drops take 6 ms a step of 20 ms, so nothing here needs WebGPU.

## The course: `src/course/`

Lessons are data, and `pages/Lesson.svelte` plays them. **What makes a good one is in [docs/course.md](../docs/course.md), "How to plan a lesson" and "Rules for a lesson"**: read those first, and write the lesson's one-page design into `docs/lessons/` before any code.

### Add a lesson

1. **Its content**: `src/course/<slug>/en.ts` and `hu.ts`, each `const lesson: Lesson = { goal, steps }; export default lesson;`. `egr/` is the one to copy: its pictures are in `where.ts`, `clogs.ts`, and `figures.ts`, and both languages only bring words. One language is enough, if that's all there is.
2. **An entry in `src/course/lessons.ts`**: slug, minutes, its unit and number, and `plan`, its name in docs/course.md letter by letter. Address, title, `lang`, and the course page follow from it: `/course/<slug>` in English, `/hu/course/<slug>` in Hungarian.
3. **In docs/course.md, that lesson has to be marked `ready`**, or `pnpm test` fails. If its mark was `fix` or `missing`, look first whether the model can show it now, and correct the unit's gaps.
4. `pnpm vitest run src/course`, `pnpm build && pnpm smoke course`, and look at `.shots/{laptop,phone}-course-<slug>.jpg`.

**Steps** (`types.ts`), in this order: `where`, `remember`, `predict`, `turn`, `rule`, `break`, `check`, `clean`, `sure`, `keep`. Leave out what doesn't fit, but keep `predict` and `sure`: the guess comes before the reveal, but nothing is ever hidden behind it, since visitors took such a page for an empty one. `where` shows the thing in the car, so it may have pictures before the guess, and no other step may. Each step is a link at the top of the page, and `at` gives it an address of its own (`#mikor`). **Those get shared, so never change one.** `name` gives a step another heading ("Follow it" where nothing turns).

**What a step can hold**, in any number and order:

- `{ text, quiet? }`, `{ list }`, `{ equation }`. Texts take `**bold**` and `[links](/lab/fluids)`.
- `{ ask?, answer }`: a question whose answer opens with a button. `{ guess }`: the prediction, one per lesson, with a reply for each option: a wrong one says so, and why in a sentence. `{ cards }`: at most three, for the end.
- `{ figure }`: sliders, one number, one sentence, and a picture that follows them. `read(values)` is a pure function that gives number and sentence, so a test can check it. `draw` loads a Svelte component of your own that takes `Drawn` (`values`, `run`, `says`, `lang`): an SVG with `role="img"` and `aria-label={says}` is enough. Share it between the languages, with the words as an argument, as in `generator/gears.ts`. `shows: true` moves the first slider from end to end once, when one gets there, so that who only scrolls sees it too. `moves: true` adds a pause button, and `run` starts as false with reduced motion.
- `{ journey }`: the whole car, and a way into it, stop by stop. See below. Start each lesson with one.
- `{ aside }`: a box for what only some need, such as where to find a number in an app, with a small picture (`draw`). Codes and foreign menu names belong in there, and plain words in the text.
- `{ choices }`: a decision, "if this, then that". `{ rows, head }`: a small table. `{ careful }`: what may hurt somebody.
- `{ model }`: the car's own parts in 3D. `files` are names from `assemblies/`, and only those load, so name few. `shots` are prepared views: camera, `layers`, nodes to take off by a pattern (`off`), a part to light up (`mark`), a `cut`, joints. With several, each gets a button. `move` is a slider for joints from `parts/`. It turns by finger, mouse, and arrows, and loads when it comes near the screen. In a `cut`, walls show their inside too, since only a few parts are there. For a part in its place, take a journey instead.
- `{ film, caption }`: one of `src/films.ts`, by id.

**Languages**: `words.ts` has all that the pages say around a lesson, and `count` and `tidy` write numbers and keep units on one line, so type a plain space in "50 km/h". Hungarian: „így”, 3,6, 4044, 10 000, and – with spaces for asides. Tests catch the usual slips, and that both languages have the same steps. A lesson in another shape (the children's) has its own `page` in `lessons.ts`. `guide: true` is for how to do something: its steps have names of their own, and no guess. `of` names the lesson that it belongs to, and in docs/course.md it stands right after that one. **Write a guide in the order of doing it, warnings included**: whoever reads it has a wrench in the other hand.

### A journey: `src/course/journey/`

The picture stays while the words go by. Each stop that comes up sends the camera on, fades groups of parts, lights some up, and names them on the part itself. Scrolling back goes back, a finger across turns the car, and a small map says where one stands and looks. With reduced motion it jumps, and without WebGL all words are still there.

- **Its parts are baked, not loaded one by one**: `journey/groups.ts` says which nodes of which assemblies make a group and how coarse it may be, and `prepare/journeys.ts` makes one file per map from that, 1.2 MB for the whole car. `src/generated/journeys.json` has each group's box, which is where to look for the place of a name. A group that finds nothing stops the build. **Another lesson about the engine takes the map `egr`**, one about the transaxle `transaxle`, and a new one adds its groups to `skin`.
- **A stop** (`Stop` in `types.ts`): `look` (and `tall` for a phone, where the other doesn't fit), `show` per group, `rest` for all others, `tags`, and if needed `streams`, `move`, `turn` (the hood), `cut`, and `dirt`. `show` is `solid`, `plain` (light gray without shine: for what's cut open, or would be black on black), `ghost` (outline), `faint`, `off`, `this` (violet), `in` (blue, air), or `out` (orange, burned gas).
- **Streams and dirt are drawn over everything**, so what they run through can be `solid` or `this`. A group with `like` shows as that other one wherever a stop doesn't name it.
- **Neighbors**: `kind: 'from'` and `'to'` on a tag print "comes from" and "goes to". `chain` in the journey and `at` in a stop show the whole way as names, with this one marked.
- **Pictures and words apart**: `journey/join.ts` puts a language's words to the stops, and stops the page when names and places differ in number.
- **At most three tags a stop**, of one to three words, and two to four short sentences. On a phone the picture has 46% of the height.
- `poster` is the first stop as a still, there until the car has loaded: an entry at the end of `scripts/course-pictures.mjs`, then `pnpm course-pictures <name> <name>-tall`. Again after the first stop or the car's look changed.
- `scene.ts` knows nothing of the page. `scripts/journey-film.mjs` drives it picture by picture for the opening of the EGR's film.
- **What's see-through is drawn from inside out** (`order`), each group with its depth first, so that it's one veil and not all its layers. A new group inside of another needs a smaller number.

### The course page and its pictures

- **`/course` is made from docs/course.md**: units, lessons, minutes, marks, what one does with model and car, gaps, and the children's six. So all of that is public: nothing private in there. `prepare/facts.ts` stops the build at a line that it can't read. Lessons in `lessons.ts` come first on the page and count as the ones that work, and nobody types a count.
- **`pnpm course-pictures [name]`** draws the pictures in `public/course/` from today's model, in this dark. After a model that one shows changed a lot. A new one is an entry in `scripts/course-pictures.mjs`.
- **The children's lesson** (`stop/`) has a page of its own: one thing at a time, big words to say aloud, small ones for the grown-up, and buttons of 72 px and more. Its brakes' pads open 16 mm where the real ones move a fraction of one, and it says so.

## Add a section

1. A page in `src/pages/`, with `<main class="page">` for text, or its own full-height layout.
2. Its name in `src/texts/{en,hu}/site.ts`, its texts beside it, and an entry in `src/sections.ts`: path, `load: () => import(…)`, and an icon if it belongs in the menu. Everything else follows from there: route, title, and a chunk of its own. Without an icon it's only reachable by links.
3. Heavy code goes behind an `import()` in the page, as in `src/course/Model.svelte`. Free the WebGL context on leaving (`dispose`), or the browser runs out of them.
4. Add it to `scripts/smoke.mjs`.

**Files that can't be in git** (pictures with others' photos in them) can't be in the build either. The gallery below shows how they get to the site.

## The gallery: `/gallery`, for David only

All pictures and films that we made, for him to go through. Its page is static like all others and has nothing private in it. The rest (index, names, captions, files) comes from `/gallery/files/`, out of the private R2 bucket `prius-gallery`.

- **Two locks, and each has to hold alone.** Cloudflare Access has an app of its own for `/gallery` (infra repo, `cloudflare/access-apps.tf`, app `prius_gallery`). And `worker/index.ts`, which answers everything below `/gallery/`, checks the token's signature, audience, issuer, time, and email before it does anything. A new Access app means a new `ACCESS_AUD` in `wrangler.jsonc`.
- The email is the Worker secret `GALLERY_EMAIL` (`wrangler secret put`), since addresses don't go into git. Without it, nobody gets in.
- **Never make the bucket public, and give it no domain.** `pnpm gallery` refuses to upload if it has one, or if the site answers without a login.
- **What we say about private pictures is private too**: `private/gallery/texts.mjs` in the main clone. `scripts/gallery-texts.mjs` is for our own renders.
- The menu has it only in a browser that got in once (`known` in `src/gallery.svelte.ts`). What David saw and noted stays there too.
- **The films' paths (`/films/*`) get to the same script, before its lock**: it hands the static files out in pieces, so that one can jump in a film. It asks only `ASSETS`, and never the bucket. Keep it so.
- `pnpm dev` and `pnpm smoke` show what the last `pnpm gallery` made, from `web/.cache-gallery/` in the main clone. After a change to the Worker: `pnpm test`, and then `pnpm locked`, which asks the site in all the ways that must stay shut.

## Rules

- Sentence case, friendly texts in whole sentences, and the site never says "I". A guess is called one. All of them in both languages: "Two languages".
- Dark only. Colors and font are the car app's (car-logger, `ui/src/app.css`). Violet (`--point`) means "this one" and nothing else.
- Icons come from Tabler, never drawn by us. **What ships needs a line in `src/credits.ts` and in [CREDITS.md](../CREDITS.md).** The car's outside is CC BY, so its credit stays on the credits page.

## Traps

- **Draw on change**: whatever changes the picture calls `invalidate()`.
- **Black paint is drawn by its reflections**: change `studio.ts`, not the paint. Chrome isn't a full metal here, or the badges mirror the dark room and vanish.
- **Black times any color is black**, so a marked part gets light of its own (`lightable` in `materials.ts`).
- **A thin shape has no triangles left at 1 mm** (the badges' letters), so it keeps its finer version.
- **Mirrored shapes are inside out**: they have batches of their own, which are mirrored too.
- **`measure` draws ten frames before it waits** for the graphics chip. After each single one, the waiting counts more than the drawing.
- **A device that can't keep up gets a worse picture, and after 5 smooth seconds a better one again** (`car/pace.ts`, in the drive, the lab, and lessons). Each failed try doubles that wait. The drive's controls list has auto, high, and low.
- On the car page, when frames take over 22 ms, the picture gets fewer pixels while it moves, and full sharpness once it rests.
- `*.html` and pictures are ignored in this repo, so a new one here needs its line in the root's `.gitignore`.
