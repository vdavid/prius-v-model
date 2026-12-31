// Fetches the site's icons and writes `src/icons.json`, plus the library's license. The build never needs this: both files are in git.
// To add an icon, add its name to the list and run `pnpm icons`. https://tabler.io/icons
import { writeFileSync } from 'node:fs';

const from = 'https://unpkg.com/@tabler/icons@3.62.0';
const names = [
	// Menu
	'car',
	'school',
	'movie',
	'chart-bar',
	'photo',
	'heart-handshake',
	'road',
	'flask',
	// Layers
	'door',
	'wiper',
	'steering-wheel',
	'armchair-2',
	'engine',
	'automatic-gearbox',
	'battery-3',
	'temperature',
	'wheel',
	'car-suspension',
	'wind',
	'gas-station',
	'bolt',
	'snowflake',
	// Controls
	'search',
	'x',
	'stack-2',
	'eye',
	'eye-off',
	'focus-2',
	'player-play',
	'player-pause',
	'rotate-360',
	'home',
	'arrows-maximize',
	'ghost-2',
	'chevron-left',
	'chevron-right',
	'chevron-down',
	'check',
	'copy',
	'link',
	'arrow-back-up',
	'keyboard',
	'zoom-in',
	'zoom-out',
	'help-circle',
	'ruler-2',
	'map-pin',
	'weight',
	'alert-triangle',
	'hand-click',
	'adjustments',
	'volume',
	'volume-off',
	'arrow-big-up',
	'arrow-big-down',
	'bulb',
	'bulb-off',
	'sun-high',
	'sun-low',
	'shield-check',
	'shield-off',
	'car-crash',
	'tool',
	'clock',
	'mood-kid',
	'message-circle',
	'wiper-wash'
];

async function get(url) {
	const response = await fetch(url);
	if (!response.ok) throw new Error(`${response.status} for ${url}`);
	return (await response.text()).replaceAll('\r\n', '\n');
}
/** All of an icon's paths as one. Anything but plain paths in a 24 by 24 box needs a look first. */
async function pathOf(name) {
	const svg = await get(`${from}/icons/outline/${name}.svg`);
	const paths = [...svg.matchAll(/<(\w+)\s([^>]*?)\/?>/g)]
		.filter(([, tag, attributes]) => tag !== 'svg' && !attributes.includes('M0 0h24v24H0z'))
		.map(([, tag, attributes]) => {
			const d = attributes.match(/\bd="(M[^"]+)"/)?.[1];
			if (tag !== 'path' || !d) throw new Error(`Not a plain path in ${name}`);
			return d;
		});
	if (!svg.includes('viewBox="0 0 24 24"') || !paths.length) throw new Error(`Odd icon: ${name}`);
	return paths.join('');
}
const icons = Object.fromEntries(
	await Promise.all(names.map(async (name) => [name, await pathOf(name)]))
);
const file = (path) => new URL(`../src/${path}`, import.meta.url);
writeFileSync(file('icons.json'), JSON.stringify(icons, null, '\t') + '\n');
writeFileSync(file('licenses/tabler-icons.txt'), await get(`${from}/LICENSE`));
console.log(`${names.length} icons`);
