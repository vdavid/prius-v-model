# The spark plug area

Everything that comes off to change the spark plugs, in the order of the job: wiper arms, plastic cowl, wiper linkage with its motor, brace, metal tray, engine cover, coils, plugs. Below them the head cover. The head and the rest of the engine are in [engine-core](../engine-core/CLAUDE.md), and the pictures show them together. `blender/make.sh spark-plug-area` builds `spark-plug-area.glb` (326 KB, 48,000 triangles, plus library bolts) from `build.py`.

- **Its frame** is the car's: meters, y up, front toward `+z`, the car's left `+x`. The origin is on the ground, midway between the axles.
- **Four frames in `build.py`**, explained at its top. `layout.json` says where the engine and the wiper linkage are, for `build.py`, `photos.mjs`, and `linkage.mjs`.
- **For the rest of the engine, use `blender/engine.py`**: it has the engine's place, lean, and lift from `layout.json`. `mount-engine`'s y points along the cylinders, and its x to the car's left. Number 1 is on the car's right. `cylinder-1` to `cylinder-4` are the middles of the plug wells at the head cover's rim, 87.5 mm apart. **The bores are 18 mm in front of them.**
- **`mount-wells`** leans 6.6 degrees more than the engine: coils and plugs hang on it, and the plugs' tips end in the middle of the chambers.
- **The wipers**: turn `wiper-crank-turn`, and four tables in `parts/couplings.json` move the rest. `node assemblies/spark-plug-area/linkage.mjs` writes them from the bars' lengths. Change `layout.json`, run it, then build.
- **Bolts whose number has a shape** are empty nodes with `extras.shape`. The special ones (90119-06786, 90119-06864, 90182-10006, 90109-06385, and the clips) are drawn here, by eye: only their thread is known.
- **`mount-` nodes** hold what's slanted, so every joint turns around its own y (or x, for lifting an arm).
- **The blades lie on the glass, wherever they are**: `node assemblies/spark-plug-area/blades.mjs` measures the windshield under each blade, and writes `blades.json` (how they rest) and eight tables: the arm's spring (`-press`), the blade's rocking, and how both halves bend. **Changed the glass? Run it, then build.** The test holds each lip within 2.5 mm of the glass.
- **How a blade bends**: `wiper-blade-left-heel` and `-tip` are empty nodes in the blade's middle, and the cover, strips, and rubber are skins between the middle and them.
- **`-press` and `-lift` turn around the same pin**: one is the spring, the other a hand that lifts the arm.

## This car isn't the American one

The repair manual that people quote is for the American Prius v. Here, by the drawings for this car and photos of its own parts:

- **One nut per wiper arm.** The American passenger wiper sits on two spindles and has two.
- **Two bolts hold the wiper linkage**, not four, and **eight the tray**, not nine. The brace has three, as in the manual.

## How sure it is

Fitted together: 182 points in 12 photos, 6.2 px off on average at 1,600 px. Among them are this car's own engine bay, a US Prius v, and used parts sold by this car's numbers. Camera positions in the bay come from the inverter's bolts in the scan ([engine-bay.md](../../docs/measurements/engine-bay.md)).

- **What nobody told the fit, and came out right**: the tray's front and rear end bolts mirror each other within 2 mm across the car (its two side bolts miss by 17), crank and rod are in line when the wipers are parked, and both bolt places of the linkage lie over brackets of the tray.
- **Engine top**: ± 3 mm within itself. In the car it hangs on the scan's oil cap, so ± 15 along the car, and its lean is 13.7 ± 2 degrees: [engine.md](../../docs/measurements/engine.md), "The lean".
- **Linkage**: bars ± 4 to 6 mm. The sweeps, 82 and 76 degrees, follow from them.
- **Cowl plastic**: its long edges ± 5 to 10 mm. The rear one lies right under the windshield's rubber (`glass` in `build.py`, from `shape.windshield_foot`), or one looks into the dashboard past it.
- **Tray**: outline ± 15, floor ± 25. Without ribs. Both ends are shallow, over the strut towers: photos show it, and the struts' nuts leave no other room.
- **Head cover**: a shell with a higher end over the chain, since both sprockets stand 23 mm above the rim. The breather's pipe is where the notch in the engine cover is.
- **The arms bow 4 mm higher than in the photos' fit** to clear the rubber at the glass's lower edge all the way (`w` in `build.py`): check with `cross.mjs --pose '{"wiper-crank-turn": 90}'` and 180.
- **How the arms sit on their teeth** follows from the glass: 3.6 degrees more for the right one than in the photo's fit, or its blade would lie below the glass's edge. The left blade's clip sits 35 mm off its middle for the same reason, and a photo of this car rather shows it on the other side.
- **By eye**: motor, blades, corner covers, seal, clips, and felt mat.
- **Doesn't add up yet**: the coil as measured ends 14 mm lower than the plug's hexagon can be, if its tip is to stay above the piston. The plug follows the chamber, so the coil's boot covers its hexagon.
- **Guessed**: how deep the plugs sit (± 4), and where the brace is. The drawing shows its bolts, but not on which side.
- **Left out**: wires, cable clamps, the crank's spring, the rubber cushions under the engine cover, and the body that all of this is bolted to. The linkage's rear pin ends in the air.
