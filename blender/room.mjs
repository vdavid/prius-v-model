/**
 * Free room in the whole car: finds a place for a box, and ways for cables with branches, around everything that's drawn.
 *
 *   node blender/room.mjs --without wiring                            # reads all assemblies but these into .out/room (20 s). Again after others changed something
 *   uv run blender/room.py free 120,40,90 -300,800,950 [150]          # the nearest place for a box of that size (across, up, along) around a point, and how far off it is
 *   uv run blender/room.py at -300,800,950 …                          # how much room there is at these places, and what's nearest
 *   uv run blender/room.py routes assemblies/wiring/harness_ways.py           # lays all cables of a plan: its docstring says how
 *
 * All in the car's millimeters (left, up, front). route.mjs does the same for hoses of the engine bay, finer, and between two ports.
 */
import { existsSync, mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { solids } from './cross.mjs';

const root = join(import.meta.dirname, '..');
const args = process.argv.slice(2);
const without = ['details', 'hardware', ...(args[args.indexOf('--without') + 1] ?? '').split(',')];
const names = readdirSync(join(root, 'assemblies')).filter((name) => !without.includes(name) && existsSync(join(root, 'assemblies', name)) && readdirSync(join(root, 'assemblies', name)).some((file) => file.endsWith('.glb')));
const pieces = await solids(names);
const folder = join(import.meta.dirname, '.out');
mkdirSync(folder, { recursive: true });
writeFileSync(join(folder, 'room.json'), JSON.stringify(pieces.map(({ name, assembly, points, faces }) => ({ name, assembly, points: points.length, faces: faces.length }))));
writeFileSync(join(folder, 'room.bin'), Buffer.concat(pieces.flatMap(({ points, faces }) => [Buffer.from(new Float32Array(points).buffer), Buffer.from(new Uint32Array(faces).buffer)])));
console.log(`${pieces.length} pieces of ${names.length} assemblies: ${names.join(' ')}`);
