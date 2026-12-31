# Prius v model

**See it at https://prius.veszelovszki.com**: the car in 3D, a course, a driving game, and a lab.

<a href="https://prius.veszelovszki.com/?apart=1"><img src="renders/readme/car.webp" alt="The Prius twice. Left: see-through, with its engine, radiator, seats, and wiring inside. Right: taken apart, with its parts floating around their places."></a>

_See-through, and taken apart._

A parts list and a 3D model of one car: a 2019 Toyota Prius Plus, known as the Prius v in America and the Prius α in Japan. It's meant to become a working model, where the wheels steer, the pistons go up and down, and every bolt you'd undo for an oil change comes out in the right order.

It's a hobby project, and it's honest about itself: each part says where its sizes come from, and how close its shape is to the real one. Much is still unknown, and marked so.

- **The parts list** is in `parts/`, as JSON that any app can read. [docs/format.md](docs/format.md) explains it.
- **The 3D models** are in `assemblies/`, built by scripts with Blender.
- **How far along it is**: `go run ./cmd/parts status`. This needs the private catalog database, which isn't in here.

<p align="center">
<a href="https://prius.veszelovszki.com/?show=left-mirror&amp;apart=1"><img width="49%" src="renders/readme/mirror.webp" alt="The left door mirror in pieces, next to a list of its 36 different parts."></a>
<a href="https://prius.veszelovszki.com/lab/fluids"><img width="49%" src="renders/readme/coolant.webp" alt="The lab: pink coolant fills the engine, the radiator, and the hoses between them, inside a see-through car."></a>
<a href="https://prius.veszelovszki.com/course/egr"><img width="49%" src="renders/readme/egr.webp" alt="A lesson about the EGR: the exhaust in orange, the EGR in purple, and the intake in blue, in a see-through car."></a>
<a href="https://prius.veszelovszki.com/drive"><img width="49%" src="renders/readme/game.webp" alt="The game: the Prius backs out of a snowy parking lot at a preschool at dusk, with two kids in the back and the picture of the reverse camera."></a>
</p>

_A mirror in pieces, coolant that fills the engine, a lesson about the EGR, and the game: pick up the kids from preschool on as little fuel as you can._

## What isn't in here

Toyota's drawings, manuals, and parts catalog aren't ours to share. We look things up in them, and write down single facts in our own words. The tools can build a private copy for your own use. Please read the site's terms first.

This project has nothing to do with Toyota. The names are Toyota's, and only say which car it's about.

## Fixes are welcome

Something's wrong, or could be better, like the car's sound in the game? Open an issue or a pull request. You're welcome to fork the repo and change it for that. For anything else, see the license below.

## License

All rights reserved. This isn't open source: no part of it may be copied or reused without David Veszelovszki's explicit permission, by people or by AI agents. Would you like to work on it together, or remix it? [Reach out to David](https://veszelovszki.com/contact). The terms are in [LICENSE](LICENSE), and what belongs to others is in [CREDITS.md](CREDITS.md).
