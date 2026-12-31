import type { Lesson } from '../types';
import { figure } from './gas';
import { model } from './parts';

const lesson: Lesson = {
	goal: 'A végére tudni fogod, mit csinál az EGR, mitől tömődik el, és mit érdemes megnézni rajta egy Priuson.',
	steps: [
		{
			id: 'remember',
			blocks: [
				{ text: 'Két kérdés bemelegítésnek. Ha nem ugrik be, semmi baj, nézd meg a választ.' },
				{
					ask: 'Mi kell ahhoz, hogy egy benzinmotor hengerében égjen valami?',
					answer:
						'Levegő, benzin és egy szikra. Ami utána kijön a kipufogón, abban már alig van oxigén, úgyhogy még egyszer nem ég el.'
				},
				{
					ask: 'Mit csinál a fojtószelep, amikor alig adsz gázt?',
					answer:
						'Majdnem becsukódik, hogy kevés levegő jusson be. A motor ilyenkor úgy szív, mint te egy összenyomott szívószálon. Ez is erőbe kerül, vagyis benzinbe.'
				}
			]
		},
		{
			id: 'predict',
			blocks: [
				{
					guess: {
						question:
							'A Prius motorja néha visszaszívja a saját kipufogógázának egy részét. Szerinted mire jó ez?',
						options: [
							'Így a benne maradt benzint is elégeti',
							'Hűvösebb lesz az égés, és könnyebben szív a motor',
							'Hamarabb bemelegszik tőle a motor'
						],
						right: 1,
						replies: {
							right: 'Rendben, akkor nézzük meg, mi történik közben a hengerben!',
							wrong: 'Rendben. Nézzük meg, mi történik közben a hengerben, és kiderül!'
						}
					}
				}
			]
		},
		{
			id: 'turn',
			name: 'Kövesd végig',
			blocks: [
				{
					text: 'Az EGR (exhaust gas recirculation) magyarul kipufogógáz-visszavezetés. Pár alkatrész az egész: a kipufogótól egy **EGR-hűtő**, utána az **EGR-szelep**, egy cső, végül vékony járatok a **szívósorban**.'
				},
				{
					model: model({
						label: 'Az EGR alkatrészei a kipufogótól a szívósorig.',
						names: ['Az egész', 'EGR-hűtő', 'EGR-szelep', 'Szívósor'],
						says: [
							'Jobbra a kipufogó, balra a fekete műanyag szívósor. A kettő között megy vissza a gáz.',
							'Kettévágva. A gáz lapos, bordás csövekben megy át rajta, a csövek között pedig a motor hűtővize folyik.',
							'Kettévágva. Egy léptetőmotor forog, és kitolja a tányért a helyéről. Húzd a csúszkát, és kinyílik!',
							'Itt oszlik el a gáz: kétfelé, aztán megint kétfelé, hogy mind a négy hengernek ugyanannyi jusson. Az újabb szívósor ilyen.'
						],
						move: 'EGR-szelep',
						ends: ['zárva', 'nyitva']
					})
				},
				{
					text: 'Most indítsd be a motort! Adj neki terhelést, hűtsd le, aztán tömítsd el egy kicsit.'
				},
				{
					figure: figure({
						unit: 'százalék kipufogógáz a hengerben',
						sliders: ['Mennyire dolgozik a motor', 'Hűtővíz', 'Eltömődés'],
						cases: ['Hidegindítás', 'Alapjárat', 'Nyugodt tempó', 'Emelkedő', 'Emelkedő, kormosan'],
						cold: '**A szelep zárva.** Hideg motorban a kipufogógáztól akadozna az égés, úgyhogy előbb melegedjen be.',
						idle: '**A szelep zárva.** Alapjáraton olyan kevés a keverék, hogy a kipufogógáztól rángatna a motor.',
						light:
							'**Nyit a szelep.** A kipufogógáz kitölti a helyet, ezért a motornak nem kell akkora erővel szívnia.',
						hard: '**Nyitva.** A lehűtött gáz visszafogja az égés hőjét, így a motor nem kopog, és a gyújtás is jöhet a legjobbkor.',
						some: '**Jobban ki kell nyitnia**, hogy ugyanannyi gáz átjusson a kormon. Vezetés közben ebből még semmit sem érzel.',
						clogged:
							'**Hiába nyit ki**, alig jut át valami. Forróbb az égés, és a motor könnyebben kopog.',
						note: 'Egyszerűsített ábra. A 15% a Toyota tanulmányából való, a köztes értékeket mi becsültük. A gáz a valóságban sokkal gyorsabb.'
					})
				},
				{
					film: 'egr-hu',
					caption: 'Ugyanez filmen, egy perc alatt.'
				}
			]
		},
		{
			id: 'rule',
			name: 'Miért jó ez?',
			blocks: [
				{
					list: [
						'**Hűvösebb az égés.** A kipufogógáz már nem ég, csak felveszi a hő egy részét. Így a motor kevésbé kopog, és jöhet a gyújtás akkor, amikor a legtöbbet ér.',
						'**Könnyebb a szívás.** Kis gáznál a kipufogógáz is helyet foglal, ezért jobban kinyílhat a fojtószelep. Megint a szívószál: most nem nyomod össze annyira.',
						'**Hűvösebb a kipufogó.** Autópályán sok motor plusz benzinnel hűti magát, hogy ne égjen le a katalizátor. Ennek erre nincs szüksége, mert a visszavezetett gáz hűti.'
					]
				},
				{
					text: 'Azért megy előbb a hűtőbe, mert a forró gáz a keveréket is felmelegítené, és attól pont jobban kopogna a motor. Ráadásul hidegen több fér be belőle.'
				},
				{
					text: 'A Priusban azért ér ez különösen sokat, mert **Atkinson-ciklusú** a motorja: későn zárja a szívószelepet, és a levegő egy részét visszaengedi. Ettől takarékos, viszont gyengébb is, tehát ugyanahhoz a tempóhoz jobban meg kell dolgoznia. Az EGR épp ilyenkor segít. A Toyota szerint 1,7 százalékot javít a motor hatásfokán, azon felül, amit az Atkinson hoz.'
				},
				{
					ask: 'Szokásos dolog ez, vagy különleges?',
					answer:
						'Is-is. Sok sima benzines külön szelep nélkül oldja meg: egy pillanatra egyszerre van nyitva a szívó- és a kipufogószelep, és bent marad egy kis gáz. Csak az forró, úgyhogy nagy terhelésnél nem segít. A hűtött EGR 2009-ben még ritka volt benzinesben, azóta egyre több új motorban van. A dízeleknél régi ismerős, ott viszont főleg a nitrogén-oxidok miatt kell, és sokkal több korom megy át rajta.'
				}
			]
		},
		{
			id: 'break',
			name: 'És ha eltömődik?',
			blocks: [
				{
					list: [
						'**Mitől?** Koromtól, meg attól a kevés olajtól és víztől, ami a motorban amúgy is kering. A sok rövid, hideg út rátesz egy lapáttal: olyankor lecsapódik a pára, és ráragad a korom.',
						'**Hol?** Az EGR-hűtő vékony járataiban, a szelepnél és a szívósor kis nyílásaiban.',
						'**Miért pont ennél a motornál?** Mert a gázt még a katalizátor előtt veszi el, ahol koszosabb. A 2016 utáni, negyedik generációs Prius már mögüle veszi, és ott sokkal ritkább a panasz.'
					]
				},
				{
					ask: 'Miről veszed észre?',
					answer:
						'Rázós, egyenetlen hidegindítás. Rángatás, amikor finoman gyorsítasz. Vagy kigyullad a motorhibalámpa: a P0401 azt jelenti, hogy kevés kipufogógáz jut vissza, a P0300–P0304 pedig azt, hogy valamelyik hengerben kimarad az égés. Csak közben ugyanezt okozhatja egy gyertya, egy trafó vagy a hengerfejtömítés is, úgyhogy ebből még nem derül ki, mi a baj.'
				},
				{
					ask: 'Tényleg ettől megy tönkre a hengerfejtömítés?',
					answer:
						'Nem tudjuk. A harmadik generációs Prius motorjánál ismert hiba a hengerfejtömítés, és sokan az eltömődött EGR-re gyanakszanak: ha kevesebb gáz jut vissza, vagy nem egyformán, akkor forróbb és egyenetlenebb az égés. Logikusan hangzik, de **nincs rá bizonyíték**. Egy amerikai hibrides műhely azt írja, hogy a hibás tömítésű autók többségénél nem is volt nagyon eltömődve, és szerintük maga a régi tömítés volt gyenge. Azt a Toyota azóta többször is áttervezte.'
				}
			]
		},
		{
			id: 'check',
			blocks: [
				{
					list: [
						'**Mérd meg, mielőtt bárki szétszedi.** Az autó menet közben magától teszteli, mennyi gáz jut át. A jobb OBD-alkalmazások ezt „Mode 6” néven mutatják. Tisztítás után 20–22 kPa-t szoktak írni, eltömődve jóval kevesebbet. A P0401-es hiba csak 1 kPa körül jön elő, vagyis a lámpa nagyon későn szól.',
						'**Nézd meg néha a hűtővizet**, hideg motornál, a tartályon. Ha fogy, és nem látod, hova tűnik, azzal ne várj, mutasd meg egy szerelőnek.',
						'**A szívósort** otthon is le lehet venni és ki lehet takarítani, ha szoktál szerelni: nagyjából egy délután. Érdemes, mert a négy kis nyílását a teszt nem látja külön-külön.',
						'**Az EGR-hűtő és a szelep** már nagyobb falat: le kell engedni a hűtővizet, szűk a hely, és rosszul férni hozzá a csavarokhoz. Ezt jobb olyan műhelyre bízni, ahol ismerik a hibrideket.'
					]
				},
				{
					text: 'Hány kilométernél? Kötelező számot nem találtunk. A hibrides műhelyek 80 000 és 120 000 km között szokták először javasolni, mások csak akkor nyúlnak hozzá, ha van valami tünete.'
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**A Toyota közölte**: mire jó az EGR ebben a motorban, miért hűtik, a 15% és az 1,7%. Az is, hogy a Prius v-re (így hívják a Plust Amerikában) új szívósort ír elő, ha kimarad az égés, miközben dolgozik az EGR.',
						'**Tulajdonosok és szerelők tapasztalata**: mitől és hol tömődik el, a 20–22 kPa, a kilométerek, és hogy melyik munka mennyire nehéz.',
						'**Valószínű**: a 2014 vége óta gyártott Plusokban már az átdolgozott dugattyúk, dugattyúgyűrűk, szívósor és hengerfejtömítés van. Az alkatrész-katalógus ezeket adja hozzájuk. Az EGR-hűtő viszont maradt a régi.',
						'**Nem bizonyított**: hogy az EGR miatt menne tönkre a hengerfejtömítés, és hogy a tisztítás megelőzi.',
						'**A mi becslésünk**: a szelep belsejének méretei, a járatok pontos helye a szívósorban, és az ábra köztes értékei.'
					]
				}
			]
		},
		{
			id: 'keep',
			blocks: [
				{
					ask: 'Egy új eset: januári reggel, két kilométer az óvodáig, aztán leállítod. Dolgozott közben az EGR?',
					answer:
						'Szinte biztosan nem. A motor végig hideg volt, a szelep meg zárva. A pára viszont lecsapódott, és nem volt ideje elpárologni.'
				},
				{
					cards: [
						{
							ask: 'Mit vezet vissza az EGR, és miért jó ez a motornak?',
							answer:
								'Lehűtött kipufogógázt. Hűvösebb tőle az égés, így a motor nem kopog, és könnyebben is szív.'
						},
						{
							ask: 'Mikor van zárva az EGR-szelep?',
							answer: 'Amikor hideg a motor, és alapjáraton.'
						},
						{
							ask: 'Mit jelent a P0401-es hibakód?',
							answer:
								'Hogy kevés kipufogógáz jut vissza a motorba. Azt nem mondja meg, hogy a hűtő, a szelep vagy a szívósor miatt.'
						}
					]
				}
			]
		}
	]
};
export default lesson;
