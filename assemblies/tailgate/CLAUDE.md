# Insides of the tailgate

Inner frame, hinges, gas struts, lock, seal, rubber stops, and lining. `blender/make.sh tailgate` builds `tailgate.glb` and draws [renders/tailgate.webp](../../renders/tailgate.webp). It works as [doors](../doors/CLAUDE.md) does, and takes its drawing helpers and its latch from there.

- `tailgate-insides` hangs on the body's `tailgate` by this folder's `joins.json`. `tailgate-on-body` is what stays: seal, striker, and one half of each hinge and strut mount.
- **The struts decide where the hinge is and how far it opens.** Makers publish 450 mm closed and 615.5 open. One ball's hole shows in a photo of this very tailgate (± 20 mm), the other ball in a photo of an open car (± 30). All of that fits only with the hinge at the roof's rear edge, and then it opens to what `motion.json` says, ± 10 degrees. The build prints a warning if a strut would have to get shorter than it can.
- **The hinge's foot stands on the rear slope of the gutter below the roof's end.** By eye. The painted sheet above the window, on which the spoiler sits, is the body's (`upper_panel`). Ours is about half as high as in photos of bare tailgates (`private/photos/doors/gate-*.jpg`), and without its pressed fields.
- `tailgate-turn` leads: each strut turns and leans on its ball and its rod slides out, and the latch lets go of the striker. `tailgate-opener-press` is the button: it only switches, and the lock's motor lifts the pawl.
- **Off a photo of this very part, ± 15 mm**: the frame's holes, clips, weight, stops, and how far apart the hinges are. **By eye**: all depths, the lock's place, and the lining, of which no photo was found.
