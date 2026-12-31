/** The car's own page: its panel, its cards, its keys, and how sure each thing is. */
export default {
	title: 'The car',
	canvas:
		'The car in 3D. The arrow keys turn it, plus and minus zoom, slash opens the search, and the question mark lists all keys.',
	failed: 'The car didn’t load.',
	failedWhy: 'The connection may have dropped on the way. You can try again right here.',
	again: 'Try again',
	reload: 'Reload the page',
	loading: 'Loading the car',
	loaded: (now: string, all: string) => `Loading the car: ${now} of ${all} MB`,
	unknown: (what: string) =>
		`We don’t know a part called “${what}”, so here’s the whole car. The search can help you find it.`,
	close: 'Close',
	only: 'You only see:',
	whole: 'Show the whole car',
	hidden: (n: number) => (n === 1 ? 'You’ve hidden one part' : `You’ve hidden ${n} parts`),
	undo: 'Undo',
	undoTitle: 'Bring back the last one (Z)',
	showAll: 'Show all',
	showAllTitle: 'Show all hidden parts again (A)',
	view: 'View',
	turn: 'Let the car turn',
	turnStop: 'Stop the turning',
	through: 'See through the body',
	reset: 'Put everything back',
	keysTitle: 'Keys and taps',
	panel: 'What to show',
	panelOpen: 'Open the panel',
	panelClose: 'Close the panel',
	apart: 'Take it apart',
	search: 'Find a door, a seat, a part…',
	searchLabel: 'Find a thing or a part',
	found: 'Found',
	nothing: 'We found nothing by that name. Try another word, or a part number.',
	waiting: 'The list of parts is still loading.',
	pieces: (n: number) => (n === 1 ? '1 piece' : `${n} pieces`),
	chips: 'Show only one thing',
	all: (n: number) => `All ${n}`,
	allThings: 'All things',
	tabLayers: 'Layers',
	tabMove: 'Move',
	layersTitle: 'Hide or show all layers (L)',
	layersShow: 'Show all',
	layersHide: 'Hide all',
	stillLoading: 'Still loading',
	everything: 'Show everything',
	onlyThis: (name: string) => `Show only: ${name}`,
	allShort: 'All',
	onlyShort: 'Only',
	layers: {
		body: 'Body and lamps',
		doors: 'Doors',
		glass: 'Glass and wipers',
		interior: 'Interior',
		seats: 'Seats and belts',
		engine: 'Engine',
		hybrid: 'Hybrid drive',
		battery: 'Hybrid battery',
		cooling: 'Cooling',
		brakes: 'Brakes and wheels',
		chassis: 'Steering and suspension',
		exhaust: 'Exhaust',
		fuel: 'Fuel',
		electrics: 'Electrics',
		climate: 'Climate'
	},
	doors: {
		fl: 'Driver’s door',
		fr: 'Passenger’s door',
		rl: 'Rear left door',
		rr: 'Rear right door'
	},
	hood: 'Hood',
	tailgate: 'Tailgate',
	wipers: 'Wipers',
	winter: 'Winter wheels',
	steer: 'Steering wheel',
	steered: (degrees: number, left: boolean) => `${degrees}° to the ${left ? 'left' : 'right'}`,
	straight: 'straight',
	run: 'Let it run',
	runs: [
		'Electric, at 50 km/h',
		'With the engine, at 50 km/h',
		'Standing, engine on',
		'At 110 km/h'
	],
	runNote:
		'Here you can watch the wheels, gears, pistons, and valves turn together. Their speeds have the same ratios as in the real car, but everything runs 60 times slower, so that you can follow it. To see the gears, tap “Only” next to “Hybrid drive” under “Layers”.',
	rights: '© 2026 David Veszelovszki. All rights reserved.',
	credits: 'Credits, and how to ask',

	// The card
	where: 'Where it is',
	car: 'Car',
	closeTitle: 'Close (Escape)',
	aloneTitle: 'Show only this (O)',
	wholeTitle: 'Show the whole car (O)',
	alone: 'Only this',
	wholeShort: 'Whole car',
	hide: 'Hide',
	hideTitle: 'Hide this (Backspace)',
	go: 'Go there',
	goTitle: 'Bring it close (G)',
	copy: 'Copy link',
	copyTitle: 'Copy a link to what you see now (C)',
	copied: 'Copied',
	notCopied: 'Couldn’t copy',

	// What's on the card of a part
	noPurpose: 'We haven’t written down yet what this part is for.',
	sure: {
		known: 'a source says so',
		likely: 'likely',
		guess: 'our guess',
		unknown: 'nobody knows'
	} as Record<string, string>,
	compared: {
		unusual: 'Unusual',
		'usual for hybrids': 'Usual for hybrids',
		'usual for Toyota': 'Usual for Toyota'
	} as Record<string, string>,
	howSure: 'How sure are we?',
	shape: 'Shape',
	place: 'Place',
	beside: (name: string) => `It follows from the part that it’s attached to: ${name}.`,
	weight: 'Weight',
	each: ' each',
	published: (by: string) => (by ? `, as published by ${by}` : ', as published'),
	noWeight: 'We haven’t found a published weight.',
	material: 'Material',
	number: 'Part number',
	why: 'Why it’s shaped like this',
	missing: 'not in our model yet',
	partly: 'partly in our model',
	shapes: {
		exact: { short: 'Exact', long: 'It’s right to within half a millimeter everywhere.' },
		sized: {
			short: 'Measured',
			long: 'Its main sizes are published or measured, and they’re good to a millimeter.'
		},
		shaped: {
			short: 'Shaped by photos',
			long: 'Its outline follows photos of the real part, to within about a centimeter.'
		},
		rough: {
			short: 'Rough',
			long: 'We drew it by eye. It’s the right kind of part in about the right size, but it may be off by a few centimeters.'
		},
		show: {
			short: 'Only an example',
			long: 'We have nothing to check it against. It’s there to explain how such a part works.'
		}
	} as Record<string, { short: string; long: string }>,
	places: {
		published: { short: 'Published', long: 'A document says where it sits.' },
		scan: { short: 'Scanned', long: 'We read its place off a 3D scan of a car.' },
		photo: { short: 'From photos', long: 'We read its place off a photo.' },
		drawing: { short: 'From a drawing', long: 'A drawing shows where it sits.' },
		neighbor: {
			short: 'From its neighbor',
			long: 'Its place follows from the part that it’s attached to.'
		},
		room: {
			short: 'Where there was room',
			long: 'It’s near where it belongs, but we had to put it where it fit.'
		},
		guess: { short: 'Guessed', long: 'We placed it by eye.' },
		unknown: { short: 'Not written down', long: 'Nobody has noted how we know its place.' }
	} as Record<string, { short: string; long: string }>,
	kilos: (low: string, high = '') => (high ? `${low} to ${high}` : low),

	// What's on the card of a thing
	parts: (kinds: number, pieces: number) =>
		kinds === 1
			? pieces === 1
				? 'It’s a single part.'
				: `It’s one kind of part, ${pieces} pieces in all.`
			: `It’s made of ${kinds} different parts, ${pieces} pieces in all. Tap one to go on to it.`,
	inside: 'What’s in it',
	more: 'Other parts in it',
	its: 'Its parts',
	showMore: (n: number) => `Show ${n} more`,

	// The list of keys
	keysHow:
		'Tap a part to pick it. If you tap it again, you pick the bigger thing that it belongs to: first the mirror, for example, and then the whole door.',
	keys: [
		['/', 'Search for a thing or a part'],
		['O', 'Show only what you picked, or the whole car again'],
		['⌫', 'Hide what you picked'],
		['Z', 'Bring back what you hid last'],
		['A', 'Show all hidden parts again'],
		['L', 'Hide or show all layers'],
		['B', 'Pick the next bigger thing'],
		['G', 'Go to what you picked'],
		['C', 'Copy a link to what you see now'],
		['X', 'See through the body'],
		['H', 'Go back to the first view'],
		['← ↑ ↓ →', 'Turn the car'],
		['+ −', 'Come closer, or go farther away'],
		['Esc', 'Close the card, then show the whole car'],
		['?', 'Show this list']
	] as [string, string][]
};
