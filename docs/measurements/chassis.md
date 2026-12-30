# Steering, suspension, brakes, wheels

"UK sheet" is `toyota-uk-prius-plus-2020`: Prius+, 2020, applies **yes**.

## Steering

- Turns from lock to lock: 3.31 with 16-inch wheels, 3.12 with 17-inch (UK sheet p2)
- Steering ratio: 16.5 with 16-inch, 16.8 with 17-inch (UK sheet p2). A US road test has 17.6 for the 2014 Prius v (Edmunds): **no**, another market's setup.
- Turning radius: 5.5 m with 16-inch, 5.8 m with 17-inch. Measured at the body 5.9 and 6.2 m (UK sheet p2). The radii of the tires match `toyota-jp-prius-alpha-2016` p1.
- Rack and pinion with electric assist, and the rack is bolted straight to the front subframe (`toyota-eu-prius-plus-chassis`): **yes**
- Free play at the steering wheel's rim: under 30 mm (`toyota-us-prius-v-my17` p560): **yes**

**Derived: wheel angles at full lock**

- 16-inch: about **41 degrees inside, 30 outside**. 17-inch: **38 and 29**.
- **The model's linkage gives 39.7 and 32.5**, from pivots that were fitted to photos without knowing these angles.
- From the wheelbase, track, and turning radius, as if all wheels rolled around one point. Check: their mean (35.6 and 33.3) is what half the turns divided by the ratio gives (36.1 and 33.4). Two ways that agree, but the split between inside and outside rests on the ideal geometry: ±3 degrees.

## Suspension

- Front: MacPherson struts with a stabilizer bar. Rear: torsion beam (UK sheet p1; `toyota-jp-prius-alpha-2016` p1): **yes**
- Front caster: **6.5 degrees** (`toyota-eu-prius-plus-chassis`; `toyota-uk-prius-plus-release-2020` p10): **yes**
- Rear shock absorbers' upper mounts: 42 mm lower than in the Prius, and mounted apart from the springs (`toyota-eu-prius-plus-chassis`): **yes**

## Brakes

- Front discs 296 × 28 mm, ventilated. Rear 291 × 12 mm, solid (UK sheet p1): **yes**
- Parking brake: a pedal, 8 to 11 clicks at 300 N (`toyota-us-prius-v-my17` p560): **yes**
- Brake pedal: at least 75 mm from the floor when pressed with 196 N, on left-hand-drive cars. Free play 1 to 6 mm (same page): **yes**

## Wheels

- 205/60R16 on 6.5J × 16 (`toyota-se-prius-plus-2018-09` p3): **yes**, on this car. The other choice was 215/50R17 on 7J × 17 (`toyota-us-prius-v-my17` p561)
- Wheel nuts 103 Nm (same page): **yes**
- Derived from the tire sizes: 652 mm across for the 16-inch, 647 mm for the 17-inch, before the car's weight presses them flat

## Missing

- **Suspension travel**, up and down, front and rear. No free source. A used front strut hangs about 58 mm longer than a loaded one
- **Steering rack travel** in mm. By the linkage and the published ratio it's 74 to each side
- Camber, toe, and the slant of the steering axis: only in the repair manual
- All pivots, from a source: [the frame](../../frame/CLAUDE.md) has them from photos of used parts and of the car from below, the front ones to 10 to 20 mm
- Spring rates, and the lengths of the dampers. Spring sizes are in the parts list: front 363 mm free, 170 across, wire 13.2. Rear 325, 127, and 13.2

Until then, a model can pose steering from the angles above, with the rack following. The photos in [photo-list.md](../photo-list.md) could settle the droop and the rack.
