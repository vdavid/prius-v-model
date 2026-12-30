/** Whose work the site stands on. Anything new that ships in it goes here and into CREDITS.md. */
import meshoptimizer from './licenses/meshoptimizer.txt?raw';
import opensans from './licenses/open-sans.txt?raw';
import svelte from './licenses/svelte.txt?raw';
import tabler from './licenses/tabler-icons.txt?raw';
import three from './licenses/three.txt?raw';
import ofl from './fonts/OFL.txt?raw';

export const CREDITS = [
	{
		name: 'three.js',
		by: 'mrdoob and contributors',
		what: 'Draws the car.',
		license: 'MIT',
		text: three,
		url: 'https://threejs.org'
	},
	{
		name: 'meshoptimizer',
		by: 'Arseny Kapoulkine',
		what: 'Makes the shapes small.',
		license: 'MIT',
		text: meshoptimizer,
		url: 'https://meshoptimizer.org'
	},
	{
		name: 'Svelte',
		by: 'the Svelte contributors',
		what: 'Runs the pages.',
		license: 'MIT',
		text: svelte,
		url: 'https://svelte.dev'
	},
	{
		name: 'Tabler Icons',
		by: 'Paweł Kuna',
		what: 'All icons.',
		license: 'MIT',
		text: tabler,
		url: 'https://tabler.io/icons'
	},
	{
		name: 'Hanken Grotesk',
		by: 'the Hanken Grotesk project authors',
		what: 'The font.',
		license: 'SIL Open Font License 1.1',
		text: ofl,
		url: 'https://fonts.google.com/specimen/Hanken+Grotesk'
	},
	{
		name: 'Open Sans',
		by: 'Steve Matteson, Google',
		what: 'The letters on the car’s own displays in the drive.',
		license: 'Apache 2.0',
		text: opensans,
		url: 'https://fonts.google.com/specimen/Open+Sans'
	}
];
