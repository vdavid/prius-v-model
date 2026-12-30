/**
 * Fits a used part's holes and pivots to photos of it: `node frame/fit.mjs subframe` (or `beam`, `arm`, `knuckle`, `underbody`).
 * Prints each size with its error (one sigma, mm), and the worst points. The photos stay in private/photos/frame/.
 */
import { fit } from '../blender/photos.mjs';

const name = process.argv[2];
if (!/^(subframe|beam|arm|knuckle|underbody|far-below)$/.test(name)) throw new Error('Which part? subframe, beam, arm, knuckle, underbody, or far-below');
const { sizes, points, cameras } = fit(await import(`./${name}.mjs`));
for (const { name: size, guess, value, error } of sizes) console.log(`${size.padEnd(10)} ${String(guess).padStart(5)} -> ${value.toFixed(0).padStart(5)} +- ${error.toFixed(0)}`);
const mean = Math.sqrt(points.reduce((sum, { miss }) => sum + miss * miss, 0) / points.length);
console.log(`${points.length} points in ${cameras.length} photos, ${mean.toFixed(1)} px off on average, at 1,600 px across. The worst:`);
for (const { photo, name: point, miss } of points.toSorted((a, b) => b.miss - a.miss).slice(0, 9)) console.log(`  ${miss.toFixed(0).padStart(3)} px  ${photo}: ${point}`);
