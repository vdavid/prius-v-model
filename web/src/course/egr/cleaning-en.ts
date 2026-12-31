import type { Lesson } from '../types';
import { cooler, manifold } from './cleaning';

const lesson: Lesson = {
	goal: 'For somebody who has changed brakes at home, and isn’t a mechanic. Whether you need it at all is for [a measurement to say](/course/egr#when), and how the EGR works is explained there too.',
	steps: [
		{
			id: 'elotte',
			at: 'before',
			name: 'Before you start',
			blocks: [
				{
					careful:
						'**Never touch orange cables or their plugs.** Don’t pull them, pry on them, or lean on them. They can have up to 650 V in them.'
				},
				{ text: 'In this order:' },
				{
					list: [
						'**Let the engine cool down.** Best start in the morning. Never open a coolant cap while it’s hot: it sprays, and burns you.',
						'**Switch the car off.** Neither READY nor the power button’s light may be lit. While it’s on, the engine can start by itself.',
						'**Take the key at least 5 meters away.** And don’t press the button “only to check”, since that may switch the car on.',
						'**Take the negative cable off the 12 V battery.** It’s in the back, on the right side of the trunk. Leave the tailgate open, since it won’t open without power.',
						'**Wait 10 minutes.** That’s how long high voltage can stay in the system.',
						'**Glasses and gloves.** If you have to reach below the car, it stands on axle stands, and never on a jack.'
					]
				},
				{ text: '**Leave it to a workshop:**' },
				{
					list: [
						'if the coolant drops, or it rattles at a cold start: that needs a head gasket test first,',
						'if there’s a hybrid system fault too,',
						'if you can only reach the cooler’s lowest nut by pushing the orange cables aside,',
						'if a bolt broke off, or you aren’t sure about bleeding the coolant,',
						'if you need the car the next morning.'
					]
				}
			]
		},
		{
			id: 'alkatresz',
			at: 'parts',
			name: 'What to buy first',
			blocks: [
				{
					text: 'Toyota’s drawing marks these as not reusable, so always fit new ones. The numbers are for a Prius Plus built since November 2014. Have them checked by your chassis number before you order, since some engines were made in Japan and some in Britain.'
				},
				{
					head: ['Gasket', 'Number', 'For which job'],
					rows: [
						[
							'Between manifold and cylinder head',
							'17177-37030, on British engines maybe 17177-0T030',
							'all three'
						],
						['Between EGR pipe and manifold', '25628-28010', 'all three'],
						[
							'Between valve and EGR pipe',
							'25634-37030 (until January 2015 25634-37010)',
							'all three'
						],
						['Between cooler and valve', '25627-37010', 'valve, cooler'],
						['Between exhaust and cooler', '25685-37010', 'cooler'],
						['Two nuts at the exhaust', '90177-08003, you need two', 'cooler']
					]
				},
				{
					text: 'The throttle’s seal (22271-37010, on British engines 22271-0T030) isn’t marked that way. Look at it, and change it if it’s hard or flat.'
				},
				{
					text: '**Tools**: 10 and 12 mm sockets, extensions, 10 and 12 mm ring wrenches, hose clamp pliers, a magnet, a lamp, and narrow brushes. For the cooler also 14 mm for the wipers, a short E8 Torx socket, four hose pinchers, a flat tray, a clean pan, two axle stands, and new coolant (Toyota Super Long Life, premixed). Take photos of everything before you take it off.'
				}
			]
		},
		{
			id: 'szivosor',
			at: 'manifold',
			name: 'Job 1: the intake manifold',
			blocks: [
				{
					list: [
						'**Time**: half a day to a day at home, the first time. Toyota counts one and a half hours to change it.',
						'**Difficulty**: medium. The hidden wiring clips are the annoying part.',
						'**What it brings**: the four cylinders get the same gas again. If that’s why it jerked at a light foot, it stops. The pressure in the test (kPa) probably won’t change much.'
					]
				},
				{
					journey: manifold('The engine bay from above, and what comes off in order.', [
						{
							name: 'Cover and air filter',
							text: 'Off with the engine cover. Then **pull the air flow sensor’s plug**, and only after that take out the air filter’s box with its hoses. 10 mm bolts, one of them hidden under the cover. For this job, the wipers and the plastic below them don’t have to come off.',
							tags: ['Engine cover', 'Air filter']
						},
						{
							name: 'Throttle aside',
							text: 'Unplug it, and then two bolts and two nuts, all 10 mm. **Leave its two thin coolant hoses on**, and tie it aside: that way you don’t have to touch the coolant. Put a clean rag into the opening.',
							tags: ['Throttle']
						},
						{
							name: 'EGR pipe, at the valve',
							text: 'Two 10 mm bolts. There are orange cables beside it, at the inverter: don’t touch them. **Catch the metal gasket**, since it falls down easily. The pipe’s other end can stay on the manifold, and they come out together.',
							tags: ['The two bolts are here', 'Intake manifold']
						},
						{
							name: 'And out comes the manifold',
							text: '**First put a bag over the A/C compressor’s plug**, down there. One owner got water into it, and a hybrid fault. Then off with the wiring, the pressure sensor’s plug, the small hoses, and the dipstick’s tube, and at last three bolts and two nuts, all 12 mm. Cover the open holes in the cylinder head at once.',
							tags: ['Intake manifold', 'EGR pipe']
						}
					])
				},
				{ text: '**Cleaning.**' },
				{
					list: [
						'Take off the pressure sensor and the small valve before it gets wet.',
						'Degreaser and warm water, and a long soak. Go through the long gas way and the four small openings with a narrow brush. They’re what this is about.',
						'Rinse it, blow it out, and **let it dry fully**. The engine sucks in whatever stays inside.',
						'Only wipe the openings of the cylinder head, toward yourself. No liquid may get in there.'
					]
				},
				{
					text: '**Back together** in reverse, with new gaskets. Start the bolts by hand, then tighten bit by bit, from the middle outward. Toyota doesn’t clean it, but changes it: the number is 17120-37054, or 17120-0T050 on a British engine. If it’s very dirty, that’s a way too.'
				}
			]
		},
		{
			id: 'szelep-huto',
			at: 'way-in',
			name: 'What else is in the way of the valve and the cooler',
			blocks: [
				{
					text: 'For both, the intake manifold has to come out first, as above. Then this, in exactly this order. **If you only take out the valve, you can stop at the second picture**: the cooler and its coolant hoses stay where they are. For the cooler, the coolant comes first, and only then the hoses.'
				},
				{
					journey: cooler(
						'The back of the engine bay: wipers, valve, the two coolant tanks, cooler.',
						[
							{
								name: 'Wipers and the tray',
								text: 'Off with both wiper arms (14 mm nuts), the plastic grille, the wiper motor, and then the metal tray. **Careful with the motor**: it sits tight in rubber, and whoever forces it can break the windshield. The grille holds the windshield’s lower edge too: slide it down, and don’t pull it up.',
								tags: ['Wipers, grille, tray', 'The EGR is below here']
							},
							{
								name: 'The valve',
								text: 'Unplug it, and then three 12 mm nuts: two at the cooler, and one on a long stud into the cylinder head. **The orange cable is right beside it.** Don’t lean on that.',
								tags: ['EGR valve', 'EGR cooler', 'High voltage: don’t touch']
							},
							{
								name: 'For the cooler: which coolant is the engine’s?',
								text: 'There are two tanks, with the same pink coolant in both. **The engine’s** is the one on your left when you stand in front of the car. That’s the one you need. **The inverter’s** is on your right, behind the inverter. Leave that closed all the way through: with air in it, the hybrid system loses its cooling.',
								tags: ['The engine’s: this one', 'The inverter’s: keep it shut']
							},
							{
								name: 'First the coolant, then the hoses',
								text: [
									'**Don’t pull off any hose yet.** Is the engine cold? Then put a tray below, and open the cap of the engine’s tank. Let about 2 liters out at the radiator’s drain, low down, into a clean pan. (The drain below the transaxle is the inverter’s: don’t touch it.) The other way: pinch all four hoses, close to the cooler.',
									'Only now may the hoses come off: two in front, two at the back. A little still runs out, and that’s what the tray is for.'
								],
								tags: ['Four coolant hoses go here', 'High voltage: don’t touch']
							},
							{
								name: 'The cooler’s nuts, seen from behind',
								text: 'Two nuts at the exhaust, one bolt on top, and one nut below, hidden. **Orange cables run beside that lowest one: up to 650 V.** Don’t push them aside, and don’t pry on them with the wrench. Look at it with a lamp before you loosen any of them. If you can’t reach it without the cables, stop here, and leave it to a workshop.',
								tags: ['Two nuts here', 'EGR cooler', 'High voltage: don’t touch']
							},
							{
								name: 'Lift the cooler out',
								text: 'Keep it level, since a few spoons of coolant stay in it. Catch the rear gasket. Cover both open ends, so that nothing falls in.',
								tags: ['EGR cooler']
							}
						]
					)
				},
				{
					text: 'The model knows only roughly where the bolts are, so go by your own car, and not by the picture.',
					quiet: true
				}
			]
		},
		{
			id: 'szelep',
			at: 'valve',
			name: 'Job 2: the valve',
			blocks: [
				{
					list: [
						'**Time**: a day, the first time. Getting there is nearly the same as for the cooler, so it’s worth doing both.',
						'**Difficulty**: cleaning it is easy, and getting to it is hard.',
						'**What it brings**: it moves freely again, and shuts well.'
					]
				},
				{
					list: [
						'A soft brush and brake cleaner, on the disc, its seat, and the passage. **Its outlet has to point down**, so that nothing runs into the motor.',
						'**Don’t force it, and don’t turn it by hand.** It counts its steps from an end stop, and that’s easy to spoil.',
						'**Don’t open its motor.** Two people stripped its screws, and one valve never worked again.',
						'Some use a wire brush, but the stem scratches easily. We wouldn’t.',
						'If it still sticks when it’s clean, you need a new one.'
					]
				}
			]
		},
		{
			id: 'huto',
			at: 'cooler',
			name: 'Job 3: the cooler',
			blocks: [
				{
					list: [
						'**Time**: a day to take it out and put it back, plus soaking: a few hours, and three days for some. In a workshop, the work takes 2 to 3 hours.',
						'**Difficulty**: hard. Coolant, little room, and high-voltage cables.',
						'**What it brings**: if the number was low, this is what usually brings it back. In the best described case from 16 to 20 kPa.'
					]
				},
				{ text: '**Cleaning.**' },
				{
					list: [
						'Plug both coolant pipes, so that nothing gets in there. Close one end of the gas way, fill it, let it soak, rinse with hot water, and blow it out. Repeat that until the water comes out clear.',
						'**With what?** Some soak it with sodium percarbonate (oxygen stain remover) in hot water. For the one who tried four things, oven cleaner with lye worked best.',
						'**Lye may only go into the cooler.** It eats aluminium, so keep it off the valve and the engine. Gloves, glasses, fresh air, and never mix two cleaners. Toyota doesn’t say whether every bit of the cooler is stainless, so oven cleaner is at your own risk.',
						'**Don’t push drill bits or wire into it.** We read of no proven damage, but there’s only a thin sheet between gas and coolant. If you pierce it, coolant gets into the engine.',
						'**No cleaner may stay in it**, since the engine sucks it in. Rinse once more with plenty of water at the end, and dry it.',
						'The ways are slanted, so you never see through all of it at once. The good sign is water running through everywhere.'
					]
				},
				{
					text: '**Back together** in reverse, with new gaskets. All four coolant hoses and their clamps have to be on before any coolant goes in. How to fill it is [further down](#after).'
				},
				{
					text: 'The guides differ a lot on one thing: several people leave the lowest nut out for good, since they couldn’t reach it. Toyota says that nowhere, so if it won’t go back on, it’s a job for a workshop.'
				}
			]
		},
		{
			id: 'utana',
			at: 'after',
			name: 'Afterwards',
			blocks: [
				{ text: '**Before you start it.** In this order:' },
				{
					list: [
						'Count the bolts and the rags. Is every plug, hose, and clamp back on?',
						'**If the cooler was out, refill the coolant**, through the engine’s tank, slowly, so that no air stays in. Priuses since 2012 are said to have no bleed valve above the cooler anymore, so many leave the topmost hose off until coolant comes out of it. Whether the Plus has one, we don’t know: look.',
						'It takes Toyota Super Long Life, premixed. The engine’s loop holds 6.5 liters, or 6.9 with exhaust heat recovery. You need as much as came out.',
						'Cap on, and only now the battery’s negative cable.'
					]
				},
				{ text: '**The first start.** Outdoors, on level ground, with the parking brake on.' },
				{
					list: [
						'If you didn’t touch the coolant, start it as always.',
						'**If you did, it needs bleeding**: the engine has to run until the fan comes on, with the heater on hot. The hybrid would stop the engine meanwhile. The **maintenance mode** is there to keep it running.',
						'**How to switch it on**, within a minute: press the power button twice without the brake (the dash lights up, but no READY). In P, press the gas pedal to the floor twice. With the brake, shift to N, and press the gas twice again. Back to P, and twice more. The display says MAINTENANCE MODE. Now brake, button, and the engine runs until you switch the car off.',
						'Does anything drip or hiss? Do you smell exhaust? Switch it off. The same if it warns of hot coolant.',
						'Keep hands, hair, and sleeves away from the fan and the pulley.',
						'Switch it off, let it cool down **fully**, and only then open the cap and fill it up to the FULL line.'
					]
				},
				{
					careful:
						'**Don’t drive off in maintenance mode.** Toyota says that it may damage the transaxle. Switch the car off first, which ends the mode too. And coolant is poisonous: keep it from children and animals, and wash off what ran out.'
				},
				{ text: '**And then:**' },
				{
					list: [
						'Read the codes.',
						'Drive it warm, let it roll for long from 60 to 70 km/h, and look at the EGR test. Then a few more times over the next weeks.',
						'The next morning, with a cold engine, check the coolant’s level, and again after a week.'
					]
				},
				{
					text: '**Does it have to learn anything?** After the manifold, Toyota only asks to clear the codes. The valve finds its shut position by itself, say owners. Whether there’s a rule of its own for this engine, we don’t know.'
				},
				{
					careful:
						'**Tightening torques: not known.** We found no public, reliable source for this engine. The numbers in the videos have no source, and some are surely wrong. Ask a Toyota workshop, or look them up in Toyota’s own manual.'
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**Published by Toyota**: the safety rules, the coolant’s kind and amount, the two separate tanks, the maintenance mode, the gaskets that can’t be used again, and that jerking is fixed with a new manifold. The 5 meters and the 10 minutes are from the rescue guide of the American five-seat Prius v.',
						'**Three or more guides agree**: the order of taking it apart, and the sizes of the wrenches.',
						'**The wipers and the manifold**: two videos take the manifold off a Prius v with the wipers in place (a 2013 and a 2014 car). The Plus is the same car, but we found no guide made on a European one. For the valve and the cooler, Toyota takes them off too.',
						'**One or two people say**: which cleaner works best, and how long to soak.',
						'**Our opinion**: when to leave it to a workshop, and not to push wire into the cooler.',
						'**Not known**: the torques, and what all of the cooler is made of.',
						'We haven’t done it ourselves yet.'
					]
				},
				{
					text: '**These are what we compared.** The first is the best, since it’s a Prius v too.'
				},
				{
					list: [
						'Merv’s Service Secrets, 2013 Prius v: [manifold](https://www.youtube.com/watch?v=4ALjAsMKhCA), [valve and cooler](https://www.youtube.com/watch?v=DTcBJm3N5nA), [cleaning and gaskets](https://www.youtube.com/watch?v=QGcZYGA2cnM)',
						'NutzAboutBolts, 2012 Prius: [manifold](https://www.youtube.com/watch?v=579M-4wPSUI), [valve and cooler](https://www.youtube.com/watch?v=2_Hr2tAK7-c)',
						'JimsGarageToys, 2010 Prius: [four cleaners compared](https://www.youtube.com/watch?v=WYfPsAfurlE)',
						'Auto Vision Services, 2014 Prius v: [the manifold only](https://www.youtube.com/watch?v=MV9JZYscsow)',
						'Atomic Auto, a hybrid workshop: [why they don’t clean without symptoms](https://atomicauto.com/articles/prius-egr-cleaning)',
						'Toyota USA, training for mechanics: [the maintenance mode](https://static.nhtsa.gov/odi/inv/2021/INRD-PE21005-16940.pdf) (its first page, where it’s called Inspection Mode)',
						'Toyota USA: [on the jerking and the new manifold](https://static.nhtsa.gov/odi/tsbs/2016/SB-10084369-5448.pdf)'
					]
				}
			]
		}
	]
};
export default lesson;
