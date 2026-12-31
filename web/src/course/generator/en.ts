import type { Lesson } from '../types';
import { figure } from './gears';
import { where } from './where';

const lesson: Lesson = {
	goal: 'By the end, you can work out the generator’s speed for any road speed and engine speed.',
	steps: [
		{
			id: 'remember',
			blocks: [
				{ text: 'Two questions, from memory. If you’re stuck, that’s fine: open the answer.' },
				{
					ask: 'What sits on the sun, the carrier, and the ring?',
					answer:
						'The generator sits on the sun in the middle, the engine on the carrier with its four planets, and the wheels hang on the ring outside.'
				},
				{
					ask: 'If the ring stands still, what does the sun do when the engine turns?',
					answer: 'It turns the same way as the engine, and 3.6 times as fast.'
				},
				{
					text: 'An ordinary automatic has a gearbox here, with a clutch or a torque converter before it, and a starter motor beside it. This car has none of the three: this one set of gears and two electric motors do their work.',
					quiet: true
				}
			]
		},
		{
			id: 'predict',
			blocks: [
				{
					guess: {
						question:
							'You drive 50 km/h, and the engine is off. What does the generator do? Say to yourself how sure you are, too.',
						options: ['It stands still', 'It turns forward, slowly', 'It turns backward, fast'],
						right: 2,
						replies: {
							right: 'Noted. How fast, do you think? Now turn it, and see.',
							wrong: 'Noted. Now turn it, and see if it agrees.'
						}
					}
				}
			]
		},
		{
			id: 'turn',
			blocks: [
				{
					text: 'These are the car’s own gears from the model, cut open in front of the planets and seen from the engine.'
				},
				{
					figure: figure({
						unit: 'rpm, the generator',
						still: 'The generator all but stands still.',
						backward: 'The generator turns backward, against the ring.',
						forward: 'The generator turns forward, with the engine.',
						held: 'The wheels hold the ring, so all of it goes to the generator.',
						road: 'Road speed, turns the ring',
						engine: 'Engine, turns the carrier',
						rpm: 'rpm',
						cases: ['50, engine off', 'Standing, engine on', '50, engine on', '90, engine on'],
						note: '200 times slower than real. Blue is the generator.'
					})
				},
				{ text: 'And this is where they sit, between the two electric motors:' },
				{
					model: where('The transaxle, beside the engine, seen from the front right of the car.', [
						[
							'Closed',
							'The transaxle, as it hangs beside the engine. An ordinary gearbox looks much the same from outside.'
						],
						[
							'Without its case',
							'The generator is on the engine’s side, the bigger drive motor on the other. The rings of copper are their coils.'
						],
						[
							'Only what turns',
							'Lit up: the ring, which leads to the wheels. The sun and the planets are inside of it.'
						]
					])
				}
			]
		},
		{
			id: 'rule',
			blocks: [
				{ equation: '30 × generator + 78 × ring = 108 × engine' },
				{
					text: '30 and 78 are the teeth on sun and ring. At 50 km/h the ring turns at 1,556 rpm. With the engine at 0, the generator has to turn at −4,044. Work that out by hand once, and then check it above.'
				}
			]
		},
		{
			id: 'break',
			blocks: [
				{
					ask: 'Stay at 50 km/h. At what engine speed does the generator stand still?',
					answer:
						'About 1,123 rpm. Below that it runs backward, above it forward. So the car can pick the engine speed it likes at any road speed. That’s the gearbox.'
				}
			]
		},
		{
			id: 'check',
			blocks: [
				{
					text: 'If your drives are logged through the diagnostic plug: open the last one and find a stretch at 40 to 60 km/h with the engine at 0 rpm. Work out what the generator did there. Look at it after the drive, never during it.'
				},
				{
					text: 'Some apps can also ask the car for the generator’s own speed. This car hasn’t confirmed that answer to us yet. Once yours does, you can test your number.',
					quiet: true
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**Published**: 3.703 turns of the ring for one of the wheels.',
						'**Counted by a lab**: 30, 23, and 78 teeth, on a 2010 Prius with the same type of transaxle. Yours is likely the same.',
						'**Guessed**: how the motors’ copper coils are wound. You can see them in [the car](/), and nothing here asks about them.'
					]
				}
			]
		},
		{
			id: 'keep',
			blocks: [
				{
					ask: 'First a new case, without the gears: 90 km/h, engine at 1,800. Backward or forward?',
					answer: 'Backward, at about 800 rpm.'
				},
				{
					cards: [
						{
							ask: '50 km/h, engine off: which way does the generator turn, and why?',
							answer:
								'Backward. The wheels turn the ring, the carrier stands still with the engine, and so the planets turn the sun the other way.'
						},
						{
							ask: 'Ring at 0, engine at 1,000 rpm: how fast is the generator?',
							answer: '3,600 rpm. That’s 108 ÷ 30 times as fast as the engine.'
						},
						{
							ask: 'Which part of the power split do the wheels hang on?',
							answer: 'The ring.'
						}
					]
				}
			]
		}
	]
};
export default lesson;
