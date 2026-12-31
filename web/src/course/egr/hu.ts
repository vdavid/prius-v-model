import type { Lesson } from '../types';
import { clogs } from './clogs';
import { heat, soot, straw } from './figures';
import { where } from './where';

const lesson: Lesson = {
	goal: 'Az EGR egy kis kerülőút a motoron: a kipufogógáz egy részét visszaviszi a motorba. Nézd meg, hol van az autódban, mire jó, és mikor kell hozzányúlni.',
	steps: [
		{
			id: 'where',
			at: 'hol',
			name: 'Hol van, és mi mihez csatlakozik?',
			blocks: [
				{
					journey: where(
						'A Prius Plus, benne a motor és az EGR.',
						['kipufogó', 'EGR-hűtő', 'EGR-szelep', 'cső', 'szívósor', '4 henger'],
						[
							{
								name: 'Itt van az EGR',
								text: 'Elöl, a motorháztető alatt, a motor mellett. Görgess, és szép lassan odamegyünk. A képet húzással el is forgathatod.',
								tags: ['EGR']
							},
							{
								name: 'Nyisd fel a motorháztetőt',
								text: 'Így látod, ha a kocsi elé állsz. Az ezüst burkolat alatt van a motor, előtte a légszűrő fekete doboza, jobbra az inverter. Az EGR-ből innen szinte semmi se látszik.',
								tags: ['Motorburkolat', 'Légszűrő doboza', 'Inverter']
							},
							{
								name: 'Mögötte bújik meg',
								text: 'Vedd le gondolatban a burkolatot és a légszűrőt. Ott az EGR, lilával: a motor végénél, az inverter felőli oldalon, és hátranyúlik a szélvédő alá. Ezért olyan nehéz hozzáférni.',
								tags: ['EGR', 'Motor', 'Inverter']
							},
							{
								name: 'Elöl beszívja a levegőt',
								text: 'Hogy értsd, mit köt össze az EGR, nézd meg, hogyan lélegzik a motor. A levegő (itt kékre festve) kívülről jön, átmegy a légszűrőn, aztán a **szívósor** négyfelé osztja, hogy mindegyik hengernek jusson.',
								tags: ['Levegő', 'Légszűrő', '4 henger']
							},
							{
								name: 'Hátul kifújja a gázt',
								text: 'A hengerekben elég a benzin a levegővel. Ami marad, az a **kipufogógáz** (narancssárga). Az a motor hátulján megy ki, aztán a kocsi alatt végig, a kipufogóig. A kettő két külön út: elöl be, hátul ki.',
								tags: ['Be', 'Itt ég el', 'Ki']
							},
							{
								name: 'Az EGR összeköti a kettőt',
								text: 'A gáz nagy része kimegy hátul. Egy kis része viszont letér, megkerüli a motor végét, és elöl visszamegy a szívósorba. **Ez az EGR.** Az angol nevéből jön (exhaust gas recirculation), magyarul kipufogógáz-visszavezetés.',
								tags: ['Szívósor', 'EGR', 'Kipufogó']
							},
							{
								name: '1. Innen veszi a gázt',
								text: 'A négy hengerből jövő csövek összefutnak a motor mögött, és onnan ágazik le egy vékonyabb cső. Ez még a katalizátor előtt van, úgyhogy a gáz itt még piszkos.',
								tags: ['4 henger', 'Leágazás a kipufogón', 'EGR-hűtő']
							},
							{
								name: '2. A hűtő lehűti',
								text: 'Hosszúkás fémdoboz, vékony járatokkal. Bennük megy a gáz, körülöttük a motor hűtővize. Kell is, mert a forró gáz a friss levegőt is felmelegítené, és attól hajlamosabb lenne kopogni a motor.',
								tags: ['Kipufogó', 'EGR-hűtő', 'EGR-szelep']
							},
							{
								name: '3. A szelep adagolja',
								text: 'Olyan, mint egy csap, csak egy kis villanymotor nyitja. A motorvezérlő mondja meg neki, mikor és mennyire.',
								tags: ['EGR-hűtő', 'EGR-szelep', 'Cső']
							},
							{
								name: '4. A cső előreviszi',
								text: 'Itt kanyarodik át a gáz a motor hátuljáról az elejére, az inverter mellett.',
								tags: ['EGR-szelep', 'Cső', 'Szívósor']
							},
							{
								name: '5. A szívósor szétosztja',
								text: 'A szívósornak van egy külön kis járata a gáznak. Kétfelé ágazik, aztán megint kétfelé, és négy kis nyíláson keveredik a levegőbe. Így mind a négy henger kap belőle.',
								tags: ['Cső', 'Szívósor', '4 henger']
							},
							{
								name: 'Az egész egyben',
								text: [
									'Kipufogó, hűtő, szelep, cső, szívósor, és újra a hengerek. Ha a kocsi előtt állsz, mindez a motor jobb szélén van, a burkolat mögött.',
									'A [3D-s autóban](/?show=egr) külön is megnézheted, és szét is szedheted.'
								],
								tags: ['Be', 'EGR', 'Ki']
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
							'Most már tudod, hol megy. De mi értelme van visszavinni valamit, ami egyszer már elégett? Szerinted?',
						options: [
							'Így a benne maradt benzint is elégeti',
							'Hűvösebb lesz az égés, és könnyebben szív a motor',
							'Hamarabb bemelegszik tőle a motor'
						],
						right: 1,
						replies: [
							'Jó gondolat, de nem ez az: a kipufogógázban szinte se benzin, se oxigén nincs már, úgyhogy nincs mi elégjen.',
							'Eltaláltad! Nézzük meg, mi történik közben a hengerben.',
							'Jó gondolat, de nem ez az: hideg motornál a szelep zárva van, tehát bemelegíteni nem tud.'
						]
					}
				}
			]
		},
		{
			id: 'turn',
			at: 'mire-jo',
			name: 'Mire jó?',
			blocks: [
				{
					text: 'A kipufogógázban már alig van oxigén, úgyhogy még egyszer nem ég el. Csak helyet foglal, és felmelegszik. Pont ez a jó benne, két okból is.'
				},
				{
					text: '**Az első: hűvösebb az égés.** Ha ugyanazon a lángon több vizet melegítesz, kevésbé lesz forró. Itt is ugyanannyi benzin ég el, csak több gáz osztozik a hőjén.'
				},
				{
					figure: heat({
						slider: 'Kipufogógáz a hengerben',
						says: [
							'**Csak levegő és benzin.** Nagyon forró az égés. Ha közben sokat dolgozik a motor, könnyen kopogni kezd.',
							'**Egy kevés gáz is van benne.** Ugyanannyi benzin, de a hő már többfelé oszlik.',
							'**Ennyi a legtöbb, amit kap.** Hűvösebb az égés, nem kopog a motor, és jöhet a szikra akkor, amikor a legtöbbet ér.'
						],
						note: 'Egyszerűsített ábra. A 15% a Toyota tanulmányából való.'
					})
				},
				{
					text: '**A második: könnyebb a szívás.** Ha alig adsz gázt, a fojtószelep majdnem becsukódik, hogy kevés levegő jusson be. A motor ilyenkor úgy szív, mint te egy összenyomott szívószálon. Ez erőbe kerül, vagyis benzinbe.'
				},
				{
					figure: straw({
						slider: 'Kipufogógáz a hengerben',
						says: [
							'**Alig van nyitva.** Kevés levegő kell, ezért a motor egy szűk résen át szív.',
							'**Kicsit jobban kinyílik.** A levegő ugyanannyi, de a gáz is kitölt valamennyit a helyből.',
							'**Jóval jobban kinyílik.** Ugyanannyi levegő jön be, mégsem kell akkorát szívni.'
						],
						note: 'Ez is egyszerűsített: az irány a lényeg, nem a szögek.'
					})
				},
				{ text: 'Azért nem dolgozik mindig. A szelep:' },
				{
					list: [
						'**hideg motornál zárva van**, mert a kipufogógáztól akadozna az égés,',
						'**alapjáraton is zárva**, mert ott olyan kevés a keverék, hogy a kipufogógáztól rángatna a motor,',
						'**meleg motornál, menet közben nyit**: nyugodt tempónál a könnyebb szívás miatt, emelkedőn a hűvösebb égés miatt.'
					]
				}
			]
		},
		{
			id: 'rule',
			name: 'Miért pont a Priusban?',
			blocks: [
				{
					text: 'A Prius motorja **Atkinson-ciklusú** (egy 19. századi brit mérnökről nevezték el): későn zárja a szívószelepet, és a levegő egy részét visszaengedi. Ettől takarékos, viszont gyengébb, tehát ugyanahhoz a tempóhoz jobban meg kell dolgoznia. Az EGR épp ilyenkor segít. A Toyota szerint 1,7 százalékot javít a motor hatásfokán, azon felül, amit az Atkinson hoz.'
				},
				{
					text: 'Autópályán még egy előnye van. Sok motor ilyenkor plusz benzinnel hűti magát, nehogy túlhevüljön a katalizátor. Ennek erre nincs szüksége, mert a visszavezetett gáz hűti.'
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
			at: 'eltomodes',
			name: 'Mi tömődik el, és miért későn veszed észre?',
			blocks: [
				{
					journey: clogs('Az EGR kettévágva, benne a korommal.', [
						{
							name: 'Három szűk hely',
							text: 'A gáz kormot hoz magával, meg egy kis olajat és vizet, ami a motorban amúgy is kering. Ez ott rakódik le, ahol szűk az út: a hűtőben, a szelepnél és a szívósor kis nyílásainál.',
							tags: ['EGR-hűtő', 'EGR-szelep', 'Négy kis nyílás']
						},
						{
							name: 'A hűtő vékony járatai',
							text: 'Kettévágva. A gáz lapos, vékony járatokban megy, és még bordák is vannak bennük. Olyan ez, mint egy fésű: a korom könnyen megül benne.',
							tags: ['EGR-hűtő, belülről']
						},
						{
							name: 'A szelep tányérja',
							text: 'Ha ráragad a korom, nehezebben mozog, vagy nem zár rendesen.',
							tags: ['A szelep tányérja']
						},
						{
							name: 'A szívósor négy kis nyílása',
							text: 'Itt nem csak az a baj, hogy kevesebb jut át. Ha az egyik nyílás eltömődik, a többi henger kapja a gázt helyette, és egyenetlenül jár a motor.',
							tags: ['Négy kis nyílás']
						}
					])
				},
				{
					text: '**Miért nem szól előbb?** Mert a szelep egy darabig elrejti a bajt. Húzd a csúszkát, és figyeld a lila szelepet meg a számot.'
				},
				{
					figure: soot({
						slider: 'Korom a járatban',
						unit: 'százalék kipufogógáz a hengerben',
						says: {
							free: '**Tiszta.** A szelep nincs is teljesen nyitva, van tartaléka.',
							hidden:
								'**Szűkül, de nem veszed észre.** A szelep jobban kinyit, és ugyanannyi gáz jut át.',
							less: '**Elfogyott a tartalék.** A szelep teljesen nyitva van, mégis egyre kevesebb jut át.',
							shut: '**Hiába van nyitva.** Alig jut át valami, forróbb az égés, és könnyebben kopog a motor.'
						},
						note: 'Egyszerűsített ábra. A tiszta 15% a Toyotától van, a kormos értékeket mi becsültük, a szelep mozgását pedig felnagyítottuk.'
					})
				},
				{ text: 'Amiből végül észreveheted:' },
				{
					list: [
						'egyenetlen, rázós járás, vagy rángatás, amikor finoman gyorsítasz,',
						'a motorhibalámpa. A **P0401** azt jelenti, hogy kevés gáz jut vissza, a P0300–P0304 pedig azt, hogy valamelyik hengerben kimarad az égés.'
					]
				},
				{
					text: 'Csak hát ugyanezt okozhatja egy gyertya, egy gyújtótrafó (az csinál 12 voltból elég nagy feszültséget a szikrához) vagy a hengerfejtömítés is. Úgyhogy ebből még nem derül ki, mi a baj.'
				},
				{
					ask: 'Miért pont ennél a motornál ennyi a panasz?',
					answer:
						'Mert a gázt még a katalizátor előtt veszi el, ahol koszosabb. A 2016 utáni, negyedik generációs Prius már mögüle veszi, és ott sokkal ritkább a panasz.'
				},
				{
					ask: 'Tényleg ettől megy tönkre a hengerfejtömítés?',
					answer:
						'Nem tudjuk. A harmadik generációs Prius motorjánál ismert hiba a hengerfejtömítés, és sokan az eltömődött EGR-re gyanakszanak: ha kevesebb gáz jut vissza, vagy nem egyformán, akkor forróbb és egyenetlenebb az égés. Logikusan hangzik, de **nincs rá bizonyíték**. Egy amerikai hibrides műhely azt írja, hogy a hibás tömítésű autók többségénél nem is volt nagyon eltömődve, és négy olyan autót is láttak, amelyiknél teljesen kitisztították az EGR-t, a tömítés mégis elment. Szerintük maga a régi tömítés volt gyenge. Azt a Toyota azóta többször is áttervezte.'
				}
			]
		},
		{
			id: 'check',
			at: 'mikor',
			name: 'Mikor kell tisztítani?',
			blocks: [
				{
					text: '**Ne a kilométer döntsön, hanem a mérés.** Az autó menet közben magától teszteli, mennyi gáz jut át: kinyitja a szelepet, és megnézi, mennyivel nő a nyomás a szívósorban. Az eredmény egyetlen szám, **kPa-ban**. Ez a nyomás mértékegysége, kilopascal: körülöttünk a levegőé nagyjából 100. Egy kis OBD-dugóval és egy telefonos alkalmazással ki tudod olvasni.'
				},
				{
					list: [
						'**Mikor fut le?** Meleg motornál, nagyjából 40 km/h felett, amikor elveszed a gázt, és hagyod gurulni. Hibakódtörlés után újra meg kell várni.',
						'**Egy mérés nem mérés.** Ugyanannál az autónál volt már 10, aztán 16–17 is. Nézd meg legalább háromszor, külön utakon.'
					]
				},
				{
					aside: {
						name: 'Hol találod az alkalmazásban?',
						list: [
							'**Dugó**: OBD-adapter, ELM327-es fajta, a kormány alatti csatlakozóba. iPhone-hoz Bluetooth LE vagy wifi kell. Ilyen például a Veepeak, a saját leírása is a Car Scannert ajánlja hozzá.',
							'**Alkalmazás**: a Car Scanner főmenüjében a „Noncontinuous Monitors”. A Toyota saját programja, a Techstream is tudja. Máshol „Mode 6” vagy „Mode $06” a neve.',
							'**A sor**: a $31-es (EGR), azon belül a $BD teszt.',
							'**Furcsa szám?** Van program, amelyik nyersen írja ki. Olyankor százzal kell osztani: az 1950 az 19,5 kPa. A mértékegységet is elronthatja, a Car Scannerrel járt már így valaki.',
							'A kép a mi rajzunk, a tiéd kicsit másképp fog kinézni.'
						],
						draw: () => import('./Reading.svelte')
					}
				},
				{
					head: ['Mért érték, kPa', 'Mit láttak ilyenkor'],
					rows: [
						['19 vagy több', 'Tisztítás után, és sok jó állapotú autónál is 19–22 jön ki.'],
						[
							'15 és 19 között',
							'Bizonytalan. Az egyiknél 16-nál a hűtő vége már nagyjából 80%-ban eltömődött, egy másiknál viszont a teljes tisztítás után is csak 15 lett.'
						],
						['1 és 15 között', 'Sokat romlott az újhoz képest. Van, aki 10-nél már tisztít.'],
						['1 alatt', 'Ekkor jön a P0401. A lámpa tehát nagyon későn szól.']
					]
				},
				{
					text: 'Ezek tulajdonosok mérései, nem gyári határok. Olyan számot, ami alatt sürgős volna a tisztítás, senki se igazolt.',
					quiet: true
				},
				{ text: 'És akkor mit csinálj?' },
				{
					choices: [
						{
							when: '19 vagy több, és nincs semmi tünet',
							then: '**Hagyd békén.** Írd fel a számot és a kilométert, és mérd meg újra úgy évente.'
						},
						{
							when: '19 vagy több, de finom gázadásnál rángat',
							then: '**A szívósorra gyanakodj.** A négy kis nyílását a teszt nem látja külön-külön. A Toyota erre a tünetre új szívósort ír elő.'
						},
						{
							when: '15 és 19 között',
							then: '**Még ne szedd szét, de figyeld.** Írd fel, és mérd meg újra úgy 10 ezer km múlva. Ha tovább csökkent, jöhet a hűtő és a szelep. Ha közben rángat is, a szívósorral kezdd. Ez a mi tanácsunk, gyári szabály nincs rá.'
						},
						{
							when: 'Többször is 15 alatt, vagy P0401 van',
							then: '**A hűtő és a szelep is.** És ha már szét van szedve, a szívósor is.'
						},
						{
							when: 'Fogy a hűtővíz, vagy hidegen zörögve, rázva indul',
							then: '**Előbb műhely, hengerfejtömítés-teszttel.** Ne az EGR-rel kezdd.'
						}
					]
				},
				{
					text: '**Hány kilométernél?** A Toyotánál nem találtunk előírást. Van hibrides műhely, amelyik megelőzésként 100–130 ezer km-nél ajánlja, más 160–190 ezernél. Egy harmadik, amelyik vagy 120 ilyen javítást nézett át, tünet nélkül egyáltalán nem nyúl hozzá.'
				},
				{
					text: '**A sok rövid, hideg úttól tömődik el?** Sokan mondják, de adatot nem találtunk rá. Hideg motornál a szelep zárva van, tehát olyankor nem is megy át rajta gáz. Az viszont biztos, hogy ilyenkor a teszt se fut le.'
				}
			]
		},
		{
			id: 'clean',
			at: 'hogyan',
			name: 'Hogyan kell kitisztítani?',
			blocks: [
				{
					text: 'Három külön munka, és nem kell mindig mindhárom:'
				},
				{
					list: [
						'**A szívósor**: otthon is megy, ha szoktál szerelni. Fél nap, egy nap.',
						'**A szelep**: egy nap, mert majdnem ugyanannyit kell szétszedni, mint a hűtőhöz.',
						'**A hűtő**: a legnehezebb. Hűtővíz, szűk hely, narancssárga kábelek mellett.'
					]
				},
				{
					text: '[Itt van lépésről lépésre](/hu/course/egr-cleaning), alkatrészszámokkal, és azzal is, hogy mikor bízd inkább műhelyre.'
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**A Toyota közölte**: mire jó az EGR ebben a motorban, miért hűtik, a 15% és az 1,7%. Az is, hogy a Prius v-re (így hívják a Prius Plust Amerikában) új szívósort ír elő, ha kimarad az égés, miközben dolgozik az EGR.',
						'**Tulajdonosok és szerelők tapasztalata**: mitől és hol tömődik el, a mért kPa-értékek, a kilométerek, és hogy melyik munka mennyire nehéz.',
						'**Valószínű**: a 2014 vége óta gyártott Plusokban már az átdolgozott dugattyúk, dugattyúgyűrűk, szívósor és hengerfejtömítés van. Az alkatrész-katalógus ezeket adja hozzájuk. Az EGR-hűtő viszont maradt a régi.',
						'**Nem bizonyított**: hogy az EGR miatt menne tönkre a hengerfejtömítés, hogy a tisztítás megelőzi, és hogy a rövid utaktól tömődik el.',
						'**A mi becslésünk**: a szelep belsejének méretei, a járatok pontos helye a szívósorban, hol ül a korom a képeken, és az ábrák köztes értékei.'
					]
				}
			]
		},
		{
			id: 'keep',
			blocks: [
				{ film: 'egr-hu', caption: 'Az egész egy perc alatt, filmen.' },
				{
					ask: 'Egy új eset: januári reggel, két kilométer az óvodáig, aztán leállítod. Dolgozott közben az EGR?',
					answer:
						'Szinte biztosan nem. A motor végig hideg volt, a szelep meg zárva. Ezért ilyen úton a tesztje se fut le.'
				},
				{
					cards: [
						{
							ask: 'Mit köt össze az EGR, és mi van közte?',
							answer: 'A kipufogót a szívósorral. Közte van a hűtő, a szelep és egy cső.'
						},
						{
							ask: 'Miért jó a motornak a visszavezetett, lehűtött gáz?',
							answer: 'Hűvösebb tőle az égés, így nem kopog, és könnyebben is szív.'
						},
						{
							ask: 'Miért veszed észre későn, ha tömődik?',
							answer:
								'Mert a szelep jobban kinyit, és egy darabig pótolja a szűkületet. Ezért érdemes megmérni.'
						}
					]
				}
			]
		}
	]
};
export default lesson;
