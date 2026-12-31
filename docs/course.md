# The course

A plan for learning this car on the model: from what makes it a Prius down to why a notch is where it is. **It lives at https://prius.veszelovszki.com/course**, which reads the units and the children's track below, so what's written there is public. Which lessons one can take is in `web/src/course/lessons.ts`, and how to add one in [web/CLAUDE.md](../web/CLAUDE.md), "Add a lesson". The plan's first version for people is `private/course/index.html`: all of it is on the site now but the owner's decisions and what to build first. Those are at the end here.

## Decided by David on 2026-12-30

- **The outline stands.** He likes it as it is.
- **Build it after the model is done** was the first plan. Lessons now come one by one, where somebody asks for one. Until then, keep the marks below true.
- **Every lesson gets something to play with**, so that it's fun: parts from the 3D model that he turns, takes apart, or cuts open come first. A 2D drawing is fine where it explains a thing better, best if it moves too. Fun comes from handling the thing, and not from points (see the rules).
- **Good starts that exist**: the gear set in the page's sample lesson, the films of the planetary gears (`blender/planetary-film.mjs`), and the fluid films (`blender/leaks.mjs --video`).
- **Open**: Anki or not, and which unit is next.

## How to plan a lesson

First on paper, one page in `docs/lessons/<slug>.md`: who learns, what they know and believe wrongly, where they stand at the end, the few ideas that carry it, their order, and the one best way to show each. [The EGR's](lessons/egr.md) is the one to copy. It was built without that at first, and a learner got lost in the first ten seconds.

1. **Write the end first**: what one can point at, say in a sentence, and decide about one's own car. "Understands X" is no end. If nothing gets decided or found, ask what the lesson is for.
2. **The whole car first, then travel in.** Car, hood open as one sees it oneself, what hides the part, the part. Never a part in empty space. At a close look, something still says where front is: the car's outline, or the little map.
3. **Place before purpose, and purpose before trouble.** "What's it for" has no "it" before one has seen it, and a fault means nothing before one knows what's lost.
4. **Context before the part**: what does one need to have seen, so that this part has a job? The EGR needs an engine that breathes in on one side and out on the other. Show that, even if it takes two more stops.
5. **A connection is seen, and not only read.** The part lights up, and its two neighbors are named on themselves: "comes from", "goes to". Then all of it once more, together.
6. **One idea per figure, one slider, and one thing that changes.** If a figure needs a legend of five, it's three figures.
7. **At most five ideas.** The rest goes behind a button, into another lesson, or out. Write down what you left out, and why.
8. **Who only scrolls gets it too.** Nothing waits for an answer, figures show themselves once, and what people came for is never behind a button. The first screen says what the thing is, and shows it.
9. **One color, one meaning** in the whole lesson, its films included.
10. **Something they know, once per idea**: a tap, a pinched straw, more water on the same flame. And say where it stops being true, if it does.
11. **Test it from the page alone**: write down the questions of a learner, answer them only with what the page shows, at 390 × 844 and 1440 × 900. What needs a second look gets fixed.

## Rules for a lesson

- **The learner** drives a Prius, is curious, and is no mechanic: the owner, and since the EGR's lesson also the club, on a phone, in Hungarian. Real numbers, and no points, streaks, badges, or mascots.
- **The same steps, in 10 to 20 minutes**: where it is in the car, predict what it does, turn it in the model, name the rule, break it, check it on the real car or in logged drives, say how sure each fact is, keep it. Two questions from memory only where another lesson came before, and never as the first thing on the page.
- **Say what's usual, each time.** The learner may know nothing about cars, so a lesson says what one would expect here, or how an ordinary car does it, before it shows how this one does. And it says plainly when something is standard: "this is in every car". `go run ./cmd/parts why <part>` has it for each part, `why -unusual` for all that's special, and each `why/<system>/README.md` for the whole.
- **A prediction comes before what a thing does.** It's an invitation, and all below is there without it. Where the thing is comes before the question.
- **Never teach a guess.** Shapes graded `rough` or `show`, and sizes whose basis is a guess, may be seen with a label. No question and no card is about them.
- **At most three Anki cards a lesson**, in a deck of their own. They ask to produce the answer, with a render as the picture.
- **Known means**: a new case solved without the model on the same day, the cards weeks later, and the unit explained aloud or drawn, then compared with the model.
- **The how-to of maintenance stays in car-logger's guides** (`ui/src/guides/`). A lesson gives the why, and links there. The one exception is a guide that the club asked for, such as [cleaning the EGR](https://prius.veszelovszki.com/course/egr-cleaning): it's marked `guide` in `lessons.ts`, needs no guess, and says what we don't know, such as torques.
- **Nobody opens the hybrid battery or touches orange cables**, in any lesson. Driving data is looked at after the drive.

## The units

`ready`: the model can show it today. `fix`: something has to be added or shown differently. `missing`: the main part isn't there. Judged on 2026-12-31 by the assemblies' `CLAUDE.md`s, the parts' joints, and [gaps.md](gaps.md), so check again before you build one. **When you close a gap, change its mark and the unit's *Gaps* here.** `pnpm test` in `web/` fails when a lesson is on the site and not `ready` here. The minutes are guesses until somebody has done a few.

### What makes it a Prius

Everything else builds on this. Once you see what drives what, you can tell what each part’s job is.

1. **The whole car at once** (`u1`): Where does the energy sit, and which way does it flow right now?
    - Find the big six [ready, 15 min]: Point out the fuel tank, the engine, the transaxle (this car’s gearbox), the inverter, the hybrid battery, and the 12 V battery in a see-through car, from memory.
    - Four states of a drive [ready, 15 min]: Tell from three numbers whether the car runs on electricity, on the engine, on both, or is braking. The numbers are speed, engine rpm, and battery current.
    - Two batteries, two jobs [ready, 15 min]: Say why a car with 201.6 V on board won’t start with a flat 12 V battery.
    - One red light to the next [fix, 20 min]: Follow the energy through one logged stretch of your own, second by second.
    - *In the model*: Fade the body, pick out each of the six, then put labels back on a bare car.
    - *On your car*: After a drive, once you’ve parked, look at the car’s Energy screen: does it name the same state you’d have said?
    - *Gaps*: The driving game shows what drives and what charges, and the car page shows only the speeds. Nothing plays a logged drive on the model yet. We took the 12 V battery’s place from a symbol on a rescue sheet, so it’s only good to 8 cm.
2. **The power split** (`u2`): How can one set of gears replace a gearbox, a clutch, and a starter?
    - Three shafts, one rule [ready, 15 min]: Point at the transaxle under your own hood. Say what turns with the sun gear, the carrier, and the ring gear, and what happens to the third when you hold one of them still.
    - The generator that runs backward [ready, 18 min]: Work out the generator’s speed for any road speed and engine speed.
    - Starting, creeping, reversing [ready, 15 min]: Show how the car starts its engine and backs up with no starter motor and no reverse gear.
    - Who gets the push [fix, 20 min]: Explain why 72% of the engine’s torque goes to the wheels and 28% to the generator, always.
    - From ring to road [ready, 15 min]: Follow the turning through the 3.703 to 1 gearing down to both wheels, and see what the differential does in a bend.
    - *In the model*: Turn any shaft and watch the rest follow. Hold one still. Cut the case off.
    - *On your car*: Look in your logged drives for a stretch where the car moves and the engine is at 0 rpm. We haven’t confirmed yet that this car also tells the generator’s own speed.
    - *Gaps*: The model moves by speed only, so torque needs an extra display. The gear teeth were counted on a 2010 Prius with the same type of transaxle. The final drive’s 22 and 80 teeth are worked out from Toyota’s 3.703, and nobody has published a count.
3. **Battery and inverter** (`u3`): What happens between 56 cells and a spinning motor?
    - Orange means stop [ready, 15 min]: Follow the orange cables from the battery to the inverter and the motors, say what the service plug cuts, and what you never touch.
    - 56 cells in a row [ready, 15 min]: Build 201.6 V out of cells, and say why the car reports eight blocks.
    - The battery breathes [ready, 15 min]: Trace its cooling air from the vent by the front seat, and say what dust does to it.
    - Three jobs in one box [fix, 20 min]: Say what the inverter does: it raises the voltage up to 650 V, turns it into alternating current, and also makes the 12 V.
    - When blocks drift apart [ready, 20 min]: Read your own battery’s eight block voltages, and tell whether a block is only low on charge or has a high internal resistance.
    - *In the model*: Take off the case, color the blocks by voltage, lift the service plug, trace every orange cable.
    - *On your car*: Look at the vent under the right front seat with a lamp. If your app reads the block voltages, look at those too. Never open the battery.
    - *Gaps*: The inverter’s inside follows the catalog’s drawings and shows how such a box is built. It lacks the capacitors and the coil, so for two of its three jobs there’s no part to point at. The size and place of the battery’s fan are guesses. We also only assume which block sits where, since nobody has published it.

### What keeps you safe, and what you look after

This is the part you use with your own hands.

4. **Stopping** (`u4`): What happens between your foot and the road?
    - Pedal to pad [ready, 15 min]: Follow the push from pedal through rod and fluid to all four wheels.
    - One piston, two pads [ready, 15 min]: Show how a sliding caliper squeezes both sides, and what stuck pins do to the pads.
    - The motor brakes first [fix, 15 min]: Explain why your pads last so long, and why your rear discs rusted.
    - How thin is too thin [ready, 15 min]: Compare a pad and a disc with their limits, and spot uneven wear, since it tells you a lot.
    - The drum inside the disc [ready, 15 min]: Set the parking brake and follow its cable to the shoes behind the rear disc.
    - When the computer steps in [fix, 20 min]: Say what changes when a wheel locks, and why the pedal pulses.
    - *In the model*: Press the pedal and watch all four brakes close. Wear the pads down. Take the caliper off in the same order as on the real car.
    - *On your car*: At the next wheel swap, look at both sides of each disc.
    - *Gaps*: The model has the plain hydraulic way. The real car puts a computer and valves in between, and here those stay a closed box. Nothing shows yet how the motor and the pads share the braking. The gaps and the travel at the pedal are guesses.
5. **Grip, steering, and springs** (`u5`): How do four hand-sized patches of rubber keep 1.5 tons on the road?
    - Four patches [ready, 15 min]: Say how the car’s grip depends on tire pressure, tread, and temperature.
    - Steering wheel to road wheel [ready, 15 min]: Follow a turn of the steering wheel through the column, the small gear at its end, the rack, and the tie rods, and find where the 16.5 to 1 ratio comes from.
    - What a strut does [ready, 15 min]: Lift one wheel and name what moves, what bends, and what holds.
    - A rear axle that twists [ready, 15 min]: Say how the two rear wheels can move on their own when a single beam joins them.
    - Alignment [fix, 20 min]: Read toe and camber, the two angles that the wheels stand at, on an alignment printout, and match them to the tire wear.
    - *In the model*: Turn the steering wheel to full lock, lift one corner of the car, let the other hang, and look from below.
    - *On your car*: Measure the tread depth in several places across each tire. Find your alignment printout, and check the tire pressures both cold and warm.
    - *Gaps*: Toe and camber are both drawn as 0. The rack’s housing and the steering column’s angle are guesses.
6. **What you do yourself** (`u6`): What can you check, change, and leave alone?
    - The hood walk [ready, 15 min]: Open the hood, name every cap and tank, and say what goes into each and what never does.
    - Oil’s round trip [ready, 15 min]: Follow oil from pan to camshafts and back, and say what the filter catches.
    - Two air filters [ready, 10 min]: Get to both filters, and tell which one is for the engine and which for you.
    - Down to the spark plugs [ready, 20 min]: Take eight layers off in the right order, and know why each is there.
    - The 12 V battery [ready, 15 min]: Take it out safely: which cable first, and why.
    - Where you stop [fix, 15 min]: Sort the jobs into yours, a friend’s, and the shop’s, with the reason for each.
    - *In the model*: Do each job once here before you do it in the cold. The order is in the parts list already.
    - *On your car*: Here you do everything on your own car. This unit tells you why. The steps, torques, and warnings are in the guides for each job.
    - *Gaps*: The oil’s ways inside the engine block are plausible, but nobody shows the real ones. The place of the hybrid coolant’s drain plug is only good to about 2 cm. “Where you stop” still needs its list of jobs with a reason for each, but no more parts.

### Where the fuel goes

This is your own game, with real numbers. It comes after the first two layers, since it needs both.

7. **The engine** (`u7`): How does it get more out of each drop than an ordinary one?
    - Two turns, four strokes [ready, 15 min]: Show where air gets in and where burned gas leaves, then turn the crank and say what each cylinder is doing at any moment.
    - The valve that closes late [fix, 20 min]: Explain why letting some air back out saves fuel, and what it costs in power.
    - Chain, cams, rockers [ready, 15 min]: Follow the crank’s turn up to a valve that lifts 8 mm.
    - Breathing its own exhaust [ready, 12 min]: Point at the EGR in your own car, say what it links and what for, and decide by a measurement whether to clean it.
    - Cleaning the EGR [ready, 12 min]: Decide whether it’s needed, and say what comes off, in which order, and where you’d stop.
    - On, off, on again [ready, 15 min]: Say when the engine starts by itself, who turns it, and why it can rest at 50 km/h.
    - *In the model*: Turn the crankshaft by hand, cut cylinder 1 open, and take off the timing chain’s cover.
    - *On your car*: Look at the engine rpm on a logged drive: when did the engine start, and when did it stop? Only do this after the drive.
    - *Gaps*: When the valves open and close is a guess in the model, so that lesson can show the idea, but no degrees. What the late valve does to the pressure still needs a figure.
8. **Heat** (`u8`): Why does a cold engine drink so much, and who warms it?
    - Two loops that never meet [ready, 15 min]: Point at both coolant tanks under your hood, trace each loop, and say why the electric side wants to stay cooler.
    - The thermostat [ready, 15 min]: Say what a thermostat stuck open does to the temperature, the heater, and the fuel.
    - Heat from the exhaust [fix, 15 min]: Show how the exhaust warms the coolant after a cold start.
    - Your warm feet [ready, 15 min]: Follow engine heat to the heater, and say why heating can keep the engine running.
    - Read a warm-up [ready, 20 min]: Take one winter drive of yours and judge the curve: healthy, or suspicious?
    - *In the model*: Pour coolant in and watch where it goes. Open and close the thermostat.
    - *On your car*: Look at the coolant temperature on your winter drives, and on one long drive see whether the thermostat holds it steady.
    - *Gaps*: Coolant runs through the exhaust’s heat recovery. We don’t know how the flap in it moves, so it stands still, and its inside is only plausible. The films show the order and what connects to what, but not the real flow speed.
9. **Where each liter goes** (`u9`): Which habits and which faults cost you the most?
    - Four ways to spend a liter [fix, 20 min]: Split a trip’s fuel into what went to air drag, rolling, stopping, and warming up.
    - The price of a cold start [fix, 15 min]: Put a number on the first 3 km, from your own trips.
    - What 110 costs over 90 [fix, 15 min]: Predict how air drag grows with speed, then check it on a steady stretch.
    - Slowing down for free [ready, 15 min]: Compare a long, soft braking with a late, hard one by the current that flows into your battery.
    - Is it you, or the car? [ready, 20 min]: Test the suspects behind rising winter consumption, one at a time.
    - *In the model*: There’s little 3D here. You see your own data next to parts that you know by now.
    - *On your car*: Look at your fuelings year by year, and compare winter with summer.
    - *Gaps*: The driving game already works out what each meter costs because of air drag, rolling, and a cold engine, but it shows only the sum. A figure has to take it apart. We’ve compared its numbers with what other owners log, but nobody has compared them with the fuel this car really took at the pump.

### System by system

Now order matters less. Take them as they come up: a noise, a job, a question.

10. **Air, fuel, and exhaust** (`u10`): What goes in, what comes out, and who keeps the mix right?
    - A breath of air [ready, 15 min]: Follow air from the front of the car to a valve, and say which of the black boxes under your hood is what.
    - Tank to cylinder [ready, 15 min]: Follow fuel from the filler to the spray.
    - Clean and quiet [ready, 15 min]: Say what the catalysts, the flexible joints, and the silencer each do.
    - The sensor that decides [fix, 20 min]: Explain fuel trims, the engine computer’s corrections to the amount of fuel, and say what a lambda of 1.03 at an inspection means. Lambda compares the air that the engine got with the air that its fuel needs.
    - *In the model*: Take the air box apart, lift the pump out of the tank, look at the exhaust from below.
    - *On your car*: Look at the fuel trims on a warm engine, and at the exhaust from outside, when it’s cold.
    - *Gaps*: The ways inside the fuel pump, its filter, and the vapor canister are plausible, but we don’t know the real ones, and the tank’s height isn’t settled. Both oxygen sensors are there, shaped after their photos. Fuel trims still need a figure.
11. **Climate** (`u11`): How does one box make cold, warm, and dry air?
    - Cold from a loop [ready, 15 min]: Point at the four stations of the cooling loop, two under the hood and two behind the dashboard, and say where it takes heat in and where it lets it go.
    - A compressor on a cable [ready, 10 min]: Say why your air conditioning works at a red light with the engine off.
    - Flaps [fix, 15 min]: Send air to the feet, the face, or the windshield, and mix it to the right warmth.
    - Fog, water, and smell [ready, 10 min]: Say why the air conditioning clears a foggy windshield, and why there’s a puddle under the car afterward.
    - *In the model*: Turn the flaps, cut the box open, follow the ducts under the seats.
    - *On your car*: Feel each vent while you change the setting. Look at the cabin filter behind the glove box.
    - *Gaps*: The box’s inside shows how such boxes work. Nobody has shown the inside of this one, so the flaps and their places are only an example. The flaps turn, but nothing shows the air yet.
12. **Body, doors, and glass** (`u12`): What does a car’s skin do besides look good?
    - How a door stays shut [ready, 15 min]: Follow a door handle to the latch, and say what holds against a crash.
    - How a window goes up [ready, 15 min]: Turn one small motor into a straight lift.
    - The cage around you [fix, 20 min]: Say which parts should fold in a crash, and which must not.
    - Two wipers, one motor [ready, 10 min]: See how a few rods turn one spinning motor into two sweeping wipers.
    - The flat belly [ready, 10 min]: Say what the covers underneath do for noise, fuel, and salt.
    - Lamps [fix, 10 min]: Name each light, and say who needs to see it.
    - *In the model*: Take off the door lining, run the window, sweep the wipers, look at the car from below.
    - *On your car*: Open the door and look at the latch and at the strap that limits how far it opens. Listen to the window’s motor.
    - *Gaps*: You can’t follow the way from the handle to the latch: the lock is two boxes with a fork, a pawl that holds it, and one lever. The body’s pillars, rails, and cross members are all one piece, placed by eye, and the parts that fold in a crash are plain boxes. In the tail lamps, the bulbs sit beside the lamp.
13. **Seats and space** (`u13`): How do seven seats, a flat floor, and safe belts fit in one cabin?
    - Seven to two [ready, 10 min]: Fold every seat, and say what has to move first.
    - Will it fit? [ready, 10 min]: Predict whether a box fits, then let the model measure.
    - The belt that grabs [ready, 15 min]: Say why a belt runs free when you lean, and locks when you’re thrown.
    - Airbags [ready, 15 min]: Say where they are, which one protects whom, and why a child seat and a front airbag don’t mix.
    - *In the model*: Fold rows, slide seats, try boxes of any size, pull a belt.
    - *On your car*: Tug a belt slowly, then fast. Fold the third row once with a stopwatch.
    - *Gaps*: We drew the insides of the belt reels, the spool with its locking wheel and pawl, by eye. How the seven airbags open is only an illustration: the times are those of ordinary cars.
14. **Wires and computers** (`u14`): Who tells whom what, and how do you listen in?
    - The fuse box [ready, 10 min]: Find a fuse for something that stopped working, and say why it’s there.
    - Where a number comes from [ready, 15 min]: Take five readings in your app and point at the sensor behind each.
    - A car full of computers [ready, 20 min]: Name the main ones and what each decides.
    - Your foot is a suggestion [fix, 20 min]: Follow the gas pedal’s signal to the motor, and see what may overrule it.
    - *In the model*: Open the fuse box, find sensors on the parts you know.
    - *On your car*: Go through all the readings that your app gets. It’s a network too, with all the usual trouble.
    - *Gaps*: Nearly all computers and sensors are there, but many sit where there was room, so they’re only good to about 6 cm. The wiring harnesses run between known ends on guessed ways, and no wire is drawn by itself. Nothing shows the gas pedal’s signal yet.

### Down to the notch

The end of the path has no end. You pick a part and ask why it’s shaped like that.

15. **Why is it shaped like this?** (`u15`): What would go wrong if this notch weren’t there?
    - Read a casting [fix, 15 min]: Tell ribs, bosses (the thick spots around bolt holes), and smoothly machined faces apart, and give each a reason.
    - Read a pressed sheet [fix, 15 min]: Explain what the pressed ridges, the holes, and the folded edges on a door’s inner frame are for.
    - What holds it together [ready, 10 min]: Pick the right fastener for a job, and say why clips are meant to break.
    - Where the water goes [ready, 15 min]: Follow rain from roof to road, past every seal and drain.
    - Any part, five whys [ready, 15 min]: Take one part you’ve never looked at, and explain it to someone.
    - *In the model*: Zoom in, hide the notch, and say what fails.
    - *On your car*: Any part within reach will do, but only when the engine is cold.
    - *Gaps*: Nearly every part has a reason by now, but most of those are likely rather than known. A notch that we drew by eye can’t teach why Toyota made it, so only shapes taken from photos or measurements count, and those are still the smaller part.

## Where each unit begins

Checked on 2026-12-31 against "How to plan a lesson". Each unit's first lesson begins with a journey from the whole car, and the unit's later ones may start where that one ended. `journey/groups.ts` has two maps so far, the engine's bay (`egr`) and the transaxle (`transaxle`), and both have the car around them.

1. `u1`: the car from outside, then see-through, and the six light up one by one from front to back. It's the map for all other units, so build it before the rest of them.
2. `u2`: has its journey, in the generator's lesson: car, engine and transaxle, two motors, the gears. When "Three shafts, one rule" gets built, it takes that over, and the generator's one starts at the gears.
3. `u3`: "Orange means stop" is first now. The orange cables are the only thing in this unit that one can see in one's own car, they link its three parts, and it's the safety rule. The cells came first before, and nobody knew where they were.
4. `u4`: from the pedal to the wheels first, then the caliper, and only then that the motor brakes too. That was first, and it explained why something doesn't get used that nobody had seen.
5. `u5`: from the side, one wheel, down to the patch it stands on. Then up: tire, wheel, strut, body.
6. `u6`: standing in front of the open hood. Second stop of the EGR's journey, with all caps named.
7. `u7`: in at the front, out at the back, as in the EGR's stops 4 and 5. "Two turns, four strokes" needs it before the crank turns, and "The valve that closes late" needs its colors.
8. `u8`: two tanks with the same pink liquid, one on each side of the engine. Which is which is the question that opens the unit.
9. `u9`: no part, so no journey. It begins with one trip of one's own, and one liter as a bar. Its end is a decision on the next drive, so each goal should end in one.
10. `u10`: the EGR's stop 5 once more, but followed all the way to the tailpipe.
11. `u11`: from the vent that blows at you, backward: box, evaporator, pipe, and out to the front of the car.
12. `u12`: from outside, one door, its lining fades. "The cage around you" is about the whole car, and may go first once the shell can show it.
13. `u13`: the doors fade, and one looks in from the side. Nothing to change.
14. `u14`: the fuse box is under the hood, so it begins like `u6`. "Where a number comes from" now comes before "A car full of computers": one reading on one's own phone, traced to one sensor, gives the word "computer" something to do.
15. `u15`: starts at a part that one has met in another lesson, never at a new one.

**The generator's lesson had the same fault as the EGR's**: two questions about sun, carrier, and ring before anybody had seen a car, and gears that floated. It begins with the journey now. Still to do there: the figure has two sliders and could show one shaft at a time first, and it could use the journey's light instead of its own.

## The children's track

For a 6-year-old with a parent beside: about 10 minutes, no reading, and something to touch. The parent asks, the child guesses, touches, and then looks inside with the model. **Only with the car off**, except the ride in 6. Nothing under the car or under the hood, and nothing near orange cables. The site shows each line below as it is.

1. Why do tires have stripes? [ready]: Touch the grooves. Pour a cup of water on a tire and see where it runs.
2. How does the car stop? [ready]: Be a brake with your own two hands, then find the real one behind the wheel’s spokes.
3. Which way would it go? [ready]: Park with the wheels turned. Lay a stick along the tire and walk where the car would drive.
4. Who holds the door shut? [fix]: Look at the hook in the door’s edge. A grown-up clicks it shut with a pencil, and you pull the handle to free it.
5. Why does the belt grab you? [ready]: Pull the belt slowly like a snail, then quickly like a frog.
6. Who’s working now? [ready]: On a drive, from your own seat: hand up when you hear the engine, hand down when it’s quiet.

For who writes them:

- **2, in full on the site** (`web/src/course/stop/`): an hour after the last drive, fingers outside the wheel, and the key in the house, since brake pedal and power button together start the car.
- **4**: the latch needs a clear view of its own. Free the latch again before the door closes.
- **5**: the reel's inside is drawn by eye, so it's an example.
- **6**: the drive's light for the energy shows afterwards who worked.

## Build next

- The rest of unit 2 (`u2`), its cards, and what the club asks for. Then `u1`'s first lesson, since every other journey starts where it does. The player, the generator's lesson, and the children's brake lesson are on the site.
- You'd know that it's worth going on if, two weeks later, you can explain the power split to a friend without opening it.
- Left for later: automatic picks from one's own driving data.
- **Reuse** `blender/couplings.mjs` for all motion, and the assemblies' `joins.json`. Don't write a second set of rules.
- `u2` in numbers: `30 × generator + 78 × ring = 108 × engine`, and the ring turns 3.7037 times as fast as the wheels. 50 km/h is 420 rpm at the wheels. Check with `couplings.mjs --rpm`.

## Open, for the owner

1. Anki or built-in reviews. Proposed: Anki. Each lesson ends with at most three questions that fit on a card. No deck exists yet.
2. Guessed parts. Proposed: show with a label, never ask. The lessons do that already.
3. Which unit next. Proposed: the rest of `u2`, or `u6` if the spark plugs come first.

Settled by building: it lives on the site, and the children's lesson is in Hungarian and English.
