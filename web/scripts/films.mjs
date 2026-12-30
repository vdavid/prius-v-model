// Makes the films' copies for the web, `public/films/<id>.mp4` and a still of each, from private/videos/ of the main clone. Needs ffmpeg and cwebp.
// Run it after a film was made anew: `pnpm films`, or `pnpm films engine-oil`. Git keeps every version, so not for each small change.
import { execFileSync } from 'node:child_process';
import { rmSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { FILMS } from '../src/films.ts';

const only = process.argv.slice(2);
const common = execFileSync('git', ['rev-parse', '--path-format=absolute', '--git-common-dir'], {
	encoding: 'utf8'
}).trim();
const videos = join(dirname(common), 'private/videos');
const out = join(import.meta.dirname, '../public/films');
const run = (...args) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args]);
for (const { id, from, still } of FILMS) {
	if (only.length && !only.includes(id)) continue;
	const [source, film] = [join(videos, from), join(out, `${id}.mp4`)];
	run(
		'-i',
		source,
		'-an',
		'-map_metadata',
		'-1',
		'-vf',
		'scale=1280:-2',
		'-c:v',
		'libx264',
		'-preset',
		'veryslow',
		'-crf',
		'27',
		'-pix_fmt',
		'yuv420p',
		'-movflags',
		'+faststart',
		film
	);
	const png = join(tmpdir(), `prius-still-${id}.png`);
	run('-ss', String(still), '-i', source, '-frames:v', '1', '-vf', 'scale=960:-2', png);
	execFileSync('cwebp', ['-quiet', '-q', '80', png, '-o', join(out, `${id}.webp`)]);
	rmSync(png);
	console.log(`${id}: ${(statSync(film).size / 1e6).toFixed(1)} MB`);
}
