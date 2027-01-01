# The car's oddities

Surprising facts about this car, best first, for a series of posts that David writes for a Prius club, and later for [the course](course.md). **Found something surprising while you work? Add it here**, in the same form. The Hungarian drafts for the first ten are in `private/posts/oddities-hu.md`.

## The form

- **Expect**: how an ordinary car does it, or what anybody would guess. The surprise needs it, so write it for someone who knows nothing about cars.
- **Really**: what's there. **Why**: the reason.
- **Label**, checked with a source too:
    - `only hybrids like this`: needs a big motor and battery, so electric cars may have it too
    - `unusual`: ordinary cars could have it, and most don't
    - `standard in most cars`: say so in a post. It can still be a great one
- **Sure**: `checked` (a good source says it for this car or its type), `likely` (good for a sister car, or it follows from other facts), `not sure`. Only `checked` ones get posted. A reason of our own is marked as ours.
- **Model**: what we can show, `ready` or not. **See it**: how an owner finds it, without tools or danger. Nobody touches orange cables or opens the hybrid battery.

Source ids are those of [sources.json](../parts/sources.json) and [why/sources.json](../why/sources.json). `toyota-eu-om47821e` is the European owner’s manual, from before the 2015 facelift, with the PDF’s page. The rest is linked at the end.

## The ten to post first

### 1. The door is wet inside, on purpose

- **Label**: `standard in most cars` (boltwiki, patent-hem-flange)
- **Expect**: a door keeps rain out, so its inside is dry.
- **Really**: rain runs down the window, past the rubber lip, and into the door. It leaves through small openings in the lower edge. A thin plastic sheet, glued all around behind the lining, is the real border to the cabin.
- **Why**: a window that moves can't be sealed perfectly, so letting water out is easier than keeping it out.
- **Sure**: `checked`. Photos of this very door show the glue line (door-photos), and the catalog has the sheet (67832-47090).
- **Model**: film ready, `private/videos/door-rain-hu.mp4`. Its 6.5 l are the model's, for a rear door without any drain. The model's doors have drain slots now, at guessed places. The glue line isn't drawn.
- **See it**: open a door after rain and look at its lower edge.

### 2. The drive motor calms the car's nodding

- **Label**: `only hybrids like this` in this form. Nissan does something similar with engine and brakes (nissan-ride)
- **Expect**: springs and shock absorbers alone deal with bumps. A motor drives.
- **Really**: when the nose rises, the car takes away a little motor torque for a moment. When it dips, it adds some. It knows from the wheels' speed sensors.
- **Why**: less nodding, and tires that press on the road more evenly. An electric motor can change its push fast and finely enough (this last part is ours).
- **Sure**: `checked`. Toyota names it Pitch and Bounce Control, and a world first in a hybrid (toyota-eu-prius-plus-chassis, toyota-uk-prius-plus-release-2020).
- **Model**: not ready. It needs a film of the whole car over a bump, exaggerated and saying so.
- **See it**: you can't, and that's the point.

### 3. The brakes wake up when you open the door

- **Label**: `only hybrids like this`, more or less: other cars with electric brake pumps exist
- **Expect**: a parked car is silent until it's started. In an ordinary petrol car, the running engine's suction helps the foot to brake.
- **Really**: open the driver's door, and a motor hums in front. A pump fills a small store of pressure for the brakes. It may also run a minute or two after switching off.
- **Why**: the engine often stands still, so there's no suction to rely on. That it starts with the door, to be ready in time, is our reading.
- **Sure**: `checked` (toyota-eu-om47821e p42 and p300, toyota-us-prius-v-my17 p251, ncf-2010-brakes for pump and store).
- **Model**: picture ready (`renders/brake-system.webp`), with English words. The pump is closed inside.
- **See it**: open the driver's door in a quiet garage after the car has stood for hours. **Whoever changes pads must know it**: the pump can run with the car off.

### 4. The full hybrid battery holds as much energy as a small glass of petrol

- **Label**: `only hybrids like this`
- **Expect**: a big battery under 200 V is a second tank.
- **Really**: 201.6 V × 5 Ah is 1.0 kWh. A liter of petrol has about 8.9, so that's 1.1 dl. The manual promises about 2 km on electricity alone.
- **Why**: it only has to catch a stop and give it back at the next start, all day long.
- **Sure**: `checked` (toyota-uk-prius-plus-2020 p1, toyota-eu-om47821e p223, epa-kwh). It compares energy, and a motor uses it about three times better than an engine. The older nickel battery has 1.3 kWh (ornl-2010-prius).
- **Model**: the open battery is ready (`renders/hybrid-battery.webp`). A glass beside it, to scale, isn't.
- **See it**: watch the battery's bars on one long hill.

### 5. This car's engine is from Britain, and the car from Japan

- **Label**: `unusual`. How common such trips are: not sure
- **Expect**: a Japanese car has a Japanese engine.
- **Really**: Toyota's plant in Deeside, Wales, built hybrid engines, and sent some to Japan for the Prius Plus. The finished car then came back to Europe.
- **Why**: not known. Deeside was the first plant outside Japan to build this hybrid engine.
- **Sure**: `checked` for this car by its chassis number (toyotaepc: British engine, built in Japan). Deeside as a supplier for the Prius Plus: deeside-plant, which was read only as a search excerpt and is gone now; deeside-2016 has the exports to Japan. The catalog has both kinds, so **not every Prius Plus is like this**.
- **Model**: the engine is ready. The map with its way isn't.
- **See it**: a parts shop can look it up by the chassis number.

### 6. The exhaust helps to heat the cabin

- **Label**: `unusual`, and mostly in hybrids (ehrs-ioniq, ehrs-wiki)
- **Expect**: the exhaust only gets rid of hot gas, and all its heat is lost.
- **Really**: behind the catalyst sits a heat exchanger. After a cold start, a flap sends the gas through it, and it warms the coolant. Once that's warm, the gas goes past.
- **Why**: a cold engine drinks more, and a hybrid can't switch it off until it's warm.
- **Sure**: `checked` (toyota-uk-prius-plus-release-2020, and this car's parts by chassis number). Not every version has it (toyota-eu-om47821e p547). That a plain thermostat moves the flap, without a computer: `likely` (toyota-club-zr).
- **Model**: the outside is ready (`renders/exhaust.webp`). The flap doesn't move, so a film has to wait.
- **See it**: nothing to see from above, and never touch it: it's hot.

### 7. A drum brake hides inside the rear disc brake

- **Label**: `unusual` to look at, and a known design: ordinary cars either have this or clamp the brake pads (drum-in-hat)
- **Expect**: the parking brake holds the same pads that stop the car.
- **Really**: two small curved shoes sit inside the hollow middle of the rear disc. A cable spreads them, with no fluid involved. A screwdriver through a plugged hole in the disc sets them.
- **Why**: a brake of its own that works when the fluid is gone.
- **Sure**: `checked` (rm-rear-brake, brembo-drawings, catalog). Good is 8 to 11 clicks at 300 N (toyota-us-prius-v-my17 p560).
- **Model**: pictures ready ("parking brake", "rear, apart without the wheel" in `renders/brakes-and-wheels.webp`). A film from pedal to shoes isn't.
- **See it**: count the pedal's clicks. With the wheel off, find the rubber plug.

### 8. The hybrid battery breathes under the right front seat

- **Label**: `only hybrids like this`
- **Expect**: a car's battery is a closed box that needs no care.
- **Really**: in the seven-seater it's between the front seats, and cabin air cools it. The air goes in under the right front seat.
- **Why**: the cells like what people like. In front, it left the place for the third row.
- **Sure**: `checked` (toyota-eu-om47821e p44; an owner of a right-hand-drive one found it in the same place, vent-reddit). The five-seat cars have it at the rear seat.
- **Model**: ready, all of it: grille, fan, duct, and the air's way between the 56 cells (`assemblies/battery-cooling`).
- **See it**: look under the seat with a flashlight. No bags, no water. Dust off the grille with a vacuum cleaner.

### 9. The engine breathes in, and pushes a part back out

- **Label**: `unusual`, and typical of hybrids
- **Expect**: an engine sucks in all the air it can, shuts the valve, and squeezes it.
- **Really**: the intake valve stays open while the piston already comes up again, so some air goes back.
- **Why**: it then squeezes less than it lets expand, and gets more out of each drop. The price is power, and the electric motor makes up for that.
- **Sure**: `checked` (toyota-uk-prius-plus-release-2020, sae-2009-01-1061)
- **Model**: film ready, `private/videos/cylinder-1.mp4`. Before it's posted: Hungarian words, and **without its degrees and valve lifts**, since the timing is a guess.
- **See it**: not possible.

### 10. A fridge magnet doesn't stick to the hood

- **Label**: `unusual`: about a fifth of Europe's cars had such hoods when the car came out, and more do today (eaa-hoods, ducker-hoods)
- **Expect**: a car's body is steel all over.
- **Really**: the hood is aluminum. Doors and fenders are steel, so the magnet holds there.
- **Why**: less weight in front.
- **Sure**: `checked` (toyota-eu-prius-plus-chassis; steel for the rest: toyota-prius-v-dismantling p11, the American sister)
- **Model**: a photo of a real magnet beats any render.
- **See it**: put paper under the magnet, against scratches. If it does stick, the hood was probably replaced.

## More that are `checked`

### 11. 99 + 82 = 136

- **Label**: `only hybrids like this`
- **Expect**: two motors add up.
- **Really**: engine 73 kW (99 hp), motor 60 kW (82 hp), together only 100 kW (136 hp).
- **Why**: the motor's current comes from the battery, which gives only a part, and from the generator, which the engine turns. That share was already counted. (ours, from the numbers)
- **Sure**: `checked` for the numbers (toyota-uk-prius-plus-release-2020)
- **Model**: needs arrows for energy. **See it**: the registration paper shows the engine's power alone.

### 12. The generator spins backward at 4,000 rpm while the engine stands still

- **Label**: `only hybrids like this`
- **Expect**: engine off, so everything stands.
- **Really**: at 50 km/h on electricity, the generator turns backward at about 4,040 rpm.
- **Why**: the gears always mesh, with no clutch. If one part stands and one turns, the third has to.
- **Sure**: `checked`: teeth from ornl-2010-prius and Toyota's 3.703. Same transaxle type.
- **Model**: ready, and **already in the second post's film** (`private/videos/bolygomu/`). **See it**: no.

### 13. There's no starter motor

- **Label**: `only hybrids like this`
- **Expect**: a small motor cranks the engine with that well-known rattle.
- **Really**: the generator spins it up through the gears, again and again on each drive.
- **Why**: it's there anyway, and it's far stronger and smoother.
- **Sure**: `checked` (toyota-evs24-p410, weber-psd). **Model**: ready, in the same film. **See it**: listen: no rattle.

### 14. There's no reverse gear

- **Label**: `only hybrids like this`
- **Expect**: an extra gear turns the wheels' direction around.
- **Really**: the electric motor simply turns the other way. The engine can't push backward: it can only make electricity meanwhile.
- **Sure**: `checked` (weber-psd, motor-psd). **Model**: the gears can turn so, and no film shows it. **See it**: reversing is silent when the engine's off.

### 15. The big battery can't start the car if the small one is flat

- **Label**: `only hybrids like this`
- **Expect**: 200 V on board, so it always starts.
- **Really**: an ordinary 12 V battery wakes the computers, and they connect the big one. When it's empty, nothing goes, not even out of P.
- **Sure**: `checked` (toyota-eu-om47821e p229, p461, p522). **Model**: both batteries ready. **See it**: a red cap in the fuse box under the hood is the place for a jump start, as the battery itself is in the rear.

### 16. One bright red lamp on the left is no fault

- **Label**: `standard in most cars` in Europe (unece-r48 allows one or two, and one goes to the side of oncoming traffic)
- **Expect**: lamps come in pairs, so one must be broken.
- **Really**: one rear fog lamp on the left, one white reversing lamp on the right.
- **Why**: one fog lamp is easier to tell from stop lamps. (ours)
- **Sure**: `checked` (toyota-eu-om47821e p9, photos of this car). **Model**: ready (`renders/lamps.webp`). **See it**: switch it on and walk around.

### 17. An alloy wheel wears a plastic cover

- **Label**: `unusual`: covers usually hide cheap steel wheels
- **Expect**: nobody covers a nice wheel.
- **Really**: on the 16-inch version, a silver plastic cover sits on a dark alloy wheel.
- **Why**: smaller openings stir less air.
- **Sure**: `checked` (toyota-eu-prius-plus-interior, this car). **Model**: ready ("closed", "cover off"). **See it**: look through the spokes.

### 18. After running dry, a small can of petrol may not do

- **Label**: `not sure`
- **Expect**: a liter gets you to the next station.
- **Really**: the manual asks for enough to put out the warning light, about 7 liters. With less, the car may not start.
- **Why**: not said.
- **Sure**: `checked` (toyota-eu-om47821e p45). **Model**: no. **See it**: please don't.

### 19. In N, the battery doesn't charge

- **Label**: `only hybrids like this`
- **Expect**: N at a red light rests the car.
- **Really**: the engine may run, and the battery still gets nothing. Toyota says to use P or D.
- **Sure**: `checked` (toyota-eu-om47821e p39). **Model**: no. **See it**: the energy screen.

### 20. Turning on the heater can start the engine

- **Label**: `only hybrids like this`
- **Expect**: heat is free in a car.
- **Really**: it's the engine's waste heat, and here the engine often rests. So it may run only to keep you warm.
- **Sure**: `checked` (toyota-eu-om47821e p40). **Model**: the heater's way is ready in `engine-coolant.mp4`. **See it**: in winter, at a red light, switch the heater off and listen.

### 21. The "leather" isn't leather

- **Label**: `standard in most cars`, as we think: not checked
- **Expect**: the ad for this car said full leather.
- **Really**: it's synthetic, called E-Tex: 30% lighter, and it wipes clean.
- **Sure**: `checked` (toyotaepc, toyota-se-prius-plus-2018-09 p8, toyota-eu-prius-plus-interior). **Model**: shape only. **See it**: the back of the material is cloth.

### 22. The glass roof isn't glass

- **Label**: `unusual`
- **Expect**: a panoramic roof is glass.
- **Really**: it's hard-coated plastic, 40% lighter, and Toyota's first.
- **Sure**: `checked` (roof-2012). **This car has a metal roof**, so ask the club. **Model**: no. **See it**: knock on it.

### 23. Each row sits higher, like in a cinema

- **Label**: `not sure`
- **Really**: 45 mm more per row, so that all see out.
- **Sure**: `checked` (toyota-eu-prius-plus-interior). **Model**: ready, a cut from the side. **See it**: sit in the third row.

### 24. The puddle under the car in summer is only water

- **Label**: `standard in most cars`
- **Expect**: a car that drips is broken.
- **Really**: the air conditioning dries the air, and a hose lets that water out below.
- **Sure**: `checked` (toyota-eu-om47821e p468). **Model**: hose ready. **See it**: clear, no smell, no color. Anything else needs a look.

## `likely`: check before posting

- **25. The crank stands 8 mm beside the cylinders' middle.** *Expect*: exactly below. *Why*: when the fire pushes hardest, the rod stands nearly upright, so the piston rubs less. Label: `unusual`, and getting common (desaxe-wiki). The number is for the engine family (toyota-club-zr, unipa-2zr). Model: the cut across cylinder 1 is ready, and needs two lines.
- **26. The brake pedal pushes against two springs.** *Expect*: you feel the brakes. *Really*: a small unit makes the pedal's travel, while a computer shares the stop between motor and discs. `only hybrids like this`. Toyota says it for the 2010 Prius (ncf-2010-brakes), and ours has the same kind of parts. Model: closed box.
- **27. A pulley that drives no belt.** *Expect*: belts for water pump, air conditioning, and alternator. *Really*: there's none (`checked`: toyota-uk-prius-plus-release-2020), and the pulley only calms the crank's twisting (ours). `only hybrids like this`. Model: ready.
- **28. The air conditioning hangs on an orange cable, and needs its own oil.** *Expect*: a belt. *Really*: a motor sits inside the compressor, in the oil, so the oil has to insulate. Wrong oil or dye can cause a high-voltage fault: worth telling the shop. `only hybrids like this`. Electric compressor `checked`; the oil is from an older Prius' repair manual (nd11-oil).
- **29. A motor as strong as a small car's, and as thin as a hand is wide.** 60 kW from a stator 264 mm across and 51 mm long, at up to 13,900 rpm (ornl-2010-prius, toyota-evs24-p410: the 2010 Prius). `only hybrids like this`. Model: ready, cut open.
- **30. Above some 65 to 75 km/h the engine turns even without fuel.** Else the generator would spin too fast. Owners measured about 74 in the ordinary Prius (mg1-limit). Ours has another final drive, and in David's car the engine never stood still above 69 (measured 2027-01). `only hybrids like this`
- **31. Weights that only shake.** A lump of iron in the tailgate, one in the steering wheel, and one on each drive shaft. The parts are in the catalog, and that they calm a hum is ours. `standard in most cars`, not checked. Model: ready.
- **32. The brake lets go because of a bent rubber ring.** *Expect*: a spring pulls the pads back. *Really*: the seal around the piston bends a little, and springs back. `standard in most cars` with disc brakes (patent-caliper-seal). Model: ready, a cut would show it.
- **33. The tailgate falls shut below about 30 degrees, and rises by itself above.** *Why*: the struts push in a better direction once it's open. `standard in most cars`, not checked. Film ready, `private/videos/tailgate-hu.mp4`. Our weight for the lid is ± 25%, so the angle is the model's: try it on the car.
- **34. The engine leans back by about 14 degrees.** Our own measuring, ± 2 ([engine.md](measurements/engine.md)). `not sure` how common. Model: ready.
- **35. The armrest is the lid of a battery.** *Expect*: a deep box below the armrest. *Really*: the box is as shallow as a hand, since it stands on the hybrid battery. A Japanese photo of a cut-open console shows it, for the seven-seat car. *Why*: with the battery between the front seats, the third row fits. `only hybrids like this`. *See it*: open the lid, and compare how deep the box is with how high the console stands. Model: ready.
- **36. The middle seat's belt has two tongues.** *Expect*: one belt, one tongue. *Really*: it comes out of the ceiling, and its lower end has a small tongue of its own, which clicks into a second buckle first. *Why*: a belt from the ceiling couldn't stay tied to a seat that folds. `standard in most cars` with three single seats in the second row, not checked. *See it*: pull it down. Model: ready, and it moves.
- **37. The tools lie in a half moon.** *Expect*: a spare wheel in the round hollow below the boot. *Really*: this car has a repair kit. A box fills one half of the hollow, and a holder of foam, a half moon, the other. That the hollow is there for a wheel is ours; other versions have one there, by the owner's manual (toyota-eu-om47821e p482, p494). `standard in most cars` by now, not checked. *See it*: lift the boards and the center box. Model: ready.
- **38. The rear window's washer fluid travels through the whole car.** *Expect*: a small tank in the rear. *Really*: there's one tank, at the right front wheel, and a thin hose of about 6 m brings the fluid along the right door sills and up to the spoiler. Its nine pieces and their lengths are in Toyota's catalog. *Why*: one tank to fill. `standard in most cars` with a rear wiper, not checked. *See it*: count how long it takes to come. Model: ready.
- **39. A wiper blade changes its shape on every sweep.** *Expect*: a stiff ruler. *Really*: a windshield curves more across the car than upward. In our model each half of the driver's blade bends by up to 6 degrees, and its arm nods by 2. *Why it works*: two strips of spring steel in the blade. `standard in most cars`, not checked. Model: ready, and it moves.
- **40. The engine breathes some of its own exhaust.** *Expect*: exhaust is waste. *Really*: up to 15% of what's in a cylinder is cooled exhaust gas (`checked`: sae-2009-01-1061). *Why*: the burn is cooler, so it doesn't knock, and there's less suction to fight. `rare in petrol cars` of 2009, more usual now. That a clogged one ruins the head gasket is a common belief without proof. Film and lesson ready: `private/videos/egr-hu.mp4`, `/hu/course/egr`.

- **41. On an easy country road, the two motors swap jobs.** *Expect*: the generator makes electricity, and the motor drives. *Really*: at some 60 to 90 km/h with little gas, the engine turns so slowly that the generator turns backward and has to push, and the drive motor makes the electricity for that. *Why*: the engine is thriftiest at few turns, even if some power runs in a circle. `only hybrids like this`. It follows from the published teeth and the engine's own chart (ours); psd-wiki describes it too. Model: ready, live in the drive with `G`.

## Busted myths

- **"B is for battery, so it charges more."** B is for braking downhill. The engine is spun without fuel to get rid of energy, and the manual warns that B costs fuel (toyota-eu-om47821e p230; how it does it: psd-wiki). Braking gently in D brings more back.
- **"It has a CVT, so there's a belt inside."** Only gears that always mesh (ornl-2010-prius, toyota-evs24-p410).
- **"MG1 makes electricity, and MG2 drives."** Both do both. MG1 starts the engine, and MG2 makes the electricity when you brake.
- **"A wet door means a bad seal."** See 1. Wet carpet is what's wrong.
- **"The plastic sheet behind the door's lining is packing."** It's what keeps the rain out.
- **"The EV button makes it an electric car."** For about 2 km, and Toyota says it may cost fuel (toyota-eu-om47821e p223).
- **"The crank is moved toward the intake."** An American agency wrote that. Toyota's own drawing has it toward the exhaust ([engine.md](measurements/engine.md)).

## Sources that aren't in the lists

Most were read as search excerpts only.

- `ncf-2010-brakes`: Toyota's description of the 2010 Prius' brakes, <https://attachments.priuschat.com/attachment-files/2017/01/119102_2010-Prius-NCF-BrakeControl-Details.pdf>, read to p32
- `boltwiki`: <https://boltwiki.com/diagnosis/wet-carpet-under-door-after-rain-check-water-shield>
- `nissan-ride`: a dealer on Nissan's Active Ride Control, <https://mausnissantampa.com/active-ride-control-explained-how-nissan-helps-smooth-out-bumps-and-uneven-roads>
- `epa-kwh`: 33.7 kWh in a US gallon, the EPA's figure, <https://caranddriver.com/features/a70248105/mpge-fuel-economy-explained>
- `deeside-plant`: <https://toyotauk.com/deeside/deeside-engine-plant.html> (404 since). `deeside-2016`: <https://media.toyota.co.uk/toyota-manufacturing-uks-deeside-plant-to-produce-next-generation-hybrid-engines-for-future-crossover-model>
- `ehrs-ioniq`: <https://newsroom.faurecia.com/news/the-faurecia-compact-exhaust-heat-recovery-system-celebrates-world-first-on-the-new-hyundai-ioniq-hybrid-2c88-65a29.html>. `ehrs-wiki`: <https://en.wikipedia.org/wiki/Exhaust_heat_recovery_system>
- `drum-in-hat`: <https://mastertechprep.com/lessons/a5/a-25>
- `vent-reddit`: <https://reddit.com/r/prius/comments/1kw8fml/public_service_announcement_hybrid_battery_fan>
- `eaa-hoods`: <https://european-aluminium.eu/wp-content/uploads/2022/10/aluminium-in-cars-unlocking-the-lightweighting-potential.pdf>, undated, 21% in Europe. `ducker-hoods`: 63% in North America in 2020, <https://drivealuminum.org/wp-content/uploads/2022/05/DuckerFrontier-Aluminum-Association-2020-Content-Study-Summary-Report-FINAL.pdf>
- `weber-psd`: Weber State University's film on the gears, <https://youtube.com/watch?v=ppyK3ZlUbtM>. `motor-psd`: <https://motor.com/magazine-summary/driveability-corner-april-2011>. `psd-wiki`: <https://en.wikipedia.org/wiki/Hybrid_Synergy_Drive>
- `unece-r48`: rule 6.11, <https://unece.org/DAM/trans/doc/2017/wp29gre/GRE-78-30e.pdf>
- `roof-2012`: <https://newsroom.toyota.eu/prius-2012-dpl-high-technology-equipment>
- `desaxe-wiki`: <https://en.wikipedia.org/wiki/Desaxe>. `unipa-2zr`: a museum with this engine, <https://preprod-museomotori.unipa.it/en/automotive-engines/toyota-2zr-fxe-18-hybrid-e-cvt>
- `nd11-oil`: <https://priuschat.com/threads/recharging-the-a-c.48720/page-2>
- `mg1-limit`: <https://priuschat.com/threads/do-pistons-move-when-ev.112394>
