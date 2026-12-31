import type { Texts } from '../en';

const car: Texts['car'] = {
	title: 'Az autó',
	canvas:
		'Az autó 3D-ben. A nyilakkal forgathatod, plusszal és mínusszal közelíthetsz és távolodhatsz, a perjel a keresőt nyitja meg, a kérdőjel pedig a billentyűk listáját.',
	failed: 'Az autó nem töltődött be.',
	failedWhy: 'Lehet, hogy közben megszakadt a kapcsolat. Itt rögtön újra is próbálhatod.',
	again: 'Próbáld újra',
	reload: 'Töltsd újra az oldalt',
	loading: 'Töltődik az autó',
	loaded: (now, all) => `Töltődik az autó: ${now} / ${all} MB`,
	unknown: (what) =>
		`„${what}” nevű alkatrészt nem ismerünk, úgyhogy itt az egész autó. A keresővel hátha megtalálod.`,
	close: 'Bezárás',
	only: 'Most csak ez látszik:',
	whole: 'Mutasd az egész autót',
	hidden: (n) => (n === 1 ? 'Egy alkatrészt elrejtettél' : `${n} alkatrészt elrejtettél`),
	undo: 'Vissza',
	undoTitle: 'Az utolsót visszahozza (Z)',
	showAll: 'Mindet mutasd',
	showAllTitle: 'Minden elrejtett alkatrészt visszahoz (A)',
	view: 'Nézet',
	turn: 'Forogjon az autó',
	turnStop: 'Ne forogjon tovább',
	through: 'Átlátszó karosszéria',
	reset: 'Tegyél vissza mindent',
	keysTitle: 'Billentyűk és koppintások',
	panel: 'Mi látsszon?',
	panelOpen: 'Panel kinyitása',
	panelClose: 'Panel becsukása',
	apart: 'Szedd szét',
	search: 'Ajtó, ülés, alkatrész…',
	searchLabel: 'Keresés az alkatrészek között',
	found: 'Találatok',
	nothing: 'Ilyen nevűt nem találtunk. Próbáld más szóval, angolul vagy cikkszámmal.',
	waiting: 'Az alkatrészek listája még töltődik.',
	pieces: (n) => `${n} darab`,
	chips: 'Csak egy dolog látsszon',
	all: (n) => `Mind a ${n}`,
	allThings: 'Az összes',
	tabLayers: 'Rétegek',
	tabMove: 'Mozgatás',
	layersTitle: 'Az összes réteg elrejtése vagy mutatása (L)',
	layersShow: 'Mindet mutasd',
	layersHide: 'Mindet rejtsd el',
	stillLoading: 'Még töltődik',
	everything: 'Mutass mindent',
	onlyThis: (name) => `Csak ez látsszon: ${name}`,
	allShort: 'Mind',
	onlyShort: 'Csak ez',
	layers: {
		body: 'Karosszéria, lámpák',
		doors: 'Ajtók',
		glass: 'Üvegek, ablaktörlők',
		interior: 'Utastér',
		seats: 'Ülések, övek',
		engine: 'Benzinmotor',
		hybrid: 'Hibrid hajtás',
		battery: 'Hibrid akksi',
		cooling: 'Hűtés',
		brakes: 'Fékek, kerekek',
		chassis: 'Kormánymű, futómű',
		exhaust: 'Kipufogó',
		fuel: 'Üzemanyag',
		electrics: 'Elektromosság',
		climate: 'Klíma, fűtés'
	},
	doors: {
		fl: 'Vezető ajtaja',
		fr: 'Utas ajtaja',
		rl: 'Bal hátsó ajtó',
		rr: 'Jobb hátsó ajtó'
	},
	hood: 'Motorháztető',
	tailgate: 'Csomagtérajtó',
	wipers: 'Ablaktörlők',
	winter: 'Téli kerekek',
	steer: 'Kormány',
	steered: (degrees, left) => `${degrees}° ${left ? 'balra' : 'jobbra'}`,
	straight: 'egyenesen',
	run: 'Indítsd be',
	runs: ['Árammal, 50 km/h', 'Benzinmotorral, 50 km/h', 'Áll, jár a motor', '110 km/h'],
	runNote:
		'Itt megnézheted, hogyan forognak együtt a kerekek, a fogaskerekek, a dugattyúk és a szelepek. Az arányaik ugyanazok, mint az igazi autóban, csak minden 60-szor lassabb, hogy követni tudd. Ha a fogaskerekeket is látni szeretnéd, a „Rétegek” alatt a „Hibrid hajtás” mellett nyomd meg a „Csak ez” gombot.',
	rights: '© 2026 David Veszelovszki. Minden jog fenntartva.',
	credits: 'Köszönet, és kihez fordulhatsz',

	where: 'Hol van az autóban',
	car: 'Autó',
	closeTitle: 'Bezárás (Escape)',
	aloneTitle: 'Csak ez látsszon (O)',
	wholeTitle: 'Az egész autó látsszon (O)',
	alone: 'Csak ez',
	wholeShort: 'Egész autó',
	hide: 'Elrejtem',
	hideTitle: 'Elrejti ezt (Backspace)',
	go: 'Odamegyek',
	goTitle: 'Közel hozza (G)',
	copy: 'Link',
	copyTitle: 'Kimásolja a linket ahhoz, amit most látsz (C)',
	copied: 'Kimásolva',
	notCopied: 'Nem sikerült',

	noPurpose: 'Azt még nem írtuk le, mire való ez az alkatrész.',
	sure: {
		known: 'van rá forrás',
		likely: 'valószínű',
		guess: 'a mi tippünk',
		unknown: 'senki se tudja'
	},
	compared: {
		unusual: 'Szokatlan',
		'usual for hybrids': 'Hibridekben szokásos',
		'usual for Toyota': 'Toyotákban szokásos'
	},
	howSure: 'Mennyire biztos ez?',
	shape: 'Formája',
	place: 'Helye',
	beside: (name) => `Abból következik, amihez csatlakozik: ${name}.`,
	weight: 'Súlya',
	each: ' darabja',
	published: (by) => (by ? `, forrás: ${by}` : ', közölt adat'),
	noWeight: 'Nem találtunk róla közölt adatot.',
	material: 'Anyaga',
	number: 'Cikkszáma',
	why: 'Miért ilyen a formája?',
	missing: 'a modellünkben még nincs meg',
	partly: 'a modellünkben részben van meg',
	shapes: {
		exact: { short: 'Pontos', long: 'Mindenhol fél milliméteren belül stimmel.' },
		sized: {
			short: 'Mért',
			long: 'A fő méreteit közölték vagy megmérték, ezek milliméterre jók.'
		},
		shaped: {
			short: 'Fénykép alapján',
			long: 'A körvonala az igazi alkatrész fotóit követi, nagyjából egy centin belül.'
		},
		rough: {
			short: 'Elnagyolt',
			long: 'Szemre rajzoltuk. Olyan fajta és nagyjából akkora, mint az igazi, de pár centit tévedhet.'
		},
		show: {
			short: 'Csak példa',
			long: 'Nincs mivel összevetnünk. Azért van itt, hogy megmutassa, hogyan működik egy ilyen alkatrész.'
		}
	},
	places: {
		published: { short: 'Közölt adat', long: 'Dokumentum írja, hol van.' },
		scan: { short: '3D-szkennelésből', long: 'Egy igazi autó 3D-szkenneléséről olvastuk le.' },
		photo: { short: 'Fényképről', long: 'Fényképről olvastuk le, hol van.' },
		drawing: { short: 'Rajzról', long: 'Egy rajzon látszik, hol van.' },
		neighbor: {
			short: 'A szomszédjából',
			long: 'Abból következik, amihez csatlakozik.'
		},
		room: {
			short: 'Ahol elfért',
			long: 'Nagyjából ott van, ahol lennie kell, de oda tettük, ahol volt hely.'
		},
		guess: { short: 'Tipp', long: 'Szemre tettük a helyére.' },
		unknown: { short: 'Nincs leírva', long: 'Senki nem jegyezte fel, honnan tudjuk a helyét.' }
	},
	kilos: (low, high = '') => (high ? `${low} és ${high} között` : low),

	parts: (kinds, pieces) =>
		kinds === 1
			? pieces === 1
				? 'Egyetlen alkatrész.'
				: `Egyféle alkatrész, összesen ${pieces} darab.`
			: `${kinds} különböző alkatrészből áll, ez összesen ${pieces} darab. Koppints valamelyikre, és továbbvisz.`,
	inside: 'Mi van benne?',
	more: 'További alkatrészek benne',
	its: 'Az alkatrészei',
	showMore: (n) => `Még ${n}`,

	keysHow:
		'Koppints egy alkatrészre, és kiválasztod. Ha még egyszer rákoppintasz, azt választod ki, amihez tartozik: például először a tükröt, aztán az egész ajtót.',
	keys: [
		['/', 'Keresés'],
		['O', 'Csak a kiválasztott látsszon, vagy újra az egész autó'],
		['⌫', 'A kiválasztott elrejtése'],
		['Z', 'Az utoljára elrejtett visszahozása'],
		['A', 'Minden elrejtett alkatrész visszahozása'],
		['L', 'Az összes réteg elrejtése vagy mutatása'],
		['B', 'A következő nagyobb egység kiválasztása'],
		['G', 'Ugrás a kiválasztotthoz'],
		['C', 'Link másolása ahhoz, amit most látsz'],
		['X', 'Átlátszó karosszéria'],
		['H', 'Vissza a kezdőnézethez'],
		['← ↑ ↓ →', 'Az autó forgatása'],
		['+ −', 'Közelebb, távolabb'],
		['Esc', 'Bezárja a kártyát, aztán újra az egész autó látszik'],
		['?', 'Ez a lista']
	]
};
export default car;
