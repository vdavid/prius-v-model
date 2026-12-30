# Why the car is the way it is

`parts/` says what each part is. This folder says **what it's for, and why it's shaped that way**. Two kinds of readers: agents who build or change a part, and a course about the car that will be written from it. `go run ./cmd/parts why <part>` prints what's here together with all else we know about that part.

## The tree

`why/<system>/<assembly>.md`. The systems have the same ids as in `parts/`. A file is called like the model's folder in `assemblies/`, or like an assembly of the parts list when a part of a folder deserves a page of its own (the wipers live in `spark-plug-area`, and have `front-wipers.md`). Each part is in one file only.

The car's own order, from what drives it to what makes it nice to sit in:

1. [Fuel](fuel/README.md): carries the energy
2. [Engine](engine/README.md): turns fuel into motion, and as little as possible into heat
3. [Hybrid battery](hybrid-battery/README.md): keeps the motion that brakes would waste
4. [Hybrid drivetrain](drivetrain/README.md): mixes engine and motors, and brings the sum to the wheels
5. [Brakes and wheels](brakes-and-wheels/README.md): grip and stop
6. [Steering and suspension](steering-and-suspension/README.md): keep the tires on the road, and point them
7. [Body](body/README.md): holds all of it, and protects who's inside
8. [Doors](doors/README.md): a hole in that body that has to be as strong as a wall
9. [Interior](interior/README.md): seats, belts, and all that hands touch
10. [Climate](climate/README.md): warm, cold, dry, and clear windows
11. [Electrics](electrics/README.md): the 12 V side, which wakes up the rest
12. [Lights](lights/README.md): see, and be seen
13. [Wipers and washers](wipers-and-washers/README.md): keep the view
14. [Labels and tools](labels-and-tools/README.md): what the car tells whoever repairs it

## An assembly's file

First, in a few sentences, the idea behind it, and how the whole compares with other cars. Then the parts, in either form:

```md
- **Compared, standard**: one would expect a car's door to be watertight. None is. (likely)

## `front-door-check-strap`, `rear-door-check-strap`

It holds the door at half open and full open, so that wind or a slope doesn't slam it. (likely)

- **Two swellings in the bar**: rollers in the box have to climb over them, and rest behind. (known: patent-door-check; in the model)
- **A stop at its end**: it keeps the door from bending its hinges. (likely; missing)

## The small parts

- `front-door-hinge-door-bolt`, `rear-door-hinge-door-bolt`: they hold the hinge to the door. (likely)
```

- **Ids in backticks make it a part's heading or line.** Several ids share one when all of it holds for each. Other headings and lists are free text.
- **One plain sentence for the purpose**, or two. Then a feature per line: a notch, bend, bead, hole, rib, or slant, and its reason.
- **Each ends with how sure it is**, in parentheses:
    - `known: source`: a source says **the reason**. The ids are those of `parts/sources.json`, or of `sources.json` here for sources that only explain. A source about such parts in general is fine when its title says so.
    - `likely`: that's how such parts work in general, or it follows from how this one works.
    - `likely: source`: the source, such as a photo, shows the feature, and the reason is ours.
    - `guess`: it makes sense, and nobody said so.
    - `unknown`: it's there, on a photo, and we don't know why. **Write these down too.** They're questions for a mechanic.
- **A feature also says if our model has it**: `in the model`, `partly in the model`, or `missing`. So `go run ./cmd/parts why -missing doors` is a list of what to build next, with the reason for each.
- **`Compared, …` says how other cars do it**, since nobody finds a thing interesting who doesn't know what's usual. Above all parts it's about the assembly, right below a part's purpose about that part, and indented below a feature or a small part about just that one. It ends with how sure it is, too.
    - `standard`: like in most cars. **Say so where one might wonder**, and what one would expect: that rain runs through a door sounds special, and isn't.
    - `usual for hybrids`: most hybrids have it, and ordinary cars don't.
    - `usual for Toyota`: Toyota does it so, or did, and many others don't. The power split is one.
    - `unusual`: few cars have it, hybrids or not.
    - All but `standard` need a sentence on how an ordinary car does it, and what one would expect here. Write it for somebody who knows nothing about cars. "Ordinary" is a petrol car of the same size and age.
    - **A part without a comparison counts as standard**, so look at each once before you leave it out. Bolts, clips, clamps, and hoses are standard, on a special part too.
    - `go run ./cmd/parts why -unusual` lists all that isn't standard.
- **Each system's `README.md` has "Compared with an ordinary car"**: what's the same, what's missing, what's extra, and why.
- **No sizes, numbers, torques, joints, or orders of removal.** They're in `parts/`. If a size matters, say what it does ("thinner in the middle"), and refer to the part.

**A reason that surprises you also goes into [docs/oddities.md](../docs/oddities.md)**, with what one would expect instead, and whether it's standard in other cars.

## Reasons that come back everywhere

Look here first. A shape in a car part nearly always has one of these:

- **Beads, ribs, and flanges stiffen.** A flat sheet bends and hums. A fold as high as a finger makes it many times stiffer for no weight. In cast parts, ribs do it, and also help the metal to flow into the mold.
- **Holes have jobs**: reach (a hand, a tool), passing (a cable, water, paint in the dip tank), placing (a pin in the press or on the line), or less weight. A round one and an oblong one far apart are a pair for placing: the oblong one takes up the error.
- **Drains sit at the lowest point.** Water always gets in, so it has to get out.
- **Round corners** spread force. Cracks begin at sharp inner corners, and thin sheet tears there when it's pressed.
- **Slanted walls** let a part leave its mold or press.
- **Rubber sits between whatever shakes and whatever hums.**
- **Two metals, or metal and salt, need zinc, paint, or a gap** between them.
- **Soft spots are on purpose**: something has to give first, in a crash or when a bolt is overdone, and it's the cheap part.
- **The odd one out prevents mistakes**: a pin off the middle or a plug with a rib fits only the right way around.
