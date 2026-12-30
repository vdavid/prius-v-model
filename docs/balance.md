# Does it balance?

Made by `node blender/balance.mjs`, never by hand. How sure it is: [modeling.md](modeling.md), "Does it balance?". Weights are the best guess of [weights.md](weights.md).

## The car on its wheels

- What's modeled, 1187 kg of about 1,530, puts **60%** on the front wheels. The real car: 59 to 60% (Curb weight: toyota-uk-prius-plus-2013. Share on the front wheels: edmunds.com measured 59.1% at 1,529 kg, Transport Canada 59% at 1,505 kg (whichtrim.com passes it on), and an owner's scale 59% (priuschat.com, thread 127385: 950 and 660 kg with a driver). All American five-seaters with the battery behind the rear seat. Ours has it between the front seats, so expect a bit more in front)
- So the missing 343 kg would have their middle at z = 182 mm, 157 cm in front of the rear wheels. The bare body's middle should be there, near the middle between the wheels (z = 0). **That fits.**
- Middle of the weight: 576 mm above the ground, and 6 mm to the left of the car's middle.

## Springs at rest

- `front-spring`: carries 3941 N (910 kg on the axle, less 113 kg that hang on the wheels, by a lever of 1.01). Stiffness 17.6 to 22.7 N/mm (4.4 turns counted on photos, of which up to one lies in its seats). So it stands **139 to 190 mm** long, of 363 free. Drawn: 150 mm. Fits. Its turns touch at about 58 mm.
- `rear-spring`: carries 2829 N (620 kg on the axle, less 93 kg that hang on the wheels, by a lever of 1.09). Stiffness 32.1 to 38.1 N/mm (6.8 turns by Monroe, of which 0.5 to 1.5 lie in its seats). So it stands **237 to 251 mm** long, of 325 free. Drawn: 209 mm. **28 mm too short: that length carries more than the car weighs**. Its turns touch at about 83 mm.

## The tailgate

It weighs 31 kg here with glass, lining, lock, and spoiler (± 25%, since most of it are open sheets), with its middle at (4, 1125, -2099). Two struts of 555 N each, published. They push up to 30% harder when closed, as such struts do. A strut is 450 mm long when closed, and 450 by its makers.

Opened by, needs, struts give, holds up to:

- 0°: 95 Nm, 69 Nm, 22 kg. **It falls**
- 10°: 112 Nm, 98 Nm, 27 kg. **It falls**
- 20°: 126 Nm, 120 Nm, 30 kg. **It falls**
- 30°: 135 Nm, 136 Nm, 31 kg. It rises
- 40°: 141 Nm, 145 Nm, 32 kg. It rises
- 50°: 142 Nm, 147 Nm, 32 kg. It rises
- 60°: 140 Nm, 144 Nm, 32 kg. It rises
- 70°: 132 Nm, 137 Nm, 32 kg. It rises
- 80°: 121 Nm, 126 Nm, 32 kg. It rises
- 90°: 106 Nm, 113 Nm, 33 kg. It rises
- 96°: 96 Nm, 105 Nm, 34 kg. It rises

- It lifts itself from about 30° on. Below that one has to lift it, and it falls shut. The real one stays up by itself, too.
- Wide open it could weigh 34 kg, and at −10 °C 30 kg, since cold gas pushes less.
- At its lower edge, closed, a hand has to lift with 34 N.

## The hood

15 kg here. A hand at its front edge lifts 80 N when it's closed. At 42° it still turns down with 62 Nm, so it needs its rod, which isn't drawn. A rod that stands under it 60 cm in front of the hinge carries 11 kg.

## Pedals

No test yet: nobody publishes a pedal's force, spring, or weight for this car, and its lever (4.4) is a guess.
