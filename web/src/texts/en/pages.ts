/** The pages of mostly text: films, progress, credits, and the course's front page. */
export default {
	films: {
		title: 'Films',
		lead: 'We made these from the 3D model itself. The ones about fluids show how everything is connected and in which order it fills up. They don’t show how fast it flows in a real car.',
		/** By id, as in src/films.ts. */
		all: {
			'power-split': {
				name: 'The power split',
				text: 'How the engine and two electric motors share one set of gears, in four situations, 300 times slower than in real life.'
			},
			'engine-coolant': {
				name: 'Engine coolant',
				text: 'We pour in coolant and follow it to every place that it reaches. This is also how we look for leaks in the model.'
			},
			'hybrid-coolant': {
				name: 'Hybrid coolant',
				text: 'The inverter and the electric motors have a loop of their own. Its coolant never mixes with the engine’s.'
			},
			'engine-oil': {
				name: 'Engine oil',
				text: 'The oil’s way from the pan through the pump and the filter, up to the camshafts.'
			},
			'brake-lines': {
				name: 'Brake fluid',
				text: 'The brake fluid’s way from the booster under the hood to all four wheels.'
			},
			'cylinder-1': {
				name: 'One cylinder',
				text: 'What happens in a cylinder while the engine turns twice: it takes in air, squeezes it, burns the fuel, and pushes out the gas. When exactly the valves open is our guess.'
			},
			'intake-air': {
				name: 'Air on its way in',
				text: 'The air’s way from the front of the car through the filter and the throttle to the valves.'
			},
			egr: {
				name: 'Exhaust gas, back into the engine',
				text: 'Where the EGR sits in the car, what it connects and what it’s for, when its valve opens, and what soot does to it. How much gas flows is simplified.'
			},
			exhaust: {
				name: 'Exhaust on its way out',
				text: 'The burned gas’s way from the valves through the catalysts and both silencers to the tailpipe.'
			},
			airbags: {
				name: 'Seven airbags',
				text: 'First the belts tighten, and then the bags open. The film is up to 570 times slower than real life. It’s an illustration: the times are those of ordinary cars, and we guessed some of the shapes.'
			}
		} as Record<string, { name: string; text: string }>,
		hungarian: 'The captions are in Hungarian.',
		english: 'The captions are in English.'
	},

	progress: {
		title: (now: string, all: string) => `${now} of ${all} parts are where they belong`,
		lead: (percent: string, placed: string, all: string, day: string) =>
			`We want the model to have every part that has a name on this car. So far, ${percent} of them have a shape of their own and a good reason to be where they are. Counting the guesses too, ${placed} of the ${all} are in the model. We last compared it with the parts catalog on ${day}.`,
		rows: {
			reason: 'Has its own shape, and we know why it sits there',
			unwritten: 'Has its own shape, but we didn’t write down how we know its place',
			room: 'Has its own shape, and sits where there was room for it',
			guessed: 'Has its own shape, at a place that we guessed',
			shared: 'Is a part of another part’s shape',
			missing: 'Isn’t in the model yet'
		},
		systems: 'System by system',
		systemsNote:
			'How many of each system’s parts are in the model so far. This counts the guesses, too.',
		of: (now: string, all: string) => `${now} of ${all}`,
		names: {} as Record<string, string>,
		shapes: 'How true are the shapes?',
		shapesNote: (modeled: string, list: string) =>
			`Our own list has ${list} parts, and ${modeled} of them have a shape. Here’s how good those shapes are.`,
		places: 'How do we know their places?',
		placesNote: 'These are the same parts, sorted by where we got each one’s place from.',
		more: 'What else the model knows',
		moving: (parts: string, joints: string, rules: string) =>
			`**${parts}** parts can move. They have ${joints} joints, and ${rules} rules say what moves along with what.`,
		reasons: (all: string, known: string, likely: string, guess: string) =>
			`We’ve written down what **${all}** parts are for. For ${known} of them, a source says so. For ${likely} it’s likely, and for ${guess} it’s our guess.`,
		weights: (n: string) => `For **${n}** parts, we found a published weight.`
	},

	credits: {
		title: 'Credits',
		lead: 'David makes this model part by part, and it builds on the work of others. Here’s who we’d like to thank.',
		use: 'May I use this?',
		useText:
			'Look around, play, and learn as much as you like, and share links to it. But all rights are reserved: please don’t copy or reuse the models, code, texts, pictures, or films without David’s explicit permission. This goes for AI agents and for training AI models, too. What belongs to others, below, keeps its own license.',
		useAsk:
			'Would you like to build on this project, or make something of your own out of it? [Write to David](https://veszelovszki.com/contact). He’d love to hear your idea.',
		skin: 'The car’s outer skin',
		skinText:
			'The surface of the doors, fenders, side panels, roof, windshield, and tailgate, and the shape of the handles, mirrors, and spoiler come from [“2012 Toyota Prius V”](https://sketchfab.com/3d-models/2012-toyota-prius-v-5fe40140c80a44c2a14a2c7d2028cc22) by [Nieve5677](https://sketchfab.com/niev) (also credited as iori308408), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We changed it: we made the skins smooth, fitted them to photos of the Prius Plus, gave the car a new nose, hood, lamps, and rear bumper, and cut it into panels that open. Everything inside is our own work.',
		names: 'Names and labels',
		namesText:
			'Toyota, Prius, and Hybrid Synergy Drive, the emblem, the badges, and the texts on the labels belong to Toyota Motor Corporation. We redrew them so that the model says what the real car says. Denso, JTEKT, Koito, Tokico, and other makers own their names on the labels of their parts. None of these companies has anything to do with this site.',
		made: 'What we made the site with',
		by: (name: string, who: string) => `**${name}** by ${who}`,
		who: {} as Record<string, string>,
		what: {
			'three.js': 'It draws the car.',
			meshoptimizer: 'It makes the 3D shapes small enough to load quickly.',
			Svelte: 'It runs the pages.',
			'Tabler Icons': 'All the icons come from here.',
			'Hanken Grotesk': 'The font that you’re reading.',
			'Open Sans': 'The letters on the car’s own displays in the driving game.'
		} as Record<string, string>
	},

	course: {
		title: 'Get to know this car, down to its last notch',
		lead: (open: string, planned: number) =>
			`You can take ${open} lessons today. We’re planning ${planned} more. They start with what makes this car a Prius, and end with why a part has exactly the shape that it has.`,
		numbers: ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'],
		picture: 'The car, from the front left',
		now: 'Take one now',
		child: 'With a child',
		place: (unit: string, lesson: number) => `Unit ${unit}, lesson ${lesson}`,
		minutes: (n: number) => `${n} minutes`,
		start: 'Start',
		path: 'All the lessons',
		pathText: (units: number, lessons: number, hours: number) =>
			`There are ${units} units with ${lessons} lessons. They’d take you about ${hours} hours, but that’s a guess until a few people have done them. It’s best to do the first three parts in order. After that, you can go wherever your car raises a question.`,
		states: {
			open: 'you can take it today',
			ready: 'planned, and the model can already show it',
			fix: 'planned, but the model needs a change first',
			missing: 'planned, but the model doesn’t have the main part yet'
		},
		unit: (lessons: number, minutes: number, open: number) =>
			`${lessons} lessons, ${minutes} minutes${open ? `. You can take ${open === 1 ? 'one' : open} today` : ''}`,
		model: 'What you’ll do in the 3D model',
		own: 'What you’ll do with your own car or your data',
		gaps: 'What the model can’t show yet',
		kids: 'With a child of about six',
		kidsText:
			'These six lessons take about ten minutes each, and there’s nothing to read for the child. You ask a question, and the child guesses, touches the real thing, and then looks inside it with the model.',
		know: 'How can you tell that you’ve learned it?',
		checks: [
			[
				'On the same day',
				'Each lesson ends with a new situation. See if you can explain it without the model.'
			],
			[
				'A few weeks later',
				'Ask yourself the same few questions again, and answer from memory. That’s harder than recognizing the right answer, and it’s what makes it stick. Flashcards, such as Anki’s, are a good way to have the questions come back.'
			],
			[
				'At the end of a unit',
				'Explain it to somebody, or draw it on paper. Then compare it with the model, part by part. Whatever you left out is worth another look.'
			]
		] as [string, string][],
		shape:
			'All the lessons follow the same path. You recall what you already know and make a guess. Then you turn the thing yourself, put the rule into words, and see what happens when something breaks. At the end you check it on your own car, and see how sure all of it is. There are no points and no streaks.'
	}
};
