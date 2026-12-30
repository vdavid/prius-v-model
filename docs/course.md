# The course

A plan for learning this car on the model: from what makes it a Prius down to why a notch is where it is. Written on 2026-12-30. **No app and no finished lessons yet.** The version for people, with two lessons worked out, is `private/course/index.html`. Open decisions are at the end.

## Decided by David on 2026-12-30

- **The outline stands.** He likes it as it is.
- **Build it after the model is done.** Until then, only keep the marks below true.
- **Every lesson gets something to play with**, so that it's fun: parts from the 3D model that he turns, takes apart, or cuts open come first. A 2D drawing is fine where it explains a thing better, best if it moves too. Fun comes from handling the thing, and not from points (see the rules).
- **Good starts that exist**: the gear set in the page's sample lesson, the films of the planetary gears (`blender/planetary-film.mjs`), and the fluid films (`blender/leaks.mjs --video`).
- **Open**: where it lives, Anki or not, which unit is first, and the children's language. The page has a recommendation for each.

## Rules for a lesson

- **One learner**: the owner, an engineer and no mechanic. Real numbers, and no points, streaks, badges, or mascots.
- **The same eight steps, in 10 to 20 minutes**: two questions from memory, predict, turn it in the model, name the rule, break it, check it on the real car or in logged drives, say how sure each fact is, keep it.
- **Say what's usual, each time.** The learner may know nothing about cars, so a lesson says what one would expect here, or how an ordinary car does it, before it shows how this one does. And it says plainly when something is standard: "this is in every car". `go run ./cmd/parts why <part>` has it for each part, `why -unusual` for all that's special, and each `why/<system>/README.md` for the whole.
- **A prediction comes before each reveal**, and can't be skipped.
- **Never teach a guess.** Shapes graded `rough` or `show`, and sizes whose basis is a guess, may be seen with a label. No question and no card is about them.
- **At most three Anki cards a lesson**, in a deck of their own. They ask to produce the answer, with a render as the picture.
- **Known means**: a new case solved without the model on the same day, the cards weeks later, and the unit explained aloud or drawn, then compared with the model.
- **The how-to of maintenance stays in car-logger's guides** (`ui/src/guides/`). A lesson gives the why, and links there.
- **Nobody opens the hybrid battery or touches orange cables**, in any lesson. Driving data is looked at after the drive.

## The units

`ready`: the model can show it today. `fix`: something has to be added or shown differently. `missing`: the main part isn't there. Judged on 2026-12-30 by the assemblies' `CLAUDE.md`s, so check again before you build one. When you close a gap, change its mark here.

### What makes it a Prius

Everything else hangs on this. Once you see who drives whom, each part has a job you can place.

1. **The whole car at once** (`u1`): Where does the energy sit, and which way does it flow right now?
    - Find the big six [ready]: Place tank, engine, transaxle, inverter, hybrid battery, and 12 V battery in a see-through car, from memory.
    - Four states of a drive [fix]: Tell electric, engine, both, and braking apart from three numbers: speed, engine rpm, and battery current.
    - Two batteries, two jobs [ready]: Say why a car with 201.6 V on board won’t start with a flat 12 V battery.
    - One red light to the next [fix]: Follow the energy through one logged stretch of your own, second by second.
    - *Gaps*: Energy arrows exist in the car app’s own 3D car, and this model has none. The 12 V battery’s place comes from a symbol on a rescue sheet, so it’s only good to 8 cm.
2. **The power split** (`u2`): How can one set of gears replace a gearbox, a clutch, and a starter?
    - Three shafts, one rule [ready]: Name what sits on sun, carrier, and ring, and say what happens to the third when you hold one still.
    - The generator that runs backward [ready]: Work out the generator’s speed for any road speed and engine speed.
    - Starting, creeping, reversing [ready]: Show how the car starts its engine and backs up with no starter motor and no reverse gear.
    - Who gets the push [fix]: Explain why 72% of the engine’s torque goes to the wheels and 28% to the generator, always.
    - From ring to road [ready]: Follow the turning through 3.703 to 1 down to both wheels, and see what the differential does in a bend.
    - *Gaps*: The model moves by speed only, so torque needs an extra display. The gear teeth were counted on a 2010 Prius with the same type of transaxle. The final drive’s 22 and 80 teeth are worked out from Toyota’s 3.703, and nobody has published a count.
3. **Battery and inverter** (`u3`): What happens between 56 cells and a spinning motor?
    - 56 cells in a row [ready]: Build 201.6 V out of cells, and say why the car reports eight blocks.
    - The battery breathes [fix]: Trace its cooling air from the vent by the front seat, and say what dust does to it.
    - Three jobs in one box [missing]: Say what the inverter does: up to 650 V, into alternating current, and down to 12 V.
    - Orange means stop [ready]: Point out everything at high voltage, and what the service plug cuts.
    - When blocks drift apart [ready]: Read your own eight block voltages, and tell low charge from high resistance.
    - *Gaps*: The inverter is empty inside. The battery’s fan isn’t built. Which block sits where is assumed, since nobody has published it.

### What keeps you safe, and what you look after

This is the part you use with your own hands.

4. **Stopping** (`u4`): What happens between your foot and the road?
    - The motor brakes first [fix]: Explain why your pads last so long, and why your rear discs rusted.
    - Pedal to pad [ready]: Follow the push from pedal through rod and fluid to all four wheels.
    - One piston, two pads [ready]: Show how a sliding caliper squeezes both sides, and what stuck pins do to the pads.
    - How thin is too thin [ready]: Read a pad and a disc against their limits, and spot the uneven wear that tells a story.
    - The drum inside the disc [ready]: Set the parking brake and follow its cable to the shoes behind the rear disc.
    - When the computer steps in [fix]: Say what changes when a wheel locks, and why the pedal pulses.
    - *Gaps*: The model has the plain hydraulic way. Your real car puts a computer and a pump in between, and the pump is closed inside. Gaps and strokes at the pedal are guesses.
5. **Grip, steering, and springs** (`u5`): How do four hand-sized patches of rubber keep 1.5 tons on the road?
    - Four patches [ready]: Connect pressure, tread, and temperature to how the car holds on.
    - Steering wheel to road wheel [ready]: Follow a turn through column, pinion, rack, and tie rods, and find the 16.5 to 1.
    - What a strut does [ready]: Lift one wheel and name what moves, what bends, and what holds.
    - A rear axle that twists [ready]: Say why one beam can let the rear wheels move on their own.
    - Alignment [fix]: Read toe and camber on a printout, and match them to tire wear.
    - *Gaps*: Toe and camber are both drawn as 0. The rack’s housing and the steering column’s angle are guesses.
6. **What you do yourself** (`u6`): What can you check, change, and leave alone?
    - The hood walk [ready]: Open the hood and name every cap and tank, what goes in, and what never does.
    - Oil’s round trip [ready]: Follow oil from pan to camshafts and back, and say what the filter catches.
    - Two air filters [ready]: Get to both filters, and tell which one is for the engine and which for you.
    - Down to the spark plugs [ready]: Take eight layers off in the right order, and know why each is there.
    - The 12 V battery [ready]: Take it out safely: which cable first, and why.
    - Where you stop [fix]: Sort the jobs into yours, a friend’s, and the shop’s, with the reason for each.
    - *Gaps*: The oil’s ways inside the block are plausible, and nobody shows the real ones. The drain plug for the hybrid coolant is only good to about 2 cm.

### Where the fuel goes

Your own game, with real numbers. It comes after the first two layers, since it needs both.

7. **The engine** (`u7`): How does it get more out of each drop than an ordinary one?
    - Two turns, four strokes [ready]: Turn the crank and say what each cylinder is doing at any moment.
    - The valve that closes late [fix]: Explain why letting some air back out saves fuel, and what it costs in power.
    - Chain, cams, rockers [ready]: Follow the crank’s turn up to a valve that lifts 8 mm.
    - Breathing its own exhaust [fix]: Say what cooled exhaust gas does in the cylinder, and what soot does to that path.
    - On, off, on again [ready]: Say when the engine starts by itself, who turns it, and why it can rest at 50 km/h.
    - *Gaps*: The valves’ timing is a guess in the model, so that lesson can show the idea, and must not show degrees. The exhaust gas valve has no moving part inside.
8. **Heat** (`u8`): Why does a cold engine drink so much, and who warms it?
    - Two loops that never meet [ready]: Trace both coolant loops, and say why the electric side wants to stay cooler.
    - The thermostat [ready]: Say what a thermostat stuck open does to the temperature, the heater, and the fuel.
    - Heat from the exhaust [fix]: Show how the exhaust warms the coolant after a cold start.
    - Your warm feet [ready]: Follow engine heat to the heater, and say why heating can keep the engine running.
    - Read a warm-up [ready]: Take one winter drive of yours and judge the curve: healthy, or suspicious?
    - *Gaps*: How the exhaust’s flap moves isn’t known, so it stands still. The films show order and connection, and no real flow speed.
9. **Where each liter goes** (`u9`): Which habits and which faults cost you the most?
    - Four ways to spend a liter [missing]: Split a trip’s fuel into air, rolling, stopping, and warming up.
    - The price of a cold start [fix]: Put a number on the first 3 km, from your own trips.
    - What 110 costs over 90 [missing]: Predict how air drag grows with speed, then check it on a steady stretch.
    - Slowing down for free [ready]: Compare long, soft braking with a late, hard one in your battery current.
    - Is it you, or the car? [ready]: Test the suspects behind rising winter consumption, one at a time.
    - *Gaps*: Splitting a liter needs a small calculator that isn’t built. The app’s fuel count per trip hasn’t been compared with the pump yet.

### System by system

Now order matters less. Take them as they come up: a noise, a job, a question.

10. **Air, fuel, and exhaust** (`u10`): What goes in, what comes out, and who keeps the mix right?
    - A breath of air [ready]: Follow air from the front to a valve, and say what each box on the way is for.
    - Tank to cylinder [missing]: Follow fuel from the filler to the spray.
    - Clean and quiet [ready]: Say what the catalysts, the flexible joints, and the silencer each do.
    - The sensor that decides [missing]: Explain fuel trims, and what a lambda of 1.03 at an inspection means.
    - *Gaps*: Injectors, fuel rail, and both oxygen sensors aren’t in the model. The tank’s height isn’t settled.
11. **Climate** (`u11`): How does one box make cold, warm, and dry air?
    - Cold from a loop [ready]: Follow refrigerant around, and say where it takes heat in and where it lets it go.
    - A compressor on a cable [ready]: Say why your A/C works at a red light with the engine off.
    - Flaps [fix]: Send air to the feet, the face, or the windshield, and mix it to the right warmth.
    - Fog, water, and smell [ready]: Say why the A/C clears a foggy windshield, and why there’s a puddle under the car.
    - *Gaps*: The box’s inside shows how such boxes work. Nobody has shown yours, so flaps and their places are only an example.
12. **Body, doors, and glass** (`u12`): What does a car’s skin do besides look good?
    - How a door stays shut [ready]: Follow a door handle to the latch, and say what holds against a crash.
    - How a window goes up [ready]: Turn one small motor into a straight lift.
    - The cage around you [missing]: Say which parts should fold in a crash, and which must not.
    - Two wipers, one motor [ready]: See how bars turn a spin into two sweeps.
    - The flat belly [ready]: Say what the covers underneath do for noise, fuel, and salt.
    - Lamps [fix]: Name each light, and say who needs to see it.
    - *Gaps*: The body shell is one simplified piece: 45 of 207 body parts are placed, with the shell as one. The latch’s levers and motor aren’t shown.
13. **Seats and space** (`u13`): How do seven seats, a flat floor, and safe belts fit in one cabin?
    - Seven to two [ready]: Fold every seat, and say what has to move first.
    - Will it fit? [ready]: Predict whether a box fits, then let the model measure.
    - The belt that grabs [missing]: Say why a belt runs free when you lean, and locks when you’re thrown.
    - Airbags [missing]: Say where they are, who gets which, and why a child seat and a front airbag don’t mix.
    - *Gaps*: Belt reels are closed boxes, and airbags are only shapes behind their covers. Both need a cut-open version, marked as an example.
14. **Wires and computers** (`u14`): Who tells whom what, and how do you listen in?
    - The fuse box [ready]: Find a fuse for something that stopped working, and say why it’s there.
    - A car full of computers [missing]: Name the main ones and what each decides.
    - Where a number comes from [fix]: Take five readings in your app and point at the sensor behind each.
    - Your foot is a suggestion [missing]: Follow the gas pedal’s signal to the motor, and see who may overrule it.
    - *Gaps*: This is the emptiest corner: 22 of 180 electric parts are placed, and there’s no wiring at all.

### Down to the notch

The end of the path has no end. You pick a part and ask why it’s shaped like that.

15. **Why is it shaped like this?** (`u15`): What would go wrong if this notch weren’t there?
    - Read a casting [fix]: Tell ribs, bosses, and machined faces apart, and give each a reason.
    - Read a pressed sheet [fix]: Explain beads, holes, and folded edges on a door’s inner frame.
    - What holds it together [ready]: Pick the right fastener for a job, and say why clips are meant to break.
    - Where the water goes [missing]: Follow rain from roof to road, past every seal and drain.
    - Any part, five whys [fix]: Take one part you’ve never looked at, and explain it to someone.
    - *Gaps*: It rests on the notes about what each part is for, and those are being written now. A notch that we drew by eye can’t teach why Toyota made it, so only shapes taken from photos or sizes count.

## The children's track

For a 6-year-old with a parent beside: about 10 minutes, no reading, and something to touch. The parent asks, the child guesses, touches, and then looks inside with the model. **Only with the car off**, except the ride in 6. Nothing under the car or under the hood, and nothing near orange cables.

1. Why do tires have stripes? [ready]
2. How does the car stop? [ready]: hands as brake pads on a spinning plate, then the real brake through the winter wheel's spokes. An hour after the last drive, fingers outside the wheel, and the key in the house, since brake pedal and power button together start the car.
3. Which way would it go? [ready]: parked with the wheels turned.
4. Who holds the door shut? [fix]: the latch needs a clear view of its own. Free the latch again before the door closes.
5. Why does the belt grab you? [missing]: the reel is a closed box.
6. Who's working now? [fix]: engine or motor, by ear, from the child's own seat. Needs arrows for the energy.

## Build first

- A player for lessons, unit 2 (`u2`), its cards, and the children's brake lesson. Laptop first. Whether a phone can draw the whole car hasn't been tested.
- **Reuse** `blender/couplings.mjs` for all motion, and the assemblies' `joins.json`. Don't write a second set of rules.
- `u2` in numbers: `30 × generator + 78 × ring = 108 × engine`, and the ring turns 3.7037 times as fast as the wheels. 50 km/h is 420 rpm at the wheels. Check with `couplings.mjs --rpm`.

## Open, for the owner

1. Where it lives. Proposed: a web app of its own.
2. Anki or built-in reviews. Proposed: Anki.
3. Guessed parts. Proposed: show with a label, never ask.
4. First unit. Proposed: `u2`, or `u6` if the spark plugs come first.
5. The children's language. Proposed: Hungarian, spoken by the parent.
