/** What the things of `things-list.ts` are called in Hungarian, by id: the name, and other words for the search. A test fails when one is missing. */
type Words = [name: string, also?: string];

/** The same on both sides: `{side}` is bal or jobb, `{who}` vezető or utas. */
const both = (all: Record<string, Words>): Record<string, Words> =>
	Object.fromEntries(
		(['left', 'right'] as const).flatMap((side) => {
			const left = side === 'left';
			const id = (text: string) =>
				text.replace('{side}', side).replace('{who}', left ? 'driver' : 'passenger');
			const say = (text: string) =>
				text
					.replaceAll('{side}', left ? 'bal' : 'jobb')
					.replaceAll('{Side}', left ? 'Bal' : 'Jobb')
					.replaceAll('{whose}', left ? 'vezető oldali' : 'utasoldali')
					.replaceAll('{Whose}', left ? 'Vezető oldali' : 'Utasoldali')
					.replaceAll('{Seat}', left ? 'Vezetőülés' : 'Első utasülés')
					.replaceAll('{seat}', left ? 'Vezetőülés' : 'Első utasülés');
			return Object.entries(all).map(
				([key, words]) => [id(key), words.map((one) => say(one!)) as Words] as const
			);
		})
	);

export const THINGS_HU: Record<string, Words> = {
	...both({
		'{who}s-door': ['{Whose} ajtó', '{side} első ajtó vezetőajtó'],
		'rear-{side}-door': ['{Side} hátsó ajtó'],
		'{side}-mirror': ['{Side} külső tükör', 'visszapillantó'],
		'{who}s-window': ['{Whose} ablak az emelőjével', 'ablakemelő {side} első'],
		'front-{side}-fender': ['{Side} első sárvédő', 'dobbetét kerékjárat'],
		'{side}-headlight': ['{Side} fényszóró', 'első lámpa'],
		'{side}-fog-light': ['{Side} ködlámpa és nappali fény', 'ködfényszóró menetfény'],
		'{side}-tail-light': ['{Side} hátsó lámpa', 'féklámpa'],
		'{who}s-seat': ['{Seat}', '{side} első ülés'],
		'middle-{side}-seat': ['Középső sor {side} ülése', 'második sor hátsó'],
		'back-{side}-seat': ['Hátsó sor {side} ülése', 'harmadik sor'],
		'{who}s-seat-belt': ['{Whose} biztonsági öv', 'övcsat övfeszítő {side} első'],
		'{who}s-sun-visor': ['{Whose} napellenző', 'napvédő {side}'],
		'front-{side}-wheel': ['{Side} első kerék a fékjével', 'gumi felni féktárcsa féknyereg'],
		'rear-{side}-wheel': ['{Side} hátsó kerék a fékjével', 'gumi felni féktárcsa féknyereg'],
		'front-{side}-brake': ['{Side} első fék', 'fékbetét féktárcsa féknyereg'],
		'rear-{side}-brake': ['{Side} hátsó fék', 'fékbetét féktárcsa féknyereg kézifék fékpofa'],
		'front-{side}-suspension': [
			'{Side} első futómű',
			'rugóstag rugó lengéscsillapító lengőkar csonkállvány gólyaláb'
		],
		'{side}-drive-shaft': ['{Side} féltengely', 'csukló gumiharang']
	}),
	tailgate: ['Csomagtérajtó', 'csomagtartó ötödik ajtó'],
	hood: ['Motorháztető', 'géptető'],
	'front-bumper': ['Első lökhárító', 'hűtőrács'],
	'rear-bumper': ['Hátsó lökhárító'],
	wipers: ['Első ablaktörlők', 'törlőlapát motor'],
	'rear-wiper': ['Hátsó ablaktörlő', 'törlőlapát'],
	washers: ['Ablakmosó', 'tartály pumpa fúvóka szélvédőmosó'],
	windshield: ['Szélvédő', 'első üveg'],
	cowl: ['Vízterelő a szélvédő alatt', 'vályú'],
	'under-covers': ['Alsó burkolatok', 'motorvédő has'],
	'license-plates': ['Rendszámtáblák'],
	badges: ['Emblémák és feliratok', 'logó'],
	'side-windows': ['Kis oldalablakok', 'háromszög üveg'],
	'body-shell': ['Karosszéria', 'váz tető oldalfal'],
	'front-panel': ['Homlokfal a hűtő körül', 'géptetőzár gerenda zárhíd'],
	'middle-center-seat': ['Középső sor középső ülése', 'második sor hátsó'],
	'middle-row': ['Középső üléssor', 'második sor hátsó ülés'],
	'back-row': ['Hátsó üléssor', 'harmadik sor'],
	'seat-belts': ['Az összes biztonsági öv', 'övcsat'],
	'steering-wheel': ['Kormánykerék', 'kormány légzsák gombok duda'],
	'steering-column': ['Kormányoszlop a kapcsolókarokkal', 'szervokormány motor bajuszkapcsoló'],
	dashboard: ['Műszerfal'],
	speedometer: ['Sebességmérő és a kijelzői', 'műszeregység műszerek'],
	radio: ['Rádió', 'érintőképernyő fejegység'],
	'glove-box': ['Kesztyűtartók'],
	'shift-lever': ['Váltókar', 'sebváltó joystick'],
	'center-console': ['Középkonzol', 'könyöklő pohártartó'],
	airbags: ['Légzsákok és érzékelőik', 'függönylégzsák térdlégzsák'],
	pedals: ['Pedálok', 'gáz fék rögzítőfék'],
	ceiling: ['Tetőkárpit', 'plafon mennyezet'],
	'inside-mirror': ['Belső tükör', 'visszapillantó'],
	'cabin-trim': ['Oszlop- és oldalburkolatok', 'műanyag'],
	'cabin-lights': ['Utastér lámpái', 'belső világítás izzó'],
	carpet: ['Padlószőnyeg és gumiszőnyegek'],
	'trunk-floor': ['Csomagtérpadló', 'csomagtartó'],
	'luggage-cover': ['Csomagtakaró roló', 'kalaptartó'],
	tools: ['Szerszámok és defektjavító készlet', 'emelő vonószem kompresszor'],
	'parking-brake': ['Rögzítőfék (kézifék)', 'lábfék bowden'],
	'brake-pump': ['Fékrásegítő és fékpumpa', 'főfékhenger fékfolyadék'],
	'brake-lines': ['Fékcsövek'],
	'rear-axle': ['Hátsó híd rugókkal és lengéscsillapítókkal', 'futómű'],
	'steering-rack': ['Kormánymű és nyomtávrudak', 'fogasléc gömbfej'],
	subframe: ['Első segédkeret', 'bölcső'],
	engine: ['Benzinmotor'],
	'spark-plugs': ['Gyertyák és gyújtótrafók', 'gyújtás'],
	pistons: ['Dugattyúk és főtengely', 'hajtókar'],
	valves: ['Vezérműtengelyek és szelepek', 'himba bütyköstengely'],
	'timing-chain': ['Vezérműlánc', 'láncfeszítő vezérlés'],
	'cylinder-head': ['Hengerfej', 'hengerfejtömítés szelepfedél'],
	'engine-block': ['Motorblokk', 'forgattyúház'],
	'engine-oil': ['Olajszűrő, olajpumpa és nívópálca', 'olajcsere olajteknő leeresztőcsavar'],
	intake: ['Szívórendszer', 'szívósor fojtószelep'],
	'air-filter': ['Légszűrő és a háza', 'levegőszűrő'],
	egr: ['Kipufogógáz-visszavezetés (EGR)', 'egr szelep hűtő'],
	'fuel-injectors': ['Befecskendezők és elosztócsövük', 'injektor porlasztó'],
	'engine-ventilation': ['Forgattyúház és benzingőz csövei', 'kartergáz'],
	'engine-mounts': ['Motortartó bakok'],
	'engine-cooling': ['Benzinmotor hűtése', 'hűtővíz fagyálló csövek'],
	radiator: ['Vízhűtő és ventilátorai'],
	'water-pump': ['Vízpumpa és termosztát'],
	'inverter-cooling': ['Inverter hűtése', 'hibrid hűtővíz pumpa'],
	exhaust: ['Kipufogó', 'dob'],
	'exhaust-manifold': ['Leömlő a katalizátorral'],
	'heat-recovery': ['Kipufogóhő-visszanyerő', 'hőcserélő'],
	transaxle: ['Hajtómű', 'váltó ecvt p410'],
	'power-split': ['Bolygómű', 'napkerék gyűrűkerék bolygókerék'],
	generator: ['Generátor (MG1)', 'villanymotor önindító'],
	'electric-motor': ['Hajtómotor (MG2)', 'villanymotor'],
	differential: ['Differenciálmű', 'difi kiegyenlítőmű'],
	'parking-lock': ['Parkolózár', 'p fokozat'],
	inverter: ['Inverter', 'átalakító'],
	'high-voltage-cables': ['Nagyfeszültségű kábelek', 'narancssárga kábel'],
	'hybrid-battery': ['Hibrid akkumulátor', 'hibrid akksi lítium'],
	'hybrid-battery-fan': ['Hibrid akksi ventilátora és légcsatornái', 'akku hűtés szűrő'],
	'battery-12v': ['12 V-os akkumulátor', 'akksi segédakku kis akku'],
	'fuel-system': ['Üzemanyagrendszer', 'benzin'],
	'fuel-tank': ['Üzemanyagtank', 'benzintank'],
	'fuel-pump': ['Üzemanyagpumpa és szintjeladó', 'benzinpumpa ac pumpa úszó'],
	'fuel-filler': ['Tankolónyílás', 'tanksapka tankajtó betöltőcső'],
	'air-conditioning': ['Klímacsövek', 'légkondi kompresszor klímagáz klímahűtő'],
	'heater-box': ['Fűtés- és klímadoboz', 'fűtőradiátor elpárologtató pollenszűrő ventilátor'],
	'heater-hoses': ['Fűtéscsövek'],
	'air-ducts': ['Légcsatornák', 'szellőző'],
	wiring: ['Vezetékek', 'kábelköteg'],
	'fuse-box': ['Biztosítékdoboz a motortérben', 'relé'],
	computers: ['Vezérlők', 'számítógép ecu motorvezérlő'],
	horns: ['Kürtök', 'duda'],
	'front-camera': ['Első kamera'],
	'smart-key': ['Okoskulcs antennái és vezérlői', 'kulcs nélküli']
};
