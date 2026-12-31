import type { Lesson } from '../types';
import { figure } from './gas';
import { model } from './parts';

const lesson: Lesson = {
	goal: 'At the end you know what the EGR does, what clogs it, and what’s worth checking on a Prius.',
	steps: [
		{
			id: 'remember',
			blocks: [
				{ text: 'Two questions to warm up. If nothing comes to mind, look at the answer.' },
				{
					ask: 'What does a petrol engine’s cylinder need for a burn?',
					answer:
						'Air, petrol, and a spark. What leaves through the exhaust has hardly any oxygen left, so it can’t burn again.'
				},
				{
					ask: 'What does the throttle do when you barely press the pedal?',
					answer:
						'It nearly closes, so that little air gets in. The engine then sucks like you do through a pinched straw. That takes effort too, and so petrol.'
				}
			]
		},
		{
			id: 'predict',
			blocks: [
				{
					guess: {
						question:
							'A Prius’ engine sometimes breathes in some of its own exhaust. What do you think that’s good for?',
						options: [
							'The petrol left in it burns too',
							'The burn gets cooler, and the engine sucks more easily',
							'The engine warms up sooner'
						],
						right: 1,
						replies: {
							right: 'All right, let’s see what happens in the cylinder.',
							wrong: 'All right. Let’s see what happens in the cylinder, and find out.'
						}
					}
				}
			]
		},
		{
			id: 'turn',
			name: 'Follow it',
			blocks: [
				{
					text: 'EGR stands for exhaust gas recirculation. It’s only a few parts: from the exhaust an **EGR cooler**, then the **EGR valve**, a pipe, and thin ways in the **intake manifold**.'
				},
				{
					model: model({
						label: 'The EGR’s parts from the exhaust to the intake manifold.',
						names: ['All of it', 'EGR cooler', 'EGR valve', 'Intake manifold'],
						says: [
							'The exhaust is on the right, the black plastic intake manifold on the left. The gas goes back between them.',
							'Cut open. The gas goes through flat tubes with fins, and the engine’s coolant flows between the tubes.',
							'Cut open. A step motor turns, and pushes the disc off its seat. Move the slider to open it.',
							'Here the gas is shared out: in two, and in two again, so that all four cylinders get the same. The newer manifold is like this.'
						],
						move: 'EGR valve',
						ends: ['shut', 'open']
					})
				},
				{ text: 'Now run the engine. Make it work, cool it down, and then clog it a little.' },
				{
					figure: figure({
						unit: 'percent exhaust gas in the cylinder',
						sliders: ['How hard the engine works', 'Coolant', 'Clogged'],
						cases: ['Cold start', 'Idling', 'Easy cruising', 'Uphill', 'Uphill, with soot'],
						cold: '**The valve is shut.** In a cold engine, exhaust gas would make the burn stumble, so it warms up first.',
						idle: '**The valve is shut.** Idling takes so little mixture that exhaust gas would make the engine shake.',
						light:
							'**The valve opens.** Exhaust gas fills up the room, so the engine doesn’t have to suck as hard.',
						hard: '**Open.** The cooled gas holds back the heat of the burn, so the engine doesn’t knock, and the spark can come at the best moment.',
						some: '**It has to open farther** to get the same gas past the soot. You feel nothing of this while driving yet.',
						clogged:
							'**Open for nothing**: hardly any gas gets through. The burn is hotter, and the engine knocks more easily.',
						note: 'A simplified picture. The 15% is from Toyota’s paper, and what’s between is our estimate. The real gas is much faster.'
					})
				},
				{ film: 'egr', caption: 'The same as a film, in a minute.' }
			]
		},
		{
			id: 'rule',
			name: 'What’s it good for?',
			blocks: [
				{
					list: [
						'**A cooler burn.** Exhaust gas doesn’t burn anymore, and only takes up some of the heat. So the engine knocks less, and the spark can come when it’s worth the most.',
						'**Easier breathing.** At light throttle the exhaust gas takes up room, so the throttle can open farther. The straw again: now you don’t pinch it as much.',
						'**A cooler exhaust.** On the motorway, many engines cool themselves with extra petrol to save their catalyst. This one doesn’t need that, since the gas let back in does it.'
					]
				},
				{
					text: 'It goes through the cooler first, since hot gas would heat the mixture, and that makes an engine knock more. Cold gas also takes less room, so more of it fits in.'
				},
				{
					text: 'In a Prius it’s worth extra, because its engine runs an **Atkinson cycle**: it shuts the intake valve late, and lets some air back out. That’s thrifty but weaker, so it has to work harder for the same speed. That’s when the EGR helps. Toyota says that it makes the engine 1.7 percent more efficient, on top of what the Atkinson cycle brings.'
				},
				{
					ask: 'Is that standard, or special?',
					answer:
						'Both. Many ordinary petrol engines do it without a valve of its own: for a moment the intake and exhaust valves are open together, and some gas stays inside. But that gas is hot, so it doesn’t help when the engine works hard. Cooled EGR was still rare in petrol engines in 2009, and more and more new ones have it. Diesels have had it for long, mostly against nitrogen oxides, and far more soot goes through theirs.'
				}
			]
		},
		{
			id: 'break',
			name: 'And when it clogs?',
			blocks: [
				{
					list: [
						'**With what?** Soot, and the little oil and water that go around in any engine. Many short, cold trips add to it: moisture settles, and soot sticks to it.',
						'**Where?** In the thin ways of the EGR cooler, at the valve, and in the small openings of the intake manifold.',
						'**Why this engine?** It takes the gas in front of the catalyst, where it’s dirtier. The fourth Prius, from 2016, takes it from behind, and has far fewer complaints.'
					]
				},
				{
					ask: 'How would you notice?',
					answer:
						'A rough, shaky cold start. Jerks when you accelerate gently. Or the engine light: P0401 means that too little exhaust gas gets back, and P0300 to P0304 that a cylinder misfires. But a spark plug, an ignition coil, or the head gasket can cause the same, so this alone doesn’t tell what’s wrong.'
				},
				{
					ask: 'Is this really what ruins the head gasket?',
					answer:
						'We don’t know. Head gaskets are a known trouble of the third Prius’ engine, and many suspect a clogged EGR: with less gas, or not the same in each cylinder, the burn is hotter and less even. That sounds logical, but **there’s no proof**. An American hybrid workshop writes that on most of the cars with a bad gasket the EGR wasn’t very clogged, and that they blame the old gasket itself. Toyota has redesigned it more than once since.'
				}
			]
		},
		{
			id: 'check',
			blocks: [
				{
					list: [
						'**Measure before anyone takes it apart.** While you drive, the car tests by itself how much gas gets through. Better OBD apps show it as “Mode 6”. Owners report 20 to 22 kPa after cleaning, and far less when it’s clogged. The P0401 code only comes at about 1 kPa, so the light is very late.',
						'**Look at the coolant now and then**, on the tank, with a cold engine. If it drops and you can’t see where it goes, don’t wait, and show it to a mechanic.',
						'**The intake manifold** can come off and be cleaned at home, if you’re used to such work: about an afternoon. It’s worth it, since the test can’t see its four small openings one by one.',
						'**The EGR cooler and the valve** are a bigger job: the coolant has to come out, there’s little room, and the bolts are hard to reach. That’s better left to a workshop that knows hybrids.'
					]
				},
				{
					text: 'At how many km? We found no official number. Hybrid workshops tend to suggest it at 80,000 to 120,000 km for the first time, and others only touch it when something’s wrong.'
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**Published by Toyota**: what the EGR is for in this engine, why it’s cooled, the 15%, and the 1.7%. Also that on the Prius v, as the Plus is called in America, misfires while the EGR works are fixed with a new intake manifold.',
						'**What owners and mechanics report**: what clogs it and where, the 20 to 22 kPa, the km, and how hard each job is.',
						'**Likely**: a Plus built since late 2014 has the revised pistons, piston rings, intake manifold, and head gasket. The parts catalog lists those for it. The EGR cooler stayed as it was.',
						'**Not proven**: that the EGR ruins the head gasket, and that cleaning prevents it.',
						'**Our estimates**: the sizes inside the valve, where exactly the ways lie in the manifold, and what’s between the known numbers in the picture.'
					]
				}
			]
		},
		{
			id: 'keep',
			blocks: [
				{
					ask: 'A new case: a January morning, two km to the kindergarten, and you switch off. Did the EGR work?',
					answer:
						'Almost certainly not. The engine was cold all the way, and the valve shut. But moisture settled, and had no time to dry.'
				},
				{
					cards: [
						{
							ask: 'What does the EGR lead back, and why is that good for the engine?',
							answer:
								'Cooled exhaust gas. It makes the burn cooler, so the engine doesn’t knock, and it breathes more easily.'
						},
						{
							ask: 'When is the EGR valve shut?',
							answer: 'While the engine is cold, and when it idles.'
						},
						{
							ask: 'What does the code P0401 mean?',
							answer:
								'That too little exhaust gas gets back into the engine. It doesn’t say whether the cooler, the valve, or the manifold is why.'
						}
					]
				}
			]
		}
	]
};
export default lesson;
