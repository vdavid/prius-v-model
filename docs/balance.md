# Does it balance?

Made by `node blender/balance.mjs`, never by hand. How sure it is: [modeling.md](modeling.md), "Does it balance?". Weights are the best guess of [weights.md](weights.md).

## The car on its wheels

- What's modeled, 1305 kg of about 1,530, puts **62%** on the front wheels. The real car: 59 to 60% (Curb weight: toyota-uk-prius-plus-2013. Share on the front wheels: edmunds.com measured 59.1% at 1,529 kg, Transport Canada 59% at 1,505 kg (whichtrim.com passes it on), and an owner's scale 59% (priuschat.com, thread 127385: 950 and 660 kg with a driver). All American five-seaters with the battery behind the rear seat. Ours has it between the front seats, so expect a bit more in front)
- So the missing 225 kg would have their middle at z = -76 mm, 131 cm in front of the rear wheels. The bare body's middle should be there, near the middle between the wheels (z = 0). **That fits.**
- Middle of the weight: 580 mm above the ground, and 10 mm to the left of the car's middle.

## Springs at rest

- `front-spring`: carries 4020 N (910 kg on the axle, less 97 kg that hang on the wheels, by a lever of 1.01). Stiffness 17.6 to 22.7 N/mm (4.4 turns counted on photos, of which up to one lies in its seats). So it stands **134 to 186 mm** long, of 363 free. Drawn: 149 mm. Fits. Its turns touch at about 58 mm.
- `rear-spring`: carries 2883 N (620 kg on the axle, less 83 kg that hang on the wheels, by a lever of 1.09). Stiffness 32.1 to 38.1 N/mm (6.8 turns by Monroe, of which 0.5 to 1.5 lie in its seats). So it stands **235 to 249 mm** long, of 325 free. Drawn: 240 mm. Fits. Its turns touch at about 83 mm.

## The tailgate

It weighs 25 kg here with glass, lining, lock, and spoiler (± 25%, since most of it are open sheets), with its middle at (6, 1103, -2070). Two struts of 555 N each, published. They push up to 30% harder when closed, as such struts do. A strut is 448 mm long when closed, and 450 by its makers.

Opened by, needs, struts give, holds up to:

- 0°: 60 Nm, 123 Nm, 52 kg. It rises
- 10°: 75 Nm, 142 Nm, 47 kg. It rises
- 20°: 88 Nm, 152 Nm, 43 kg. It rises
- 30°: 98 Nm, 156 Nm, 40 kg. It rises
- 40°: 105 Nm, 154 Nm, 36 kg. It rises
- 50°: 109 Nm, 147 Nm, 33 kg. It rises
- 60°: 110 Nm, 136 Nm, 31 kg. It rises
- 70°: 108 Nm, 123 Nm, 29 kg. It rises
- 80°: 102 Nm, 108 Nm, 27 kg. It rises
- 89°: 94 Nm, 94 Nm, 25 kg. **It falls**

- It lifts itself from the start, as soon as the lock lets go. The real one stays up by itself, too.
- Wide open it could weigh 25 kg, and at −10 °C 22 kg, since cold gas pushes less.
- At its lower edge, closed, the struts push it open with 82 N, which the lock holds.

## The hood

7.6 kg here. A hand at its front edge lifts 40 N when it's closed. At 42° it still turns down with 30 Nm, so it needs its rod. One that stands under it 60 cm in front of the hinge carries 5 kg.

## Pedals

No test yet: nobody publishes a pedal's force, spring, or weight for this car, and its lever (4.4) is a guess.
