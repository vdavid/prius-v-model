# Technical sources

Free documents with real numbers, and how to get and search them. The numbers are in [measurements/](measurements/), one file per system. Part catalogs and shops are a different topic: see [catalog-db.md](catalog-db.md).

## The tool

- `go run ./cmd/source fetch <id> <url>` gets one PDF or page into the gitignored `private/sources/<id>/`, once, if robots.txt allows it.
- `go run ./cmd/source find '<regexp>' [id]` searches all of them and gives the page. `text <id> <page>` prints a page, `look <id> <page>` draws it. **Page numbers here and in `measurements/` are the PDF's own (1 is the first sheet)**, never the printed ones.
- **A 401, 403, or 429 for the document means no.** Leave the site alone, also through Firecrawl. A 401 or 403 for robots.txt means no as well, even where the standard would allow it.
- Run a fetch in the foreground, one at a time: `techinfo.toyota.com` sends about 10 KB a second.

## What we have

Each id is a folder in `private/sources/`. "This car" is the seven-seat ZVW40 for Europe.

- **`toyota-uk-prius-plus-2020`**: Toyota GB's specification sheet for the Prius+, 2020. This car, closest in date. The best single page. <https://media.toyota.co.uk/wp-content/uploads/sites/5/2021/03/1599224534200312MPriustechspecWLTP.pdf>
- **`toyota-uk-prius-plus-release-2020`**: the press text that goes with it. This car. <https://media.toyota.co.uk/wp-content/uploads/sites/5/2021/03/1599224530200312MPriusfullreleaseWLTP.pdf>
- **`toyota-it-prius-plus-my18`**: Toyota Italy's sheet, model year 2018. This car. <https://newsroom.toyota.it/download/495603/schedatecnicapriusmy18.pdf>
- **`toyota-se-prius-plus-2018-09`**: Toyota Sweden's brochure, September 2018. **The best one for equipment, paint, trim, and wheels**: this car's market, half a year before it was built. Also the only one with the overhangs from after the facelift. <https://toyotasverigebroschyr.com/webbroschyr/produktblad/prp_pf_web.pdf>
- **`cita-airbag-test`**: a European study on how to test airbags, with 1999's cars on a sled. Sizes, times, thresholds, and pictures of bags as they open, for ordinary cars. What we took from it: [airbags.md](airbags.md). NHTSA's reports would have more, but that server's robots.txt answers 403.
- **`toyota-uk-prius-plus-2013`**: Toyota GB's brochure, November 2013, so before the facelift: grades, paints, and sizes of the old car. David's own copy, no link.
- **`toyota-us-prius-v-my17`** (OM47B23U) and **`toyota-us-prius-v-my18`** (OM47B78U): the American owner's manuals of the Prius v. David's own copies, no link. After the facelift, but five seats and a nickel battery. Page numbers are the printed ones too. Everything we took from the European manual says the same here, except what's marked in `measurements/`. The 2018 one has the sizes on p536 to p543.
- **The color display of cars from 2015 on**: `toyota-us-prius-v-my18`, pages 90 to 101, shows every page of it with l/100 km, but in gray. **David's own photos of his car's** are in `private/photos/dash-display/`: the energy monitor, the eco score, and the whole meter in color, by day and at night. The three of 2024-04-30 at 14:56 show an older Prius with a green display, not his. Colors are also in a Japanese dealer's picture of the Prius α (`private/photos/displays/prius-alpha-feature-35.jpg`, from <https://www.ibaraki-toyota.jp/lineup/priusalpha/feature>). No color picture of its energy monitor with arrows turned up: his shows the car standing, and videos show the older green display, or other pages.
- **What a Prius+ really burns**: owners' logs at <https://www.spritmonitor.de>, by season and tank. Ten cars: 5.4 to 6.6 l/100 km over the years, 4.5 to 5.5 on calm summer tanks, 6 to 8 in winter.
- **`toyota-eu-om47821e`**: the European owner's manual of the Prius+, OM47821E, from before the 2015 facelift (4,615 mm long). **Read once, from a Toyota Europe server that we no longer fetch from**: it refuses robots.txt. David has no European manual, so it's still the only source for two things: the load per axle, and the coolant without exhaust heat recovery. Cite another source for the rest.
- **`toyota-jp-prius-alpha-2016`**: Toyota Japan's specification table for the Prius α, May 2016, with the seven-seat ZVW40W beside the five-seat ZVW41W. <https://toyota.jp/pages/contents/priusalpha/001_p_008/pdf/spec/priusalpha_spec_201605.pdf>
- **`toyota-eu-prius-plus-chassis`**: Toyota Europe on the suspension and steering, 2012. This car. <https://newsroom.toyota.eu/2019-prius-2012-dpl-a-flat-ride-combined-with-smooth-handling>
- **`toyota-eu-prius-plus-interior`**: the same for body, seats, and luggage. This car. <https://newsroom.toyota.eu/2019-prius-2012-dpl-iconic-styling-and-new-design-approach-to-spacious-interior>
- **`toyota-prius-v-dismantling`**: Toyota's dismantling guide for the US Prius v, 2011. Five seats and a nickel battery in the trunk, so its battery pages don't apply. Good for where things are. <https://techinfo.toyota.com/techInfoPortal/staticcontent/en/techinfo/html/prelogin/docs/priusvdisman.pdf>
- **`toyota-de-prius-plus-rescue`**: Toyota Germany's rescue sheet for the Prius+, January 2013. **The best picture of where things are in this car**: side and top view as exact vectors, with seven seats, tank, and both batteries. How to read it: [frame/CLAUDE.md](../frame/CLAUDE.md). Listed with those of other models at <https://www.toyota.de/zubehoer-service/fahrzeuginformationen/rettungsdatenblaetter>. All rights are Toyota's: numbers only.
- **`nhtsa-8106`**: 20 distances measured on a 2013 Prius v before a crash test, as JSON. Public domain. <https://nrd.api.nhtsa.dot.gov/nhtsa/vehicle/api/v1/vehicle-database-test-results/get-vehicle-detail-info/1/8106>. Tests 8108 and 8110 are the same model from the side. **Photos and reports** (261 photos, six PDFs, in `nhtsa-8106`, `-8108`, `-8110`): the same interface lists them with links, `…/get-multimedia-files/8106`, kept as `media.json` with captions. **Agents may fetch these**, one at a time with plain requests: the agency's own interface hands out the links, and they're public domain. `cmd/source` won't, because the files' host answers 403 for robots.txt, though not for the files. Decided on 2026-12-30 for this host only. Best: `v08106P024` and `P026`, the whole car from below, each system in its own color ([frame/CLAUDE.md](../frame/CLAUDE.md)). Their camera data is in the JPEG. Never put a photo with the car's VIN label into git.
- **`ornl-2010-prius`**: Oak Ridge National Laboratory's teardown of the 2010 Prius, ORNL/TM-2010/253. Measured motors, gears, and inverter. <https://info.ornl.gov/sites/publications/files/Pub26762.pdf>
- **`toyota-evs24-p410`**: Toyota's own paper on the P410 transaxle, EVS24, 2009. Main sizes, and a cross section. <https://citelec.vub.ac.be/EVS24/files/proceedings/EVS-24-740055.pdf>
- **`maguire-gen3`**: Damien Maguire's CAD of the face where the third-generation Prius transaxle meets its engine, with a photo of the plate bolted on. GPL-3.0. <https://github.com/damienmaguire/Prius-Gen3-Inverter> (`Transaxle/CAD/`) How its license matters: `imports/files.json`.
- **`maguire-gen3-3dparts`**: jamiejones85's covers and connector shrouds for the same generation's inverter, as STL. MIT. <https://github.com/jamiejones85/Gen3PriusInverter3DParts>
- **`toyota-club-zr`** and **`toyota-club-hybrid-trans`**: an enthusiast site's careful write-ups of the engine family and the transaxles. Second hand, but **the first one shows Toyota's own sections of the ZR block and head, to scale** (up and down 3% more than sideways). In `private/photos/engine-core/club-*.png`. <https://toyota-club.net/files/faq/19-09-30_faq_zr-engine_eng.htm>, <https://toyota-club.net/files/faq/21-12-01_faq_hybrid_tr_en.htm>
- **`adac-prius-plus-2015`**: ADAC's test of the facelifted car: load volumes by its own rule, and the sill's height. <https://assets.adac.de/image/upload/Autodatenbank/Autotest/AT5336_Toyota_Prius_1_8_Hybrid_Comfort/Toyota_Prius_1_8_Hybrid_Comfort.pdf>
- **`toyota-ttr57-prius`**: Toyota Technical Review 57-1, July 2010, in English, with an article on the third Prius' hybrid system (PDF p12 to 19): the reduction's teeth, magnets, and engine maps. Scanned, so its text is garbled: use `look`. <https://global.toyota/pages/global_toyota/mobility/technology/toyota-technical-review/TTR_Vol57-1_E.pdf>
- **`maxpeedingrods-2zr`, `taiho-2zr-main`, `asumi-2zr-chain`**: shops' pages with the sizes of rods, main bearings, and chains. The links are in `parts/sources.json`.
- **`priuschat-cams`**: an owner's measurements of both camshafts, with photos.
- **`openinverter-p410`**: a wiki page on the transaxle, for pin-outs. Its counter gears are swapped (see [transaxle.md](measurements/transaxle.md)). <https://openinverter.org/wiki/Toyota_P410_CVT>

Read online, with nothing kept:

- **`toyota-d0h`**: Toyota's 27 pages on changing the brake booster's pump of a 2010 Prius, on priuschat.com. **Drawings of the bay under the brake fluid's tank**, which no photo shows. Recall instructions are a source worth trying for other hidden corners.
- **`weber-p410`**: WeberAuto's 83-minute teardown of a P410, with subtitles. The best way to see how it goes together. <https://www.youtube.com/watch?v=5lg6yC5_-Bs>
- **`takagi-2014`**: Takagi et al., "Detecting hybrid and electric vehicles using a smartphone" (UbiComp 2014). Recorded a third-generation Prius plug-in at 5 to 30 km/h: **its inverter is loudest at 5 kHz**, more than at 10 or 20. Only a search excerpt was read. <https://doi.org/10.1145/2632048.2632088>
- **`sae-2001-01-1415`**, **`sae-2007-01-2232`**: Toyota on the noise of its hybrids: the drive motor's 24th order is what people hear, at low speed and while braking. Only search excerpts were read. <https://doi.org/10.4271/2001-01-1415>, <https://doi.org/10.4271/2007-01-2232>
- **Recordings of a Prius driving**: none that a tool may fetch. Freesound has two under CC0 (795866, a 2006 car from inside, and buddhafish's of 2015), but its robots.txt shuts us out, and so does Pixabay's. A minute from David's own phone would be better anyway.
- **`epa-2016`**: the US EPA's draft technical assessment, EPA-420-D-16-900, on engine technology. Only a search excerpt was read, so the page is missing. It puts the crank on the wrong side of the bores. <https://downloads.regulations.gov/EPA-HQ-OAR-2015-0827-9579/attachment_12.pdf>

## Photos of parts

`go run ./cmd/source images <page>` lists a page's pictures, `photo <assembly> <name> <picture> [page]` fetches one, and `photos <assembly> <name> <page> <part of the address>` all big ones of one thing for sale. All of them only if robots.txt allows it.

- **Roof spoilers by number, from above, below, and behind**: `autoparts-24.com` under 76085-47911, ten photos of three. 76085-47900 there is the older Prius'.
- **`autoparts-24.com`**: used parts of European cars, by Toyota number (`/oem/47730-42091/`), often with four sides. The best for castings, and for covers, trays, and linkages too. An item's pictures all have its number in their address: `photos spark-plug-area motor-a https://www.autoparts-24.com/item/D_0122_3013090/ D/0122/3013090/`.
- **The car from outside** (`private/photos/body/`): Toyota's press pictures of the 2015 facelift from three sides, 7,000 px wide, at <https://www.toyotanews.eu/sk/modely-sk/prius-p/fotografie-prius/7-prius-2015> (the links that end in `hires=1`). Details at <https://media.toyota.co.uk/images/prius-detail-2015-current/>. Owners' cars at <https://commons.wikimedia.org/wiki/Category:Toyota_Prius%2B>. **All have fitted cameras** in `assemblies/body/fit/cameras.json`, so whatever shows in one can be placed.
- **NHTSA's photos of tests 8106 and 8108** are in `private/sources/`: a 2013 Prius v from straight ahead, behind, both sides, and below. Good for doors, glass, and roof, not for nose and lamps.
- **Struts and drive shafts there lie beside rulers** (Atracco, LKQ): search by the number from this car's year, and look at every seller.
- **For many numbers at once**: `images` on `/oem/<number>/` gives one picture per item for sale, and its address has the item's id. A list of eight numbers takes two minutes.
- **The cabin, black seats like this car's** (`private/photos/seats/`): 18 pictures by Toyota UK at <https://media.toyota.co.uk/images/prius-interior-2015-current/>, with seats folded, and three of the boot from one place. One of a seven-seat Prius α with its second row flat, through <https://matome.response.jp/articles/5550>. What each shows: [seats.md](measurements/seats.md).
- **Doors and lids from inside**: `autoparts-24.com` under 67004-47180 and 67003-47180 (rear doors), 67005-47470 (tailgate), 69802-21010 (lifter), 69040-53140 (lock), 68610-47030 (check strap). **Not 67002-47040, which is another car.** Linings: only eBay, and only the American front one. In `private/photos/doors/`.
- **An open Prius v from behind**, with struts, hinges, and seal: HighTechDad's photos of 2012 on [Wikimedia Commons](<https://commons.wikimedia.org/wiki/File:Rear_Cargo_-_2012_Toyota_Prius_V_(8228833548).jpg>).
- **By number in one command**: `go run ./cmd/source number <number or part id>`, from `autoparts-24.com`. [looks.md](looks.md), "Photos".
- **`priuschat.com` bans Claude's and Anthropic's bots in its robots.txt** (seen 2026-12-31), so leave it, also through Firecrawl. What's here from it was read before, or came from a search engine's excerpts.
- **Answered 403 on 2026-12-30, so leave them**: `rrr.lt` (Ovoko), `ebay.co.uk`, `b-parts.com`, `amayama.com`. **`bildelsbasen.se`** has parts by number too, but its robots.txt only welcomes agents who help someone buy, with five numbers an hour. Not for collecting photos.
- **`ws-autoteile.com`**: makers' photos. `parts sizes` has already read the pages, so search `private/sizes/pages/` for `/img/`.
- **What parts lie on sets the scale**: a EUR pallet is 1,200 x 800 mm, with boards 145 and 100 wide.
- **eBay answers 403**: leave its listings and pictures alone, also through other tools.
- **A Prius without its dashboard** (`private/photos/climate/evap-*.jpg`): <https://priuschat.com/threads/replaced-the-ac-evaporator-this-weekend-about-at-expected.234706>. Heater box, beam, wires, and tunnel from two sides.
- **`priuschat.com`**: owners' repairs, American cars. **Threads 179092 (page 18), 195023, and 221919 have the 2ZR-FXE taken apart**: chains, deck, crank from below, open head, and camshafts.
- **Refuse us, so leave them**: pictures of Toyota dealers on `s3.amazonaws.com`, `customwheeloffset.com`. `factorywheelreplacement.com` allows it, and answers 429 after two.

## 3D models

What we use, what we left, and the rule for licenses: [imports.md](imports.md).

- **"2012 Toyota Prius V" by Nieve5677**, CC BY 4.0, 1.46 million triangles, 17 materials: the only one of this body. <https://sketchfab.com/3d-models/5fe40140c80a44c2a14a2c7d2028cc22>. The surface of our outside comes from it: [the body](../assemblies/body/CLAUDE.md), with credit in [CREDITS.md](../CREDITS.md).
- **`prius-under-bonnet`**: "Prius under bonnet" by TheHybridFix.Co.uk, CC BY-NC-SA 4.0, a phone scan (Scaniverse): <https://sketchfab.com/3d-models/prius-under-bonnet-5e6a2be323f343528b86700c66681cd4>. **A right-hand-drive ZVW30 from 2009 to 2011**, 1.2% too big, sharp to a few millimeters. Measured in [engine-bay.md](measurements/engine-bay.md), with [cmd/scan](scans.md). Non-commercial and share-alike: its record is in `imports/files.json`.
- **Photo of a 2012 US Prius v's engine bay**, left-hand drive, 1,600 pixels wide, everything in view: <https://wildsau.ca/2012/06/2012-toyota-prius-v/>. The best picture of our bay so far. In `private/photos/engine-bay/`.
- **Prius gen 3 inverter on GrabCAD**: <https://grabcad.com/library/prius-gen-3-inverter-1>. Coarse. We use a laser scan of the same one: [imports.md](imports.md).
- **"Toyota 1ZZ-FE, complete engine block, 3D scan" by SYBA garage**, CC BY: <https://sketchfab.com/3d-models/0746cac279b24dea90e3bc952e8d0614>. The previous engine family. Take no sizes from it.
- All of these need an account to download, and agents don't make accounts. David's own Chrome is signed in to Sketchfab.

## Patents, for how things fit together

Never take a size from one.

- [EP0791495](https://patents.google.com/patent/EP0791495): Toyota's early layouts with engine, planetary gears, and both motors on one axis.
- [US10780771](https://patents.justia.com/patent/10780771) and [US11772477](https://patents.justia.com/patent/11772477): later layouts with the motor on its own axis. That's the P610, and **not this car**. Easy to mix up.

## Dead ends

- **Copies of Toyota's repair manual** turn up in nearly every search for a clearance, an alignment angle, or a valve length: on forums' attachment servers and on "service manual" sites. We don't open, quote, or link them.
- **`kingenginebuilders.com`, `kmotorshop.com`, and `car-parts.ie`** (engine parts with sizes) answer 403 for robots.txt or for the page.
- **`assets.sia.toyota.com`** (US owner's manuals) answers 403.
- **David's folder of car papers has no European owner's manual**, only the two American ones.
- **`myportalcontent.toyota-europe.com`** (European owner's manuals) refuses robots.txt, and **`australiancar.reviews`** (engine descriptions) refuses our fetcher. Leave both alone.
- **Toyota's emergency response guide** for Australia (ERG300E, with a Prius V page) answers 301 to nowhere. It shows places, no sizes.
- **SAE papers** cost money. These would help most: 2009-01-1061 (the 2ZR-FXE) and 2009-01-0726 (the P410). A library may have them.
- **`gazoo.com`** (Toyota's own magazine, with a test of the Prius α's seats and load space) answers 403.
- **`enginetechspecs.com`, `tractortechspecs.com`, `cartimeline.com`**: written by a machine, or mixed from several engines. They contradict Toyota on valves, brakes, and steering.
- **`nhtsa-underbody-far`**: tests 8108 (P101) and 8110 (P069), the whole underbody of the American Prius v in one picture each. Public domain. **Both are from after the crash**: the lab turned the wrecks over to look for leaks ("static rollover" in `media.json`). P024 and P026 of test 8106 say "pre-test". What that does to places:
  - **8108 (P101)**, hit from the left by a barrier: 28 points that P024 and P026 show too lie 3 mm from them on average along the car and 7 across, 20 at most, front and rear. Between the axles (z 750 to -750) no photo from before a crash shows the floor, but its lines and rails are straight there. Good to use.
  - **8110 (P069)**, driven into a pole with its left side: behind z -770 it agrees just as well (17 at most). In front of that its floor is bent: holders of the fuel lines sit 10 to 25 mm off across and 17 to 44 along, the floor beside them 56. **Never use it there.**
  - **What rests on 8108 alone**: the big can of the exhaust and the heat recovery, the straight middle of fuel lines and brake tubes, and their holders. Read again in both photos: they follow 8108, and not the bent car. Nothing rests on 8110 alone.
  - The best source for exhaust, tank, lines, and shields: [frame/CLAUDE.md](../frame/CLAUDE.md), 7.
- **`fuel-tank-photos`**: used Prius Plus tanks at autoparts24, from above and below. **speedysusedparts.com answered 429**, so stay out.
- **`toyotapartsdeal`**: an American dealer's weights and sizes per number, of the box, and which cars a number fits. `go run ./cmd/source weights` reads them, from the site's own list of all its pages. robots.txt leaves `/oem/` open.
- **What a whole car's systems weigh**: `inl-14-33863` (<https://inldigitallibrary.inl.gov/sites/sti/sti/6492855.pdf>) has FEV's table of a 2010 Toyota Venza, taken apart for the EPA, in 60 systems (p71 to 73, as pictures: use `look`). `lotus-venza-slides` (<https://19january2017snapshot.epa.gov/sites/production/files/2015-01/documents/10052010mstrs_peterson.pdf>) has the bare body, closures, and seats (p33 and 49). `downloads.regulations.gov` and `nhtsa.gov/sites`, with the full report, answer 403 for robots.txt, so leave them.
