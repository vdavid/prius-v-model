/** The lab: its front page, and its four views. */
export default {
	title: 'Lab',
	lead: 'Here you can play with the tests that we run on the 3D model. We use them to find faults in the model, so when something leaks here, it’s most likely our mistake, and the real car is fine.',
	older: (day: string) =>
		`The model has changed since some of these tests ran. The oldest result is from ${day}. Rain and Fluids tell you which ones are affected.`,
	views: {
		rain: 'Pour rain or a hose over the car, open one of its doors, and follow the water into the door and out at the bottom.',
		fluids:
			'Fill one of the car’s loops, watch where the fluid goes, and see what happens when a hose comes off.',
		open: 'Move the doors, windows, seats, and wheels, and see where the parts of our model bump into each other.',
		balance:
			'Put people and luggage into the car, and see how much each axle has to carry. Or let go of the tailgate.'
	},
	elsewhere: 'More like this',
	more: [
		{
			path: '/course/generator',
			name: 'The power split in slow motion',
			text: 'A lesson with gears that you turn yourself.'
		},
		{
			path: '/films',
			name: 'Films from the same tests',
			text: 'For example, one cylinder over two turns of the engine.'
		}
	],

	// Around each view
	live: 'Live, simplified.',
	recorded: 'Recorded.',
	car: (view: string) => `The car: ${view}`,
	failed: 'The car didn’t load. The connection may have dropped.',
	again: 'Try again',
	loading: (percent: number) => `Loading the car, ${percent}%`,
	oldWalls: (day: string) =>
		`This test ran on ${day}. The model has changed since, so some walls may be somewhere else today.`,
	fullTest: 'What the full test found',
	through: 'See through the body',
	/** The right one of two parts that share a name. */
	right: (name: string) => `${name}, on the right`,

	rain: {
		without:
			'Your browser computes this by the same rules as our own rain test. It leaves out the wind once water has landed, drops that cling to an overhang, and very thin gaps.',
		busy: 'Working out where the water can go',
		scenes: {
			car: {
				name: 'Whole car',
				say: 'Here the car is built from cubes of 8 mm. Real seals and joints are finer than that, so more water gets in here than would into a real car.'
			},
			'front-door-slot': {
				name: 'Inside the door',
				say: 'Rain that runs down the window gets past the seal and into the door. That’s normal, and the inside of a door is made to get wet. A plastic film behind the lining keeps the cabin dry, and slots along the bottom edge let the water out.'
			},
			cowl: {
				name: 'Under the wipers',
				say: 'Water from the windshield lands in a tray below the wipers. In the real car, it runs out at both ends. We haven’t drawn those drains yet, so here the tray fills up.'
			},
			tailgate: {
				name: 'Tailgate',
				say: 'Some rain gets into the tailgate, too. It leaves through holes in the bottom edge.'
			}
		} as Record<string, { name: string; say: string }>,
		lids: {
			fl: 'Driver’s door',
			fr: 'Passenger’s door',
			rl: 'Rear left door',
			rr: 'Rear right door',
			hood: 'Hood',
			tailgate: 'Tailgate'
		} as Record<string, string>,
		winds: ['From ahead', 'From behind', 'From the left', 'From the right'],
		/** From the weakest up. */
		strengths: ['drizzle', 'rain', 'heavy rain', 'downpour', 'cloudburst'],
		missing: 'This test hasn’t run yet, so there’s no water to show for now.',
		water: 'Water',
		rain: 'Rain',
		glass: 'Water down the window',
		much: 'How much rain',
		perSecond: (ml: number) => `${ml} ml a second`,
		perHour: (mm: number, strength: string) => `${mm} mm an hour, ${strength}`,
		wind: 'Wind',
		hose: 'Use a hose',
		hoseMove: 'Tap another place to move the hose there.',
		hoseStart: 'Tap the car where you want the water to go.',
		open: 'Open something',
		openNote: 'We don’t follow the rain that lands on the outer half of an open door.',
		look: 'Look inside',
		cut: 'Cut the car open',
		cutAt: 'Where the cut is',
		time: 'Speed',
		faster: (times: number) => (times === 1 ? 'as in real life' : `${times} times faster`),
		slow: (times: string) => `, but this computer only manages ${times}`,
		now: 'Where the water is now',
		landed: 'Has fallen so far',
		still: 'Still on or in the car',
		gone: 'Has run off',
		wet: 'Got to where it should be dry',
		crowded: 'This is as much water as we can follow at once, so it has stopped raining.',
		fault:
			'We know about this fault in our model: even with everything closed, some water gets to the rear of the cabin through gaps at the edge of the roof.',
		dry: 'Dry the car',
		found:
			'We recorded this from our own test with the car closed. Each line is either a fault of our model, or a drain that we haven’t drawn yet.',
		show: 'Show them on the car',
		into: (where: string) => `Water gets in ${where}`,
		gap: (mm: string, parts: string) => `Through a gap of ${mm} mm between two parts: ${parts}`,
		stands: (much: string, mm: number) => `${much} of water stays here, ${mm} mm deep`,
		on: (parts: string) => `On ${parts}`,
		/** The places in docs/rain.md that water gets to. */
		wheres: { 'above the engine': 'above the engine' } as Record<string, string>
	},

	fluids: {
		without:
			'Your browser computes this inside the spaces that our leak test found in the model. It leaves out the pressure of the pump, how narrow the pipes are, and caps that would hold the fluid back.',
		busy: 'Filling the spaces with little cubes',
		loops: {
			'engine-coolant': {
				name: 'Engine coolant',
				say: 'The coolant carries the engine’s heat to the radiator and to the heater. While the engine is cold, it also picks up heat from the exhaust.'
			},
			'hybrid-coolant': {
				name: 'Hybrid coolant',
				say: 'The inverter and the electric motors have a loop of their own, with their own pump and radiator, because they have to stay cooler than the engine.'
			},
			'engine-oil': {
				name: 'Engine oil',
				say: 'You see only the channels where the pump keeps the oil under pressure: from the strainer through the filter, and up into the block and the head. We don’t show the oil that lies in the pan.'
			},
			'brake-lines': {
				name: 'Brake fluid',
				say: 'It goes from the booster under the hood to all four wheels. The pipes are drawn thicker than they are, so that you can follow them.'
			},
			'washer-fluid': {
				name: 'Washer fluid',
				say: 'One tank serves both the windshield and the rear window. At its bottom there’s a separate pump for each. The rear window’s water travels about 6 meters, through the whole car.'
			},
			'intake-air': {
				name: 'Intake air',
				say: 'The engine sucks air in through the opening behind the grille. The air passes the filter and the throttle, and then goes to the four cylinders.'
			},
			exhaust: {
				name: 'Exhaust',
				say: 'The engine pushes the burned gas out of the four cylinders, through both catalysts and the silencers, to the tailpipe.'
			},
			'battery-air': {
				name: 'Battery air',
				say: 'The hybrid battery sits between the front seats. A fan under the right one draws air from the cabin and blows it between the cells to cool them.'
			}
		} as Record<string, { name: string; say: string }>,
		missing: 'This test hasn’t run yet, so there’s nothing to fill for now.',
		filling: 'Filling up',
		flowing: 'Flowing',
		full: 'Full',
		reached: (percent: number, part: string) => `${percent}%. It has just reached: ${part}`,
		start: 'the start',
		all: 'It has reached every part.',
		fillAgain: 'Fill it again',
		off: (part: string) => `You took this off: ${part}`,
		sucked:
			'Now the engine sucks in air through the hole (orange), and the parts before the hole get none.',
		blown: 'Now the gas escapes through the hole, and the parts after it get none.',
		/** The places that the test looks for. In English they have the test's own names, but for these. */
		places: {
			'first can': 'first catalyst',
			'second can': 'second catalyst'
		} as Record<string, string>,
		without2: (parts: string) => `These get none: ${parts}.`,
		andMore: (n: number) => `${n} more`,
		back: 'Put it back',
		out: 'Has run out so far',
		outAll: 'Will run out in total',
		stays: 'Will stay in, because it’s lower than the hole',
		falls:
			'Here the fluid falls straight to the ground. In the real car, other parts would be in the way.',
		backFill: 'Put it back and fill it again',
		take: 'Take a hose or a part off',
		takeGas: 'Take a pipe off',
		around: 'Show the parts around it',
		recorded: 'Recorded.',
		holds: (ours: string, toyota: string) =>
			`In our model, this loop holds ${ours} l${toyota ? `. Toyota says ${toyota}` : ''}.`,
		leaks: (n: number) =>
			n === 0
				? 'We found no leaks.'
				: n === 1
					? 'It leaks at one place in our model, and we still have to fix that:'
					: `It leaks at ${n} places in our model, and we still have to fix them:`,
		slit: (mm: string) => `A gap of ${mm} mm`,
		at: (parts: string) => `Between ${parts}`,
		washers: {
			without:
				'Your browser computes how fast the water flows, from the length and width of our hoses, their heights, and the pump’s pressure. It also computes where the jets land on the glass. How the drops spread, stick, and run down is only drawn, and so is the hoses’ thickness when you look from afar.',
			wash: { front: 'Wash the windshield', rear: 'Wash the rear window' },
			hint: 'Tap a button, or hold it to keep the pump running.',
			coming: 'The water is on its way',
			reached: (percent: number, part: string) => `${percent}%. It’s in this part now: ${part}`,
			spraying: {
				front: 'It sprays onto the windshield',
				rear: 'It sprays onto the rear window'
			},
			rate: (ml: number) => `About ${ml} ml a second.`,
			leaking: 'It runs out before the glass',
			nothing: (part: string) => `Nothing gets past the place where this was: ${part}`,
			empty: 'The tank is empty',
			ready: 'Ready to wash',
			start: 'The tank is full, and the hoses are still empty.',
			held: 'The valve under the hood keeps the water in the hoses, so the next jet comes almost at once.',
			back: 'The rear hose has no valve in our model, so its water runs back to the tank until it stands equally high in both.',
			used: 'Used so far',
			left: 'Left in the tank',
			refill: 'Fill the tank',
			dry: 'Dry the windows',
			first: 'Put that part back before you wash: the tank can’t feed the pumps without it.',
			take: { tank: 'At the tank', front: 'To the windshield', rear: 'To the rear window' },
			side: { right: 'right', left: 'left' },
			why: 'Why two pumps?',
			whyText:
				'So that each button brings water only to its own window. That’s one of the two usual ways. Many other cars have a single pump that can turn both ways, and valves that pick the hose. We’re sure about this, because a big maker of pumps sells both kinds.',
			sure: 'How sure are we?',
			sureText:
				'Shops say that pumps like the rear one move about 2 liters a minute, so we count with that for both. We guessed the pump’s pressure, how wide the hoses and the nozzles are inside, and how far a jet fans out. The valve is in Toyota’s drawings, and that it holds the water back is likely. The nozzles’ aim is our guess too: about a third of the passenger’s jet lands beyond that wiper’s reach.',
			tank: 'Toyota’s Japanese manual is quoted with 4.5 liters for this tank, so ours is too small.',
			blocked: (mm: number) =>
				`In our model, the hood’s rear edge is in the way of the front jets, ${mm} mm from the nozzles. That’s our mistake. Here the water goes through it.`
		}
	},

	open: {
		without:
			'You move the car live. Where the parts touch comes from our own test, which measured a few positions along the way. You see the result for the nearest one. Parts that already touch at rest aren’t listed.',
		moves: {
			'front-door-turn': { name: 'Front doors', ends: ['shut', 'open'] },
			'rear-door-turn': { name: 'Rear doors', ends: ['shut', 'open'] },
			'front-door-window-turn': { name: 'Front windows', ends: ['up', 'down'] },
			'rear-door-window-turn': { name: 'Rear windows', ends: ['up', 'down'] },
			'hood-turn': { name: 'Hood', ends: ['shut', 'open'] },
			'tailgate-turn': { name: 'Tailgate', ends: ['shut', 'open'] },
			'steering-wheel-turn': { name: 'Steering', ends: ['all the way right', 'all the way left'] },
			'front-lower-arm-swing': { name: 'Front wheels', ends: ['hanging', 'pushed up'] },
			'rear-axle-arm-swing': { name: 'Rear wheels', ends: ['hanging', 'pushed up'] },
			'front-seat-left-slide': { name: 'Driver’s seat, sliding', ends: ['back', 'forward'] },
			'front-seat-left-recline': { name: 'Driver’s backrest', ends: ['flat', 'forward'] },
			'middle-seat-left-slide': { name: 'Middle row, sliding', ends: ['back', 'forward'] },
			'middle-seat-left-fold': { name: 'Middle row, folding', ends: ['up', 'folded'] },
			'third-seat-left-fold': { name: 'Back row, folding', ends: ['up', 'folded'] }
		} as Record<string, { name: string; ends: [string, string] }>,
		untested: 'You can move this one, but we haven’t tested yet what it touches.',
		none: 'Nothing bumps into anything here',
		pairs: (n: number) =>
			n === 1
				? 'Two parts run into each other here'
				: `${n} pairs of parts run into each other here`,
		deep: (mm: string) => `${mm} mm into each other`,
		measured: (day: string, at: string, poses: number, pairs: number) =>
			`We measured this on ${day} at ${at}, one of ${poses} positions. ${
				pairs
					? `Over the whole way, ${pairs === 1 ? 'one pair touches' : `${pairs} pairs touch`}.`
					: 'Nothing touches over the whole way.'
			} Where parts do, that’s a fault of our model: the real ones bend out of the way, or are a bit smaller.`
	},

	balance: {
		without:
			'We compute this from the car’s published weight, and from the springs and struts in our balance test. It leaves out how the car leans sideways, how the tires give, and where exactly each person’s weight is.',
		none: 'We couldn’t read the results of the balance test this time, so there’s nothing to weigh for now.',
		who: 'Who’s in the car?',
		seats: {
			driver: 'Driver',
			front: 'Front passenger',
			left: 'Middle left',
			center: 'Middle center',
			right: 'Middle right',
			'back-left': 'Back left',
			'back-right': 'Back right'
		} as Record<string, string>,
		each: 'Weight of each person',
		trunk: 'In the trunk',
		roof: 'On the roof',
		carries: 'What the axles carry',
		rear: 'Rear axle',
		front: 'Front axle',
		same: 'sits as high as when empty',
		sinks: (mm: number) => `sits ${mm} mm lower than when empty`,
		rises: (mm: number) => `sits ${mm} mm higher than when empty`,
		whole: 'The whole car',
		share: 'Share of the front wheels',
		high: 'Center of gravity, above the ground',
		over: {
			car: (kg: number) => `The car is ${kg} kg heavier than it’s allowed to be.`,
			front: (kg: number) => `The front axle carries ${kg} kg more than it’s allowed to.`,
			rear: (kg: number) => `The rear axle carries ${kg} kg more than it’s allowed to.`
		},
		may: (car: string, axle: string) =>
			`The loaded car may weigh up to ${car} kg, and each axle may carry up to ${axle} kg.`,
		dot: 'The bright dot is the car’s center of gravity.',
		gate: 'The tailgate',
		openIt: 'Open it',
		pulls: (kg: string) => `Its ${kg} kg pull it down with`,
		pushes: 'The two struts push it up with',
		up: 'If you let go here, it rises by itself.',
		down: 'If you let go here, it falls shut.',
		shut: 'It’s closed, and it stays closed.',
		let: 'Let go of it',
		hood: 'The hood',
		hoodSay: (kg: string, edge: string, rod: string) =>
			`The hood weighs ${kg} kg, and no struts help you with it. To lift it at its front edge, you need a force of ${edge} N, about as much as for a bag of ${Math.round(+edge / 9.81)} kg. When it’s open, a thin rod holds it up and carries about ${rod} kg.`
	}
};
