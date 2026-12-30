# A day at Toyota's site: what to look up

**David hasn't decided to buy it, and nothing here waits for it.** [toyota-tech.eu](https://toyota-tech.eu/OnlineSubscriptions.aspx) sells 2 hours for 8 EUR and a day for 20 (read on 2026-12-30). This is the list for one prepared day, best first, so that stopping early still pays.

**The document names are what Toyota's manuals usually call them.** We haven't seen this site's table of contents. The car: ZVW40L-AWXEBW, built in spring 2019, engine 2ZR-FXE from the UK, transaxle P410.

## What it would change

By [the frame](../frame/CLAUDE.md), with 118 points (left and right counted apart). **An estimate**: it assumes that Toyota lists the usual points to 1 mm, and that we tie them to the wheels to 5.

- **32 points are within 30 mm on every axis today. It would be about 85.** The middle error goes from 45 mm to 20, and the sum of all errors drops by about 45%.
- **33 points come straight from the body dimensions**: strut tops, subframe and beam bolts, hinges, glass corners, seat bolts, tank straps, engine mounts. From 25 to 130 mm down to about 5.
- **38 more follow**, since they're bolted to those: arms, rack, engine, transaxle, drive shafts, inverter. Down to 10 to 20 mm.
- **47 don't get better by it**: 14 were good already (wheels, body's width, filler door), and 33 are what body dimensions don't list: pedals, steering wheel, exhaust, radiator, both batteries, the tank's middle, seat backs.
- **It gives places, hardly any shapes.** So parts sit right, and look as before.

## In this order

The number is roughly how many named parts of this car are in the catalog sections that the answer would place or move.

1. **Body dimensions, under the body** (about 260 parts). *Collision or body repair manual > Body dimensions > Under body*, three-dimensional and two-dimensional.
    - All points, with their letters, hole sizes, and heights above the datum line. Copy the whole table first: everything else hangs on it.
    - Must have: front subframe's four body bolts, front member's bolts, side rails, rear beam's bolts, rear spring seats, rear damper tops, tank straps, locating holes in the floor.
2. **How the body sits on the wheels** (all of them). *Repair manual > Suspension > Front wheel alignment* and *Rear wheel alignment > Vehicle height*.
    - The height difference between the wheels' centers and the arm's and the beam's bolts, front and rear. **Without it, item 1 floats**: this ties the body's datum line to the ground.
    - Camber, caster, steering axis inclination, toe, and wheel angles at full lock, for 16-inch wheels. The axis, with the strut tops, places the ball joint.
3. **Body dimensions, engine compartment** (about 240 parts). *Body dimensions > Engine compartment*.
    - Strut tops (three bolts and the middle), engine mount bolts on the right and left rail, radiator support, hood hinges, headlamp and fender bolts, cowl.
4. **Body dimensions, side and openings** (about 250 parts). *Body dimensions > Side body*, *Body opening areas*, *Back door opening*, *Windshield opening*.
    - Upper and lower hinge bolts of all doors, strikers, tailgate hinges and dampers, corners of windshield, rear window, and quarter windows.
5. **Body dimensions, inside** (about 170 parts). *Body dimensions > Floor*, or the front and center floor.
    - Seat rail bolts, second and third row mounts, belt anchors, the hybrid battery's bolts.
6. **Engine and transaxle mounts** (about 95 parts). *Repair manual > Engine mechanical > Engine assembly > Removal, Installation*, and *Hybrid transaxle > Hybrid vehicle transaxle assembly*.
    - How all four mounts attach, and any distance that is set at installation. How far the engine leans, if it's said: we have 13.7 degrees. The three shafts' places seen from the side. Outside view of the inverter with its feet and height.
7. **Steering and travel** (about 50 parts). *Steering gear assembly > Service data*, *Suspension > Service data*.
    - Rack travel in mm, rack end length, tie rod length. Free and fitted lengths of springs and dampers.
8. **Service data for motion** (about 30 parts). *Engine mechanical > Service data*, *Hybrid transaxle > Service data*.
    - When the intake and exhaust valves open and close, and how far the intake shifts: 41 or 62 degrees. Valve springs' built-in length, ring thickness, teeth of the oil pump's sprockets. Final drive teeth: we expect 22 and 80. Teeth of the parking gear and the differential.
9. **Pedals, column, exhaust, tank** (about 110 parts). *Brake > Brake pedal > Adjustment*, *Steering column*, *Exhaust pipe > Installation*, *Fuel tank > Components*.
    - Pedal height from the dash panel, column angle and joints, hangers of the exhaust, tank's outline.
10. **Torques, one-time bolts, and order of removal** for the assemblies in [plan.md](plan.md), "Maintenance". Quick to collect, and no place gets better by it.
11. **Wiring** (75 parts). *Electrical wiring diagram > Position of parts, Routing of wire harness, Ground points*. Where harnesses run, and which connector is where.

## How to spend the day

- **Before paying**: sign up, check that the free part of the site shows ZVW40, and have this page open. Agents make no accounts, so David signs in, and reads the terms on saving pages.
- **Hour 1**: items 1 and 2. That's most of the gain, so **the 8 EUR ticket for two hours is enough for items 1 to 4** if all goes well.
- **Write numbers into `measurements/body.md` in our own words**, with the document's name and date. Toyota's drawings and text never go into git.
- Then change `frame/points.json`, run `go run ./cmd/frame check`, and draw the picture again.
