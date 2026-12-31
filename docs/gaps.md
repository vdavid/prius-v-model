# Where the model is glossed over

A list to pick from, and no plan. **Nothing on it gets fixed unless the owner picks it.** Agents: don't start an entry on your own, also when you work right beside it. When a picked one is done, delete its line, and correct the counts on top.

**This page or [redo.md](redo.md)?** redo.md is written by a script and ranks parts by how much one sees of them and how plain they look. It can't tell whether a shape is right. This page is written by hand, from Toyota's drawings beside our parts: what's missing inside, what's one lump, what nothing holds, and what has another shape than the real one. So a hidden part can be high here and absent there. For "make it look better" take redo.md, for "make it true" this page.

State: 2026-12-31, after commit d8bbb89.

## In short

- **The machine is mostly real, and the things around it are mostly not.** Engine, transaxle, brakes, suspension, belts, and the hybrid battery come apart into the pieces that the drawings show. The weak spots are the seats' frames, the backs of the lamps, everything behind the bumpers, the boot's trim, and small body parts.
- **The mirrors weren't the only case of a light in the wrong place.** The tail lamps' bulbs sit beside the lamp, about 8 cm from the fields that they should light, and the headlamp's leveling motor hangs free below it.
- **Compared**: 1,288 of our 1,679 parts with a shape are named on 191 of the 205 drawings on disk, and were looked at beside them, small. Some 190 of them were then looked at bigger or measured. The other 14 drawings are tables, plugs, or name nothing that we have as a part.
- **On this list**: 100 entries. 20 lack pieces, 10 are lumps where the real thing is an assembly, 20 are held by nothing or run through a neighbor, and 50 have a shape that has little to do with the drawing. 56 of them show without taking anything apart. 15 break something that works. By effort: 60 small, 34 medium, 6 large.
- **Counted by program for the whole car**: 167 of the catalog's 1,761 names for this car aren't in the model (9 need no shape). 128 more only share another part's shape. 262 have a shape that stands where there was room.
- 29 parts or small groups touch nothing at all, not counting the mirrors. 18 pairs run through each other without an explanation, 9 of them at the fuse box.

## The ten that would matter most

By how visible it is, whether it's wrong or only plain, and whether something else depends on it.

1. **Tail lamps: bulbs outside the lamp.** The same mistake as in the mirrors: in the model, these bulbs can't light their fields.
2. **Headlamps: no back.** The housing is a flat tray. Leveling motor and cap have nothing to sit on, and all five repair brackets are one invented shape.
3. **Fuse box: things run through it.** The hood's cable goes 8 mm deep through its fuses and relays, and a fender guard through its lid. One sees it with the hood open. Its eleven relays are plain blocks in one piece.
4. **Wheel liners.** Two smooth arches, in view behind every wheel. The real ones are deep, ribbed shells with some 20 clips, and they close the way for water into the bay.
5. **Behind the front bumper: what leads the air.** The tray behind the grille is a flat loop, the corner ducts are strips that touch nothing, and the walls beside the radiators are flat. Every bracket around them is a stand-in, too. The way of the air to the radiators is a story that the real shapes tell and ours don't.
6. **Front seats: rails and a back frame, and nothing under the cushion.** The real seat pan with its lifting gear is missing, and the cushion is one solid block that weighs 2 kg too much. The seats are among the biggest things that one sees in the cabin.
7. **Middle seats: two flat blades where closed side covers belong.** One looks right at them when a rear door opens, and 17 names share that one shape.
8. **Carpet and the pads under it.** One bent sheet over two plain slabs. The real carpet is pressed into the footwells and over the tunnel, and seven different pads lie under it.
9. **Boot side trim.** Folded planes instead of a molded wall with pockets, lids, and the belt's way out. It's what one sees with the tailgate open.
10. **Door locks.** Two boxes with a fork and a pawl. The real one is the best mechanism in the door, everything that opens a door ends in it, and we have six photos.

## How to read an entry

- **Kind**: `missing` (the drawing shows pieces that we lack), `lump` (one body, or a few blocks, where the real thing is an assembly), `loose` (nothing holds it, or it runs through a neighbor), `shape` (it has little to do with the drawing).
- **Seen**: outside, cabin, hood (open), below, or apart (only when taken apart).
- **Breaks**: something that works and is wrong because of it. Left out when we know of nothing.
- **From**: the drawing's figure number in `private/drawings/`, and photos in `private/photos/` when there are any.
- **Effort**: small (an hour or less for an agent), medium (one agent's session), large (more than one, or a search for sources first).

## In progress, so not judged here

- Door mirrors, the bare body's sheets, the door linings, and the fuel leak. The airbags' bags landed while this list was made, and weren't looked at.

## Lamps

- **tail-bulb-board**, **tail-bulb-turn**, **tail-bulb-fog**, **tail-bulb-reverse** · loose · the board with its bulbs stands beside the lamp, 3 cm further in, and the bulbs are about 8 cm from the fog and reversing fields. The lamp has no chambers and no hole for them. Seen: apart. Breaks: light comes from a place without a bulb. From: 817211B. Effort: medium
- **headlamp-housing** · missing · an open tray without its deep back, its bosses, and its openings. Seen: hood. From: 817181D. Effort: medium
- **headlamp-level-motor** · loose · hangs several cm away from the housing and tilts nothing. Seen: apart. From: 817181D. Effort: small, with the housing
- **headlamp-cap** · loose · about 5 cm from the housing, and its edge is in the fuse box. Seen: hood. From: 817181D. Effort: small, with the housing
- **headlamp-mount-inner**, **-upper**, **-rear**, **-lower**, **-outer** · shape · one angle with a rib, five times. The drawing has five different ones. Seen: hood. From: 817181D. Effort: small
- **turn-signal-bulb** · loose · 2 cm away from the reflector that it lights, and in no socket. Seen: apart. From: 817181D. Effort: small
- **front-fog-lamp** · missing · a lens and a cone. The real one is a round can with three ears and a screw to aim it. Seen: apart. From: 817177A. Effort: small
- **license-plate-lamp** · shape · two flat strips of 1 cm. The real lens is a wedge with a housing, and our bulb is 15 mm away from it. Seen: outside. From: 815609B. Effort: small
- **high-stop-lamp** · missing · a bar without its housing and its wire. Seen: outside, the lens only. From: 815613B. Effort: small
- **trunk-lamp** · loose · hangs in the tailgate's middle, near no trim. Seen: cabin. From: 816177D. Effort: small
- **glove-box-lamp** · loose · 2 cm away from the glove box. Seen: apart. From: 816177D. Effort: small

## Under the hood

- **fuse-box** · loose · the hood's cable runs up to 8 mm deep through box, fuses, and relays. `front-fender-top-guard` goes 9 mm into its lid. Seen: hood. Breaks: `cross.mjs` over the whole car no longer ends clean. From: 84L536, bay-electrics-and-fluids/fusebox-a-1 to -3. Effort: small
- **fuse-box-relay** · lump · blocks for eleven names, all in one piece of the model, without their sockets. Seen: hood, with the lid off. From: 84L536, fusebox-a-1 to -3. Effort: medium
- **engine-computer** · loose · its corner is 7 mm inside the fuse box's main link and its block. Seen: hood. From: 84F644A, 84L536. Effort: small
- **high-voltage-cable-floor** · loose · meets the other half 11 mm too deep, where 4 are meant. Seen: hood. From: 827441C. Effort: small
- **brake-booster** · lump · a few boxes and cylinders. The real one is a valve block with a computer, a dozen ports, and a pressure tank. Seen: hood. From: 477492D, bay-electrics-and-fluids/booster-a-1 to -4. Effort: medium
- **brake-tank-bracket** · shape · a thin bent strip. The real one is a wide pressed plate with two feet. Seen: hood. From: 477492D. Effort: small
- **hood-hinge** · shape · two folded strips without a pin. The real one has two arms on a pivot, so ours can't show how the hood turns. Seen: hood. From: 533408F. Effort: small
- **hood-insulator** · shape · its outline is right, and its deep hollows aren't there. Seen: hood. From: 537207, this-car (2023-06-08). Effort: small
- **timing-cover** · shape · a trough with few ribs. The real casting is covered with ribs and bolt ears, and has the water pump's seat. Seen: hood, from the side. From: 11D393A, engine-core/rebuild-1 to -7. Effort: medium
- **water-pump** · lump · a round block. The real one has a finned motor housing and a plug. Seen: hood, hard to see. From: 165705C, cooling/pump-a-1 to -4. Effort: medium
- **exhaust-manifold-shield-upper**, **-lower** · shape · bent sheets without beads, edges, or bolt seats. Seen: hood. From: 177997D. Effort: small
- **heat-recovery-shield**, **front-pipe-shield** · shape · a plain bent sheet each. The drawing's are stepped and have feet. Seen: below. From: 178006D. Effort: small
- **cowl-tray-insulator** · shape · a flat strip under a stepped tray. Seen: apart. From: 552968E. Effort: small
- **cowl water guards (55734A, 55737B)** · missing · two plates and a seal at the ends of the cowl that keep rain away from the air intake and the wheel house. Seen: hood. Breaks: the rain test has open ends where these belong. From: 552968E. Effort: small
- **radar-bracket** · shape · an open fork. The real one is a long carrier with a foot below, and ours reaches no part of the body. Seen: apart. From: 84D216B, by-number/88210-48070. Effort: small
- **knock-sensor** · loose · about 4 cm away from the block that it listens to, whose boss is missing. Seen: apart. From: 84D221. Effort: small
- **coolant-tank-grommet**, **mount-wire**, **wire-joint-1**, **computer-plug-cover** · loose · they float 1 to 3 cm from everything. Seen: hood. From: 166330I, 828253D, 829175B. Effort: small

## Inside engine and transaxle

- **chain-tensioner** · missing · only its plunger, as a plain tube. The housing with its flange, ratchet, and two nuts isn't there, so nothing holds it. Seen: apart. Breaks: the chain drive has no reason to be tight, which the course has to explain. From: 132095F, engine-core/club-mech. Effort: small
- **oil-pump-housing** · missing · an outside without its two rotors. Seen: apart. Breaks: the oil's way can be shown, but not what moves it. From: 152207C, engine-core/club-mech. Effort: medium
- **chain-guide-front**, **chain-slipper** · shape · smooth blades. The real ones have ribbed backs. Seen: apart. From: 132095F. Effort: small
- **cylinder-block-casting** · missing · oil and water ways, the oil separator's chamber, and the knock sensor's boss. Seen: apart. From: 119267D, 119268, engine-core/club-mech. Effort: large
- **transaxle-cable-bracket-1**, **-2** · shape · the same plain angle twice. The drawing's are different, with clips. Seen: hood, hard to see. From: 390218H. Effort: small
- **transaxle-oil-separator** · shape · a bent strip instead of a molded catch tray. Seen: apart. From: 390521A. Effort: small

## Wheels, steering, and below

- **front-wheel-liner** · shape · a smooth arch with a step. The real one is a deep shell with ribs, a splash wall toward the bay, and about 20 clips. Seen: outside. From: 537208B. Effort: medium
- **rear-wheel-liner** · shape · the same, with a few ribs. Seen: outside. From: 614237F. Effort: medium
- **rear-wheel-deflector** · shape · a flat plate with an edge instead of a shaped flap. Seen: below. From: 760937B. Effort: small
- **steering-column-housing** · lump · tubes, a plate, and a gear shape. Its casting, tilt bracket, and computer cable are missing. Seen: apart. From: 455783, 455784, steering-and-suspension/column-1 to -6. Effort: medium
- **steering-column hole cover (45025D) and its pad (45259A)** · missing · the big rubber boot where the shaft goes through the front wall. Seen: cabin, down at the pedals. Breaks: the front wall has an open hole there for water and noise. From: 455783. Effort: small
- **steering-gear-housing** · shape · a tube with seven rings. The real one is a slim tube with a tall pinion tower and two feet. Seen: below. From: 455781C, by-number/45510-47100. Effort: medium
- **front-strut's dust cover (48684A)** · missing · the cap on top of the strut's mount. Seen: hood. From: 483538G. Effort: small
- **front-pad-clip-1**, **-2**, **rear-pad-clip** · shape · a folded strip of 14 triangles each. The real ones have spring tongues. Seen: apart. From: 478311E, 477489H. Effort: small
- **front-hub** · missing · no balls and no magnet ring inside, so its cut shows a solid. Seen: apart. From: 432480D, brakes-and-wheels/front-hub-meyle. Effort: medium
- **height-sensor** · loose · its rod reaches no arm: the axle beam is 40 cm away. Seen: below. Breaks: nothing tells the headlamps how the car stands. From: 84B958. Effort: small
- **subframe braces (52257, 52258A) and the floor's braces (57533B, 58251C, 58252B)** · missing · bolted plates and bars that stiffen the car from below. Seen: below. From: 513026E, 584519E. Effort: medium
- **floor hatch (58136A), rear side covers (57627A, 58308C), transport hooks** · missing · what one unbolts or ties the car down by. Seen: below. From: 584519E, 533757K. Effort: medium

## Behind the bumpers and around the body

- **front-air-duct** · shape · a waisted strip that touches nothing. The real one is a broad molded duct that closes the bumper's corner in front of the wheel. Seen: below. From: 523052W. Effort: small
- **front-air-frame** · shape · a flat loop. The real one is a ribbed tray with a wall at each end, which leads air from the lower grille to the radiators. Seen: outside, through the grille. From: 523052W. Effort: small
- **radiator-side-deflector** · shape · a flat strip on each side instead of a molded wall that closes the gap beside the radiators. Seen: apart. Breaks: in the air test, air could slip past the radiators. From: 533417F. Effort: small
- **front-bumper-side-support**, **rear-bumper-side-support**, **rear-bumper-corner**, **front-bumper-corner-trim** · shape · bent strips. The real ones are molded brackets with hooks for the bumper's edge. Seen: apart. From: 523052W, 522652C. Effort: medium
- **front-beam-foot**, **rear-beam-arm** · shape · an open box each. The real crash boxes are folded so that they crush. Seen: apart. Breaks: a crash lesson would show the wrong thing. From: 523052W, 522652C. Effort: small
- **front-bumper-stay**, **dash-frame-brace**, **front-beam-foam**, **cowl-side-foam** · loose · they float. Seen: apart. From: 523052W, 533417F, 614237F. Effort: small
- **hood-lock-lever** · loose · a small block in the footwell, 2 cm from its own cable, and it can't be pulled. Seen: cabin. From: 533408F. Effort: small
- **fuel-lid** · missing · a round disc on a pin. Its hinge arm and its spring aren't there. Seen: outside, when open. From: 772930. Effort: small
- **fuel-lid-lever** · shape · a rounded block, up to 10 cm off its place. Seen: cabin. From: 772930. Effort: small
- **front-fender-top-guard**, **front-fender-pad**, **front-fender-foam**, **pillar-foam**, **wheel-house-pad**, **noise-plate** · shape · rounded blocks as placeholders. Seen: apart. From: 537207, 614237F. Effort: small
- **rocker-molding** · shape · a thin bar. The real one is a broad molded sill cover with a row of clips. Seen: outside. From: 753484C. Effort: medium
- **dash insulators outside and in (55210, 55223A)** · missing · the thick mats on both sides of the front wall. Seen: hood, and in the footwell. From: 533417F. Effort: medium

## Doors and tailgate

- **rain on the front floor** · missing · 5.9 l stand in the footwells after the whole-car rain. It gets in behind the tail lamps, where panels 61031 and 61032 are missing, and past the right front door's seal. The rain test still says that the cabin stays dry, because it doesn't look at the footwells: count them first, then close the ways. Seen: apart. Breaks: rain. From: the shell's figures, `assemblies/body-shell/CLAUDE.md`. Effort: medium
- **front-door-lock**, **rear-door-lock** · lump · two boxes, with fork, pawl, and one lever. Motor, levers, foam, and rain cover are missing. Seen: apart. Breaks: the way from handle to pawl can't be followed. From: 677410B, 678422A, doors/lock-1 to -3, lock-a-1 to -3. Effort: medium
- **front-door-lifter**, **rear-door-lifter** · shape · a flat plate. The real one is a pressed bracket with arms to its bolts. The scissor arms are right. Seen: apart. From: 676755B, doors/reg-1 to -3, reg-a-1 to -3. Effort: small
- **front-door-hinge-upper**, **-lower**, **rear-door-hinge-upper**, **-lower** · lump · a plate with a cylinder on it, the same for all four. The drawing has two leaves and a pin, and upper and lower differ. Seen: outside, with a door open. From: 676755B, 676756B. Effort: small
- **front-door-handle-frame**, **rear-door-handle-frame** · shape · a bar with a block. The real one is a long carrier with a lever, a spring, and a counterweight. Seen: apart. From: 677410B. Effort: small
- **front-door-inner-handle-bowl**, **front-door-inner-handle** · shape · a slanted block and a wedge, for all doors. Seen: cabin. From: 677410B, doors/lining-f1 to -f3. Effort: small
- **front-door-speaker**, **rear-door-speaker** · shape · a plain funnel. The real one has a round basket in an oval plate with eight rivets. Seen: apart. From: 864506A. Effort: small
- **front-door-weatherstrip-holder**, **-corner-foam**, **-handle-cap**, **-lock-cover**, and the rear doors' · shape · rounded blocks as placeholders. Seen: outside, the handle's cap only. From: 679234D, 677410B. Effort: small
- **front-door-trim-bracket** · loose · two plates that touch neither door nor lining. Seen: apart. From: 676782E. Effort: small
- **front-door-wire**, **rear-door-wire** · missing · the folded rubber tube between door and pillar. Seen: outside, with a door open. From: 827438. Effort: small
- **tailgate-lining-lid** · shape · one flat plate with 12 triangles. The drawing has two frames with clips. Seen: cabin. From: 676781A. Effort: small

## Seats and belts

- **front-seat** · missing · two rails, and no seat pan, no lifting gear beyond its arms, and no slide lock. Six brackets and shields (71873A to 71876G) are missing, too. Seen: cabin, below the cushion. Breaks: raising the seat moves a cushion that has no frame. From: 717850F, 717852F. Effort: large
- **front-seat-cushion** · lump · cover, foam, and heater are one solid. Seen: apart. Breaks: about 2 kg too heavy on each front seat. From: 717850F, by-number/71071-47400. Effort: medium
- **front-seat-back-frame** · shape · a ladder of tube and wires. The real one is a pressed shell with a lumbar motor. Seen: apart. From: 717850F. Effort: medium
- **middle-seat-hinge-cover** · shape · two flat blades per seat, for 17 names. The drawing has closed shields on both sides, with inner covers and caps. Seen: cabin. From: 717842D, cabin/lhd-13, seats/uk-15. Effort: medium
- **middle-seat** · missing · bent strips as feet under an upholstered block: no frame, no pan, no locks. 20 names share this one shape. Seen: cabin, partly. From: 717842D, 717843D, 717844D. Effort: large
- **middle-seat-back**, **third-seat-back** · lump · cover, foam, frame, and back board in one. 21 names in two shapes. Seen: cabin, the board from behind. From: 717842D, 717838G. Effort: large
- **third-seat-base** · shape · a grid of bars. The real one is two pressed feet with latches. Seen: cabin, with the seats folded. From: 717838G. Effort: medium
- **the seats' release cables (72210F, 72590B, 72704A)** · missing · they lead from lever to lock. Seen: apart. Breaks: a lever moves, and nothing connects it to what it frees. From: 717842D, 717838G. Effort: medium
- **third-buckle** · loose · ends in the air, 15 mm or more from the seat. Seen: cabin. From: 717845B. Effort: small

## Cabin

- **cabin-carpet** · shape · a bent sheet with straight cuts. The real one is pressed over tunnel, sills, and seat feet. Seen: cabin. From: 584481D, cabin/lhd-13, lhd-2. Effort: medium
- **floor-pad-front**, **floor-pad-rear** · shape · two slabs. The drawing has seven stepped pads and a big mat over the tunnel. Seen: apart. From: 584481D. Effort: medium
- **deck-trim** · shape · folded planes. The real one is a molded wall with pockets, lids, and holes for hooks. Seen: cabin, boot. From: 643085A, load-floor/de-boot, seats/uk-13. Effort: medium
- **quarter-trim** · shape · a crumpled sheet instead of a panel with a window's frame. Seen: cabin. From: 643063D, seats/uk-13. Effort: medium
- **tool-holder** · shape · a bar with bumps. The real one is a foam tray for jack and tools. Seen: boot, below the floor. From: 643085A, by-number/09111-50080. Effort: small
- **towing-eyelet** · loose · lies 1 cm above its tray. Seen: boot, below the floor. From: by-number/51961-47020. Effort: small
- **dash-lower-frame** · shape · rails and posts. The real one is a whole molded carrier behind the dashboard. Seen: apart. From: 552948H. Effort: large
- **dash-beam**, **dash-leg-driver**, **dash-leg-passenger** · shape · a tube with end plates and two plain posts. The brackets for column, pedals, and radio are missing. Seen: apart. From: 552948H. Effort: medium
- **passenger-airbag** · loose · 5 cm away from the beam that has to hold it. Seen: apart. Breaks: once it opens, nothing takes its push. From: 552948H, by-number/73960-47080. Effort: small, for whoever draws the airbags
- **airbag-cutoff-switch**, **shift-lever-insert**, **guard-kick-left**, **cruise-switch-wire** · loose · they touch neither trim nor each other. Seen: cabin, the switch only. From: 84D231G, 334207B, 827439D. Effort: small
- **shift-unit** · shape · a box with ribs. The real one is a leaning casting with three feet. Seen: apart. From: 334207B, by-number/35395-47040 may have the switch only. Effort: medium
- **kick-panel** · shape · a flat square. The real one goes around the corner of the front wall. Seen: cabin. From: 643063D, cabin/lhd-1. Effort: small
- **dash-meter**, **meter-frame**, **meter-back** · lump · a closed bar, with frame and back as thin strips beside it. The drawing has a deep back, an inner case, a frame, and a curved glass that go into each other. Seen: apart. From: 832061A, by-number/83809-47142. Effort: medium
- **meter-bracket-left**, **-right** · shape · one plain angle twice, and the drawing has two different castings. Seen: apart. From: 832061A. Effort: small
- **dash-climate-panel** · missing · face and block, without its circuit board. Seen: apart. From: 87C844A, climate/panel-a-1 to -3. Effort: small
- **column-switches** · lump · a square ring stands for the clock spring and both switch blocks. Seen: apart. From: 84D225A, by-number/84307-47060. Effort: medium

## Climate and electrics

- **heater-box** · shape · a straight box. Flaps, cores, and servos inside are right, and the real shell is round around each flap. Seen: apart. From: 87C852D. Effort: large
- **air-duct-windshield** · shape · a flat nozzle bar. The real one is a wide funnel. Seen: apart. From: 87C846. Effort: medium
- **computer-holder** · shape · a cage of thin bars. The real one is a solid pressed carrier. Seen: apart. From: 84D232F, by-number/82877-47060. Effort: small
- **hybrid-computer**, **body-computer**, **transmission-computer**, **driving-support-computer** · shape · one flat case in several sizes. Seen: apart. From: 84D232F, by-number/89981-47340, 89221-4EC90, 88150-47180. Effort: medium
- **key-antenna-front**, **-rear**, **-outside**, **key-buzzer**, **radio-filter**, **outside-temperature-sensor** · loose · they float where there was room. Three of the four antennas are one shape, and the drawing has four different ones. Seen: apart. From: 84I211A, 864957E, 87B794B. Effort: small
- **battery-12v-tray**, **battery-12v-clamp** · shape · thin plates without the tray's three arms. Seen: boot, below the floor. From: 743050. Effort: small

## Better than its grade

Parts that say `rough`, although they fit what `shaped` asks for. No one has to do anything but look again and write the grade.

- **engine-under-cover**, **floor-cover-front-left**, **floor-cover-front-right**: their outline was read off a straight photo, and every field and hole of the drawing is there (513026E, 512447).
- **engine-side-cover-left**, **-right**: the same (513026E).
- **battery-intake-duct-4**, **battery-exhaust-duct**: they follow the drawing bend by bend (828292A). Their sizes come from the battery beside them.
- **accelerator-body**: all four sides follow photos by its own number (781315).

And good where one wouldn't expect it: belts with reel, spool, pawl, and tongue, the scissor lifters, the parking brake inside the rear disc, the wipers' whole linkage, and the inverter's inside.

## What this can't say

- **Places.** The drawings show what belongs together, and never how far apart. A part can match its drawing and stand 5 cm off.
- **Insides that the catalog doesn't draw**, since they aren't sold: compressor, brake pump, valve block, radio, computers.
- **Small wires, clips, and guards**: the drawings of wiring were only checked for what's there.
- **Sheets under the skin**: the body shell is being rebuilt.
- 391 parts of ours are on no drawing on disk. They're mostly inner pieces and bolts that we added.

## How to look again

`node --max-old-space-size=12000 blender/gaps.mjs` writes numbers for every part and lists what floats (about two minutes). `node blender/gaps.mjs 817211B` puts a drawing beside all parts that it names, and `817211B=tail-lamp+tail-bulb-board,tail-bulb-turn` only these, bigger, with `+` for one picture. `node blender/cross.mjs --with <all assemblies>` finds what runs through what. **Check a suspicion before you write it down**: a part can have several nodes, and one alone looked like a tie rod's end without its arm. `docs/small-tests.md` still says that a closed sheet blocks the radiators: run now, the test finds 12 to 20% free, so that's no gap anymore.
