/**
 * Finds a way for hoses through the finished assemblies, from port to port around everything in between:
 *
 *   node blender/route.mjs '[{ "name": "inverter-hose-3", "radius": 13, "points": [[…start], [30 mm along its pipe], …through here, [30 mm before the end], [end]] }]'
 *
 * Places are the bay's millimeters, as in a build's ROUTES, and so is what it prints. Hoses, their clamps, and `"skip": ["name", …]` aren't in the way.
 * It says how long the hose gets and what it passes closest. The way is the shortest that keeps 3 mm away, and 10 where it can: a guess,
 * unless the points between come from a photo. Say so where you use it.
 */
import { spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { ALL, solids } from './cross.mjs';

const { axle, lift, back } = JSON.parse(readFileSync(join(import.meta.dirname, '../assemblies/spark-plug-area/layout.json'), 'utf8'));
const off = [0, lift, -axle - back];
const asked = JSON.parse(process.argv[2]).map((one) => ({ ...one, back: off.map((v) => -v), points: one.points.map((p) => p.map((v, k) => v + off[k])) }));
const skip = asked.flatMap((one) => one.skip ?? []);
const pieces = (await solids([...ALL, 'brakes-and-wheels'])).filter(({ name }) => (!/hose|clamp|coolant-pipe$/.test(name) || /connector|coolant-pipe$/.test(name)) && !skip.includes(name) && !/^(coolant|brake-fluid|washer-fluid|inverter-coolant)$/.test(name));
const folder = join(import.meta.dirname, '.out/cross');
mkdirSync(folder, { recursive: true });
const file = join(folder, `route-${process.pid}`);
writeFileSync(`${file}.json`, JSON.stringify([asked, pieces.map(({ points, faces, name }) => ({ name, points: points.length, faces: faces.length }))]));
writeFileSync(`${file}.bin`, Buffer.concat(pieces.flatMap(({ points, faces }) => [Buffer.from(new Float32Array(points).buffer), Buffer.from(new Uint32Array(faces).buffer)])));
const { stdout } = spawnSync(process.env.BLENDER ?? '/opt/homebrew/bin/blender', ['-b', '--factory-startup', '--python-exit-code', '1', '-P', join(import.meta.dirname, 'route.py'), '--', file], { encoding: 'utf8', maxBuffer: 1e8 });
console.log(stdout.split('\n').filter((line) => /^\S+: |^ {2}P|Error|line /.test(line)).join('\n'));
