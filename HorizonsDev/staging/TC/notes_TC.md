# Batch TC - the Chart (maps, travel, position) - notes

Everything staged is written by `_work\gen_tc.py` (one table); `_work\verify_tc.py` checks the batch rules.
Validator: `python tools\hz_validate.py "<absolute path>\staging\TC"` -> ERRORS 0, WARNINGS 0. verify_tc: 0 problems.

## What is in the batch

| tech (cost col) | ordinary | wonders |
|---|---|---|
| Wayfinding (23) | Wayfinders' Lodge 139 | Taputapuatea (WW 834) |
| Geography (36) | Geographers' School 243, Mansio 243 (AND Road Building) | Tabula Peutingeriana (WW 1458, AND Road Building) |
| Pilgrimage (44) | Pilgrim Hospice 320, Pilgrim Badge Workshop 320 | (El Camino de Santiago: re-home) |
| Map Projection (52) | Chart House 425 | Casa de Contratacion (WW 2550) |
| Geodesy (59) | Trigonometrical Survey Office 555 | Struve Geodetic Arc (WW 3330), Royal Geographical Society (capstone NW 1110) |
| Satellite Navigation (87) | Satellite Reference Station 1845 | (Global Positioning System NW: re-home) |
| Pulsar Navigation (111) | Pulsar Timing Station 6155 (space, both orbital categories, hurry 10000) | - |

Quotas met: 9 ordinary, 4 WW, 1 NW, 0 units. Tech effects: Wayfinding `bGoodyTech:1`, Satellite Navigation
`iWorkerSpeedModifier:10` (machine guidance of graders and tractors) - 2 of 7.

## Decisions and deviations

* **Hostel not re-homed.** The brief names it as a starting point, but the live `BUILDING_HOSTEL` is the modern budget
  youth hostel (its pedia: bunk beds, shared kitchen; first youth hostel 1912) - not the subject of Pilgrimage. Instead
  the batch has its own **Pilgrim Hospice** (medieval hospice for pilgrims of any faith).
* **Pilgrims' Rest (AB) not re-homed** (rehome_check: SAFE-LATER, column 33 -> 44): it is the Atlas round's lodge at
  natural wonders, gated on them; moving it 11 columns later would gut that design. Its subject (pilgrims at sacred
  natural sites) is close to the Pilgrim Hospice: the coordinator may judge it a double; the Hospice needs Roads and is
  for any city.
* **Cartographer's Shop and Surveyor's Office not re-homed**: their subjects are cartography and surveying (their own
  live techs), not map projection or geodesy; rehome_check also says RISKY for both (they would strand the Tabula
  Rogeriana and the Domesday Book of batch HC). The Chart House and the Survey Office build next to them (each accepts
  them as an OR prerequisite).
* **Modern Cartographer** (Satellites) stays: it is not satellite navigation.
* Re-homes proposed (rehome_TC.tsv): El Camino de Santiago -> Pilgrimage (SAFE-LATER, 42 -> 44), Global Positioning
  System + its Effect - GPS -> Satellite Navigation (SAFE-EARLIER, 88 -> 87). The GPS pair should move together.
* **Ownership**: the guide gives TC the Paris Observatory, the Cassini survey, the Struve arc, the Great Trigonometrical
  Survey and the pilgrim roads. A project "Cassini Survey" (PJ) and a "Prime Meridian Conference" project already exist,
  and saga SB already has the Great Theodolite relic (Lambton's GTS instrument), the Well of Syene, Mercator's Atlas and
  the Rihla; so no Cassini, GTS, Eratosthenes or Mercator wonder here. Santiago exists (re-home); Tabula Rogeriana (HC)
  and Magellan's / Zheng He's Voyage exist. Chosen: Taputapuatea, Tabula Peutingeriana, Casa de Contratacion, Struve
  Geodetic Arc, Royal Geographical Society. Paris Observatory left unused (it would sit beside the Cassini Survey project).
* **Geography's buildings**: Literature and Road Building are NOT ancestors of Geography in the woven tree. The
  Geographers' School takes School of Scribes OR Library; the Mansio and the Tabula Peutingeriana carry Road Building as
  an AND tech (`TechTypes`, the live Lighthouse shape; both lie in column 34, before Geography's 36).
* **Chart House** gives `PROMOTION_NAVIGATION1` (+1 move) to units built in the city, the same tag and promotion as the
  live Naval Academy and Magellan's Voyage (both coastal). UNVERIFIED in the DLL whether a land unit built there could
  receive it; the precedent buildings have the same exposure.
* **Pilgrim Badge Workshop** obsoletes with `TECH_HZ_REFORMATION` (TU's tech; any plan tech may be an ObsoleteTech): the
  badge trade died with the Reformation.
* **Wayfinders' Lodge** obsoletes with Satellite Navigation (the Taputapuatea bonus on lodges ends then too). The
  capstone counts the never-obsolete Geographers' School (3, scaling with map size) and Trigonometrical Survey Office (1).
* Space building: house style (6,155, 1/1/1/1, hurry 10000, conquest 66), numbers like the live Cislunar Timing
  Constellation (10 gold, 25 research) plus 25 percent trade route yield (pays only on trajectory-linked cities).
* Validator quirk (for the tools engineer): run on a RELATIVE path with forward slashes (`staging/TC`), the great-people
  and hint checks report every row as "also in batch TC" (the file compares itself); with the absolute Windows path the
  check is clean.

## Quotations (all checked 2026-11-14; the session's web-search budget ran out early, so checks were made by fetching the pages named)

| tech | quotation | source / check |
|---|---|---|
| Wayfinding | "How shall we account for this nation's having spread itself, in so many detached islands, so widely disjoined from each other in every quarter of the Pacific Ocean?" - James Cook | Cook's journal, Feb 1778, printed in A Voyage to the Pacific Ocean (1784); quoted in Wikipedia "Polynesian navigation" (citing A. Crowe, Pathway of the Birds, 2018, p. 236) |
| Geography | "The science of Geography, which I now propose to investigate, is, I think, quite as much as any other science, a concern of the philosopher." - Strabo | Geography 1.1.1, Loeb vol. I (1917, tr. H. L. Jones), LacusCurtius page fetched; first sentence ends after "philosopher;" in the original (semicolon made a full stop) |
| Pilgrimage | "Thanne longen folk to goon on pilgrimages, and palmeres for to seken straunge strondes." - Geoffrey Chaucer | Canterbury Tales, General Prologue ll. 12-13; lines checked on Wikipedia "General Prologue" (line break joined, "And" lower-cased) |
| Map Projection | "To spread on a plane the surface of the sphere in such a way that the positions of places shall correspond on all sides with each other." - Gerardus Mercator | Legend 3 of the 1569 world map, English translation in Wikipedia "Mercator 1569 world map": "Firstly, to spread ... with each other both in so far as true direction and distance are concerned ..." - quoted to its first clause, "Firstly," dropped |
| Geodesy | "The Figure of the Earth, determined by the observations of Messieurs Maupertuis, Clairaut, Camus, Le Monnier and of the Abbe Outhier, accompanied by M. Celsius." - Maupertuis | title page of La Figure de la Terre (1738), French title as on Wikipedia "Pierre Louis Maupertuis", my literal translation - an epigraph from a primary document (no Voltaire quip: its wording could not be verified) |
| Satellite Navigation | "A navigation system wherein the navigator's location is obtained by determining the navigator's distance from one or more satellites of known location." - Roger L. Easton, US patent 3789409 | Google Patents US3789409A, abstract, first sentence; "(or range)" left out (no brackets allowed) |
| Pulsar Navigation | "I switched on the high speed recorder and it came blip... blip... blip... blip... blip..." - Jocelyn Bell Burnell | English Wikiquote, from the BBC documentary Beautiful Minds (2010). She is living but a public scientist, not a private person |

## Sources of facts in the texts (pages fetched 2026-11-14)

* Wikipedia "Polynesian navigation" (Lapita 1300-900 BC to Tonga/Samoa, star compass, swells, birds, Tupaia's chart of
  islands within about 3,200 km, Mau Piailug 1932-2010). Hokule'a/Mau Piailug are only mentioned generally (no date).
* Wikipedia "Taputapuatea marae" (Opoa, Raiatea; about AD 1000; enlarged 14th-18th c.; friendly alliance; stone carried
  to each new marae; restored 1994; World Heritage 2017).
* LacusCurtius Strabo 1.1.1; Eratosthenes, Ptolemy (about 8,000 places), Pei Xiu (224-271): from general knowledge,
  standard facts - not re-fetched.
* Wikipedia "Tabula Peutingeriana" (copy about 1200; 6.75 m x 0.35 m, eleven sections; 555 cities; Celtes 1494,
  Peutinger; Vienna since 1738; Memory of the World 2007; Iberia and Britain lost with the first section).
* Mansio / cursus publicus founded by Augustus, Antonine Itinerary: general knowledge (standard), not re-fetched.
* Wikipedia "Pilgrim badge" (lead alloy, stone/bronze moulds, 14th-15th c. peak, Regensburg "reportedly" 120,000 in
  1520, decline with the Reformation, tens of thousands found in rivers, "largest corpus of medieval art objects").
  Egeria, Faxian 399-412, Xuanzang, Shikoku/Kukai, Roncesvalles hospice (12th c.), osettai: general knowledge.
* Wikipedia "Mercator 1569 world map" (18 sheets, copper plates, legend 3). Mercator at Duisburg, Edward Wright's
  Certaine Errors in Navigation 1599: general knowledge (the page fetched did not give Wright's date).
* Wikipedia "Casa de Contratacion" (1503 Seville under Isabella; Padron Real from 1508; Vespucci chief pilot 1508, died
  1512; Alcazar until 1717, then Cadiz; abolished 1790; navigation school).
* Wikipedia "French Geodesic Mission" and "Pierre Louis Maupertuis" (Peru/Quito 1735-1744; Lapland under Maupertuis;
  oblate Earth). Snellius 1615, Picard 1669, Ordnance Survey 1791, GTS 1802, British Hydrographic Office 1795:
  general knowledge.
* Wikipedia "Struve Geodetic Arc" (1816-1855, over 2,820 km, 265 stations, Hammerfest to near Izmail, three countries
  then and ten now, World Heritage 2005 with 34 points).
* Wikipedia "Royal Geographical Society" (16 July 1830; charter 1859; African Association; Lowther Lodge 1913; merger
  1995; about one million map sheets; Livingstone, Burton, Speke, Scott, Shackleton).
* Wikipedia "Global Positioning System" and "Transit (satellite)" (Guier and Weiffenbach Oct 1957, McClure 1958, Transit
  in service 1964, first Block I 1978, full capability April 1995, SA off May 2000; GLONASS, Galileo, BeiDou).
* Wikipedia "PSR B1919+21" (28 Nov 1967, Bell and Hewish, 1.337 s, Nature Feb 1968), "Pulsar" (PSR B1937+21 in 1982,
  about 1.6 ms; Pioneer plaques and Voyager record with 14 pulsars), "Pulsar-based navigation" (XPNAV-1 Nov 2016;
  NICER/SEXTANT demonstration January 2018).

## Great people (gp_names_TC.tsv)

Twelve names, none in names_existing_r7.tsv or in another batch's list (TQ already took Tupaia and Mau Piailug, so they
were replaced by Juan de la Cosa and Alexander Dalrymple). Life dates are general knowledge, not re-fetched.

## Unsure

* Taputapuatea's founding (about AD 1000) is far younger than the Ancient-era Wayfinding tech; the pedia gives the true
  date. The wonder stands for the voyaging tradition the tech names.
* Roncesvalles hospice "from the twelfth century" and the VOC employing its own chart-maker (the Blaeus) are stated from
  memory.
* The Pilgrim Hospice / Pilgrims' Rest overlap (above).
