# The car in the Android app

[car-logger](https://github.com/vdavid/car-logger)'s app shows this model live: doors, windows, lamps, seats, wipers, the hybrid system, the turning shafts, and the steps of the maintenance guides. **That repo is public and MIT, and this one is proprietary**, so whatever knows the model is here: no shape, no code of the site, and no name of a part, joint, or file may be committed there.

## How it gets there

- `node scripts/car.mjs` in car-logger's `ui/` copies this folder, **as it's committed** (`--ref`, usually `origin/main`), into its gitignored `ui/car/app/`, and runs `build.mjs` there. That's a build product: never edit it.
- `build.mjs` makes `ui/car/packs/` (the shapes for a phone) and `ui/car/site/` (the site's loader from `web/src/car/` and the rules from `blender/`). It needs `web/node_modules` in the checkout, and uses a copy of `web/.cache`.
- car-logger finds `ui/car/app/scene.ts` by itself (`ui/src/car/detailed.ts`). Without it, it shows its plain car.
- Imports like `../../src/car/scene` are car-logger's files, so nothing here runs or type-checks in this repo. The site's build and tests never look in here.

## To change something

```
git commit                                        # on a branch
cd ../car-logger/ui                               # or a worktree of it
node scripts/car.mjs --ref <the branch>           # about 10 s
pnpm check && pnpm dev                            # http://127.0.0.1:21873/?scene=drive&screen=energy, the scenes are in its ui/CLAUDE.md
```

In the dev server's console, `body`, `renderer`, `camera`, `scene`, and `root` are there.

- `scene.ts` is the frame: camera, light, what eases, when it draws. It keeps car-logger's `CarScene`, as its plain car does.
- `body.ts` has the car, loaded file by file. `files.ts` says which files each screen needs.
- `lamps.ts`, `places.ts`, `energy.ts`, and `shafts.ts`: lamps, where words go, the glass car, and what turns.
- `guide.ts` and `guideParts.ts`: what a maintenance step does, and which of our parts each of car-logger's part names is. **After a node, a joint, or a file is renamed here, look for its name in this folder.** A missing name leaves the picture without that part, and nothing fails.
- `parts.mjs`: which files the app takes along, which shapes nobody can see there (`drops`), what comes in pieces (`splits`), what's thinner than on the site (`thinned`), and what's cut at the window line for the look inside (`tops`).

## A phone in a hot car

- **It draws only when something changed**, and at most 30 times a second for what goes on and on.
- The site's finest version of each shape is left out, except for what mirrors. From where the whole car fits, all shapes are the coarsest ones.
- **`build.mjs` changes one line of the site's `batches.ts`**: how much room each material gets at first. As it is there, it takes 350 MB of graphics memory, and like this about 50. The site would gain from that too.
- A phone that can't keep up gets fewer pixels, by the site's `pace.ts`.
