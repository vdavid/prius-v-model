# Ideas for later

Not planned, and nothing waits for them. Move one into [workflow.md](workflow.md) or a spec when it starts.

## Wear and dirt

An optional layer on top of the clean materials, which an app can switch off: stone chips, scratches, dust, and rust.

- **Separate from `materials/`**, so the clean model stays as it is, and so do the shared materials.
- First use: this car has stone chips on the hood and the front edge of the roof, from years of highway driving. Its owner wants those in it.
- To find out: whether it's a second mesh just above the paint or a texture, and what it costs on a phone.

## A generator for a mobile version

**Only once a real test on the phone shows that the full model is too slow** ([factory.md](factory.md), "Size"). It simplifies the finished files on demand, so nobody builds or marks a part twice.

We tried one for an hour on 2026-12-30 and threw it away. What we learned:

- **Thinning alone isn't enough**: with 1% error, the brakes kept 28,000 triangles.
- **Dropping what can't be seen from outside works by itself**: draw the assembly from 48 sides in headless Chrome, each triangle in its own color, and keep those that show up. Leave out parts that show less than 40 mm² from anywhere.
- **Then thin all by the same few millimeters** (`simplifyWithAttributes` in meshoptimizer, with `ErrorAbsolute`, `Prune`, and `Permissive`, and normals weighted 0.01 to 0.03). The battery went from 59,438 triangles to 3,000, at up to 4 mm off, and from 302 to 65 KB, with all node names, pivots, and motion kept. How it looks wasn't checked.
- **The brakes got to 27,000**, and 19,000 of that was tire tread: separate blocks don't melt together. That needs a remesh, such as meshoptimizer's `remesh`.
- **Draws**: a palette texture that all files share, and three.js' `BatchedMesh`, should bring a whole car down to a few. Not tried.
