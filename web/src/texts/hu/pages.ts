import type { Texts } from '../en';

const pages: Pick<Texts, 'films' | 'progress' | 'credits' | 'course'> = {
	films: {
		title: 'Filmek',
		lead: 'Ezeket magából a 3D-modellből készítettük. A folyadékos filmeken azt látod, mi mivel van összekötve, és milyen sorrendben telik meg. Azt nem mutatják, milyen gyorsan folyik az igazi autóban.',
		all: {
			'power-split': {
				name: 'A bolygómű',
				text: 'Hogyan osztozik a benzinmotor és a két villanymotor ugyanazokon a fogaskerekeken, négy helyzetben, a valóságnál 300-szor lassabban.'
			},
			'engine-coolant': {
				name: 'A motor hűtővize',
				text: 'Beletöltjük a hűtővizet, és követjük mindenhová, ahová eljut. Így keressük meg azt is, hol ereszt a modell.'
			},
			'hybrid-coolant': {
				name: 'A hibrid hűtővíz',
				text: 'Az inverternek és a villanymotoroknak saját hűtőköre van. A vize sosem keveredik a benzinmotoréval.'
			},
			'engine-oil': {
				name: 'A motorolaj',
				text: 'Az olaj útja az olajteknőtől a pumpán és a szűrőn át egészen a vezérműtengelyekig.'
			},
			'brake-lines': {
				name: 'A fékfolyadék',
				text: 'A fékfolyadék útja a motorháztető alatti fékrásegítőtől mind a négy kerékig.'
			},
			'cylinder-1': {
				name: 'Egy henger',
				text: 'Mi történik egy hengerben, amíg a motor kettőt fordul: beszívja a levegőt, összenyomja, elégeti a benzint, és kitolja a gázt. Hogy pontosan mikor nyílnak a szelepek, az a mi tippünk.'
			},
			'intake-air': {
				name: 'Ahogy a levegő bejut',
				text: 'A levegő útja az autó elejétől a légszűrőn és a fojtószelepen át a szelepekig.'
			},
			egr: {
				name: 'Kipufogógáz, vissza a motorba',
				text: 'Hol van az EGR az autóban, mit köt össze, mire jó, mikor nyit a szelepe, és mit csinál vele a korom. Azt, hogy mennyi gáz megy át rajta, egyszerűsítve mutatja.'
			},
			exhaust: {
				name: 'Ahogy a kipufogógáz kijut',
				text: 'Az elégett gáz útja a szelepektől a katalizátorokon és a két dobon át a kipufogó végéig.'
			},
			airbags: {
				name: 'Hét légzsák',
				text: 'Előbb megfeszülnek az övek, aztán kinyílnak a légzsákok. A film akár 570-szer lassabb a valóságnál. Ez szemléltetés: az idők átlagos autókéi, és a formák egy részét tippeltük.'
			}
		},
		hungarian: 'Magyar feliratokkal.',
		english: 'Angol feliratokkal.'
	},

	progress: {
		title: (now, all) => `${all} alkatrészből ${now} már a helyén van`,
		lead: (percent, placed, all, day) =>
			`Azt szeretnénk, hogy a modellben minden alkatrész benne legyen, aminek ezen az autón neve van. Eddig ${percent} kapott saját formát, és jó okunk van rá, hogy oda tettük, ahol van. A tippekkel együtt ${all} alkatrészből ${placed} van benne a modellben. Utoljára ekkor vetettük össze az alkatrész-katalógussal: ${day}`,
		rows: {
			reason: 'Saját formája van, és tudjuk, miért ott van',
			unwritten: 'Saját formája van, de nem írtuk le, honnan tudjuk a helyét',
			room: 'Saját formája van, és ott van, ahol elfért',
			guessed: 'Saját formája van, de a helyét tippeltük',
			shared: 'Egy másik alkatrész formájának a része',
			missing: 'Még nincs a modellben'
		},
		systems: 'Rendszerenként',
		systemsNote:
			'Az egyes rendszerek alkatrészeiből eddig ennyi van a modellben, a tippekkel együtt.',
		of: (now, all) => `${now} / ${all}`,
		names: {
			body: 'Karosszéria',
			'brakes-and-wheels': 'Fékek és kerekek',
			climate: 'Klíma és fűtés',
			doors: 'Ajtók',
			drivetrain: 'Hibrid hajtás',
			electrics: 'Elektromosság',
			engine: 'Benzinmotor',
			fuel: 'Üzemanyag',
			'hybrid-battery': 'Hibrid akksi',
			interior: 'Utastér',
			'labels-and-tools': 'Matricák és szerszámok',
			lights: 'Lámpák',
			'steering-and-suspension': 'Kormánymű és futómű',
			'wipers-and-washers': 'Ablaktörlők és ablakmosó'
		},
		shapes: 'Mennyire igaziak a formák?',
		shapesNote: (modeled, list) =>
			`A saját listánkon ${list} alkatrész van, és ebből ${modeled} kapott formát. Ennyire jók ezek a formák:`,
		places: 'Honnan tudjuk, mi hol van?',
		placesNote: 'Ugyanezek az alkatrészek, aszerint, hogy honnan tudjuk a helyüket.',
		more: 'Mit tud még a modell?',
		moving: (parts, joints, rules) =>
			`**${parts}** alkatrész tud mozogni. Összesen ${joints} csuklójuk és csúszásuk van, és ${rules} szabály mondja meg, mivel mi mozog együtt.`,
		reasons: (all, known, likely, guess) =>
			`**${all}** alkatrészről leírtuk, mire való. Ebből ${known} esetben forrás is mondja, ${likely} esetben valószínű, ${guess} esetben pedig tippeltünk.`,
		weights: (n) => `**${n}** alkatrésznek találtuk meg a közölt súlyát.`
	},

	credits: {
		title: 'Köszönet',
		lead: 'A modellt David készíti, alkatrészről alkatrészre, de mások munkájára is épít. Nekik jár a köszönet.',
		use: 'Felhasználhatom?',
		useText:
			'Nézz körül, játssz, tanulj belőle, amennyit csak szeretnél, és nyugodtan oszd meg a linkjét. De minden jog fenntartva: kérlek, David kifejezett engedélye nélkül ne másold és ne használd fel a modelleket, a kódot, a szövegeket, a képeket és a filmeket. Ez az AI-ügynökökre és az AI-modellek tanítására is vonatkozik. Ami másoké, annak lentebb ott a saját licence.',
		useAsk:
			'Szívesen dolgoznál rajta te is, vagy csinálnál belőle valami sajátot? [Írj Davidnek](https://veszelovszki.com/contact), kíváncsi az ötletedre!',
		skin: 'Az autó külseje',
		skinText:
			'Az ajtók, a sárvédők, az oldalfalak, a tető, a szélvédő és a csomagtérajtó felülete, meg a kilincsek, a tükrök és a légterelő formája a [„2012 Toyota Prius V”](https://sketchfab.com/3d-models/2012-toyota-prius-v-5fe40140c80a44c2a14a2c7d2028cc22) című modellből való. [Nieve5677](https://sketchfab.com/niev) készítette (iori308408 néven is szerepel), a licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mi változtattunk rajta: kisimítottuk a felületeket, a Prius Plus fotóihoz igazítottuk őket, új orrot, motorháztetőt, lámpákat és hátsó lökhárítót kapott az autó, és nyitható elemekre vágtuk. Ami belül van, az mind a saját munkánk.',
		names: 'Nevek és matricák',
		namesText:
			'A Toyota, a Prius és a Hybrid Synergy Drive név, az embléma, a feliratok és a matricák szövege a Toyota Motor Corporationé. Azért rajzoltuk újra őket, hogy a modellen is az álljon, ami az igazi autón. A Denso, a JTEKT, a Koito, a Tokico és a többi gyártó neve az alkatrészeik matricáin az övék. Egyik cégnek sincs köze ehhez az oldalhoz.',
		made: 'Amivel az oldal készült',
		by: (name, who) => `**${name}**, készítette: ${who}`,
		who: {
			'mrdoob and contributors': 'mrdoob és a közreműködők',
			'the Svelte contributors': 'a Svelte közreműködői',
			'the Hanken Grotesk project authors': 'a Hanken Grotesk projekt szerzői'
		},
		what: {
			'three.js': 'Ez rajzolja az autót.',
			meshoptimizer: 'Ettől lesznek olyan kicsik a 3D-formák, hogy gyorsan betöltődjenek.',
			Svelte: 'Ez működteti az oldalakat.',
			'Tabler Icons': 'Innen van az összes ikon.',
			'Hanken Grotesk': 'A betűtípus, amit épp olvasol.',
			'Open Sans': 'A vezetős játékban az autó saját kijelzőinek a betűi.'
		}
	},

	course: {
		title: 'Ismerd meg ezt az autót az utolsó bevágásig',
		lead: (open, planned) =>
			`Ma ${open} leckét tudsz elvégezni, és még ${planned} van tervben. Az elején arról szólnak, mitől Prius a Prius, a végén pedig arról, miért pont olyan egy alkatrész formája, amilyen.`,
		numbers: ['nulla', 'egy', 'két', 'három', 'négy', 'öt', 'hat', 'hét', 'nyolc', 'kilenc'],
		picture: 'Az autó balról, szemből',
		now: 'Kezdj bele valamelyikbe',
		child: 'Gyerekkel',
		place: (unit, lesson) => `${unit}. fejezet, ${lesson}. lecke`,
		minutes: (n) => `${n} perc`,
		start: 'Kezdem',
		path: 'Az összes lecke',
		pathText: (units, lessons, hours) =>
			`${units} fejezet, ${lessons} lecke. Körülbelül ${hours} óra az egész, de ez csak tipp, amíg páran végig nem mennek rajta. Az első három részt érdemes sorban végigcsinálni. Utána ugorj oda, amiről épp kérdésed van az autóddal kapcsolatban.`,
		states: {
			open: 'már elvégezheted',
			ready: 'tervben van, a modell már meg tudja mutatni',
			fix: 'tervben van, de előbb a modellen kell változtatni',
			missing: 'tervben van, de a legfontosabb alkatrész még hiányzik a modellből'
		},
		unit: (lessons, minutes, open) =>
			`${lessons} lecke, ${minutes} perc${open ? `. Ebből ${open} már kész` : ''}`,
		model: 'Mit csinálsz majd a 3D-modellben?',
		own: 'Mit csinálsz majd a saját autódon vagy az adataiddal?',
		gaps: 'Amit a modell még nem tud megmutatni',
		kids: 'Egy hat év körüli gyerekkel',
		kidsText:
			'Hat rövid lecke, egyenként nagyjából tíz perc, és a gyereknek semmit sem kell olvasnia. Te kérdezel, ő tippel, megtapogatja az igazit, aztán a modellen belenéz.',
		know: 'Miből veszed észre, hogy már tudod?',
		checks: [
			[
				'Még aznap',
				'Minden lecke végén kapsz egy új helyzetet. Próbáld meg elmagyarázni, a modell nélkül.'
			],
			[
				'Pár hét múlva',
				'Tedd fel magadnak újra ugyanazt a pár kérdést, és válaszolj fejből. Ez nehezebb, mint ráismerni a jó válaszra, és pont ettől marad meg. A szókártyák, például az Anki, segítenek, hogy időnként újra előkerüljenek a kérdések.'
			],
			[
				'A fejezet végén',
				'Magyarázd el valakinek, vagy rajzold le papírra. Aztán hasonlítsd össze a modellel, alkatrészről alkatrészre. Ami kimaradt, azt érdemes újra megnézni.'
			]
		],
		shape:
			'Mindegyik lecke ugyanazt az utat járja be. Felidézed, amit már tudsz, és tippelsz. Aztán te magad forgatod meg a dolgot, szavakba öntöd a szabályt, és megnézed, mi történik, ha valami elromlik. A végén a saját autódon is megnézed, és kiderül, mennyire biztos mindez. Pontok és sorozatok nincsenek.'
	}
};
export default pages;
