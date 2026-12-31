import type { Lesson } from '../types';
import { cooler, manifold } from './cleaning';

const lesson: Lesson = {
	goal: 'Annak írtuk, aki féket már cserélt otthon, de nem szerelő. Hogy kell-e egyáltalán, azt [a mérés dönti el](/hu/course/egr#mikor), és az EGR működéséről is ott van a magyarázat.',
	steps: [
		{
			id: 'elotte',
			name: 'Mielőtt hozzákezdesz',
			blocks: [
				{
					careful:
						'**Narancssárga kábelhez, dugóhoz ne nyúlj.** Ne húzd, ne feszítsd, ne támaszkodj rá. Akár 650 V is lehet bennük.'
				},
				{ text: 'Ebben a sorrendben:' },
				{
					list: [
						'**Hűljön ki a motor.** A legjobb reggel nekiállni. Hűtővizes sapkát melegen soha ne nyiss ki, mert kispriccel, és megéget.',
						'**Kapcsold ki a kocsit.** Se a READY, se a bekapcsológomb lámpája ne világítson. Amíg be van kapcsolva, a motor magától is beindulhat.',
						'**Vidd a kulcsot legalább 5 méterre.** És ne nyomd meg a gombot „csak ellenőrzésképp”, mert lehet, hogy azzal kapcsolod be.',
						'**Vedd le a 12 voltos akku mínuszát.** Hátul van, a csomagtérben, jobb oldalt. A csomagtérajtót hagyd nyitva, mert áram nélkül nem nyílik.',
						'**Várj 10 percet.** Ennyi ideig maradhat nagyfeszültség a rendszerben.',
						'**Szemüveg, kesztyű.** Ha a kocsi alá is be kell nyúlnod, bakokon álljon, ne emelőn.'
					]
				},
				{ text: '**Ezt inkább bízd műhelyre:**' },
				{
					list: [
						'ha fogy a hűtővíz, vagy hidegen zörögve indul: előbb hengerfejtömítés-teszt kell,',
						'ha hibridrendszer-hiba is van,',
						'ha a hűtő alsó anyáját csak a narancssárga kábelek félrenyomásával érnéd el,',
						'ha beletört egy csavar, vagy nem vagy biztos a légtelenítésben,',
						'ha másnap reggel mindenképp kell az autó.'
					]
				}
			]
		},
		{
			id: 'alkatresz',
			name: 'Amit vegyél meg előtte',
			blocks: [
				{
					text: 'A Toyota rajza ezeket egyszer használatosnak jelöli, tehát mindig újat tegyél be. A számok a 2014 novembere utáni Prius Plusra jók. Rendelés előtt nézesd meg alvázszám alapján, mert van, amelyik motor Japánban, és van, amelyik Nagy-Britanniában készült.'
				},
				{
					head: ['Tömítés', 'Szám', 'Melyik munkához'],
					rows: [
						[
							'Szívósor és hengerfej között',
							'17177-37030, a brit motorokon lehet 17177-0T030',
							'mindhárom'
						],
						['EGR-cső és szívósor között', '25628-28010', 'mindhárom'],
						['Szelep és EGR-cső között', '25634-37030 (2015 januárjáig 25634-37010)', 'mindhárom'],
						['Hűtő és szelep között', '25627-37010', 'szelep, hűtő'],
						['Kipufogó és hűtő között', '25685-37010', 'hűtő'],
						['Két anya a kipufogónál', '90177-08003, kettő kell', 'hűtő']
					]
				},
				{
					text: 'A fojtószelep tömítése (22271-37010, brit motoron 22271-0T030) a rajzon nincs egyszer használatosnak jelölve. Nézd meg, és ha kemény vagy lapos, cseréld.'
				},
				{
					text: '**Szerszám**: 10-es és 12-es dugókulcs, hosszabbítók, 10-es és 12-es csillagkulcs, csőbilincsfogó, mágnes, lámpa, keskeny kefék. A hűtőhöz 14-es kulcs is kell a törlőkhöz, meg egy rövid E8-as torx dugókulcs, négy csőelszorító, egy lapos tálca, egy tiszta edény, két bak és új hűtővíz (Toyota Super Long Life, előre kevert). Fotózz le mindent, mielőtt leveszed.'
				}
			]
		},
		{
			id: 'szivosor',
			name: '1. munka: a szívósor',
			blocks: [
				{
					list: [
						'**Idő**: otthon, először fél nap vagy egy nap. A Toyota másfél órát számol a cseréjére.',
						'**Nehézség**: közepes. Leginkább az eldugott kábelpatentek idegesítőek.',
						'**Mit hoz?** Újra egyformán kap gázt a négy henger. Ha ettől rángatott kis gáznál, elmúlik. A teszten mért nyomás (kPa) ettől valószínűleg nem sokat változik.'
					]
				},
				{
					journey: manifold('A motortér felülről, és ami sorban lekerül róla.', [
						{
							name: 'Burkolat és légszűrő',
							text: 'Le a motorburkolat. Aztán **húzd le a légmennyiségmérő dugóját**, és csak utána vedd ki a légszűrő dobozát a csöveivel együtt. 10-es csavarok, az egyik a burkolat alatt bújik meg. Az ablaktörlőt és az alatta lévő műanyagot ehhez a munkához nem kell levenni.',
							tags: ['Motorburkolat', 'Légszűrő']
						},
						{
							name: 'Fojtószelep félre',
							text: 'Húzd le a dugóját, aztán két csavar és két anya, mind 10-es. **A két vékony vízcsövét hagyd rajta**, és kösd félre az egészet: így nem kell a hűtővízhez nyúlni. A nyílásba tegyél tiszta rongyot.',
							tags: ['Fojtószelep']
						},
						{
							name: 'EGR-cső, a szelepnél',
							text: 'Két 10-es csavar. Mellette az inverternél narancssárga kábelek vannak, azokhoz ne érj. **Kapd el a fémtömítést**, mert könnyen leesik. A cső másik vége maradhat a szívósoron, együtt jönnek ki.',
							tags: ['Itt a két csavar', 'Szívósor']
						},
						{
							name: 'És kijön a szívósor',
							text: '**Előbb húzz zacskót a klímakompresszor dugójára**, odalent. Egy tulajdonosnál víz ment bele, és hibridhiba lett belőle. Aztán le a kábelek, a nyomásérzékelő dugója, a kis gumicsövek és a nívópálca csöve, végül három csavar és két anya, mind 12-es. A hengerfej nyitott lyukait azonnal takard le.',
							tags: ['Szívósor', 'EGR-cső']
						}
					])
				},
				{ text: '**Tisztítás.**' },
				{
					list: [
						'Vedd le róla a nyomásérzékelőt és a kis szelepet, mielőtt víz éri.',
						'Zsíroldó és meleg víz, jó sokáig áztatva. Keskeny kefével menj végig a hosszú gázjáraton és a négy kis nyíláson. Azok a lényeg.',
						'Öblítsd ki, fújd ki, és **teljesen száradjon meg**. Ami benne marad, azt a motor szívja be.',
						'A hengerfej nyílásait csak törölgesd, magad felé. Folyadék oda ne menjen.'
					]
				},
				{
					text: '**Vissza** fordított sorrendben, új tömítésekkel. A csavarokat kézzel kezdd, aztán középről kifelé haladva, apránként húzd meg. A Toyota nem tisztítja, hanem kicseréli: a szám 17120-37054, brit motoron 17120-0T050. Ha nagyon koszos, ez is egy út.'
				}
			]
		},
		{
			id: 'szelep-huto',
			name: 'Ami a szelephez és a hűtőhöz még útban van',
			blocks: [
				{
					text: 'Mindkettőhöz előbb ki kell venni a szívósort, úgy, mint fent. Utána jön ez, pont ebben a sorrendben. **Ha csak a szelepet veszed ki, a második képnél megállhatsz**: a hűtő és a vízcsövei a helyükön maradnak. A hűtőnél a víz az első, és csak utána a csövek.'
				},
				{
					journey: cooler('A motortér hátulja: ablaktörlők, szelep, a két hűtővíztartály, hűtő.', [
						{
							name: 'Törlők és a tálca',
							text: 'Le a két törlőkar (14-es anya), a műanyag rács, a törlőmotor, végül a fémtálca. **A motornál óvatosan**: gumiba van beszorítva, és aki erővel feszegeti, betörheti a szélvédőt. A rács alul a szélvédőt is fogja: lefelé csúsztasd, ne felfelé tépd.',
							tags: ['Törlők, rács, tálca', 'Itt alatta az EGR']
						},
						{
							name: 'A szelep',
							text: 'Dugó le, aztán három 12-es anya: kettő a hűtőnél, egy a hengerfejbe csavart tőcsavaron. **Mellette ott a narancssárga kábel.** Ne arra támaszkodj.',
							tags: ['EGR-szelep', 'EGR-hűtő', 'Nagyfeszültség: ne érj hozzá']
						},
						{
							name: 'A hűtőhöz: melyik víz a motoré?',
							text: 'Két tartály van, és mindkettőben ugyanolyan rózsaszín hűtővíz. **A motoré** az, amelyik balra van, ha a kocsi előtt állsz. Neked ez kell. **Az inverteré** jobbra van, az inverter mögött. Azt végig hagyd zárva: ha levegő megy bele, a hibridrendszer hűtése áll le.',
							tags: ['A motoré: ez kell', 'Az inverteré: ne nyisd ki']
						},
						{
							name: 'Előbb a víz, aztán a csövek',
							text: [
								'**Még egy csövet se húzz le.** Hideg a motor? Akkor tegyél alá tálcát, és nyisd ki a motor tartályának sapkáját. A hűtőradiátor alján, a leeresztőnél engedj le úgy 2 litert, tiszta edénybe. (A váltó alján lévő leeresztő az inverteré, ahhoz ne nyúlj.) A másik mód: mind a négy csövet elszorítod, közel a hűtőhöz.',
								'Csak most jöhetnek le a csövek: kettő elöl, kettő hátul. Egy kevés így is kifolyik, a tálca ezért van ott.'
							],
							tags: ['Négy vízcső megy ide', 'Nagyfeszültség: ne érj hozzá']
						},
						{
							name: 'A hűtő anyái, hátulról nézve',
							text: 'Két anya a kipufogónál, egy csavar felül, és egy anya alul, eldugva. **Az alsó mellett narancssárga kábelek mennek: akár 650 V.** Ne nyomd félre őket, és ne feszíts rajtuk a kulccsal. Nézd meg lámpával, mielőtt bármelyiket meglazítod. Ha nem férsz hozzá a kábelek nélkül, itt állj meg, és bízd műhelyre.',
							tags: ['Két anya itt', 'EGR-hűtő', 'Nagyfeszültség: ne érj hozzá']
						},
						{
							name: 'Kiemeled a hűtőt',
							text: 'Vízszintesen tartsd, mert pár kanál hűtővíz marad benne. A hátsó tömítést kapd el. Fogd be a két nyitott véget, hogy semmi se essen bele.',
							tags: ['EGR-hűtő']
						}
					])
				},
				{
					text: 'A csavarok helyét a modell csak nagyjából tudja, úgyhogy a saját autódat nézd, ne a képet.',
					quiet: true
				}
			]
		},
		{
			id: 'szelep',
			name: '2. munka: a szelep',
			blocks: [
				{
					list: [
						'**Idő**: egy nap, először. A szétszedés majdnem ugyanaz, mint a hűtőnél, úgyhogy érdemes a kettőt együtt.',
						'**Nehézség**: a tisztítása könnyű, odajutni nehéz.',
						'**Mit hoz?** Újra szabadon mozog, és rendesen zár.'
					]
				},
				{
					list: [
						'Puha kefe és féktisztító, a tányérra, a helyére és a járatba. **A kivezető nyílás nézzen lefelé**, hogy semmi se folyjon a motorjába.',
						'**Ne feszegesd, és ne tekergesd kézzel.** Egy végállástól számolja a lépéseit, és könnyű elrontani.',
						'**A villanymotorját ne szedd szét.** Ketten is elnyalták a csavarjait, és volt szelep, amelyik utána soha többé nem működött.',
						'Drótkefével van, aki megy neki, de a szárát könnyű megkarcolni vele. Mi nem tennénk.',
						'Ha tisztán is akad, új kell.'
					]
				}
			]
		},
		{
			id: 'huto',
			name: '3. munka: a hűtő',
			blocks: [
				{
					list: [
						'**Idő**: egy nap a ki- és beszerelés, plusz az áztatás: pár óra, de volt, akinél három nap. Műhelyben a szerelés 2–3 óra.',
						'**Nehézség**: nehéz. Hűtővíz, szűk hely, nagyfeszültségű kábelek.',
						'**Mit hoz?** Ha alacsony volt a szám, általában ez hozza vissza. A legjobban leírt esetben 16-ról 20 kPa-ra.'
					]
				},
				{ text: '**Tisztítás.**' },
				{
					list: [
						'Dugaszold be a két vízcsonkot, hogy oda ne menjen semmi. Zárd le a gázjárat egyik végét, töltsd fel, áztasd, öblítsd ki forró vízzel, fújd ki. Ezt addig ismételd, amíg tiszta víz jön.',
						'**Mivel?** Van, aki nátrium-perkarbonáttal (oxigénes folttisztító) áztatja forró vízben. Aki négyfélét is kipróbált, annál a lúgos sütőtisztító vált be a legjobban.',
						'**Lúg csak a hűtőbe mehet.** Az alumíniumot megeszi, tehát a szelephez és a motorhoz ne érjen. Kesztyű, szemüveg, szabad levegő, és kétféle szert soha ne keverj. Hogy a hűtő minden része rozsdamentes-e, azt a Toyotától nem tudjuk, úgyhogy a sütőtisztító a te kockázatod.',
						'**Fúrószárat, drótot ne dugj bele.** Bizonyított kárról nem olvastunk, de a gáz és a víz között csak egy vékony lemez van. Ha átszúrod, hűtővíz jut a motorba.',
						'**Tisztító ne maradjon benne**, mert a motor szívja be. A végén még egyszer bő vízzel, aztán szárazra.',
						'A járatok ferdék, úgyhogy egyszerre sose látsz át az egészen. Az a jó jel, ha a víz mindenhol szabadon átfolyik.'
					]
				},
				{
					text: '**Vissza** fordított sorrendben, új tömítésekkel. Előbb legyen a helyén mind a négy vízcső és a bilincsük, és csak utána jöhet a hűtővíz. A feltöltés [lejjebb van](#utana).'
				},
				{
					text: 'A leírások egy dologban nagyon eltérnek: többen az alsó anyát végleg kihagyják, mert nem fértek hozzá. Olyat a Toyota sehol se ír, úgyhogy ha nem megy vissza, az inkább műhelyes munka.'
				}
			]
		},
		{
			id: 'utana',
			name: 'Utána',
			blocks: [
				{ text: '**Mielőtt beindítod.** Ebben a sorrendben:' },
				{
					list: [
						'Számold meg a csavarokat és a rongyokat. Minden dugó, cső és bilincs a helyén?',
						'**Ha a hűtő is kint volt, töltsd vissza a hűtővizet**, a motor tartályán át, lassan, hogy ne maradjon benne levegő. A 2012 utáni Priusokon állítólag már nincs légtelenítő a hűtő felett, ezért sokan a legfelső csövet addig nyitva hagyják, amíg víz nem jön belőle. Hogy a Pluson van-e, azt nem tudjuk: nézd meg.',
						'Toyota Super Long Life kell bele, előre kevert. A motor körébe összesen 6,5 liter megy, kipufogógáz-hőcserélővel 6,9. Neked annyi, amennyi kijött.',
						'Sapka vissza, és csak most az akku mínusza.'
					]
				},
				{ text: '**Az első indítás.** Szabadban, vízszintes helyen, behúzott rögzítőfékkel.' },
				{
					list: [
						'Ha a hűtővízhez nem nyúltál, indítsd el, mint máskor.',
						'**Ha igen, légteleníteni kell**: a motornak addig kell járnia, amíg be nem kapcsol a ventilátor, forróra állított fűtéssel. A hibrid közben leállítaná a motort. A **karbantartó mód** arra jó, hogy ne tegye.',
						'**Így kapcsolod be**, egy percen belül: fék nélkül kétszer megnyomod a bekapcsológombot (világít a műszerfal, de nincs READY). P-ben kétszer padlóig nyomod a gázt. Fékkel N-be váltasz, és megint kétszer a gázt. Vissza P-be, és még kétszer. A kijelzőre kiírja, hogy MAINTENANCE MODE. Most fék, gomb, és a motor jár, amíg ki nem kapcsolod a kocsit.',
						'Csöpög, sziszeg valami? Érzel kipufogószagot? Kapcsold ki. Akkor is, ha a hűtővíz hőfokára figyelmeztet.',
						'A kezed, a hajad, az ujjad maradjon távol a ventilátortól és a szíjtárcsától.',
						'Kapcsold ki, hagyd **teljesen kihűlni**, és csak akkor nyisd ki a sapkát, és töltsd fel a FULL vonalig.'
					]
				},
				{
					careful:
						'**Karbantartó módban ne indulj el.** A Toyota szerint tönkremehet tőle a hajtómű. Előbb kapcsold ki a kocsit, azzal a mód is kikapcsol. A hűtővíz pedig mérgező: gyerektől, állattól tartsd távol, és ami kifolyt, mosd le.'
				},
				{ text: '**És aztán:**' },
				{
					list: [
						'Olvasd ki a hibakódokat.',
						'Menj egyet melegen, 60–70 km/h-ról hosszan gurulva, és nézd meg az EGR-tesztet. Aztán még párszor, a következő hetekben.',
						'Másnap reggel, hideg motornál nézd meg a hűtővíz szintjét, és egy hét múlva újra.'
					]
				},
				{
					text: '**Be kell tanítani?** Szívósornál a Toyota csak a kódok törlését kéri. A szelep a tulajdonosok szerint magától megtalálja a zárt állását. Hogy a mi motorunkra van-e külön előírás, azt nem tudjuk.'
				},
				{
					careful:
						'**Meghúzási nyomaték: nem tudjuk.** Nyilvános, megbízható forrást nem találtunk ehhez a motorhoz, a videókban lévő számoknak meg nincs forrásuk, és van, amelyik biztosan nem stimmel. Kérdezd meg egy Toyota-szervizben, vagy nézd meg a gyári leírásban.'
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**A Toyota közölte**: a biztonsági szabályok, a hűtővíz fajtája és mennyisége, a két külön tartály, a karbantartó mód, az egyszer használatos tömítések, és hogy rángatásra új szívósort ír elő. Az 5 méter és a 10 perc az amerikai, ötüléses Prius v mentési útmutatójából való.',
						'**Három vagy több leírás egyezik**: a szétszedés sorrendje, és a kulcsméretek.',
						'**A törlők a szívósornál**: két videóban is Prius v-ről szerelik le a szívósort úgy, hogy a törlők a helyükön maradnak (2013-as és 2014-es kocsi). A Plus ugyanez az autó, de Európában készült leírást nem találtunk hozzá. A szelephez és a hűtőhöz a Toyota is leszedeti őket.',
						'**Egy-két ember mondja**: melyik tisztító a legjobb, és mennyi ideig ázzon.',
						'**A mi véleményünk**: mikor bízd műhelyre, és hogy ne dugj drótot a hűtőbe.',
						'**Nem tudjuk**: a nyomatékokat, és hogy a hűtő miből van egészen.',
						'Mi magunk még nem csináltuk végig.'
					]
				},
				{ text: '**Ezeket hasonlítottuk össze.** Az első a legjobb, mert az is Prius v.' },
				{
					list: [
						'Merv’s Service Secrets, 2013-as Prius v: [szívósor](https://www.youtube.com/watch?v=4ALjAsMKhCA), [szelep és hűtő](https://www.youtube.com/watch?v=DTcBJm3N5nA), [tisztítás és tömítések](https://www.youtube.com/watch?v=QGcZYGA2cnM)',
						'NutzAboutBolts, 2012-es Prius: [szívósor](https://www.youtube.com/watch?v=579M-4wPSUI), [szelep és hűtő](https://www.youtube.com/watch?v=2_Hr2tAK7-c)',
						'JimsGarageToys, 2010-es Prius: [négyféle tisztító összehasonlítva](https://www.youtube.com/watch?v=WYfPsAfurlE)',
						'Auto Vision Services, 2014-es Prius v: [csak a szívósor](https://www.youtube.com/watch?v=MV9JZYscsow)',
						'Atomic Auto, hibrides műhely: [miért nem tisztítják tünet nélkül](https://atomicauto.com/articles/prius-egr-cleaning)',
						'Toyota USA, szerelői tananyag: [a karbantartó mód](https://static.nhtsa.gov/odi/inv/2021/INRD-PE21005-16940.pdf) (az első oldal; ott Inspection Mode a neve)',
						'Toyota USA: [a rángatásról és az új szívósorról](https://static.nhtsa.gov/odi/tsbs/2016/SB-10084369-5448.pdf)'
					]
				}
			]
		}
	]
};
export default lesson;
