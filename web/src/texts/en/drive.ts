/**
 * The driving game. What comes up over the picture is short, since somebody drives meanwhile, but still a sentence. The cards at the end say what
 * happened, why, and what one can do.
 */
type Kid = [who: 0 | 1, text: string][];
type Place = { next: string; before: string; on: string; from: string };

export default {
	title: 'Drive',
	canvas: 'The car on a winding road at dusk',
	failed: 'The drive didn’t load',
	failedWhy: 'The connection may have dropped, or the site was updated a moment ago.',
	reload: 'Reload the page',
	loading: (percent: number) => `Getting the car ready, ${percent}%`,
	changing: 'You change the wheel, which takes a cold quarter of an hour',
	turning: 'Hats and mittens on, seat belts fastened',
	odometer: (km: string) => `Odometer ${km} km`,
	best: (km: string) => `Your longest ${km} km`,

	// The buttons above
	soundOn: 'Sound on',
	soundOff: 'Sound off',
	sound: 'Sound (M)',
	fromBehind: 'Look from behind',
	fromSeat: 'Look from the driver’s seat',
	view: 'View (C)',
	reverse: 'What the reversing camera sees',
	usual: 'Back to the usual view',
	usualTitle: 'Usual view (C, or a double click)',
	pause: 'Pause',
	goOn: 'Go on',
	pauseTitle: 'Pause (P)',
	help: 'All controls',
	helpTitle: 'All controls (?)',

	// The car's numbers
	helps: {
		abs: 'The ABS keeps your wheels from locking',
		stability: 'The stability control is catching a slide'
	},
	noStability: 'Stability control is off',
	dash: 'Speed, power, and consumption',
	limit: (kmh: number) => `Speed limit: ${kmh} km/h`,
	limitFast: (kmh: number) => `Speed limit: ${kmh} km/h. You’re going faster.`,
	backward: 'in reverse',
	engineHeat: 'Engine temperature',
	average: 'Average so far',
	now: 'Now',
	engine: 'Engine',
	estimates:
		'These are estimates. We work them out from a model of the engine, both electric motors, and the battery, and we check them against what owners of this car write down.',
	energy: {
		standing: 'Standing still',
		electric: 'Driving on battery',
		engine: 'Engine drives',
		'engine-charging': 'Engine drives and charges',
		both: 'Engine and battery drive',
		braking: 'Braking charges battery',
		coasting: 'Rolling along',
		'coasting-charging': 'Rolling charges battery',
		'warming-up': 'Engine is warming up',
		'standing-charging': 'Engine charges battery'
	},
	display: 'The car’s own display',
	nextPage: 'Next page',
	tripPage: 'Total or trip',

	// What comes up while one drives
	astray: {
		there: 'This isn’t the way to the preschool, but it’s nice here.',
		back: 'This isn’t the way home, but it’s nice here.'
	},
	takeBack: 'Take me back',
	parks: {
		further: 'Almost there! Go a bit further.',
		back: 'Almost there! Back up a bit.',
		left: 'Almost there! Go a bit more to the left.',
		right: 'Almost there! Go a bit more to the right.',
		straighter: 'Almost there! Stand a bit straighter.'
	},
	leaves: {
		back: 'Hold the brake to back out of your spot.',
		turn: 'Now turn around, and follow the green arrows.'
	},
	pushedMotorway: 'You’re too slow for the motorway.',
	pushedMotorwayDo: (limit: number) =>
		`Others come up fast behind you. You can go up to ${limit} here.`,
	pushed: 'Someone behind you wants to get home, too.',
	pushedDo: (limit: number) => `You can go up to ${limit} here.`,
	toRoad: 'Back to the road',
	steer: 'Slide to steer',
	brake: 'Brake',
	gas: 'Gas',
	hold: 'Hold to go',
	police: {
		pass: ['There’s a police car behind you.', 'Keep to the right, and it’ll pass you.'],
		stop: ['The police want to talk to you.', 'Slow down, and stop at the side of the road.'],
		gone: ['The police got another call and turned off.', 'You were lucky, so take it easy now.']
	},
	policeTalk: (kmh: number, limit: number) => [
		`“Good evening! You were going ${kmh}, and the limit here is ${limit}.`,
		'There are elk about tonight, so please take it easy. Have a nice drive!”'
	],
	wheels: ['front left', 'front right', 'rear left', 'rear right'],
	tire: {
		flat: (wheel: string) => `Your ${wheel} tire is flat.`,
		hedgehog: (wheel: string) => `A hedgehog has punctured your ${wheel} tire.`,
		hedgehogMore:
			'It isn’t hurt, only offended. In real life it would be asleep in winter, and it couldn’t puncture a tire.',
		nails: (wheel: string) => `Nails from the roadworks have punctured your ${wheel} tire.`,
		plank: (wheel: string) => `A broken plank from the roadworks has punctured your ${wheel} tire.`,
		todo: 'You can go on slowly, or stop and change it.',
		put: 'Put the spare on',
		stop: 'Stop the car first',
		fast: 'You’re too fast for the spare wheel.',
		fastMore: (kmh: number) => `It’s only made for up to ${kmh} km/h.`,
		spare: 'You’re on the spare wheel now.',
		spareMore: (kmh: number) =>
			`It’s narrow and grips less, so don’t go faster than ${kmh} km/h. There isn’t a second one.`
	},

	// The start, the preschool, and a pause
	trip: 'Time to pick up the kids',
	tripText: 'Drive to the preschool and bring the kids home, on as little fuel as you can.',
	free: 'Out into the evening',
	freeText: 'This road never ends. See how far you get, on as little fuel as you can.',
	keyGas: 'gas',
	keyBrake: 'brake',
	keySteer: 'steer',
	drive: 'Drive',
	toFree: 'Free drive',
	toTrip: 'Drive to the preschool',
	late: 'Sorry we’re late!',
	lateText:
		'The preschool had already closed, but somebody waited with the kids, and they got an extra banana.',
	there: 'There they are!',
	thereText: 'Both kids are in their seats, and their belts are fastened.',
	thereFuel: (liters: string, per100: string) =>
		`Getting here took ${liters} l of fuel, which is ${per100} l/100 km.`,
	driveHome: 'Drive home',
	paused: 'Paused',
	driveOn: 'Drive on',

	// The end
	ends: {
		car: 'You hit another car',
		lorry: 'You hit a truck',
		tractor: 'You hit the slow one ahead of you',
		truck: 'You hit a parked truck',
		board: 'You drove into the roadworks',
		digger: 'You hit a digger',
		elk: 'You hit an elk',
		police: 'You hit a police car, of all cars',
		tree: 'You hit a tree',
		rock: 'You hit a boulder that the ice age left here',
		house: 'You drove into somebody’s house',
		bales: 'You drove into hay, so at least it was soft',
		rail: 'You hit the railing, and it held',
		wall: 'You hit a concrete wall, and it held',
		river: 'You ended up in the river, and it’s cold',
		roll: 'The car has rolled over',
		stuck: 'You’re stuck in deep snow',
		flat: 'That was your second flat tire'
	},
	fine: 'Everyone’s fine.',
	more: 'Read more',
	less: 'Read less',
	around: 'Drag the picture to look around the car.',
	fineHedgehog: 'Everyone’s fine, and so is the hedgehog.',
	oneSpare: 'The car has only one spare wheel, so it can’t go any farther.',
	mended:
		'The car is as good as new, and you can go on. The fuel that you’ve used so far still counts.',
	drove: (km: string) => `You drove ${km} km.`,
	droveOn: (km: string, per100: string) => `You drove ${km} km, and used about ${per100} l/100 km.`,
	record: 'That’s your longest drive so far!',
	again: 'Drive again',

	airbags: {
		none: 'The airbags didn’t open.',
		both: 'The airbags opened in front of you and beside you.',
		front: (kmh: number, needs: number) =>
			`The front airbags opened. For the car, this was like driving into a wall at ${kmh} km/h, and they open from about ${needs} km/h.`,
		left: 'The airbags on the left opened: one in the seat, and one above the windows.',
		right: 'The airbags on the right opened: one in the seat, and one above the windows.',
		unlocked:
			'The doors are unlocked now, and the hazard lights are on, so that help can find you.',
		facts: {
			front: [
				'Each of them was full in about 30 milliseconds. A blink of your eye takes three times as long.',
				'They let their gas out through holes in the back right away. That’s why you sink into them like into a cushion, and don’t bounce off.',
				'The passenger’s airbag seems to open even if nobody sits there. The manual mentions no scale in the seat, only a switch that you turn with the key.',
				'The seat belts worked first. They pulled themselves tight, and the airbags only helped them.',
				'One of them is below the steering wheel, at your knees. It keeps you from sliding forward under the belt.'
			],
			side: [
				'There’s only a hand’s width between you and the door, so these fill up in half the time that the front ones need.',
				'The one above the windows reaches back past the third row. It has no holes, so it stays full for longer.',
				'The side airbag is built into the backrest, so it’s beside you wherever you slide the seat. That’s why seat covers need an opening there.'
			],
			roll: [
				'Going by its manual, this car has no sensor for rolling over. The airbags opened because the ground hit the car from the side.'
			]
		},
		behind:
			'When something hits the car from behind, they stay closed, because the seat and the headrest catch you.',
		rolled:
			'Rolling over alone doesn’t open them in this car. Your seat belt is what holds you then.',
		light: (lost: number, needs: number) =>
			`The hit was too light for them. They open when a crash is about as hard as driving into a wall at ${needs} km/h, and yours only cost you ${lost} km/h. In a small bump like that, your seat belt protects you better on its own.`,
		beside: (kmh: number) =>
			`The hit was too light for them. From the side, they open when it’s about as hard as another car driving into your door at ${kmh} km/h.`
	},

	// The trip's bar
	way: {
		label: 'The trip',
		waits: 'At the preschool',
		there: 'Preschool',
		back: 'Home',
		at: ' at',
		closes: (time: string) => `closes at ${time}`,
		closed: (time: string) => `closed at ${time}`,
		next: (place: string, far: string) => `${place} in ${far}`,
		mark: 'park on the green mark',
		score:
			'Your points so far, out of 100: you get 50 for driving there and back, and up to 50 for using little fuel',
		progress: 'The way there and back'
	},
	/** What turns inside the car, in its corner. */
	machine: {
		label: 'What turns inside the car',
		show: 'Show what turns inside',
		hide: 'Hide what turns inside',
		row: 'What turns inside',
		shown: 'shown',
		hidden: 'hidden',
		slower: (times: number) => `Slowed down ${times} times`,
		rpm: (n: string) => `${n} rpm`,
		engine: 'Engine',
		generator: 'Generator',
		motor: 'Motor',
		gives: (kw: string) => `gives ${kw}`,
		noFuel: 'turns without fuel',
		rests: 'rests',
		along: 'turns along',
		pushes: (kw: string) => `pushes with ${kw}`,
		makes: (kw: string) => `makes ${kw}`
	},
	/** What the stretches of the way are called: by themselves, and for a place on the way. */
	places: {
		driveway: {
			next: 'the driveway',
			before: 'before the driveway',
			on: 'in the driveway',
			from: 'the driveway'
		},
		street: {
			next: 'your street',
			before: 'before your street',
			on: 'on your street',
			from: 'your street'
		},
		village: {
			next: 'the village',
			before: 'before the village',
			on: 'in the village',
			from: 'the village'
		},
		country: {
			next: 'the country road',
			before: 'before the country road',
			on: 'on the country road',
			from: 'the country road'
		},
		bridge: {
			next: 'the bridge',
			before: 'before the bridge',
			on: 'on the bridge',
			from: 'the bridge'
		},
		ramp: { next: 'the ramp', before: 'before the ramp', on: 'on the ramp', from: 'the ramp' },
		motorway: {
			next: 'the motorway',
			before: 'before the motorway',
			on: 'on the motorway',
			from: 'the motorway'
		},
		local: {
			next: 'the preschool’s road',
			before: 'before the preschool’s road',
			on: 'on the preschool’s road',
			from: 'the preschool’s road'
		},
		school: {
			next: 'the preschool’s street',
			before: 'before the preschool’s street',
			on: 'on the preschool’s street',
			from: 'the preschool’s street'
		},
		yard: {
			next: 'the parking lot',
			before: 'before the parking lot',
			on: 'in the parking lot',
			from: 'the parking lot'
		}
	} as Record<string, Place>,
	resume: (from: string) => `Go on from ${from}`,

	// The tips at the end
	legs: { there: 'on the way there', back: 'on the way home' },
	atEnd: { there: 'when you got to the preschool', back: 'when you got home' },
	tips: {
		stop: (liters: string, where: string, from: number) =>
			`Your most expensive braking was ${where}: you braked from ${from} km/h to a stop, and that wasted ${liters} l. If you let go of the gas earlier, the car slows down by itself and saves that fuel.`,
		slow: (liters: string, where: string, from: number, to: number) =>
			`Your most expensive braking was ${where}: you braked from ${from} to ${to} km/h, and that wasted ${liters} l. If you let go of the gas earlier, the car slows down by itself and saves that fuel.`,
		brakes: (times: number, liters: string) =>
			`Besides your hardest braking, you braked ${times} more times, which wasted ${liters} l in all. Let go of the gas as soon as you see that you’ll have to slow down.`,
		speeding: (liters: string) =>
			`Driving faster than the limit cost you ${liters} l. The faster you go, the more fuel it takes to push the air out of the way.`,
		motorway: (kmh: number, liters: string) =>
			`At ${kmh} km/h on the motorway, you’d have saved ${liters} l and arrived about ten seconds later.`,
		battery: (liters: string) =>
			`The battery was emptier at the end than when you left. Charging it again takes about ${liters} l, so we count that, too. If you press the gas more gently, the car takes less out of the battery.`,
		creep: (liters: string) =>
			`Driving much slower than the others saves less than you’d think, because the heating and the lights run for longer. They took ${liters} l on this trip.`,
		cold: (liters: string) =>
			`Warming up the engine took ${liters} l, and you can’t avoid that. But if you do two errands in one trip, it only has to warm up once.`
	},
	home: {
		title: 'Everyone’s home',
		late: 'You were a bit late for the preschool, but they forgive you.',
		liters: 'liters',
		points: 'of 100 points',
		usual: 'What a Prius Plus usually takes on such a winter trip',
		usualValue: (per100: string) => `about ${per100}, our estimate`,
		bestBefore: 'Your best trip until now',
		best: 'Your best trip',
		thisOne: 'this one',
		there: 'To the preschool',
		back: 'Home, with the kids',
		where: 'Where the fuel went',
		shares: {
			air: 'Pushing the air aside',
			rolling: 'Rolling on cold tires',
			brakes: 'Braking',
			cold: 'Warming up the engine',
			heat: 'Heating the cabin',
			aside: 'Lights and fans',
			climbs: 'Driving uphill'
		},
		minutes: (n: number) => `${n} min`,
		next: 'What you could do next time',
		again: 'Drive again',
		free: 'Free drive',
		how: (way: number, points: number, most: number, all: string, usual: string) =>
			`How we count the points: you get ${way} for driving there and back. For your fuel, you got ${points} of ${most}. An average of ${all} l/100 km gives you all of those, and ${usual} gives you half.`,
		held: 'You held others up for a while, so you got a bit less.',
		estimates:
			'All the liters are estimates. If the battery is emptier than when you left, we count that as fuel, too.'
	},

	// Behind the “?”
	controls: 'Controls',
	close: 'Close',
	rows: {
		look: 'Look from',
		seat: 'the driver’s seat',
		behind: 'behind',
		lights: 'Lights',
		stability: 'Stability control',
		on: 'on',
		off: 'off',
		slides: 'off, so the car slides more easily',
		gear: 'Gear',
		b: 'B: slows down more when you let go of the gas, for long downhills',
		d: 'D: the usual one',
		display: 'The car’s display',
		large: 'large',
		small: 'in the car',
		picture: 'Picture',
		quality: {
			auto: 'automatic: sharp, as long as your device keeps up',
			high: 'always sharp, though it may stutter',
			low: 'less sharp, but smoother'
		},
		sound: 'Sound',
		talks: 'What the kids say',
		anew: 'starts a new drive',
		wipers: 'Front wipers',
		lever: {
			auto: 'automatic: they wipe when the glass is wet',
			slow: 'slow',
			fast: 'fast',
			off: 'off'
		},
		rear: 'Rear wiper',
		rears: { off: 'off', pauses: 'now and then', on: 'all the time' },
		washFront: 'Wash the windshield',
		tank: (percent: number) => `the washer tank is ${percent}% full`,
		washRear: 'Wash the rear window',
		far: 'the water needs a few seconds to get there'
	},
	lights: { off: 'off', position: 'position lights', low: 'low beams', high: 'high beams' },
	keysTitle: 'More keys',
	keys: [
		['W A S D', 'drive, like the arrows'],
		['Q E', 'turn signals'],
		['I', 'next page of the car’s display'],
		['O', 'total or trip on that display'],
		['P', 'pause'],
		['K', 'look back at the kids'],
		['F', 'change a flat tire'],
		['R', 'back to the road'],
		['Drag', 'look around, up to 5 km/h'],
		['Wheel', 'closer or further away'],
		['Shift Drag', 'move the view (or drag with the right button)']
	] as [string, string][],
	touch:
		'To steer, slide a finger anywhere on the picture. To drive in reverse, stop, and then press the brake once more and hold it. To look around the car, stop, take your foot off the pedals, and drag with one finger. Up to 5 km/h, two fingers move the view and zoom. A double tap brings the usual view back.',
	stuck:
		'If you’re off the road and can’t get back, wait for two seconds. Then a “Back to the road” button comes up.',
	notes:
		'A hedgehog or nails can puncture a tire. When that happens, stop and put on the spare wheel. You only have one. The liters are estimates, and they’re close to what owners of this car write down. The eco score on the car’s display is an estimate, too.',

	windows:
		'The road’s salt makes the windows gray. Once they’re dirty, a wash button comes up. Hold it, and the wipers follow by themselves. They don’t reach the corners, as in the real car.',
	/** The washers' button, and what comes up when the wipers can't help. */
	wash: {
		front: 'Front',
		rear: 'Rear',
		frontTitle: 'Wash the windshield (J)',
		rearTitle: 'Wash the rear window (U)',
		smears: 'The wipers only smear this dirt. It needs a wash.',
		dry: 'The glass is dry, and wiping it like that can scratch it.',
		empty: 'The washer tank is empty.'
	},

	/** 0 is the bigger one, on the right, and 1 the smaller one. The smaller one has the stone, and the bigger one the raisins. */
	kids: {
		in: [
			[0, 'You took ages. I made you a drawing. It’s a potato.'],
			[1, 'I have a stone in my pocket. It’s asleep.'],
			[0, 'We had soup. It was brown, but it was fine.']
		] as Kid,
		any: [
			[1, 'Are we there yet?'],
			[0, 'Do trees get bored?'],
			[1, 'My mitten ran away.'],
			[0, 'When I’m big, I’ll drive, and you can sit here.'],
			[1, 'I’m not tired. My eyes are only resting.'],
			[0, 'Is the car electric now? And now? And now?'],
			[1, 'I can see the moon. It’s following us.'],
			[0, 'I know a song. It has forty verses.']
		] as Kid,
		bridge: [
			[0, 'Do the fish know that we’re up here?'],
			[1, 'Hello, water!']
		] as Kid,
		motorway: [
			[1, 'That truck is very big. I’ll have that one.'],
			[0, 'Everybody’s in a hurry. Are they late for soup?']
		] as Kid,
		elk: [
			[1, 'Big cow!'],
			[0, 'That elk looked at me. We’re friends now.']
		] as Kid,
		police: [[1, 'Blue! Blue! Blue!']] as Kid,
		hedgehog: [
			[0, 'You should say sorry to it.'],
			[1, 'It’s only cross. I’m cross sometimes, too.']
		] as Kid,
		brakes: [
			[1, 'Whee! Again!'],
			[0, 'My raisins flew away.']
		] as Kid,
		slow: [[0, 'A snail just waved at us.']] as Kid,
		crash: [
			[0, 'Bump! Do it again!'],
			[1, 'We’re fine. But my stone woke up.']
		] as Kid,
		last: [
			[0, 'I can see our house! No, that’s a barn.'],
			[1, 'I’ll run in first. I’ve already started.']
		] as Kid,
		home: [
			[1, 'Can we do it again tomorrow?'],
			[0, 'That was good driving. You can have half of my raisin.']
		] as Kid
	},
	quote: (text: string) => `“${text}”`
};
