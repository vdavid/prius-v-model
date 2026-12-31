# Prius v model

**See it at https://prius.veszelovszki.com**: the car in 3D, a course, a driving game, and a lab.

A parts list and a 3D model of one car: a 2019 Toyota Prius Plus, known as the Prius v in America and the Prius α in Japan. It's meant to become a working model, where the wheels steer, the pistons go up and down, and every bolt you'd undo for an oil change comes out in the right order.

It's a hobby project, and it's honest about itself: each part says where its sizes come from, and how close its shape is to the real one. Much is still unknown, and marked so.

- **The parts list** is in `parts/`, as JSON that any app can read. [docs/format.md](docs/format.md) explains it.
- **The 3D models** are in `assemblies/`, built by scripts with Blender.
- **How far along it is**: `go run ./cmd/parts status`. This needs the private catalog database, which isn't in here.

## What isn't in here

Toyota's drawings, manuals, and parts catalog aren't ours to share. We look things up in them, and write down single facts in our own words. The tools can build a private copy for your own use. Please read the site's terms first.

This project has nothing to do with Toyota. The names are Toyota's, and only say which car it's about.

## License

All rights reserved. This isn't open source: no part of it may be copied or reused without David Veszelovszki's explicit permission, by people or by AI agents. Would you like to work on it together, or remix it? [Reach out to David](https://veszelovszki.com/contact). The terms are in [LICENSE](LICENSE), and what belongs to others is in [CREDITS.md](CREDITS.md).
