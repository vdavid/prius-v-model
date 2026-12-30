# Labels in the driver's door frame

The maker's plate and the tire label, on the pillar between the left doors. `blender/make.sh door-labels` builds `door-labels.glb` and draws [renders/door-labels.webp](../../renders/door-labels.webp). Source of all: `private/photos/labels/this-car-driver-door-frame-2026-12-30.jpg`.

- **The frame is the car's.** Nodes: `door-labels` > `maker-plate`, `tire-pressure-label`. The words are in `labels/maker-plate.svg` and `labels/tire-pressure.svg`.
- **They're laid against the body shell's file**: each is a stiff card, as close to the pillar as it gets with nothing in front of it. **Rebuild after each change of the pillar.** On a flat face they lie flat by themselves, and the build prints how far they stand off.
- **The pillar's face is as wide as in the photo** (`pillar_face` in [shape.py](../body/shape.py)). The plate lies within 5 mm of it. The tire label's lower inner corner hangs over where our pillar bends into the sill, by up to 30 mm: the real one bends lower.

## How sure

- **Proportions**: a camera fitted to the eight corners gives 2.1 to 2.2 for the plate, 2.7 to 2.9 for the tire label. With 2.75, the wheels in its drawing come out round.
- **Size, ± 10%**: a hinge bolt's flange, further back in the photo, taken as 17 mm. No ruler in the photo.
- **Height, ± 50 mm**: the tire label ends above where the pillar bends into the sill. By that, the hinge pin in the photo stands at about y 590, seen from above. We moved the rear door's lower hinge from 465 to 500, within what the drawing allows.
- **How far from the pillar's edge**: 30 mm here, 20 to 30 in the photo.
