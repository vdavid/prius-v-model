import type { Texts } from '../en';
import places from './places';

const lab: Texts['lab'] = {
	title: 'Labor',
	lead: 'Itt azokkal a tesztekkel játszhatsz, amiket a 3D-modellen futtatunk. A modell hibáit keressük velük, úgyhogy ha itt valami ereszt, az jó eséllyel a mi hibánk, az igazi autóval nincs baj.',
	older: (day) =>
		`Néhány teszt óta már változott a modell. A legrégebbi eredmény dátuma: ${day} Hogy melyikeket érinti, azt az Eső és a Folyadékok oldalán látod.`,
	views: {
		rain: 'Locsold meg az autót esővel vagy slaggal, nyisd ki valamelyik ajtaját, és kövesd a vizet, ahogy befolyik az ajtóba, aztán alul kifolyik.',
		fluids:
			'Töltsd fel az autó valamelyik körét, nézd meg, merre megy a folyadék, és mi történik, ha lejön egy cső.',
		open: 'Mozgasd az ajtókat, az ablakokat, az üléseket és a kerekeket, és nézd meg, hol ütköznek egymásba a modellünk alkatrészei.',
		balance:
			'Ültess be embereket, pakolj be csomagokat, és nézd meg, mennyit visznek a tengelyek. Vagy engedd el a csomagtérajtót.'
	},
	elsewhere: 'Ha tetszett, ez is érdekelhet',
	more: [
		{
			path: '/course/generator',
			name: 'A bolygómű lassítva',
			text: 'Lecke, amiben te forgatod a fogaskerekeket.'
		},
		{
			path: '/films',
			name: 'Filmek ugyanezekből a tesztekből',
			text: 'Például egy henger, amíg kettőt fordul a motor.'
		}
	],

	live: 'Élő, egyszerűsített.',
	recorded: 'Felvétel.',
	car: (view) => `Az autó: ${view}`,
	failed: 'Az autó nem töltődött be. Lehet, hogy megszakadt a kapcsolat.',
	again: 'Próbáld újra',
	loading: (percent) => `Töltődik az autó, ${percent}%`,
	oldWalls: (day) =>
		`Ennek a tesztnek a dátuma: ${day} Azóta változott a modell, úgyhogy egy-két fal ma már máshol lehet.`,
	fullTest: 'Mit talált a teljes teszt?',
	through: 'Átlátszó karosszéria',
	right: (name) => `${name} (jobb oldali)`,

	rain: {
		without:
			'A böngésződ számolja, ugyanazokkal a szabályokkal, mint a mi esőtesztünk. Kimarad belőle, hogy a szél a már leesett vizet is fújja, hogy a cseppek megtapadnak egy perem alján, és a nagyon vékony rések is.',
		busy: 'Kiszámolja, merre mehet a víz',
		scenes: {
			car: {
				name: 'Egész autó',
				say: 'Itt 8 mm-es kockákból áll az autó. Az igazi tömítések és illesztések ennél finomabbak, úgyhogy itt több víz jut be, mint egy igazi autóba.'
			},
			'front-door-slot': {
				name: 'Az ajtó belsejében',
				say: 'Az ablakon lefolyó eső átjut a tömítésen, be az ajtóba. Ez normális: az ajtó belseje arra készült, hogy vizes legyen. Az utasteret a kárpit mögötti fólia tartja szárazon, a víz pedig az ajtó alsó élén lévő réseken folyik ki.'
			},
			cowl: {
				name: 'Az ablaktörlők alatt',
				say: 'A szélvédőről lefolyó víz egy vályúba érkezik az ablaktörlők alatt. Az igazi autóban a két végén kifolyik. Azokat a lefolyókat még nem rajzoltuk meg, ezért itt megtelik a vályú.'
			},
			tailgate: {
				name: 'Csomagtérajtó',
				say: 'Egy kis eső a csomagtérajtóba is bejut. Az alsó élén lévő lyukakon folyik ki.'
			}
		},
		lids: {
			fl: 'Vezető ajtaja',
			fr: 'Utas ajtaja',
			rl: 'Bal hátsó ajtó',
			rr: 'Jobb hátsó ajtó',
			hood: 'Motorháztető',
			tailgate: 'Csomagtérajtó'
		},
		winds: ['Szemből', 'Hátulról', 'Balról', 'Jobbról'],
		strengths: ['szitálás', 'eső', 'erős eső', 'zuhé', 'felhőszakadás'],
		missing: 'Ez a teszt még nem futott le, úgyhogy egyelőre nincs mit mutatni.',
		water: 'Víz',
		rain: 'Eső',
		glass: 'Az ablakon lefolyó víz',
		much: 'Mennyi essen?',
		perSecond: (ml) => `${ml} ml másodpercenként`,
		perHour: (mm, strength) => `óránként ${mm} mm, ${strength}`,
		wind: 'Szél',
		hose: 'Slaggal',
		hoseMove: 'Koppints máshová, és oda viszi a slagot.',
		hoseStart: 'Koppints az autóra ott, ahová a vizet szeretnéd.',
		open: 'Nyiss ki valamit',
		openNote: 'Azt az esőt, ami a nyitott ajtó külső felére esik, nem követjük.',
		look: 'Nézz bele',
		cut: 'Vágd fel az autót',
		cutAt: 'Hol legyen a vágás?',
		time: 'Sebesség',
		faster: (times) => (times === 1 ? 'mint a valóságban' : `${times}× gyorsabban`),
		slow: (times) => `, de ez a gép csak ennyit bír: ${times}`,
		now: 'Hol van most a víz?',
		landed: 'Eddig leesett',
		still: 'Még az autón vagy benne van',
		gone: 'Lefolyt',
		wet: 'Bejutott oda, ahol száraznak kéne lennie',
		crowded: 'Ennél több vizet egyszerre nem tudunk követni, úgyhogy elállt az eső.',
		fault:
			'Erről a hibáról tudunk: a mi modellünkben csukott ajtókkal is bejut egy kis víz az utastér hátuljába, a tető szélén lévő réseken.',
		dry: 'Szárítsd meg az autót',
		found:
			'Ezt a saját tesztünkkel vettük fel, csukott autóval. Mindegyik sor vagy a modell hibája, vagy egy lefolyó, amit még nem rajzoltunk meg.',
		show: 'Mutasd az autón',
		into: (where) => `Víz jut be ide: ${where}`,
		gap: (mm, parts) => `${mm} mm-es résen, két alkatrész között: ${parts}`,
		stands: (much, mm) => `Itt ${much} víz áll meg, ${mm} mm mélyen`,
		on: (parts) => `Ezen: ${parts}`,
		wheres: { 'above the engine': 'a motor fölé' }
	},

	fluids: {
		without:
			'A böngésződ számolja, azokban az üregekben, amiket a szivárgástesztünk talált a modellben. Kimarad belőle a pumpa nyomása, az, hogy mennyire szűkek a csövek, és azok a kupakok, amik visszatartanák a folyadékot.',
		busy: 'Kis kockákkal tölti meg az üregeket',
		loops: {
			'engine-coolant': {
				name: 'Motor hűtővize',
				say: 'A hűtővíz a motor hőjét a hűtőhöz és a fűtéshez viszi. Amíg hideg a motor, a kipufogótól is vesz fel meleget.'
			},
			'hybrid-coolant': {
				name: 'Hibrid hűtővíz',
				say: 'Az inverternek és a villanymotoroknak saját köre van, saját pumpával és hűtővel, mert ezeknek hűvösebbnek kell maradniuk, mint a benzinmotornak.'
			},
			'engine-oil': {
				name: 'Motorolaj',
				say: 'Csak azokat a járatokat látod, ahol a pumpa nyomás alatt tartja az olajat: a szűrőkosártól a szűrőn át fel a motorblokkba és a hengerfejbe. Az olajteknőben álló olajat nem mutatjuk.'
			},
			'brake-lines': {
				name: 'Fékfolyadék',
				say: 'A motorháztető alatti fékrásegítőtől megy mind a négy kerékhez. A csöveket vastagabbra rajzoltuk, hogy követni tudd őket.'
			},
			'washer-fluid': {
				name: 'Ablakmosó',
				say: 'Egyetlen tartály szolgálja ki a szélvédőt és a hátsó ablakot. Az alján mindkettőnek külön pumpája van. A hátsó ablak vize nagyjából 6 métert tesz meg, végig az autón.'
			},
			'intake-air': {
				name: 'Szívott levegő',
				say: 'A motor a hűtőrács mögötti nyíláson szívja be a levegőt. Az átmegy a légszűrőn és a fojtószelepen, aztán a négy hengerbe jut.'
			},
			exhaust: {
				name: 'Kipufogógáz',
				say: 'A motor kitolja az elégett gázt a négy hengerből, át a két katalizátoron és a dobokon, egészen a kipufogó végéig.'
			},
			'battery-air': {
				name: 'Akksi levegője',
				say: 'A hibrid akksi a két első ülés között van. A jobb első ülés alatt egy ventilátor beszívja az utastér levegőjét, és a cellák közé fújja, hogy hűtse őket.'
			}
		},
		missing: 'Ez a teszt még nem futott le, úgyhogy egyelőre nincs mit feltölteni.',
		filling: 'Töltődik',
		flowing: 'Áramlik',
		full: 'Tele van',
		reached: (percent, part) => `${percent}%. Most ért ${part}.`,
		start: 'az elejére',
		all: 'Mindenhová eljutott.',
		fillAgain: 'Töltsd fel újra',
		off: (part) => `Ezt vetted le: ${part}`,
		sucked:
			'A motor most a lyukon szívja be a levegőt (narancssárga), és ami a lyuk előtt van, oda nem jut.',
		blown: 'A gáz most kimegy a lyukon, és ami a lyuk után van, oda nem jut.',
		places,
		without2: (parts) => `Most nem jut levegő ide: ${parts}.`,
		andMore: (n) => `még ${n} helyre`,
		back: 'Tedd vissza',
		out: 'Eddig kifolyt',
		outAll: 'Összesen ennyi fog kifolyni',
		stays: 'Bent marad, mert a lyuknál lejjebb van',
		falls: 'Itt egyenesen a földre folyik. Az igazi autóban más alkatrészek is útban lennének.',
		backFill: 'Tedd vissza, és töltsd fel újra',
		take: 'Vegyél le egy csövet vagy alkatrészt',
		takeGas: 'Vegyél le egy csövet',
		around: 'Mutasd a körülötte lévő alkatrészeket',
		recorded: 'Felvétel.',
		holds: (ours, toyota) =>
			`A mi modellünkben ${ours} l fér ebbe a körbe${toyota ? `, a Toyota szerint ${toyota}` : ''}.`,
		leaks: (n) =>
			n === 0
				? 'Sehol sem ereszt.'
				: n === 1
					? 'Egy helyen ereszt a modellünk, ezt még meg kell javítanunk:'
					: `${n} helyen ereszt a modellünk, ezeket még meg kell javítanunk:`,
		slit: (mm) => `${mm} mm-es rés`,
		at: (parts) => `Itt: ${parts}`,
		washers: {
			without:
				'A böngésződ kiszámolja, milyen gyorsan folyik a víz: a csöveink hosszából, szélességéből és magasságából, meg a pumpa nyomásából. Azt is, hogy az üvegen hová érkeznek a sugarak. Az, ahogy a cseppek szétszóródnak, megtapadnak és lefolynak, csak rajz, és messziről a csöveket is vastagabbnak rajzoljuk.',
			wash: { front: 'Mosd le a szélvédőt', rear: 'Mosd le a hátsó ablakot' },
			hint: 'Koppints egy gombra, vagy tartsd nyomva, és addig megy a pumpa.',
			coming: 'Úton van a víz',
			reached: (percent, part) => `${percent}%. Most itt jár: ${part}`,
			spraying: {
				front: 'Spricceli a szélvédőt',
				rear: 'Spricceli a hátsó ablakot'
			},
			rate: (ml) => `Másodpercenként nagyjából ${ml} ml.`,
			leaking: 'Kifolyik, mielőtt az üveghez érne',
			nothing: (part) => `Nem jut tovább onnan, ahol ez volt: ${part}`,
			empty: 'Kiürült a tartály',
			ready: 'Lehet mosni',
			start: 'A tartály tele van, a csövek még üresek.',
			held: 'A motorháztető alatti szelep bent tartja a vizet a csövekben, így a következő sugár szinte azonnal jön.',
			back: 'A hátsó csőben a modellünk szerint nincs szelep, ezért a víz visszafolyik a tartályba, amíg mindkettőben egy magasságban nem áll.',
			used: 'Eddig elfogyott',
			left: 'Ennyi maradt a tartályban',
			refill: 'Töltsd fel a tartályt',
			dry: 'Töröld szárazra az ablakokat',
			first:
				'Mosás előtt tedd vissza ezt az alkatrészt, mert nélküle a tartályból nem jut víz a pumpákhoz.',
			take: { tank: 'A tartálynál', front: 'A szélvédő felé', rear: 'A hátsó ablak felé' },
			side: { right: 'jobb', left: 'bal' },
			why: 'Miért van két pumpa?',
			whyText:
				'Így mindkét gomb csak a saját ablakára visz vizet. Ez az egyik szokásos megoldás. Sok más autóban egyetlen pumpa van, ami mindkét irányba tud forogni, és szelepek döntik el, melyik csőbe megy a víz. Ebben biztosak vagyunk, mert egy nagy pumpagyártó mindkét fajtát árulja.',
			sure: 'Mennyire biztos ez?',
			sureText:
				'A boltok szerint egy ilyen hátsó pumpa percenként nagyjából 2 litert szállít, úgyhogy mindkettőnél ezzel számolunk. A pumpa nyomását, a csövek és a fúvókák belső méretét, meg azt, hogy mennyire terül szét a sugár, mi tippeltük. A szelep rajta van a Toyota rajzain, és valószínű, hogy tényleg visszatartja a vizet. A fúvókák irányát is tippeltük: az utasoldali sugár nagyjából harmada olyan helyre esik, ahová az ottani ablaktörlő nem ér el.',
			tank: 'A Toyota japán kézikönyvéből 4,5 litert idéznek erre a tartályra, úgyhogy a miénk túl kicsi.',
			blocked: (mm) =>
				`A modellünkben a motorháztető hátsó széle az első sugarak útjában van, ${mm} mm-re a fúvókáktól. Ez a mi hibánk. Itt átengedjük rajta a vizet.`
		}
	},

	open: {
		without:
			'A mozgás élő. Hogy mi mihez ér hozzá, azt a saját tesztünk mérte meg, néhány helyzetben. Mindig a legközelebbinek az eredményét látod. Ami alaphelyzetben is összeér, az nincs a listán.',
		moves: {
			'front-door-turn': { name: 'Első ajtók', ends: ['csukva', 'nyitva'] },
			'rear-door-turn': { name: 'Hátsó ajtók', ends: ['csukva', 'nyitva'] },
			'front-door-window-turn': { name: 'Első ablakok', ends: ['fent', 'lent'] },
			'rear-door-window-turn': { name: 'Hátsó ablakok', ends: ['fent', 'lent'] },
			'hood-turn': { name: 'Motorháztető', ends: ['csukva', 'nyitva'] },
			'tailgate-turn': { name: 'Csomagtérajtó', ends: ['csukva', 'nyitva'] },
			'steering-wheel-turn': { name: 'Kormány', ends: ['ütközésig jobbra', 'ütközésig balra'] },
			'front-lower-arm-swing': { name: 'Első kerekek', ends: ['lelóg', 'felnyomva'] },
			'rear-axle-arm-swing': { name: 'Hátsó kerekek', ends: ['lelóg', 'felnyomva'] },
			'front-seat-left-slide': { name: 'Vezetőülés tologatása', ends: ['hátul', 'elöl'] },
			'front-seat-left-recline': {
				name: 'Vezetőülés háttámlája',
				ends: ['ledöntve', 'előrehajtva']
			},
			'middle-seat-left-slide': { name: 'Középső sor tologatása', ends: ['hátul', 'elöl'] },
			'middle-seat-left-fold': { name: 'Középső sor lehajtása', ends: ['felhajtva', 'lehajtva'] },
			'third-seat-left-fold': { name: 'Hátsó sor lehajtása', ends: ['felhajtva', 'lehajtva'] }
		},
		untested: 'Ezt mozgathatod, de még nem teszteltük, mihez ér hozzá.',
		none: 'Itt semmi sem ütközik semmivel',
		pairs: (n) =>
			n === 1 ? 'Itt két alkatrész egymásba ér' : `Itt ${n} pár alkatrész egymásba ér`,
		deep: (mm) => `${mm} mm-re lóg egymásba`,
		measured: (day, at, poses, pairs) =>
			`A mérés dátuma: ${day} Itt a ${at} helyzetet látod, a megmért ${poses} közül az egyiket. ${
				pairs ? `A teljes úton ${pairs} pár ér össze.` : 'A teljes úton semmi sem ér össze.'
			} Ahol igen, az a modellünk hibája: az igazi alkatrészek elhajlanak, vagy egy kicsit kisebbek.`
	},

	balance: {
		without:
			'Az autó közölt súlyából számoljuk, meg abból, ahogyan a rugókat és a gázrugókat az egyensúlytesztünk ismeri. Kimarad belőle az oldalra dőlés, a gumik rugózása, és hogy pontosan hol van egy-egy ember súlya.',
		none: 'Az egyensúlyteszt eredményét most nem tudtuk beolvasni, úgyhogy egyelőre nincs mit mérlegre tenni.',
		who: 'Ki ül az autóban?',
		seats: {
			driver: 'Vezető',
			front: 'Mellette',
			left: 'Középső sor, bal',
			center: 'Középső sor, közép',
			right: 'Középső sor, jobb',
			'back-left': 'Hátsó sor, bal',
			'back-right': 'Hátsó sor, jobb'
		},
		each: 'Egy ember súlya',
		trunk: 'A csomagtérben',
		roof: 'A tetőn',
		carries: 'Mennyit visznek a tengelyek?',
		rear: 'Hátsó tengely',
		front: 'Első tengely',
		same: 'olyan magasan áll, mint üresen',
		sinks: (mm) => `${mm} mm-rel lejjebb áll, mint üresen`,
		rises: (mm) => `${mm} mm-rel feljebb áll, mint üresen`,
		whole: 'Az egész autó',
		share: 'Ebből az első kerekeken',
		high: 'Súlypont, a föld fölött',
		over: {
			car: (kg) => `Az autó ${kg} kg-mal nehezebb a megengedettnél.`,
			front: (kg) => `Az első tengelyen ${kg} kg-mal több van a megengedettnél.`,
			rear: (kg) => `A hátsó tengelyen ${kg} kg-mal több van a megengedettnél.`
		},
		may: (car, axle) =>
			`Megrakva legfeljebb ${car} kg lehet az autó, és egy-egy tengelyen legfeljebb ${axle} kg.`,
		dot: 'A világos pötty az autó súlypontja.',
		gate: 'A csomagtérajtó',
		openIt: 'Nyisd ki',
		pulls: (kg) => `A ${kg} kg-ja ennyivel húzza lefelé`,
		pushes: 'A két gázrugó ennyivel nyomja felfelé',
		up: 'Ha itt elengeded, magától felemelkedik.',
		down: 'Ha itt elengeded, lecsukódik.',
		shut: 'Csukva van, és úgy is marad.',
		let: 'Engedd el',
		hood: 'A motorháztető',
		hoodSay: (kg, edge, rod) =>
			`A motorháztető ${kg} kg, és nem segít hozzá gázrugó. Az elejénél ${edge} N erővel tudod megemelni, nagyjából annyival, mint egy ${Math.round(+edge / 9.81)} kg-os szatyrot. Nyitva egy vékony rúd támasztja ki, azon nagyjából ${rod} kg van.`
	}
};
export default lab;
