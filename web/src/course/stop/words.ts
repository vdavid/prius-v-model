/** “How does the car stop?”, for a child with a grown-up beside. The big words are for saying aloud, the small ones for the grown-up. */
import type { Lang } from '../types';

export interface Part {
	name: string;
	/** Said aloud, one after the other. */
	say: string[];
	/** For the grown-up only. */
	do: string[];
	/** In `public/course/`, with what's on it. The last part has the live brake instead. */
	picture?: [string, string];
}
interface Words {
	lead: string;
	before: string;
	rules: string[];
	start: string;
	next: string;
	back: string;
	again: string;
	parts: Part[];
	press: string;
	near: string;
	all: string;
	live: string;
	truth: string;
}
export const STOP: Record<Lang, Words> = {
	en: {
		lead: 'About ten minutes, for a child of about six and a grown-up. The big words are for saying aloud. The small ones are for the grown-up.',
		before: 'Before you start',
		rules: [
			'Park on flat ground, with the parking brake on and the car off.',
			'Leave the key in the house: with it nearby, the brake pedal and the power button together start the car. Unlock a door first.',
			'Wait at least an hour after the last drive. Brake discs get hot.',
			'You need a wheel that you can look through, a flashlight, and a frisbee or a plastic plate. Fingers stay outside the wheel.'
		],
		start: 'Start',
		next: 'Next',
		back: 'Back',
		again: 'Once more',
		parts: [
			{
				name: 'Guess',
				say: ['The car is big and rolls fast. How does it stop?', 'Does it have feet?'],
				do: ['Any answer is good. Don’t correct it. You’ll come back to it.'],
				picture: ['tire', 'A wheel with a winter tire']
			},
			{
				name: 'Be a brake',
				say: ['Stop the plate with your hands!', 'What do your hands feel?'],
				do: [
					'Spin the plate on your finger. The child claps both flat hands onto it, one from each side, and squeezes.',
					'Then rub your palms together, fast. They get warm. A brake does, too.'
				],
				picture: ['brake', 'The front brake: a round metal plate, and the gray lump that holds it']
			},
			{
				name: 'Find it',
				say: ['Can you find the plate?', 'And the hands that squeeze it?'],
				do: [
					'At a front wheel, with the flashlight. The shiny ring is the plate. The big gray lump has the hands inside.'
				],
				picture: ['spokes', 'The brake behind the spokes of the wheel']
			},
			{
				name: 'Push the pedal',
				say: ['Your foot is here. The wheels are over there.', 'How do they know?'],
				do: ['In the driver’s seat, the child pushes the wide pedal in the middle.'],
				picture: ['pedals', 'Three pedals: parking brake, brake, and gas']
			},
			{
				name: 'Look inside',
				say: ['Push the button. What do the hands do?', 'So how does the car stop?'],
				do: [
					'The push runs through thin pipes full of liquid, as in a bottle that you squeeze.',
					'Now the child tells you. Showing it with both hands counts, too.',
					'The next day, ask once at a red light: “Who’s squeezing now?”'
				]
			}
		],
		press: 'Hold to brake',
		near: 'One wheel',
		all: 'All four',
		live: 'The car’s brakes without wheels and calipers. The discs turn, and stop when the pads close on them.',
		truth:
			'Here the gray lumps are off, and the hands, which are called pads, are painted and open wide, so that one sees them. In the real car, they hardly move. This also leaves out the car’s computer, and that the electric motor brakes, too. That’s fine for now. Discs like these are in nearly every car.'
	},
	hu: {
		lead: 'Körülbelül tíz perc, egy hat év körüli gyereknek és egy felnőttnek. A nagy betűs részt mondd ki hangosan. A kis betűs a felnőttnek szól.',
		before: 'Mielőtt elkezditek',
		rules: [
			'Állj sík helyen, behúzott rögzítőfékkel, kikapcsolt autóval.',
			'A kulcs maradjon a lakásban: ha a közelben van, a fékpedál és az indítógomb együtt elindítja az autót. Előtte nyiss ki egy ajtót.',
			'Az utolsó út után várj legalább egy órát. A féktárcsa felforrósodik.',
			'Kell egy kerék, amelyiken át lehet látni, egy zseblámpa, és egy frizbi vagy egy műanyag tányér. Az ujjak maradjanak a keréken kívül.'
		],
		start: 'Kezdjük',
		next: 'Tovább',
		back: 'Vissza',
		again: 'Még egyszer',
		parts: [
			{
				name: 'Tippelj',
				say: ['Az autó nagy, és gyorsan gurul. Hogyan áll meg?', 'Van lába?'],
				do: ['Minden válasz jó. Ne javítsd ki, a végén úgyis visszatértek rá.'],
				picture: ['tire', 'Egy kerék téli gumival']
			},
			{
				name: 'Legyél te a fék',
				say: ['Állítsd meg a tányért a kezeddel!', 'Mit érez a kezed?'],
				do: [
					'Pörgesd meg a tányért az ujjadon. A gyerek két tenyérrel, két oldalról rácsap, és összeszorítja.',
					'Aztán dörzsöljétek össze gyorsan a tenyereteket. Felmelegszik. A fék is.'
				],
				picture: ['brake', 'Az első fék: egy kerek fémtányér, és a szürke doboz, amelyik fogja']
			},
			{
				name: 'Keresd meg',
				say: ['Megtalálod a tányért?', 'És a kezeket, amelyek összeszorítják?'],
				do: [
					'Az egyik első keréknél, zseblámpával. A fényes gyűrű a tányér. A nagy szürke dobozban vannak a kezek.'
				],
				picture: ['spokes', 'A fék a kerék küllői mögött']
			},
			{
				name: 'Nyomd meg a pedált',
				say: ['A lábad itt van. A kerekek meg ott.', 'Honnan tudják?'],
				do: ['A vezetőülésben a gyerek megnyomja a középső, széles pedált.'],
				picture: ['pedals', 'Három pedál: rögzítőfék, fék és gáz']
			},
			{
				name: 'Nézz bele',
				say: ['Nyomd meg a gombot! Mit csinálnak a kezek?', 'Na, hogyan áll meg az autó?'],
				do: [
					'A nyomás vékony, folyadékkal teli csöveken fut végig, mint amikor összenyomsz egy teli palackot.',
					'Most a gyerek mondja el neked. Az is jó, ha a két kezével mutatja meg.',
					'Másnap egy piros lámpánál kérdezd meg egyszer: „Most ki szorít?”'
				]
			}
		],
		press: 'Tartsd nyomva, és fékez',
		near: 'Egy kerék',
		all: 'Mind a négy',
		live: 'Az autó fékei, kerekek és féknyergek nélkül. A tárcsák forognak, és megállnak, amikor a fékbetétek rájuk szorulnak.',
		truth:
			'Itt levettük a szürke dobozokat, a „kezeket”, vagyis a fékbetéteket pedig befestettük, és messzire kinyitottuk, hogy látni lehessen. Az igazi autóban alig mozdulnak. Az is kimaradt, hogy egy számítógép is dolgozik benne, és hogy a villanymotor is fékez. Most ez így jó. Ilyen tárcsák szinte minden autóban vannak.'
	}
};
