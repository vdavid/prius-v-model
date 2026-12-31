import type { Lesson } from '../types';
import { clogs } from './clogs';
import { heat, soot, straw } from './figures';
import { where } from './where';

const lesson: Lesson = {
	goal: 'The EGR is a small detour on the engine: it takes some of the exhaust gas back in. See where it is in your car, what it’s for, and when it needs you.',
	steps: [
		{
			id: 'where',
			name: 'Where is it, and what connects to what?',
			blocks: [
				{
					journey: where(
						'A Prius Plus with its engine and the EGR.',
						['exhaust', 'EGR cooler', 'EGR valve', 'pipe', 'intake manifold', '4 cylinders'],
						[
							{
								name: 'Here’s the EGR',
								text: 'In front, under the hood, beside the engine. Scroll, and we’ll go there step by step. Drag the picture to turn it.',
								tags: ['EGR']
							},
							{
								name: 'Open the hood',
								text: 'This is what you see when you stand in front of the car. The engine is under the silver cover, the black box before it is the air filter’s, and on the right is the inverter. You can hardly see any of the EGR from here.',
								tags: ['Engine cover', 'Air filter box', 'Inverter']
							},
							{
								name: 'It hides behind them',
								text: 'Take the cover and the air filter off in your mind. There’s the EGR, in violet: at the engine’s end, on the inverter’s side, reaching back below the windshield. That’s why it’s so hard to get at.',
								tags: ['EGR', 'Engine', 'Inverter']
							},
							{
								name: 'The front breathes in',
								text: 'To see what the EGR links, look at how the engine breathes. Air (painted blue here) comes from outside, goes through the filter, and the **intake manifold** splits it in four, so that each cylinder gets some.',
								tags: ['Air', 'Air filter', '4 cylinders']
							},
							{
								name: 'The back breathes out',
								text: 'In the cylinders, the petrol burns with the air. What’s left is **exhaust gas** (orange). It leaves at the back of the engine, and goes all the way below the car to the tailpipe. Two separate ways: in at the front, out at the back.',
								tags: ['In', 'It burns here', 'Out']
							},
							{
								name: 'The EGR links the two',
								text: 'Most of the gas leaves at the back. But a little turns off, goes around the engine’s end, and gets back into the intake manifold in front. **That’s the EGR**, short for exhaust gas recirculation.',
								tags: ['Intake manifold', 'EGR', 'Exhaust']
							},
							{
								name: '1. It takes the gas from here',
								text: 'The pipes from the four cylinders meet behind the engine, and a thinner pipe branches off there. That’s still in front of the catalyst, so the gas is dirty.',
								tags: ['4 cylinders', 'Branch on the exhaust', 'EGR cooler']
							},
							{
								name: '2. The cooler cools it',
								text: 'A long metal box with thin ways inside. The gas goes through them, and the engine’s coolant around them. It has to, since hot gas would heat the fresh air too, and that makes an engine knock more easily.',
								tags: ['Exhaust', 'EGR cooler', 'EGR valve']
							},
							{
								name: '3. The valve doses it',
								text: 'It’s like a tap, only that a small electric motor turns it. The engine computer tells it when, and how far.',
								tags: ['EGR cooler', 'EGR valve', 'Pipe']
							},
							{
								name: '4. The pipe takes it to the front',
								text: 'Here the gas gets from the back of the engine to its front, right beside the inverter.',
								tags: ['EGR valve', 'Pipe', 'Intake manifold']
							},
							{
								name: '5. The manifold shares it out',
								text: 'The intake manifold has a small way of its own for the gas. It splits in two, and in two again, and mixes into the air through four small openings. So each of the four cylinders gets some.',
								tags: ['Pipe', 'Intake manifold', '4 cylinders']
							},
							{
								name: 'All of it at once',
								text: [
									'Exhaust, cooler, valve, pipe, intake manifold, and back to the cylinders. When you stand in front of the car, it’s all at the engine’s right edge, behind the cover.',
									'You can look at it alone, and take it apart, [in the 3D car](/?show=egr).'
								],
								tags: ['In', 'EGR', 'Out']
							}
						]
					)
				}
			]
		},
		{
			id: 'predict',
			blocks: [
				{
					guess: {
						question:
							'Now you know where it goes. But why take something back in that has already burned? What do you think?',
						options: [
							'The petrol left in it burns too',
							'The burn gets cooler, and the engine sucks more easily',
							'The engine warms up sooner'
						],
						right: 1,
						replies: [
							'Good thinking, but that’s not it: exhaust gas has hardly any petrol or oxygen left, so there’s nothing in it to burn.',
							'You got it! Let’s see what happens in the cylinder.',
							'Good thinking, but that’s not it: in a cold engine the valve is shut, so it can’t warm anything up.'
						]
					}
				}
			]
		},
		{
			id: 'turn',
			at: 'what-for',
			name: 'What’s it good for?',
			blocks: [
				{
					text: 'Exhaust gas has hardly any oxygen left, so it can’t burn again. It only takes up room, and heat. That’s the good thing about it, for two reasons.'
				},
				{
					text: '**The first: a cooler burn.** Heat more water on the same flame, and it won’t get as hot. The same here: the same petrol burns, but more gas shares its heat.'
				},
				{
					figure: heat({
						slider: 'Exhaust gas in the cylinder',
						says: [
							'**Only air and petrol.** The burn is very hot. When the engine works hard, it easily starts to knock.',
							'**With a little gas.** The same petrol, but its heat already spreads over more.',
							'**The most it ever gets.** The burn is cooler, the engine doesn’t knock, and the spark can come when it’s worth the most.'
						],
						note: 'A simplified picture. The 15% is from Toyota’s paper.'
					})
				},
				{
					text: '**The second: easier breathing.** When you barely press the pedal, the throttle nearly closes, so that little air gets in. The engine then sucks like you do through a pinched straw. That takes effort, and so petrol.'
				},
				{
					figure: straw({
						slider: 'Exhaust gas in the cylinder',
						says: [
							'**Barely open.** It needs little air, so the engine sucks through a narrow gap.',
							'**A bit farther open.** The same air, but the gas fills some of the room.',
							'**Much farther open.** The same air gets in, and the engine doesn’t have to suck as hard.'
						],
						note: 'Simplified as well: it’s about the direction, and not about the angles.'
					})
				},
				{ text: 'So it doesn’t work all the time. The valve is:' },
				{
					list: [
						'**shut in a cold engine**, since exhaust gas would make the burn stumble,',
						'**shut when idling**, since there’s so little mixture that the engine would shake,',
						'**open when it’s warm and you drive**: at an easy pace for the easier breathing, and uphill for the cooler burn.'
					]
				}
			]
		},
		{
			id: 'rule',
			name: 'Why in a Prius?',
			blocks: [
				{
					text: 'Its engine runs an **Atkinson cycle** (after a British engineer of the 19th century): it shuts the intake valve late, and lets some air back out. That’s thrifty but weaker, so it has to work harder for the same speed. That’s when the EGR helps. Toyota says that it makes the engine 1.7 percent more efficient, on top of what the Atkinson cycle brings.'
				},
				{
					text: 'On the motorway it has one more advantage. Many engines cool themselves with extra petrol there, so that their catalyst doesn’t overheat. This one doesn’t need that, since the gas let back in does it.'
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
			at: 'clogging',
			name: 'What clogs, and why do you notice so late?',
			blocks: [
				{
					journey: clogs('The EGR cut open, with soot in it.', [
						{
							name: 'Three narrow places',
							text: 'The gas brings soot along, and the little oil and water that go around in any engine. It settles where the way is narrow: in the cooler, at the valve, and at the intake manifold’s small openings.',
							tags: ['EGR cooler', 'EGR valve', 'Four small openings']
						},
						{
							name: 'The cooler’s thin ways',
							text: 'Cut open. The gas goes through flat, thin ways with fins in them. It’s like a comb, and soot easily gets stuck in it.',
							tags: ['Inside the EGR cooler']
						},
						{
							name: 'The valve’s disc',
							text: 'With soot on it, it moves less easily, or doesn’t shut well.',
							tags: ['The valve’s disc']
						},
						{
							name: 'The manifold’s four small openings',
							text: 'Here it’s not only that less gets through. When one opening clogs, the other cylinders get its gas, and the engine runs unevenly.',
							tags: ['Four small openings']
						}
					])
				},
				{
					text: '**Why doesn’t it tell you sooner?** Because the valve hides the trouble for a while. Move the slider, and watch the violet valve and the number.'
				},
				{
					figure: soot({
						slider: 'Soot in the way',
						unit: 'percent exhaust gas in the cylinder',
						says: {
							free: '**Clean.** The valve isn’t even fully open, so it has some reserve.',
							hidden:
								'**It gets narrower, and you feel nothing.** The valve opens farther, and the same gas gets through.',
							less: '**The reserve is gone.** The valve is wide open, and still less and less gets through.',
							shut: '**Open for nothing.** Hardly any gas gets through, the burn is hotter, and the engine knocks more easily.'
						},
						note: 'A simplified picture. The clean 15% is from Toyota, with soot it’s our estimate, and the valve moves much farther here than in the car.'
					})
				},
				{ text: 'What you may notice in the end:' },
				{
					list: [
						'rough, shaky running, or jerks when you accelerate gently,',
						'the engine light. **P0401** means that too little gas gets back, and P0300 to P0304 that a cylinder misfires.'
					]
				},
				{
					text: 'But a spark plug, an ignition coil (it makes the spark’s high voltage out of 12 V), or the head gasket can cause the same. So this alone doesn’t tell what’s wrong.'
				},
				{
					ask: 'Why do so many complain about this engine?',
					answer:
						'It takes the gas in front of the catalyst, where it’s dirtier. The fourth Prius, from 2016, takes it from behind, and has far fewer complaints.'
				},
				{
					ask: 'Is this really what ruins the head gasket?',
					answer:
						'We don’t know. Head gaskets are a known trouble of the third Prius’ engine, and many suspect a clogged EGR: with less gas, or not the same in each cylinder, the burn is hotter and less even. That sounds logical, but **there’s no proof**. An American hybrid workshop writes that on most of the cars with a bad gasket the EGR wasn’t very clogged, and that four cars lost the gasket after a full EGR cleaning. They blame the old gasket itself. Toyota has redesigned it more than once since.'
				}
			]
		},
		{
			id: 'check',
			at: 'when',
			name: 'When does it need cleaning?',
			blocks: [
				{
					text: '**Go by a measurement, and not by the km.** While you drive, the car tests by itself how much gas gets through: it opens the valve, and looks at how much the pressure in the intake manifold rises. The result is a single number, in **kPa**. That’s the unit of pressure, kilopascal: the air around us has about 100. With a small OBD plug and an app on your phone, you can read it.'
				},
				{
					list: [
						'**When does it run?** With a warm engine, above about 40 km/h, when you lift your foot and let the car roll. After you clear the codes, you have to wait for it again.',
						'**One reading is none.** The same car has shown 10 once, and then 16 to 17. Look at least three times, on different drives.'
					]
				},
				{
					aside: {
						name: 'Where to find it in the app',
						list: [
							'**Plug**: an OBD adapter of the ELM327 kind, for the socket below the steering wheel. An iPhone needs one with Bluetooth LE or Wi-Fi. Veepeak is one, and its own guide suggests Car Scanner.',
							'**App**: “Noncontinuous Monitors” in Car Scanner’s main menu. Toyota’s own Techstream shows it too. Elsewhere it may be called “Mode 6” or “Mode $06”.',
							'**The line**: $31 (EGR), and in there test $BD.',
							'**An odd number?** Some programs show it raw. Then divide it by a hundred: 1950 is 19.5 kPa. The unit may be wrong as well, as it was for one owner in Car Scanner.',
							'We drew this picture, so yours will look a bit different.'
						],
						draw: () => import('./Reading.svelte')
					}
				},
				{
					head: ['Reading, kPa', 'What people found then'],
					rows: [
						['19 or more', 'Most get 19 to 22 after cleaning, and on many cars in good shape.'],
						[
							'Between 15 and 19',
							'Unclear. On one car, the cooler’s end was already about 80% blocked at 16. On another, it was only 15 after a full cleaning.'
						],
						['Between 1 and 15', 'Much worse than new. One owner cleans at 10.'],
						['Below 1', 'That’s when P0401 comes. So the light is very late.']
					]
				},
				{
					text: 'These are owners’ readings, and no limits from Toyota. Nobody has shown a number below which cleaning gets urgent.',
					quiet: true
				},
				{ text: 'So what do you do?' },
				{
					choices: [
						{
							when: '19 or more, and no symptoms',
							then: '**Leave it alone.** Write down the number and the km, and measure again in about a year.'
						},
						{
							when: '19 or more, but it jerks at a light foot',
							then: '**Think of the intake manifold.** The test can’t see its four small openings one by one. Toyota’s remedy for this symptom is a new manifold.'
						},
						{
							when: 'Between 15 and 19',
							then: '**Don’t take it apart yet, but watch it.** Write it down, and measure again after some 10,000 km. If it dropped further, it’s time for the cooler and the valve. If it jerks as well, begin with the manifold. That’s our advice, and no rule of Toyota’s.'
						},
						{
							when: 'Below 15 several times, or P0401',
							then: '**The cooler and the valve too.** And since it’s apart already, the manifold as well.'
						},
						{
							when: 'The coolant drops, or it rattles and shakes at a cold start',
							then: '**A workshop first, with a head gasket test.** Don’t start with the EGR.'
						}
					]
				},
				{
					text: '**At how many km?** We found nothing from Toyota. One hybrid workshop suggests it at 100,000 to 130,000 km to prevent trouble, others at 160,000 to 190,000. A third one, which went through some 120 such repairs, doesn’t touch it at all without symptoms.'
				},
				{
					text: '**Do many short, cold trips clog it?** Many say so, and we found no data. In a cold engine the valve is shut, so no gas goes through it then. What’s sure is that the test doesn’t run on such trips either.'
				}
			]
		},
		{
			id: 'clean',
			at: 'how',
			name: 'How do you clean it?',
			blocks: [
				{ text: 'There are three separate jobs, and you don’t always need all of them:' },
				{
					list: [
						'**The intake manifold**: fine at home, if you’re used to such work. Half a day to a day.',
						'**The valve**: a day, since you have to take off nearly as much as for the cooler.',
						'**The cooler**: the hardest. Coolant, little room, and orange cables beside it.'
					]
				},
				{
					text: '[Here it is step by step](/course/egr-cleaning), with part numbers, and with when to leave it to a workshop.'
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**Published by Toyota**: what the EGR is for in this engine, why it’s cooled, the 15%, and the 1.7%. Also that on the Prius v, as the Plus is called in America, misfires while the EGR works are fixed with a new intake manifold.',
						'**What owners and mechanics report**: what clogs it and where, the readings in kPa, the km, and how hard each job is.',
						'**Likely**: a Plus built since late 2014 has the revised pistons, piston rings, intake manifold, and head gasket. The parts catalog lists those for it. The EGR cooler stayed as it was.',
						'**Not proven**: that the EGR ruins the head gasket, that cleaning prevents it, and that short trips clog it.',
						'**Our estimates**: the sizes inside the valve, where exactly the ways lie in the manifold, where the soot sits in the pictures, and what’s between the known numbers in the figures.'
					]
				}
			]
		},
		{
			id: 'keep',
			blocks: [
				{ film: 'egr', caption: 'All of it as a film, in a minute.' },
				{
					ask: 'A new case: a January morning, two km to the kindergarten, and you switch off. Did the EGR work?',
					answer:
						'Almost certainly not. The engine was cold all the way, and the valve shut. That’s why its test doesn’t run on such a trip either.'
				},
				{
					cards: [
						{
							ask: 'What does the EGR link, and what’s in between?',
							answer:
								'The exhaust and the intake manifold. In between are the cooler, the valve, and a pipe.'
						},
						{
							ask: 'Why is cooled exhaust gas good for the engine?',
							answer: 'The burn gets cooler, so it doesn’t knock, and it breathes more easily.'
						},
						{
							ask: 'Why do you notice so late that it’s clogging?',
							answer:
								'The valve opens farther, and makes up for it for a while. That’s why it’s worth measuring.'
						}
					]
				}
			]
		}
	]
};
export default lesson;
