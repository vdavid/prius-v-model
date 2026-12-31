import type { Texts } from '../en';

const drive: Texts['drive'] = {
	title: 'Vezetés',
	canvas: 'Az autó egy kanyargós úton, alkonyatkor',
	failed: 'A játék nem töltődött be',
	failedWhy: 'Lehet, hogy megszakadt a kapcsolat, vagy épp most frissült az oldal.',
	reload: 'Töltsd újra az oldalt',
	loading: (percent) => `Készül az autó, ${percent}%`,
	changing: 'Kereket cserélsz, negyedóra a hidegben',
	turning: 'Sapka, kesztyű fel, övek bekapcsolva',
	odometer: (km) => `Kilométeróra: ${km} km`,
	best: (km) => `Leghosszabb utad: ${km} km`,

	soundOn: 'Hang bekapcsolása',
	soundOff: 'Hang kikapcsolása',
	sound: 'Hang (M)',
	fromBehind: 'Nézet hátulról',
	reverse: 'A tolatókamera képe',
	usual: 'Vissza a szokásos nézethez',
	usualTitle: 'Szokásos nézet (C vagy dupla kattintás)',
	fromSeat: 'Nézet a vezetőülésből',
	view: 'Nézet (C)',
	pause: 'Szünet',
	goOn: 'Tovább',
	pauseTitle: 'Szünet (P)',
	help: 'Az összes gomb',
	helpTitle: 'Az összes gomb (?)',

	helps: {
		abs: 'Az ABS nem engedi blokkolni a kerekeket',
		stability: 'A menetstabilizáló megfogja a csúszást'
	},
	noStability: 'A menetstabilizáló ki van kapcsolva',
	dash: 'Sebesség, teljesítmény és fogyasztás',
	limit: (kmh) => `Megengedett sebesség: ${kmh} km/h`,
	limitFast: (kmh) => `Megengedett sebesség: ${kmh} km/h. Ennél gyorsabban mész.`,
	backward: 'tolatsz',
	engineHeat: 'A motor hőmérséklete',
	average: 'Eddigi átlag',
	now: 'Most',
	engine: 'Motor',
	estimates:
		'Ezek becslések. A benzinmotor, a két villanymotor és az akksi modelljéből számoljuk őket, és összevetjük azzal, amit az ilyen autók tulajdonosai feljegyeznek.',
	energy: {
		standing: 'Áll az autó',
		electric: 'Az akksi hajt',
		engine: 'A benzinmotor hajt',
		'engine-charging': 'A motor hajt és tölt',
		both: 'A motor és az akksi hajt',
		braking: 'A fékezés tölti az akksit',
		coasting: 'Gurul',
		'coasting-charging': 'A gurulás tölti az akksit',
		'warming-up': 'Melegszik a motor',
		'standing-charging': 'A motor tölti az akksit'
	},
	display: 'Az autó saját kijelzője',
	nextPage: 'Következő oldal',
	tripPage: 'Összes vagy napi',

	astray: {
		there: 'Az ovi nem erre van, de itt is szép.',
		back: 'Haza nem erre kell menni, de itt is szép.'
	},
	takeBack: 'Vigyél vissza',
	parks: {
		further: 'Majdnem jó! Menj egy kicsit előrébb.',
		back: 'Majdnem jó! Tolass egy kicsit.',
		left: 'Majdnem jó! Állj egy kicsit balrább.',
		right: 'Majdnem jó! Állj egy kicsit jobbrább.',
		straighter: 'Majdnem jó! Állj egy kicsit egyenesebben.'
	},
	leaves: {
		back: 'Tartsd nyomva a féket, és kitolatsz a helyedről.',
		turn: 'Most fordulj meg, és menj a zöld nyilak felé.'
	},
	pushedMotorway: 'Autópályán ez túl lassú.',
	pushedMotorwayDo: (limit) => `A többiek gyorsan jönnek mögötted. Itt ${limit}-ig mehetsz.`,
	pushed: 'Valaki mögötted is szeretne hazaérni.',
	pushedDo: (limit) => `Itt ${limit}-ig mehetsz.`,
	toRoad: 'Vissza az útra',
	steer: 'Húzd, és kormányzol',
	brake: 'Fék',
	gas: 'Gáz',
	hold: 'Nyomd!',
	police: {
		pass: ['Rendőrautó van mögötted.', 'Húzódj jobbra, és megelőz.'],
		stop: ['A rendőrök beszélni szeretnének veled.', 'Lassíts, és állj meg az út szélén.'],
		gone: [
			'A rendőröket máshová hívták, és elkanyarodtak.',
			'Ezt megúsztad, de innen csak nyugodtan.'
		]
	},
	policeTalk: (kmh, limit) => [
		`„Jó estét! ${kmh} km/h-val jött, itt pedig ${limit} a megengedett.`,
		'Ma este jávorszarvasok járnak erre, úgyhogy csak óvatosan. Jó utat!”'
	],
	wheels: ['bal első', 'jobb első', 'bal hátsó', 'jobb hátsó'],
	tire: {
		flat: (wheel) => `Lapos a ${wheel} gumid.`,
		hedgehog: (wheel) => `Egy sün kiszúrta a ${wheel} gumidat.`,
		hedgehogMore:
			'Nem esett baja, csak megsértődött. A valóságban télen aludna, és gumit se tudna kiszúrni.',
		nails: (wheel) => `Az útépítésnél egy szög kiszúrta a ${wheel} gumidat.`,
		plank: (wheel) => `Az útépítésnél egy törött deszka kiszúrta a ${wheel} gumidat.`,
		todo: 'Lassan továbbmehetsz, vagy megállsz, és kereket cserélsz.',
		put: 'Felteszem a pótkereket',
		stop: 'Előbb állj meg',
		fast: 'A pótkerékhez ez túl gyors.',
		fastMore: (kmh) => `Legfeljebb ${kmh} km/h-val szabad menni vele.`,
		spare: 'Most a pótkeréken mész.',
		spareMore: (kmh) =>
			`Keskeny, és kevésbé tapad, úgyhogy ne menj ${kmh} km/h-nál gyorsabban. Másik pótkereked nincs.`
	},

	trip: 'Megyünk a gyerekekért',
	tripText: 'Menj el az oviba, és hozd haza a gyerekeket, minél kevesebb benzinnel.',
	free: 'Ki az estébe',
	freeText: 'Ennek az útnak nincs vége. Nézd meg, meddig jutsz, minél kevesebb benzinnel.',
	keyGas: 'gáz',
	keyBrake: 'fék',
	keySteer: 'kormány',
	drive: 'Indulás',
	toFree: 'Szabad vezetés',
	toTrip: 'Irány az ovi',
	late: 'Bocsi, elkéstünk!',
	lateText: 'Az ovi már bezárt, de valaki megvárt a gyerekekkel, és kaptak egy ráadás banánt.',
	there: 'Ott vannak!',
	thereText: 'Mindkét gyerek a helyén ül, és be van kötve.',
	thereFuel: (liters, per100) => `Idáig ${liters} l benzin fogyott, ez ${per100} l/100 km.`,
	driveHome: 'Indulás haza',
	paused: 'Szünet',
	driveOn: 'Megyek tovább',

	ends: {
		car: 'Nekimentél egy másik autónak',
		lorry: 'Nekimentél egy kamionnak',
		tractor: 'Nekimentél annak, aki előtted döcögött',
		truck: 'Nekimentél egy parkoló teherautónak',
		board: 'Belehajtottál az útépítésbe',
		digger: 'Nekimentél egy markolónak',
		elk: 'Nekimentél egy jávorszarvasnak',
		police: 'Nekimentél egy autónak, és pont egy rendőrautónak',
		tree: 'Nekimentél egy fának',
		rock: 'Nekimentél egy sziklának, ami a jégkorszakból maradt itt',
		house: 'Belehajtottál valakinek a házába',
		bales: 'Szénába hajtottál, az legalább puha',
		rail: 'Nekimentél a korlátnak, de megfogott',
		wall: 'Nekimentél egy betonfalnak, de megfogott',
		river: 'Beleestél a folyóba, és hideg',
		roll: 'Felborult az autó',
		stuck: 'Elakadtál a mély hóban',
		flat: 'Ez volt a második defekted'
	},
	fine: 'Mindenki jól van.',
	more: 'Bővebben',
	less: 'Rövidebben',
	around: 'Húzd a képet, és körülnézhetsz az autó körül.',
	fineHedgehog: 'Mindenki jól van, a sün is.',
	oneSpare: 'Az autóban csak egy pótkerék van, úgyhogy innen már nem megy tovább.',
	mended: 'Az autó újra olyan, mint új, mehetsz tovább. Az eddig elfogyott benzin viszont számít.',
	drove: (km) => `${km} km-t mentél.`,
	droveOn: (km, per100) => `${km} km-t mentél, körülbelül ${per100} l/100 km-es fogyasztással.`,
	record: 'Ez a leghosszabb utad eddig!',
	again: 'Még egyszer',

	airbags: {
		none: 'A légzsákok nem nyíltak ki.',
		both: 'Előtted és melletted is kinyíltak a légzsákok.',
		front: (kmh, needs) =>
			`Kinyíltak az első légzsákok. Az autónak ez olyan volt, mintha ${kmh} km/h-val mentél volna falnak, és nagyjából ${needs} km/h-tól nyílnak ki.`,
		left: 'Kinyíltak a bal oldali légzsákok: az egyik az ülésben, a másik az ablakok fölött.',
		right: 'Kinyíltak a jobb oldali légzsákok: az egyik az ülésben, a másik az ablakok fölött.',
		unlocked:
			'Az ajtózárak kioldottak, és villog a vészvillogó, hogy könnyen megtaláljon a segítség.',
		facts: {
			front: [
				'Mindegyik nagyjából 30 ezredmásodperc alatt telt meg. Egy pislogás háromszor ennyi.',
				'A hátuljukon lévő lyukakon rögtön ki is engedik a gázt. Ezért süppedsz beléjük, mint egy párnába, és nem pattansz vissza.',
				'Úgy tűnik, az utas légzsákja akkor is kinyílik, ha nem ül ott senki. A könyv nem ír az ülésbe épített mérlegről, csak egy kapcsolóról, amit a kulccsal lehet elfordítani.',
				'Először a biztonsági övek dolgoztak. Megfeszültek, a légzsákok pedig segítettek nekik.',
				'Az egyik a kormány alatt van, a térdednél. Ez nem engedi, hogy előrecsússz az öv alatt.'
			],
			side: [
				'Közted és az ajtó között csak egy tenyérnyi hely van, ezért ezek feleannyi idő alatt telnek meg, mint az elsők.',
				'Az ablakok fölötti a hátsó soron is túlér. Nincs rajta lyuk, ezért tovább marad tele.',
				'Az oldallégzsák a háttámlában van, így mindig melletted van, akárhová tolod az ülést. Ezért kell az üléshuzaton nyílást hagyni neki.'
			],
			roll: [
				'A kezelési könyv szerint ebben az autóban nincs borulásérzékelő. A légzsákok azért nyíltak ki, mert a föld oldalról ütötte meg az autót.'
			]
		},
		behind: 'Ha hátulról jön az ütés, zárva maradnak, mert az ülés és a fejtámla megfog.',
		rolled: 'Ebben az autóban a borulástól még nem nyílnak ki. Ilyenkor a biztonsági öv tart meg.',
		light: (lost, needs) =>
			`Az ütés túl gyenge volt hozzá. Akkor nyílnak ki, ha akkorát ütközöl, mintha nagyjából ${needs} km/h-val mennél falnak, te viszont csak ${lost} km/h-t veszítettél. Egy ilyen kis koccanásnál a biztonsági öv egyedül jobban véd.`,
		beside: (kmh) =>
			`Az ütés túl gyenge volt hozzá. Oldalról akkor nyílnak ki, ha akkora az ütés, mintha egy másik autó nagyjából ${kmh} km/h-val hajtana az ajtódnak.`
	},

	way: {
		label: 'Az út',
		waits: 'Az ovinál',
		there: 'Ovi',
		back: 'Otthon',
		at: ':',
		closes: (time) => `zár: ${time}`,
		closed: (time) => `bezárt: ${time}`,
		next: (place, far) => `${place}: ${far}`,
		mark: 'állj a zöld jelre',
		score:
			'Az eddigi pontjaid, 100-ból: 50 jár az útért oda-vissza, és legfeljebb 50 azért, ha kevés benzin fogy',
		progress: 'Az út oda-vissza'
	},
	machine: {
		label: 'Mi forog az autó belsejében?',
		show: 'Mutasd, mi forog belül',
		hide: 'Rejtsd el, mi forog belül',
		row: 'Mi forog belül?',
		shown: 'látszik',
		hidden: 'nem látszik',
		slower: (times) => `${times}× lassítva`,
		rpm: (n) => `${n}/perc`,
		engine: 'Benzinmotor',
		generator: 'Generátor',
		motor: 'Hajtómotor',
		gives: (kw) => `hajt, ${kw}`,
		noFuel: 'benzin nélkül forog',
		rests: 'pihen',
		along: 'csak forog vele',
		pushes: (kw) => `hajt, ${kw}`,
		makes: (kw) => `termel, ${kw}`
	},
	places: {
		driveway: {
			next: 'kocsibeálló',
			before: 'a kocsibeálló előtt',
			on: 'a kocsibeállón',
			from: 'a kocsibeállótól'
		},
		street: {
			next: 'a ti utcátok',
			before: 'az utcátok előtt',
			on: 'az utcátokban',
			from: 'az utcátoktól'
		},
		village: { next: 'falu', before: 'a falu előtt', on: 'a faluban', from: 'a falutól' },
		country: {
			next: 'országút',
			before: 'az országút előtt',
			on: 'az országúton',
			from: 'az országúttól'
		},
		bridge: { next: 'híd', before: 'a híd előtt', on: 'a hídon', from: 'a hídtól' },
		ramp: {
			next: 'felhajtó',
			before: 'a felhajtó előtt',
			on: 'a felhajtón',
			from: 'a felhajtótól'
		},
		motorway: {
			next: 'autópálya',
			before: 'az autópálya előtt',
			on: 'az autópályán',
			from: 'az autópályától'
		},
		local: {
			next: 'az ovihoz vezető út',
			before: 'az ovihoz vezető út előtt',
			on: 'az ovihoz vezető úton',
			from: 'az ovihoz vezető úttól'
		},
		school: {
			next: 'az ovi utcája',
			before: 'az ovi utcája előtt',
			on: 'az ovi utcájában',
			from: 'az ovi utcájától'
		},
		yard: { next: 'parkoló', before: 'a parkoló előtt', on: 'a parkolóban', from: 'a parkolótól' }
	},
	resume: (from) => `Tovább ${from}`,

	legs: { there: 'odafelé', back: 'hazafelé' },
	atEnd: { there: 'az ovihoz érve', back: 'hazaérve' },
	tips: {
		stop: (liters, where, from) =>
			`A legdrágább fékezésed ${where} volt: ${from} km/h-ról fékeztél megállásig, és ez ${liters} l benzinedbe került. Ha előbb leveszed a lábad a gázról, az autó magától lelassul, és ennyit megspórolsz.`,
		slow: (liters, where, from, to) =>
			`A legdrágább fékezésed ${where} volt: ${from} km/h-ról ${to} km/h-ra fékeztél, és ez ${liters} l benzinedbe került. Ha előbb leveszed a lábad a gázról, az autó magától lelassul, és ennyit megspórolsz.`,
		brakes: (times, liters) =>
			`A legerősebb fékezésen kívül még ${times} alkalommal fékeztél, ez összesen ${liters} l benzin. Vedd le a lábad a gázról, amint látod, hogy lassítanod kell majd.`,
		speeding: (liters) =>
			`A gyorshajtás ${liters} l-be került. Minél gyorsabban mész, annál több benzin kell a légellenállás ellen.`,
		motorway: (kmh, liters) =>
			`Az autópályán ${kmh} km/h-val ${liters} l-t spóroltál volna, és csak nagyjából tíz másodperccel érsz oda később.`,
		battery: (liters) =>
			`Az akksi a végére lemerültebb lett, mint induláskor. Nagyjából ${liters} l benzin kell, hogy visszatöltődjön, úgyhogy ezt is beleszámoljuk. Ha finomabban nyomod a gázt, kevesebbet vesz ki belőle az autó.`,
		creep: (liters) =>
			`Ha sokkal lassabban mész, mint a többiek, azzal kevesebbet spórolsz, mint gondolnád, mert tovább megy a fűtés és a világítás. Ezen az úton ${liters} l ment el rájuk.`,
		cold: (liters) =>
			`A motor bemelegítésére ${liters} l ment el, és ezt nem lehet megúszni. Ha viszont egy úttal két dolgot is elintézel, csak egyszer kell bemelegednie.`
	},
	home: {
		title: 'Mindenki hazaért',
		late: 'Az oviból egy kicsit késve hoztad el őket, de megbocsátják.',
		liters: 'liter',
		points: 'pont a 100-ból',
		usual: 'Ennyi szokott fogyni egy Prius Plusban egy ilyen téli úton',
		usualValue: (per100) => `kb. ${per100}, a mi becslésünk`,
		bestBefore: 'Eddig ez volt a legjobb utad',
		best: 'A legjobb utad',
		thisOne: 'ez a mostani',
		there: 'Az oviba',
		back: 'Haza, a gyerekekkel',
		where: 'Mire ment el a benzin?',
		shares: {
			air: 'Légellenállás',
			rolling: 'Gördülés hideg gumikon',
			brakes: 'Fékezés',
			cold: 'A motor bemelegítése',
			heat: 'Fűtés',
			aside: 'Lámpák, ventilátorok',
			climbs: 'Emelkedők'
		},
		minutes: (n) => `${n} perc`,
		next: 'Mit csinálhatsz legközelebb másképp?',
		again: 'Még egyszer',
		free: 'Szabad vezetés',
		how: (way, points, most, all, usual) =>
			`Így jönnek ki a pontok: az útért oda-vissza ${way} jár. A fogyasztásodért ${points} pontot kaptál, a lehetséges ${most} közül. ${all} l/100 km-es átlagért az összes jár, ${usual}-ért a fele.`,
		held: 'Egy darabig feltartottál másokat, ezért egy kicsit kevesebb lett.',
		estimates:
			'A literek mind becslések. Ha az akksi a végére lemerültebb, mint induláskor, azt is benzinnek számoljuk.'
	},

	controls: 'Gombok',
	close: 'Bezárás',
	rows: {
		look: 'Nézet',
		seat: 'a vezetőülésből',
		behind: 'hátulról',
		lights: 'Lámpák',
		stability: 'Menetstabilizáló',
		on: 'bekapcsolva',
		off: 'kikapcsolva',
		slides: 'kikapcsolva, így könnyebben megcsúszik az autó',
		gear: 'Fokozat',
		b: 'B: gáz nélkül jobban lassul, hosszú lejtőn jön jól',
		d: 'D: a szokásos',
		display: 'Az autó kijelzője',
		large: 'nagyban',
		small: 'az autóban',
		picture: 'Kép',
		quality: {
			auto: 'automatikus: éles, amíg bírja a készülék',
			high: 'mindig éles, de akadozhat',
			low: 'kevésbé éles, de simább'
		},
		sound: 'Hang',
		talks: 'Amit a gyerekek mondanak',
		anew: 'új utat kezd',
		wipers: 'Első ablaktörlők',
		lever: {
			auto: 'automatikus: akkor töröl, ha vizes az üveg',
			slow: 'lassú',
			fast: 'gyors',
			off: 'kikapcsolva'
		},
		rear: 'Hátsó ablaktörlő',
		rears: { off: 'kikapcsolva', pauses: 'szakaszos', on: 'folyamatos' },
		washFront: 'Szélvédő mosása',
		tank: (percent) => `az ablakmosó tartálya ${percent}%-ig van tele`,
		washRear: 'Hátsó ablak mosása',
		far: 'a víz pár másodperc alatt ér oda'
	},
	lights: {
		off: 'kikapcsolva',
		position: 'helyzetjelző',
		low: 'tompított fény',
		high: 'távolsági fény'
	},
	keysTitle: 'További billentyűk',
	keys: [
		['W A S D', 'vezetés, mint a nyilakkal'],
		['Q E', 'irányjelző'],
		['I', 'az autó kijelzőjének következő oldala'],
		['O', 'összes vagy napi, ugyanott'],
		['P', 'szünet'],
		['K', 'hátranézel a gyerekekre'],
		['F', 'kerékcsere defektnél'],
		['R', 'vissza az útra'],
		['Húzás', 'körülnézel, legfeljebb 5 km/h-nál'],
		['Görgő', 'közelebb vagy távolabb'],
		['Shift Húzás', 'arrébb viszed a képet (vagy húzd a jobb gombbal)']
	],
	touch:
		'A kormányzáshoz húzd az ujjad bárhol a képen. A tolatáshoz állj meg, aztán nyomd meg még egyszer a féket, és tartsd nyomva. Ha körül akarod nézni az autót, állj meg, engedd el a pedálokat, és húzd a képet egy ujjal. 5 km/h-ig két ujjal arrébb viheted a képet, és nagyíthatsz. Dupla koppintásra visszajön a szokásos nézet.',
	stuck:
		'Ha lementél az útról, és nem jutsz vissza, várj két másodpercet, és megjelenik egy „Vissza az útra” gomb.',
	notes:
		'Egy sün vagy egy szög kiszúrhatja a gumidat. Ilyenkor állj meg, és tedd fel a pótkereket. Csak egy van belőle. A literek becslések, de közel vannak ahhoz, amit az ilyen autók tulajdonosai feljegyeznek. Az autó kijelzőjén az eco-pontszám is becslés.',
	windows:
		'Az úton lévő sótól beszürkülnek az ablakok. Ha már koszosak, megjelenik egy mosógomb. Tartsd nyomva, a törlők maguktól indulnak utána. A sarkokat nem érik el, ahogy az igazi autón sem.',
	wash: {
		front: 'Elöl',
		rear: 'Hátul',
		frontTitle: 'Szélvédő mosása (J)',
		rearTitle: 'Hátsó ablak mosása (U)',
		smears: 'A törlő ezt csak szétkeni, le is kell mosni.',
		dry: 'Száraz az üveg, és így a törlő megkarcolhatja.',
		empty: 'Kifogyott az ablakmosó.'
	},

	kids: {
		in: [
			[0, 'Ezer éve várunk! Rajzoltam neked valamit. Krumpli.'],
			[1, 'Van egy kavics a zsebemben. Alszik.'],
			[0, 'Leves volt. Barna volt, de azért finom.']
		],
		any: [
			[1, 'Ott vagyunk már?'],
			[0, 'A fák nem unatkoznak?'],
			[1, 'Elszaladt a kesztyűm.'],
			[0, 'Ha nagy leszek, én vezetek, te meg ülhetsz itt.'],
			[1, 'Nem vagyok álmos. Csak a szemem pihen.'],
			[0, 'Most árammal megyünk? És most? És most?'],
			[1, 'Látom a holdat. Jön utánunk.'],
			[0, 'Tudok egy dalt. Negyven versszak.']
		],
		bridge: [
			[0, 'A halak tudják, hogy itt vagyunk fent?'],
			[1, 'Szia, víz!']
		],
		motorway: [
			[1, 'Az a kamion nagyon nagy. Azt kérem.'],
			[0, 'Mindenki siet. Elkésnek a levesről?']
		],
		elk: [
			[1, 'Nagy tehén!'],
			[0, 'Rám nézett az a szarvas. Most már barátok vagyunk.']
		],
		police: [[1, 'Kék! Kék! Kék!']],
		hedgehog: [
			[0, 'Kérj tőle bocsánatot!'],
			[1, 'Csak mérges. Én is szoktam mérges lenni.']
		],
		brakes: [
			[1, 'Hííí! Még egyszer!'],
			[0, 'Elrepült a mazsolám.']
		],
		slow: [[0, 'Az előbb integetett nekünk egy csiga.']],
		crash: [
			[0, 'Bumm! Csináld még egyszer!'],
			[1, 'Jól vagyunk. De felébredt a kavicsom.']
		],
		last: [
			[0, 'Látom a házunkat! Ja nem, az egy pajta.'],
			[1, 'Én érek be elsőnek. Már el is indultam.']
		],
		home: [
			[1, 'Holnap megint megyünk?'],
			[0, 'Ügyesen vezettél. Kapsz egy fél mazsolát.']
		]
	},
	quote: (text) => `„${text}”`
};
export default drive;
