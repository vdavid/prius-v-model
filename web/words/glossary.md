# Hungarian words for the car

What each part of the car is called in the Hungarian site. The course's and David's words come first, else the ones that Hungarian mechanics use. **One English word, one Hungarian word**, everywhere: names, reasons, course, lab, and game. The names themselves are in `parts/*.json` here, keyed by their English text. New ones: web/CLAUDE.md, "Two languages".

## How a name is built

- Sentence case, no article at the start: „Első féknyereg”, and „Az első féknyereg” only inside a sentence.
- "X of the Y": „Y X-e”: _Bolt of the front caliper_ is „Első féknyereg csavarja”. Avoid three possessives in a row: say it with a colon („Bal féltengely: a külső gumiharang nagy bilincse”) or a relative clause („Csavar, amelyik a … tartja”).
- "Bolt that holds X": „Csavar, amelyik az X-et tartja”, or shorter „X rögzítőcsavarja”. "Bolt between A and B": „Csavar az A és a B között”.
- Left and right are the driver's: „bal”, „jobb”. „bal első”, „jobb hátsó” in this order.
- One thing is singular, even if the car has four.
- A thing that people know by two names may have the other in parentheses once: „Rögzítőfék (kézifék)”.
- Quotes „így”, decimal comma, 12 V, 21 W, 10 000. No capital in the middle: „MG2 hajtómotor”, but EGR, ABS, ECO.

## Body and doors

body shell: karosszéria · panel: elem, lemez · side panel: oldalfal · sill: küszöb · pillar, post: oszlop (első, középső, hátsó) · cross member: kereszttartó · hood: motorháztető · hood lock: géptetőzár · fender: sárvédő · bumper: lökhárító · bumper beam: lökhárító-merevítő · absorber: energiaelnyelő · grille: hűtőrács · wheel arch: kerékjárat · wheel arch liner: kerékjárati dobbetét · cowl: szélvédő alatti vízterelő (metal: a szélvédő alatti vályú) · firewall, front wall: tűzfal · under cover: alsó burkolat · tailgate: csomagtérajtó · strut (tailgate): gázrugó · windshield: szélvédő · quarter window: kis oldalablak · window lifter: ablakemelő · check strap: ajtóhatároló · hinge: zsanér · lock: zár · striker: zárfogadó · handle: kilincs · seal: tömítés (rubber along a door: tömítőgumi) · lining: kárpit (door: ajtókárpit, ceiling: tetőkárpit) · trim: burkolat (thin: díszléc) · film: fólia · foam: hab · pad: párna, felt: filc · drain: vízelvezető · plug (in a hole): dugó · emblem: embléma · license plate: rendszám, its holder: rendszámtábla-tartó · mirror: tükör (outside: külső tükör, inside: belső tükör)

## Lamps, wipers

headlamp: fényszóró · tail lamp: hátsó lámpa · fog lamp: ködlámpa · daytime light: nappali fény · turn signal: irányjelző · stop lamp: féklámpa · reversing lamp: tolatólámpa · bulb: izzó · lens, clear cover: búra · reflector: tükör, on the body: fényvisszaverő · wiper: ablaktörlő · arm: törlőkar · blade: törlőlapát · linkage: mozgató rudazat · washer: ablakmosó · washer tank: ablakmosó-tartály · nozzle: fúvóka

## Interior and seats

dashboard: műszerfal · instruments: műszeregység · display: kijelző · console: középkonzol · glove box: kesztyűtartó · cup holder: pohártartó · vent: szellőző · steering wheel: kormánykerék (in sentences: kormány) · column: kormányoszlop · stalk: kapcsolókar · gear lever: váltókar · switch: kapcsoló · button: gomb · blank: vakfedél · sun visor: napellenző · grip: kapaszkodó · carpet: padlószőnyeg · mat: gumiszőnyeg or szőnyeg · trunk: csomagtér · trunk floor: csomagtérpadló · luggage cover: csomagtakaró roló · front seat: első ülés · second or middle row: középső sor · third or back row: hátsó sor · seat cushion: ülőlap · backrest: háttámla · headrest: fejtámla · recliner: háttámla-állító · rail: sín · seat belt: biztonsági öv · buckle: övcsat · reel: övcsévélő · pretensioner: övfeszítő · airbag: légzsák · gas generator: gázgenerátor · folded bag: összehajtott légzsák

## Engine

engine: motor, benzinmotor where the electric ones are near · block: motorblokk · cylinder head: hengerfej · head gasket: hengerfejtömítés · head cover: szelepfedél · crankcase: forgattyúház · crankshaft: főtengely · main bearing: főtengelycsapágy · connecting rod: hajtókar · piston: dugattyú · piston ring: dugattyúgyűrű · camshaft: vezérműtengely (intake: szívó, exhaust: kipufogó) · valve: szelep · timing chain: vezérműlánc · tensioner: láncfeszítő · guide: láncvezető · sprocket: lánckerék · timing cover: vezérműlánc fedele · flywheel: lendkerék · pulley: szíjtárcsa · oil pan: olajteknő · dipstick: nívópálca · oil pump: olajpumpa · strainer: olajszűrő kosár · relief valve: nyomáshatároló szelep · intake: szívórendszer · intake manifold: szívósor · throttle: fojtószelep · air filter: légszűrő, its box: légszűrőház · mass air flow sensor: légtömegmérő · exhaust manifold: leömlő · EGR: EGR · EGR cooler: EGR-hűtő · EGR valve: EGR-szelep · injector: befecskendező · fuel rail: üzemanyag-elosztó cső · spark plug: gyertya · ignition coil: gyújtótrafó · engine mount: motortartó bak · crankcase ventilation: forgattyúház-szellőzés

## Cooling, exhaust, fuel

radiator: hűtő (vízhűtő) · fan: ventilátor · coolant: hűtővíz · coolant tank: kiegyenlítőtartály · water pump: vízpumpa · thermostat: termosztát · bleed hose, bleeder: légtelenítőcső, légtelenítő · drain plug: leeresztőcsavar · heat recovery: kipufogóhő-visszanyerő · catalyst: katalizátor · silencer: kipufogódob · tail pipe: kipufogóvég · hanger: gumiakasztó · heat shield: hővédő lemez · fuel: üzemanyag, benzin where it's about the liquid · fuel tank: üzemanyagtank · filler pipe: betöltőcső · fuel lid: tankajtó · cap: tanksapka · fuel pump: üzemanyagpumpa · charcoal canister: aktívszén-szűrő · vapor: benzingőz · breather hose: szellőzőcső

## Hybrid drive and battery

transaxle: hajtómű · planetary gears, power split: bolygómű · sun gear: napkerék · ring gear: gyűrűkerék · carrier: tartó · planet: bolygókerék · MG1: generátor (MG1) · MG2, drive motor: hajtómotor (MG2) · stator: állórész · rotor: forgórész · winding: tekercs · counter gear: közlőkerék · differential: differenciálmű · parking lock: parkolózár · pawl: zárókilincs · inverter: inverter · converter: átalakító · capacitor: kondenzátor · power module: teljesítménymodul · board: vezérlőpanel · busbar: áramsín · hybrid battery: hibrid akksi in sentences, „Hibrid akkumulátor” in names · cell: cella · block, stack: cellablokk · service plug: szervizdugó · junction block: elosztó · orange cable: narancssárga kábel · 12 V battery: 12 V-os akkumulátor · drive shaft: féltengely · inner and outer joint: belső és külső csukló · boot: gumiharang

## Brakes, wheels, chassis

brake disc: féktárcsa · caliper: féknyereg · its bracket: féknyeregtartó · pad: fékbetét · slide pin: vezetőcsap · bleeder screw: légtelenítőcsavar · booster: fékrásegítő · pump: pumpa · accumulator: nyomástároló · brake fluid: fékfolyadék · brake tube (steel): fékcső · brake hose: gumi fékcső · parking brake: rögzítőfék (kézifék) · shoe: fékpofa · adjuster: utánállító · pedal: pedál · wheel: kerék, the metal alone: felni · tire: gumi · wheel nut: kerékanya · tire pressure sensor: keréknyomás-jeladó · hub: kerékagy · knuckle: csonkállvány · lower arm: alsó lengőkar · ball joint: gömbfej · strut: rugóstag · upper mount: toronycsapágy · spring: rugó (front, rear: tekercsrugó) · shock absorber: lengéscsillapító · stabilizer bar: stabilizátor · its link: stabilizátor-összekötő · subframe: segédkeret · rear axle: hátsó híd · bushing: szilent · bump stop: ütközőgumi · steering rack: kormánymű · tie rod: nyomtávrúd · tie rod end: nyomtávrúd gömbfeje

## Climate and electrics

heater: fűtés · heater core: fűtőradiátor · evaporator: elpárologtató · condenser: klímahűtő · compressor: klímakompresszor · refrigerant: hűtőközeg, klímagáz in sentences · blower: szellőzőventilátor · cabin filter: pollenszűrő · flap: terelőlap · air duct: légcsatorna · actuator, servo motor: állítómotor · harness, wiring: kábelköteg · wire, lead: vezeték · cable: kábel, a pulled one: bowden · connector: csatlakozó · ground: test · relay: relé · fuse: biztosíték · fuse box: biztosítékdoboz · computer: vezérlő (engine computer: motorvezérlő) · sensor: érzékelő · antenna: antenna · speaker: hangszóró · horn: kürt · key: kulcs · camera: kamera

## Small things

bolt, screw: csavar · nut: anya · stud: tőcsavar · washer (ring): alátét · pin: csap · dowel: illesztőcsap · clip: patent (pushed into a hole) or kapocs (grips something) · clamp: bilincs (hose: csőbilincs) · bracket, holder, stay: tartó · cover, lid: fedél, burkolat · cap: kupak, sapka · housing, case, box: ház, doboz · gasket: tömítés · O-ring: O-gyűrű · seal ring: szimering on a shaft · snap ring: zégergyűrű · shim: hézagoló alátét · grommet: átvezető gumi · boot: porvédő gumi (drive shaft: gumiharang) · bearing: csapágy · cushion, rubber stop: gumibak, gumiütköző · bush: persely · hose: cső (gumicső where steel ones are near) · pipe, tube: cső · elbow: könyökcső · lever: kar · rod: rúd · slot: rés · hole: furat · groove: horony · rib: borda · slide: csúszka · guide: vezető
