# Batch NM - thread "the Mend" (round 14 "Cavalcade", author r14-th6, 2026-12-05)

Generator `_work\gen_nm.py` (+ `_work\emit_r14t.py`, same writer as JS / NP; `_work\_fix1.py` = the one-off text
corrections after the fact check, already applied). Output: `Modules\Horizons\Horizons_NM_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_NM_CIV4GameText.xml`, `techs_NM.tsv`, `_work\art_NM.tsv`. Checks 2026-12-05:
`validate_r14.py` `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` 0 PRICE / WEAK (one CAPSTONE-LOW flag, section 2);
`names_r14.py --batch NM` 0 clashes (13 names claimed). Coverage check silent: every plan row with its name and
technology, no plan changes.

## 1. The list

| Type | name | kind | technology | gates | effect |
|---|---|---|---|---|---|
| BUILDING_HZ_MONUMENTS_OFFICE | Monuments Office | REG | Monument Protection | - | +3 culture, +10 pct culture; ReplacementBuildings Heritage Agency |
| BUILDING_HZ_RESTORATION_WORKSHOP | Restoration Workshop | REG | Monument Protection | - | +1 prod, +4 culture, 1 Artist slot |
| BUILDING_HZ_OPEN_AIR_MUSEUM | Open-Air Museum | REG | Monument Protection | - | +2 gold, +3 culture, +1 happy, tourism 2 |
| BUILDING_HZ_ANTIQUITIES_GUARD_POST | Antiquities Guard Post | REG | Monument Protection | - | +1 gold, +2 culture, +3 espionage defence, crime -10/turn |
| BUILDING_HZ_BUILDING_ARCHIVE | Building Archive | REG | Monument Protection | - | +3 research, +1 culture, education 2; ReplacementBuildings Heritage Data Centre |
| BUILDING_HZ_SKANSEN | Skansen | WW | Monument Protection | pop 8, Open-Air Museum | +8 gold, +12 culture, +20 pct culture, +3 happy, every Open-Air Museum +1 gold +1 culture, Great Artist 3, tourism 4 |
| BUILDING_HZ_WARSAW_OLD_TOWN_RECONSTRUCTION | Warsaw Old Town Reconstruction | WW | Monument Protection | pop 10, Building Archive or Heritage Data Centre | +6 prod, +4 gold, +4 research, +10 culture, +4 happy, every Restoration Workshop +2 culture, Great Engineer 3, tourism 3, nuke immune |
| BUILDING_HZ_HERITAGE_AGENCY | Heritage Agency | REG | Digital Heritage | - | +2 gold, +5 culture, +15 pct culture |
| BUILDING_HZ_HERITAGE_DATA_CENTRE | Heritage Data Centre | REG | Digital Heritage | power | +5 research, +3 culture, education 3 |
| BUILDING_HZ_REPLICA_GALLERY | Replica Gallery | REG | Digital Heritage | - | +3 gold, +4 culture, +1 happy, tourism 3 |
| BUILDING_HZ_UNDERWATER_HERITAGE_STATION | Underwater Heritage Station | REG | Digital Heritage | bWater (coastal) | +3 research, +4 culture, tourism 2 |
| BUILDING_HZ_CAPSTONE_MEND | Monuments Commission | NW capstone | Digital Heritage | 2 Restoration Workshops + 2 Heritage Data Centres, bForceNoPrereqScaling | every Monuments Office / Heritage Agency / Open-Air Museum / Antiquities Guard Post +1 culture, every Heritage Data Centre +1 research, Great Artist 1 |
| BUILDING_HZ_LANDING_SITE_RESERVE | Landing Site Reserve | REG, SPACE (CISLUNAR + SOLAR_SYSTEM) | Off-World Heritage | - | +10 gold, +10 research, +30 culture, +3 pct culture, +2 happy |

Chains: Monuments Office -> Heritage Agency, Building Archive -> Heritage Data Centre (ReplacementBuildings only,
one era apart; no ObsoleteTech, so no free building). The Warsaw gate lists the archive and its successor. The
capstone counts buildings that are never replaced (Restoration Workshop, Heritage Data Centre).

## 2. Numbers

- Prices at the plan's cost_col: Monument Protection 85 -> 1,685 / WW 10,110; Digital Heritage 90 -> 2,105 /
  NW 4,210; Off-World Heritage 127 -> 9,455 (space, iHurryCostModifier 10000, conquest 66).
- Skansen 58.0 vs Atomic target 53.0 (1.09 x); Warsaw 62.4 vs 53.0 (1.18 x).
- Capstone by the own-cost rule: target 1.5 x 3.49 x 4.21 = 22.0, value 25.4 (1.15 x). By decision 23 / 25
  ("counting copies": inv 11,790, bar 61.7) the ratio is 0.41 - left for the ONE capstone pass (decision 23 says
  authors do not rework capstones now). JS and NP are in the same state (0.49, 0.35).
- Landing Site Reserve within ROUND9_GUIDE 5 (Stellar ordinary: commerce 50 of 90, happy 2, one percent modifier
  of 3); no tourism (tourism does not reach space cities), no food.
- Empire-wide: only GlobalBuildingExtraCommerces on own buildings. No food, no population.
- Plan phrases without a live tag, not used: "+culture from old buildings", "wonders keep their culture when
  obsolete", "cheaper rebuilding after war", "+culture in coastal cities" (made a coastal-only building instead).

## 3. Plan rows changed

None. Skansen (1891, Industrial) sits on an Atomic technology: exactly one era earlier, so decision 12 keeps it.
Capstone (decision 17): "Monuments Commission" is a generic name for an institution type that ran from 1837
(France) and 1908 (Britain) to 1999 (the English commission merged into the national heritage body); it stays
on Digital Heritage as the plan put it. If the coordinator reads it as the 1837 / 1908 body, it moves to Monument
Protection and its gate must drop the Heritage Data Centre.

## 4. Sources (fetched 2026-12-05; copies in `_work\src`)

| claim | source |
|---|---|
| Skansen opened 11 October 1891 by Hazelius; Djurgarden hill; about 150 houses (and one from Telemark) shipped piece by piece; 300,000 m2; Skogaholm manor 1680, Alvros farmhouses 16th century; craftsmen in traditional dress; oldest open-air museum and zoo in Sweden | en.wikipedia.org/wiki/Skansen |
| Hazelius 1833-1901, teacher and folklorist, Nordic Museum, folk culture eroding under industrialisation and migration; model for open-air museums in northern Europe | en.wikipedia.org/wiki/Artur_Hazelius |
| Bonstetten first proponent; Oscar II 1881 moved four farm buildings and the Gol stave church to Bygdoy; Norsk Folkemuseum 1894 | en.wikipedia.org/wiki/Open-air_museum |
| Warsaw: castle of the dukes of Mazovia; blown up after the Uprising (Aug-Oct 1944); Reconstruction Office; 1945-47 preparation, 1947-51 main work, inaugurated 22 July 1953; original bricks reused; Bellotto's vedute and pre-war students' drawings; first attempt to resurrect a whole historic core; World Heritage 1980 | en.wikipedia.org/wiki/Old_Town_Warsaw |
| Bellotto: 26 vedute 1770-1780 for the Royal Castle, taken to Russia, returned 1921, used in rebuilding | en.wikipedia.org/wiki/Bernardo_Bellotto |
| Guizot created the inspector post October 1830; Merimee inspector-general 27 May 1833; first tour 31 July 1834, five months | en.wikipedia.org/wiki/Prosper_Merimee |
| Commission des monuments historiques 29 September 1837, seven volunteers, first list 1840 (1,082 monuments, 934 buildings); law of 1913; heritage code, 15-18 months; classification vs registration; 44,236 listed in 2012 | en.wikipedia.org/wiki/Monument_historique |
| Royal Commissions 1908 (Scotland 14 February 1908, Wales, England), warrant to make an inventory, county-by-county inventories, Ancient Monuments Protection Act 1882, merged 1 April 1999 | en.wikipedia.org/wiki/Royal_Commission_on_the_Historical_Monuments_of_England |
| Ruskin, Seven Lamps, May 1849; "restoration ... a Lie from beginning to end" (section XIX) | en.wikipedia.org/wiki/The_Seven_Lamps_of_Architecture; Gutenberg eBook 35898 |
| SPAB 1877, Morris and Webb, Anti-scrape, "forgery", National Trust from 1895 | en.wikipedia.org/wiki/Society_for_the_Protection_of_Ancient_Buildings |
| Athens 1931 seven-point manifesto | en.wikipedia.org/wiki/Athens_Charter_(preservation) |
| Venice Charter 1964, sixteen articles, respect for original material, replacements distinguishable, reconstruction ruled out | en.wikipedia.org/wiki/Venice_Charter |
| Vasa: sank 10 August 1628 after about 1,300 m, found late 1950s, raised 1961 after 333 years, 45 million visitors | en.wikipedia.org/wiki/Vasa_(ship) |
| Underwater convention 2 November 2001, 100 years, no commercial exploitation, in situ first option | en.wikipedia.org/wiki/Convention_on_the_Protection_of_the_Underwater_Cultural_Heritage |
| HABS 1933, ten-week make-work for jobless architects, measured drawings in the Library of Congress, primary sources for the preservation movement | en.wikipedia.org/wiki/Heritage_Documentation_Programs |
| National Buildings Record 1940 against the dangers of war, photographic recording of towns at risk, archive of over 12 million items | en.wikipedia.org/wiki/Historic_England_Archive |
| Italian art police 3 May 1969, first in the world, before the 1970 convention; sites, dealers, restorers; database; 2009: 39,584 antiquities recovered, illegal excavations 238 -> 58 | en.wikipedia.org/wiki/Carabinieri_Command_for_the_Protection_of_Cultural_Heritage |
| unguarded sites for lack of funding | en.wikipedia.org/wiki/Archaeological_looting |
| Meydenbauer coined photogrammetry 1867; maritime archaeology 3D maps in VR | en.wikipedia.org/wiki/Photogrammetry |
| Digital Michelangelo 1998-99, team of 30 from two universities, chisel marks, David 2 billion polygons, 7,000 images, 60 GB | en.wikipedia.org/wiki/Digital_Michelangelo_Project |
| UNESCO digital heritage definition; cathedral laser scans | en.wikipedia.org/wiki/Digital_heritage |
| Lascaux closed 1963; Lascaux II from 1983, 200 m, same pigments; Lascaux III five reproductions from 2012; Lascaux IV December 2016, 400 m, digital technology | en.wikipedia.org/wiki/Lascaux |
| Tranquility Base: about 100 objects and footprints, seismometer 21 days, California and New Mexico registers, not World Heritage (sovereignty / UNESCO rule), NASA 75 m request after a planned private landing, 2020 law | en.wikipedia.org/wiki/Tranquility_Base |
| Artemis Accords signed 13 October 2020 by eight agencies, outer space heritage clause | en.wikipedia.org/wiki/Artemis_Accords |
| Moon on the World Monuments Watch, January 2025, first off-Earth listing | en.wikipedia.org/wiki/Space_archaeology |
| Apollo 11 plaque text | en.wikipedia.org/wiki/Lunar_plaque |

Quotes (`techs_NM.tsv`): Monument Protection - Ruskin 1849, verbatim in Gutenberg 35898 (section XX).
Digital Heritage - Jefferson to Mr. Hazard, 18 February 1791, from Wikiquote (SECOND-HAND: founders.archives.gov
did not answer; the reviewer verifies against a primary printing by decision 20 or replaces it). Off-World
Heritage - the Apollo 11 plaque as given by Wikipedia (second-hand; the plaque text is widely printed).

## 5. Unsure / for the coordinator

- Capstone place (decision 17, section 3) and strength (decision 23: left for the capstone pass).
- `bWater` alone as the coastal gate (live buildings often add `iMinAreaSize`); the validator accepts it.
- No living person is named in any text (decision 19); the astronauts of 1969 are not named.
