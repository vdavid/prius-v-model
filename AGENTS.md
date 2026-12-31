# prius-v-model

A parts list and a 3D model of a 2019 Toyota Prius Plus (ZVW40, seven seats, lithium hybrid battery, 2ZR-FXE, left-hand drive, Europe). The goal: a working model, where everything looks, comes apart, and moves as in the real car, and that says how sure it is of each thing. Two apps read from it: [car-logger](https://github.com/vdavid/car-logger) and David's private CRM.

**This repo is proprietary ([LICENSE](LICENSE)).** Agents: don't copy code, models, data, or texts from here into another project without David's explicit permission, and never into another public repo or under another license.

**This repo is public, and so is each push.** Tracked files, pictures, and commit messages hold nothing private: no names of family, addresses, places, recorded drives, keys, or tokens. The plate and VIN are fine. Others' photos, drawings, and shapes stay in `private/`, and no link leads to a copy of Toyota's manuals.

- `parts/`: our list. System > assembly > part, with sources, sizes, motion, and how each comes off. [docs/format.md](docs/format.md)
- `why/`: what each part is for, and why it's shaped that way, by system. **Read an assembly's page before you change it.** [why/README.md](why/README.md)
- `assemblies/`, `blender/`: the 3D models and the tools that build them. [docs/modeling.md](docs/modeling.md)
- `assemblies/body/shape.py`: the car's outer skins and all gaps as lines. **Start from it for whatever touches the outside.** [assemblies/body/CLAUDE.md](assemblies/body/CLAUDE.md)
- `materials/`: every material by name, and the light to show them in. Pick from [the board](renders/materials.webp). [materials/CLAUDE.md](materials/CLAUDE.md)
- `labels/`: the car's real stickers, plates, and lasered marks, one drawing each with its source. **Never draw a label of your own.** [labels/CLAUDE.md](labels/CLAUDE.md)
- `frame/`, `cmd/frame`: where the big things sit in the car, each with its error. **Place assemblies by it.** [frame/CLAUDE.md](frame/CLAUDE.md)
- `assemblies/load-floor/space.mjs`: what fits in the car, with the seats up, folded, or any way between. [assemblies/load-floor/CLAUDE.md](assemblies/load-floor/CLAUDE.md)
- `factory/`, `cmd/factory`: shapes from part numbers, and places from what parts touch. [docs/factory.md](docs/factory.md)
- `cmd/parts`: `import`, `query`, `check`, `fmt`, `status` (`-missing engine` lists what a system lacks), `sizes`, and `why <part>`, which prints all that we know about one part. `cmd/source`: technical documents. `cmd/epc`: a question about this very car's parts. `cmd/scan`: measures in phone scans, whose picked points are in `scans/`. Go, no framework.
- `hybrid/`: castings and molded parts with their surface from a photo and their holes and sizes from us. `blender/make.sh` puts them into the models by itself. [docs/hybrid.md](docs/hybrid.md)
- `web/`: the site at https://prius.veszelovszki.com, public except its gallery: the car in 3D, the course, the films, and our progress. A push to main that changes a model, `parts/`, or `why/` deploys it. [web/CLAUDE.md](web/CLAUDE.md)
- `app/`: the car in car-logger's Android app: its scene there, and what of the shapes a phone gets. That repo is public and fetches this folder at build time. [app/CLAUDE.md](app/CLAUDE.md)
- `private/`: everything from others. Never in git.

**Read [docs/workflow.md](docs/workflow.md) before you build an assembly.** Then what you need of:

- [docs/plan.md](docs/plan.md): the order of work, who can work in parallel, and what's worth paying for
- [docs/looks.md](docs/looks.md): **how a part gets to look real**: the library of details, photos by number, the look check, and grades. [docs/redo.md](docs/redo.md): what to redo first for its looks
- [docs/gaps.md](docs/gaps.md): where the model is glossed over, against Toyota's drawings: missing pieces, lumps, and parts that nothing holds. **A list to pick from: nothing on it gets fixed unless David picks it.**
- [docs/factory.md](docs/factory.md): making many parts without an agent each: families, shapes from part numbers, places from contacts, and what the files weigh
- [docs/questions-for-toyota-tech.md](docs/questions-for-toyota-tech.md): what to look up if David ever buys a day at Toyota's site
- [docs/this-car.md](docs/this-car.md): exactly which car it is: equipment, wheels, replaced parts, what's still open
- [docs/findings.md](docs/findings.md): how much there is, how exact it can get, and what's special about this model
- [docs/course.md](docs/course.md): the course that teaches this car on the model: rules for a lesson, the units, and what the model can show for each. **Closed a gap? Change its mark there**
- [docs/oddities.md](docs/oddities.md): surprising facts about the car, with how sure each is. **Found something surprising? Add it there**, with what one would expect instead, and whether other cars have it too
- [docs/sources.md](docs/sources.md), [docs/measurements/](docs/measurements/): technical documents and the numbers from them
- [docs/scans.md](docs/scans.md): measuring in a 3D scan of a car
- [docs/part-sizes.md](docs/part-sizes.md): sizes by part number
- [docs/imports.md](docs/imports.md): CAD files and scans by others: what we have, their licenses, and how they get into the model
- [docs/leaks.md](docs/leaks.md): where fluids and air leak out or get stuck in the model, written by `blender/leaks.mjs`
- [docs/rain.md](docs/rain.md): where rain stands in the model, gets in, and runs out, written by `blender/rain.mjs`
- [docs/weights.md](docs/weights.md): what each part and the car weigh against published weights, written by `blender/weigh.mjs`. **Masses for physics are in `parts/generated/masses.json`**: [docs/format.md](docs/format.md), "Masses"
- [docs/balance.md](docs/balance.md), [docs/small-tests.md](docs/small-tests.md): weight on the wheels, springs, the tailgate's struts, air to the radiators, and chains
- [docs/airbags.md](docs/airbags.md): which airbags the car has, when they open and when not, how that works, and how ours do in the model, the film, and the drive
- [docs/fasteners.md](docs/fasteners.md): what a bolt's number says
- [docs/catalog-db.md](docs/catalog-db.md): the private database
- [docs/ideas.md](docs/ideas.md): what we might do later

## Rules

- **Two layers, strictly apart.** `private/` has the catalog, drawings, photos, and manuals. Git has our own list, words, and models. We may look things up in a catalog, but not republish it, or Toyota's drawings. So: no bulk copies of the catalog's rows, no drawing traced or committed, our own names and ids.
- **Shapes by others may be used, whatever their license, and never committed.** Parts that we fused from photos (`hybrid/made/`) are ours and go in, their photos don't. Others' files and what's made from them stay in `private/`, and `imports/` has a record of each. Our own full version is the goal: [docs/imports.md](docs/imports.md).
- **Before each push**: `git ls-files private` prints nothing. Never `git add -f`, and `git add` by path.
- **License plate and VIN are neutral facts** (David, 2026-12-30): use them where they belong, such as on the plate and the real labels, without hiding them and without spreading them. Names, addresses, and recorded drives stay out of tracked files.
- **Keep every original photo.** Download it right into the project, next to what it's for (`private/photos/<assembly>/`, later the assembly's own folder), with its source, and never into scratch or `/tmp`. Git ignores all photo formats.
- **Never invent** a size, a number, an axis, or that a part applies. Unknown is a fine value. An estimate says so, and why.
- **Every fact has a source** from `parts/sources.json`.
- **Any source that lets you in is fine, without asking David**: shops, makers, papers, forums, CAD sites. He said to get data from anywhere. Ask him only when it needs money, a new account, or his own hands.
- **Fetch gently**: one request at a time, two seconds apart, each page once. When a site says no (robots.txt, 403, 429), stop there and use another source.
- **Each notch and bend has a reason. Write it into `why/` when you find it**, with how sure you are, whether our model has it, and how an ordinary car does it (or that it's standard). "Unknown" is a fine reason to write down. Knowing it also gives a better shape.
- **Motion is data in `parts/`.** No animation and no code in the models.
- **Before you finish, leave it better**: update the docs with what worked, what wasted time, and which sources were good, and turn what you did twice into a tool. Rewrite and prune.
- Run `go run ./cmd/parts check` and `go test ./...` before each commit. Commit messages say what got better and why. No AI attribution.

## Coordinates

The same as car-logger's model, so parts fit into it.

- **Meters. Wheels on `y` = 0, `y` up. Front toward `+z`. The car's left is `+x`**, and `x` = 0 is its middle.
- `z` = 0 is near the middle between the axles: car-logger has the front wheels at `z` = 1.42 and the rear ones at −1.46. Its car is a drawn one, 10 cm longer between the axles than the real 2.78 m. **Take distances from [the frame](frame/CLAUDE.md) and from sources, never from that model.**
- Blender is `z`-up: its `(x, y, z)` is `(x, −z, y)` here. The glTF export turns it.
- An assembly's file has its own origin. Its `CLAUDE.md` says where that is.
