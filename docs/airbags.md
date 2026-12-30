# Airbags

What this car has, when it opens, how that works, and what of it our model shows. **Our bags are an illustration, never a crash simulation**: nobody sits in the car, it stands still, and neither forces nor injuries are worked out.

Sources: the European owner's manual (`toyota-eu-om47821e`, pages in parentheses), the rescue sheet (`toyota-de-prius-plus-rescue`), the parts list by chassis number, and for how ordinary cars do it `cita-airbag-test` (1999's cars on a sled) and `iihs-airbags`.

## Which ones

**Seven**, and all sources agree (158 to 160, the rescue sheet, the parts list, Toyota New Zealand, and ANCAP, whose table has the curtain for the third row too):

- **Driver**, in the steering wheel's cover: head and chest.
- **Passenger**, on top of the dashboard under its skin. The place right in front of the passenger is the upper glove box, which most cars don't have.
- **Driver's knees**, behind the panel below the steering column. The passenger has none.
- **Two in the front seats**, in the backrest's outer edge: the torso.
- **Two curtains** above the doors, from the windshield's pillar to behind the third row, with the gas generator behind the second row's door.
- **Belts**: the front ones have a pretensioner and a force limiter (124, 160). The rescue sheet has the pretensioners at the foot of the pillar between the doors. The other five have neither, as far as the sources say.
- **None** in the rear seats, between the seats, or for whoever is hit outside.

## Who gets the passenger's

- **A key switch at the dashboard's right end turns it off** for a child's seat, and a lamp says so (171).
- **No weight sensor here.** The American car weighs whoever sits there, and keeps the bag in when the seat is empty. The European manual has nothing of that, so with the switch on, it opens for an empty seat as well. That it does so in every case is reasoned.

## When they open

- **Front**: a hit like **20 to 30 km/h into a wall that doesn't give way** (161). Much more is needed with what moves or crumples, such as a parked car or a sign post, and when the car goes under a truck's bed. In between, it can be only the belts.
- **Side and curtain**: a hit like **a car of 1,500 kg that comes from straight beside with 20 to 30 km/h, into the cabin** (162). They may stay in when it comes at an angle, or hits the fender.
- **Not generally**: front bags in a side or rear hit, side ones in a front or rear hit, and **none of them because the car rolls over** (162, 163). Enough push from ahead opens the front ones in any crash. Many newer cars have a sensor for rolling, and curtains that stay full for ten seconds.
- **A hard blow from below** can open the front ones: a curb, a deep hole, a landing (162).
- **Once.** The pretensioners work in the first hit only (126), and bags don't fold themselves again.
- **Ordinary cars**: with a belt on, about 26 km/h into a wall in America. Side ones from about 13 km/h into a tree, and 29 when it's a car. So this one is standard.

## How, in milliseconds

- **Sensors**: two in front behind the headlamps, one in each pillar between the doors, one behind each rear door, and one in the computer on the tunnel. The computer's own has to agree with one farther out. That's how ordinary systems do it, and for this car it's reasoned from its parts.
- **What it watches is how much speed is lost, and how fast**, more than how hard a jolt is. In the published tests, systems let go once some 10 km/h were lost.
- **Front, as published for ordinary cars** (`cita-airbag-test`, p. 9): spark at 25 ms after the first touch, cover torn at 30, driver's bag full at 55. The passenger's goes 10 ms later, and is full at 65. At 150 all is over, and both are mostly empty. In hard hits the spark comes from 15 ms on. Filling alone took 24 to 38 ms.
- **Side**: full within 10 to 20 ms, since there's only a hand's width between door and body (`iihs-airbags`).
- **The film uses** 12 ms for the belts, 15 for driver and knees, 25 for the passenger, and 6 for the sides. They fit into what's published, and none is this car's own.

## How a bag works

- **The gas**: tablets burn in a steel can within hundredths of a second, and the gas goes through a mesh that cools it and holds back the ash. The manual says "a chemical reaction", non-toxic gas, a loud noise, white powder, and parts that stay hot for minutes (161). What the powder is, it doesn't say. In ordinary bags it's mostly talc or starch that keeps the folds from sticking (from memory, not checked).
- **Straps** inside hold it flat, so that it's wide and doesn't shoot at the face.
- **Vents** at its back, away from the person, are what makes it a cushion. A closed one would throw the head back, like a ball. That's why it's limp in no time, and why one can see again.
- **The curtain has none**, and rooms side by side like an air mattress: it should hold for longer.
- **The belt comes first.** Its pretensioner winds in the slack, then its force limiter gives way a bit so that it doesn't break ribs. How many kN is published for no Prius that we found. The bag only helps the belt: that's what the S in SRS says, "supplemental".
- **After a crash**, the high-voltage battery is cut off once a bag opened, says the rescue sheet's back. **Whether this car unlocks its doors and turns on its hazard lights by itself isn't in the manual.** Many cars do both (from memory, not checked).

All of it is standard, but for the knee bag, which many cars lack, and for a curtain as long as three rows.

## In the model

- `blender/airbags-open.mjs` works out how they open: a cloth that only pulls, folded in zigzags in its can, with gas inside, straps, vents, and the cabin's own shapes as walls. **A pull leads each point along to where it belongs while it fills**: without it, folds pass through each other and get stuck, since the cloth doesn't feel itself. So the way there is shaped, and the shape at its end is the cloth's.
- **Two sizes have a source**: about 35 and 65 l for European front bags. Ours have 31 and 48, which is what the wheel, the dashboard, and the windshield leave. The rest is guessed: other sizes, vents, straps, and the curtain's rooms.
- **Guessed too**: where the covers tear. Ours open in the middle, with a flap up and one down. The seat's seam and the lining's edge don't move: the bag comes out through them.
- **What cost time**: a mirrored frame blew bags up inside out, and so did a zigzag that began the wrong way. Both looked like bad cloth. If a bag stays small and crumpled, look at how far each point is from its goal, and at the worst one's place in its panel. And a net whose edges only pull grows into corners where no edge runs: threads across each edge fix that.

## In the drive

`web/src/drive/airbags.ts` decides by the numbers above, with 25 km/h for both kinds, and says which bags. [web/CLAUDE.md](../web/CLAUDE.md), "Airbags".
