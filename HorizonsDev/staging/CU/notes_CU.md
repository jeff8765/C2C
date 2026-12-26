# Batch CU - "the Bell" (public safety and disaster), round 8 "Crescendo"

Author `r8-cu`, 2026-11-15. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (Threads), guide sections 1-4, 14, 15; scout page
`content\r8\scout\bell.md`; Preparedness block `staging\YP\preparedness_block.md`; Warden slot `staging\YS\specialists_YS.tsv`;
tradition `staging\NT\capstone_tag_NT.md`.

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_cu.py`; the batch's own
rules are checked by `_work\verify_cu.py`. Re-run after any change:

    python HZ\staging\CU\_work\gen_cu.py
    python HZ\staging\CU\_work\verify_cu.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CU"
    python HZ\staging\CU\_work\rehome_r8_cu.py --table

Coordinator, 2026-11-15: Lazzaretto Vecchio re-home to Quarantine accepted (Dubrovnik's lazaretto is the Quarantine
wonder); Lunar Ark re-home to Civilizational Refuges accepted (no other batch claims it); Space Weather Forecasting
with a space building only is fine. Re-homes stay proposals until the round-8 tool confirms them. Reviewer:
`r8-rev-threads-3`.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_CU_CIV4BuildingInfos.xml` | 17 buildings: 10 ordinary (2 for space cities), 5 World Wonders, 2 National Wonders (the capstone and the RNLI) |
| `XML\GameText\Modules\Horizons\Horizons_CU_CIV4GameText.xml` | 83 texts: 8 technologies x 4, 17 buildings x 3 |
| `techs_CU.tsv` | advisor, flavours, effect, quotation source of the 8 technologies |
| `art_CU.tsv` | 32 rows: 8 tech icons, 17 building icons, 7 splashes (5 WW + 2 NW) |
| `rehome_CU.tsv` | 7 re-home proposals with verdicts |
| `gp_names_CU.tsv` | 12 great-people names |
| `hints_CU.json` | 2 hints |
| `_work\gen_cu.py` | the table and the writer; switches `USE_PREPAREDNESS`, `USE_TRADITION` (both True) |
| `_work\verify_cu.py` | checker of this batch's rules |
| `_work\rehome_r8_cu.py` | read-only wrapper that runs `tools\rehome_check.py`'s own model and judge with the round-8 plan added (see Re-homes) |

## Last runs (2026-11-15)

* `validate_r8.py staging\CU` -> `ERRORS: 0   WARNINGS: 0` (175 plan technologies known; PROPERTY_HZ_PREPAREDNESS,
  SPECIALIST_HZ_WARDEN and PROMOTION_HZ_TRADITION_BELL resolve).
* `verify_cu.py` -> `verify_cu: 17 buildings (NW 2, REG 10, WW 5), 2 space, 8 technologies, Preparedness on on 11
  buildings, Civil Warden slots on 4, tradition on, 0 problems`. All four switch states (Preparedness on/off x
  tradition on/off) were generated and checked: 0 problems each; the files are left in the on/on state.
* `names_r8.py --batch CU` -> `0 clash(es)`.
* `rehome_r8_cu.py --table` -> 6 x SAFE-LATER (nothing stranded), 1 x SAFE-EARLIER; TOGETHER: nothing waits longer.

## Technologies (plan rows; texts in the GameText file)

| tech | cost col | advisor | flavours | effect | leads to (named in the pedia) |
|---|---|---|---|---|---|
| Famine Relief (Cla) | 40 | growth | growth 6, gold 2 | `iHealth:1` (the plain meaning: fewer die of hunger) | Guilds |
| Quarantine (Med) | 49 | growth | growth 5, gold 3 | - | Mercantilism |
| Building Codes (Ind) | 70 | growth | growth 4, production 3 | - | Fire Suppression |
| Sea Rescue (Ato) | 72 | growth | growth 4, military 2, gold 2 | - | Coast Guard |
| Civil Defense (Ato) | 84 | military | growth 4, military 3 | - | Integrated Air Defense |
| Space Weather Forecasting (Inf) | 98 | science | science 6, growth 3 | - | Electromagnetic Field Shielding |
| Existential Risk Studies (Inf) | 98 | science | science 7, growth 2 | - | Synthetic Sentience |
| Civilizational Refuges (Nan) | 106 | growth | growth 5, science 3 | - | Deep Space Colonies |

One effect in eight (cap: a third).

## What I made

Costs: the house table at each technology's cost_col (x1 / x2 / x6), space buildings too (rule R8-B13). Earth
`iHurryCostModifier` 100; space 10000, `iConquestProb` 66. Nothing obsoletes and nothing is replaced.

| name | class | tech | cost | effect | gates | Prep. |
|---|---|---|---:|---|---|---:|
| Ever-Normal Granary | REG | Famine Relief | 280 | +10 percent food kept, +1 health | Granary or Modern Granary | 2 |
| Horrea Galbae | WW | Famine Relief | 1680 | +25 percent food kept, +2 health, +3 gold, +2 culture (doubles), +1 happy in every city with an Ever-Normal Granary, Great Merchant 2, tourism 3 | pop 6, Ever-Normal Granary | - |
| Lazaretto | REG | Quarantine | 380 | disease -10/turn, +5 percent trade route yield, -1 gold | coast, a harbor-class building | - |
| Lazareti of Dubrovnik | WW | Quarantine | 2280 | +1 trade route, every Lazaretto +2 gold, disease -15, Great Merchant 2, tourism 2 | pop 5, Lazaretto | - |
| District Surveyor's Office | REG | Building Codes | 870 | flammability -20 (static), 1 Civil Warden, -2 gold | - | 5 |
| Fire Alarm Telegraph | REG | Building Codes | 870 | flammability -15 (static), +1 happy, -1 gold | Telegraph Station or Telephone Network | 2 |
| Monument to the Great Fire of London | WW | Building Codes | 5220 | flammability -10 in ALL cities (`PropertiesAllCities`, team-wide: `CvCity.cpp` 4615-4639), +2 research, +3 culture (doubles), Great Engineer 2, tourism 4 | pop 8, District Surveyor's Office | - |
| Lifeboat Station | REG | Sea Rescue | 950 | +1 happy, 1 Civil Warden, +2 XP for sea units | coast, harbor-class building | 5 |
| Royal National Lifeboat Institution | NW | Sea Rescue | 1900 | +1 happy in every city with a Lifeboat Station (player-wide: `CvPlayer.cpp` 7593-7596), +3 sea XP here, +2 culture, Great Admiral 1 | coast, 3 Lifeboat Stations (scaled) | 10 |
| Wardens' Post | REG | Civil Defense | 1605 | 2 Civil Wardens, -15 percent air damage, -10 percent war weariness, -2 gold | - | 5 |
| Delta Works | WW | Civil Defense | 9630 | +1 happy in every city with a Levee / Seawalls / Advanced Floodwall / River Administration, +3 food, +2 health, Great Engineer 2, tourism 3 | coast, pop 10, one of those flood defences | - |
| Emergency Planning College (`BUILDING_HZ_CAPSTONE_BELL`) | NW capstone | Civil Defense | 3210 | +1 happy in every city with a District Surveyor's Office, +1 in every city with a Wardens' Post; 2 Civil Wardens, +3 research, education 5, Great Doctor 1, Tradition of the Bell | 3 District Surveyor's Offices + 2 Wardens' Posts, `bForceNoPrereqScaling` 1 | 10 |
| Flare Watch Station | REG space | Space Weather Forecasting | 2985 | health = 5 percent of population (`iHealthPercentPerPopulation` 5) | space cities | 5 |
| Local Resilience Forum | REG | Existential Risk Studies | 2985 | +3 research, +1 happy | - | 5 |
| Doomsday Clock | WW | Existential Risk Studies | 17910 | every Local Resilience Forum +2 research, +10 research, +4 culture (doubles), Great Scientist 2, tourism 3 | pop 12, University | - |
| Deep Refuge | REG | Civilizational Refuges | 4145 | -20 percent nuclear damage, +2 health, +2 culture | - | 5 |
| Refuge Biome | REG space | Civilizational Refuges | 4145 | happiness = 5 percent of population | space cities | 5 |

Quotas (guide 4.1, T = 8): ordinary round(10.4) = 10, at least one per technology; World Wonders round(4.8) = 5;
National Wonders: the capstone + one famous institution that is not a World Wonder (the RNLI). Units: none (see Open).
Space buildings: 2 (guide 4.4: a thread ending in Nanotech needs at least two). Map categories of both space buildings:
CISLUNAR, SOLAR_SYSTEM, LUNAR, MARTIAN, VENUSIAN, TITANIC (Jovian left out as ROUND3_GUIDE and YP do; Jovian cities also
carry SOLAR_SYSTEM).

Envelope (looked at with `content\r3\showb.py`): ordinary buildings against Granary / Modern Granary, Almshouse, Plague
Hospital, Lazar House (TM), Fire Brigade, Fire Station, Fire Hydrants, Ordinance - Fire Code, Coast Guard Station,
Bunker, Bomb Shelters, Fire Safety Drone Control Center, Financial Risk Monitor, Radiation / Superconducting Storm
Shelter; wonders against Via Appia, Pir-e Naraki, Marco Polo's Embassy, Troyes Trade Fair, Gateway Arch, Penicillin,
Alcatraz, Svalbard Global Seed Vault, Seaside, Species Recovery Center, ATLAST; NWs against National Fire Service, Red
Cross, Dutch Dike. Where unsure I stayed below the comparison (the Doomsday Clock's +10 research is far below ATLAST's
+50 at the same cost).

## Preparedness (brief: at least six sources; YP's block exactly)

11 buildings carry the block of `preparedness_block.md` section 1 (`PROPERTYSOURCE_CONSTANT`, no object or relation
type, inside the building's single `PropertyManipulators` block, sources together): small 2 = Ever-Normal Granary, Fire
Alarm Telegraph; medium 5 = District Surveyor's Office, Lifeboat Station, Wardens' Post, Local Resilience Forum, Flare
Watch Station (space), Deep Refuge, Refuge Biome (space); large 10 = the two great institutions only (Emergency
Planning College, RNLI). World Wonders carry none (a building reaches only its own city). Two of the sources serve
space cities, as YP asked. Behind `USE_PREPAREDNESS`: off = no source and no "It raises the city's Preparedness."
sentence in the strategies (checked). An Earth coastal city with every ordinary CU building gets 2+2+5+5+5+5+5 = 29 a
turn (plus 2 per Civil Warden): with the drain of a size-40 city that rests near 33 x 25 = 825 (Resilient); the top
level still needs other threads. **For the coordinator:** this is more than YP's "two or three small or medium per
thread" mix (that guide was written for the four-source threads; my brief makes CU the Preparedness thread and asks
for at least six). If it is too generous, the switch-free fix is to drop the two small sources and the Local Resilience
Forum's (one line each in `gen_cu.py`).

Civil Warden slots (block of `specialists_YS.tsv`) on four buildings: District Surveyor's Office 1, Lifeboat Station 1,
Wardens' Post 2, Emergency Planning College 2.

## The capstone

`BUILDING_HZ_CAPSTONE_BELL` "Emergency Planning College" (the real college at Easingwold, from 1937): National Wonder on
Civil Defense (5th of 8 technologies), Earth, no ObsoleteTech, no replacement, `bNeverCapture`; requires 3 District
Surveyor's Offices and 2 Wardens' Posts (neither ever obsoletes, neither is coastal or a space building - so every
empire can build it in any later era, as The Long Vigil needs; `bForceNoPrereqScaling` 1 so the count does not grow on
large maps; live tag, `Regular_` / `SpecialBuildings_CIV4BuildingInfos.xml`); strengthens exactly those two buildings
(+1 happy in every city that has one, `BuildingHappinessChanges`, player-wide). Tradition block exactly as guide 4.3,
immediately before `<MapCategoryTypes>`, behind `USE_TRADITION` (NT: Bell = healers and police). The strategy text
drops the tradition clause when the switch is off.

## Decisions

1. **Lazzaretto Vecchio exists** (round 1, batch HC, on Plague Medicine) - the obvious Quarantine wonder. I propose to
   re-home it to Quarantine and made the Quarantine wonder the other great lazaretto: Dubrovnik's caravan lazaretto at
   Ploce ("Lazareti of Dubrovnik"), the city that invented quarantine. The ordinary "Lazaretto" is the generic port
   quarantine station, not a second Venice.
2. **Lloyd's, the Red Cross** belong to round 7 (TP, TJ); the Red Cross is live. Insurance (G32) appears only in the
   texts (Barbon as a great person). No bell foundry (G15): bells appear as the warning bell - the fire alarm telegraph's
   bells and the siren - not as a craft; a foundry has no place on any of the eight technologies.
3. **Civil Defense carries Delta Works**: flood defence (G45) is mine and Civil Defense is the thread's Atomic
   technology about protecting civilians; Delta Works is 1954-1997.
4. **Fire** is crowded in the live game (Fire Brigade, Fire Station, Fire Hydrants, National Fire Service, fire codes,
   drone centres, megatower levels ...). The thread adds what is missing: the inspector (District Surveyor's Office),
   the alarm (Fire Alarm Telegraph), the memorial (the Monument) - none of them another fire station.
5. **Interstate highways**: the plan note says the 1956 roads were enacted "with the evacuation of cities among its
   reasons"; Wikipedia calls the evacuation purpose a common misconception (primary motivations civilian). The texts
   only say the system was named "of Interstate and Defense Highways" and that the FCDA's early plans centred on
   evacuation.
6. **Space Weather Forecasting** unlocks only a space building (the quota of ten ordinary buildings is used up); an
   Earth-only empire gets nothing from it but the road to Electromagnetic Field Shielding. If the coordinator wants an
   Earth building there (a grid storm watch), that is an eleventh ordinary building.
7. No units: a lifeboat or fire engine unit would need the unit facts and a role the AI uses; live Coast Guard Cutter
   and Ambulance cover the obvious roles. Guide 4.1 allows 0.

## Re-home proposals (rehome_CU.tsv)

`tools\rehome_check.py` answers "cannot be answered (unknown technology)" for every round-8 technology (it reads only
the round-7 plan). `_work\rehome_r8_cu.py` imports the tool's own `Check` and model unchanged and adds the round-8 plan
rows with position = cost_col + 0.5 (the inserted-column convention of `hz_r7.plan_position`). Verdicts:

| type | old | new | verdict |
|---|---|---|---|
| BUILDING_HZ_LAZZARETTO_VECCHIO (HC) | Plague Medicine | Quarantine | SAFE-LATER, nothing stranded (46 -> 49.5) |
| BUILDING_ORDINANCE_FIRE_CODE | Civil Engineering | Building Codes | SAFE-LATER, nothing stranded (68 -> 70.5); UNIT_JUDGE lists it in Buildings (info only) |
| BUILDING_BOMB_SHELTERS | Fission | Civil Defense | SAFE-LATER, nothing stranded (75 -> 84.5); the Bunker obsoletes into it at Superstrong Alloys (later) |
| BUILDING_CENTER_FOR_AI_SAFETY | Computational Sociology | Existential Risk Studies | SAFE-LATER (94 -> 98.5) |
| BUILDING_CENTER_FOR_BIOTECH_SAFETY | Computational Sociology | Existential Risk Studies | SAFE-LATER (94 -> 98.5) |
| BUILDING_CENTER_FOR_NANOTECH_SAFETY | Computational Sociology | Existential Risk Studies | SAFE-LATER (94 -> 98.5) |
| BUILDING_HZ_LUNAR_ARK (AO) | Cryonics | Civilizational Refuges | SAFE-EARLIER (113 -> 106.5); still waits for its Lunar Base and lunar rille; event AO_SEEDS_RETURNED names it (info) |

The two pack buildings (HC, AO): guide 4.5 allows re-homing pack content only if no other round-8 batch wants it - the
coordinator please confirm (DV might want the Lunar Ark). Not proposed: Radiation Storm Shelter / Superconducting Storm
Shelter (shelters, not forecasting), Coast Guard Station (the subject of Coast Guard), Svalbard (TB re-homed it in round 7).

## Quotations (genuine; sources)

* Famine Relief - Mencius, Book I Part I ch. 3, trans. James Legge: "There are people dying from famine on the roads,
  and you do not issue the stores of your granaries for them." Verified verbatim on Wikisource (The Chinese Classics
  vol. 2, The_Works_of_Mencius/chapter01).
* Quarantine - the TITLE of the Ragusan ordinance of 27 July 1377, "Veniens de locis pestiferis non intret Ragusinum
  vel districtum" (Latin verified in G. Ravancic, "Dubrovnik's Invention of the Quarantine...", Radovi Zavod za
  hrvatsku povijest 53, 2021, p. 82, hrcak.srce.hr/file/398280); the English rendering "Whoever comes from places of
  plague shall not enter Ragusa or its district." is MY translation of the Latin title (an epigraph from a primary
  document, ROUND7_GUIDE "Your technologies"). A reviewer may prefer a published translation.
* Building Codes - Code of Hammurabi, law 229, trans. L. W. King, verified verbatim at avalon.law.yale.edu/ancient/hamcode.asp.
* Sea Rescue - Jack Phillips (Titanic) to Harold Cottam: "Come at once. We have struck a berg. It's a CQD, old man."
  As given in en.wikipedia.org/wiki/Harold_Cottam (Cottam's account); not checked against the inquiry transcripts.
* Civil Defense - Stanley Baldwin, House of Commons, 10 November 1932; the three parts of the sentence verified in
  en.wikipedia.org/wiki/The_bomber_will_always_get_through (the joined wording is the standard one).
* Space Weather Forecasting - Richard Carrington, MNRAS 20 (1859): "...being somewhat flurried by the surprise, I
  hastily ran to call some one to witness the exhibition with me." Verified in the transcription at
  pwg.gsfc.nasa.gov/Education/whcarr.html (the sentence begins "and being ...").
* Existential Risk Studies - Russell-Einstein Manifesto, London, 9 July 1955: "If you can do so, the way lies open to
  a new Paradise; if you cannot, there lies before you the risk of universal death." Verified at pugwash.org.
* Civilizational Refuges - Carl Sagan, Pale Blue Dot (1994) p. 371: "...every surviving civilization is obliged to
  become spacefaring - not because of exploratory or romantic zeal, but for the most practical reason imaginable:
  staying alive." Verified on en.wikiquote.org/wiki/Carl_Sagan (the dash is an em dash in the original).

## Sources of the facts (all fetched 2026-11-14/15)

* Famine Relief / Ever-Normal Granary: en.wikipedia.org Ever-normal granary (first one 54 BC; Wang Anshi; Qing network
  2.2-3.3 million tonnes, destroyed in the Taiping Rebellion; Wallace read the term in a Columbia dissertation on
  Confucian economics), Li Kui (legalist) (455-395 BC, chancellor 422 BC, Law of Equalising Purchases), Henry A. Wallace
  (AAA 1938 implemented his ever-normal granary plan), Cura Annonae (Gracchus 123 BC approved by the popular assembly;
  Augustus personal responsibility, 200,000 recipients; Egypt and Africa).
* Horrea Galbae: en.wikipedia.org Horrea Galbae (location, Sulpicii Galbae, tomb in front, renamed under Galba, three
  courtyards, 140 rooms, about 21,000 m2, annona / oil / wine / clothing / marble, Baetican oil and Monte Testaccio
  "probably"). The date of building is uncertain (the article: 1st century BC with a question mark) - text says
  "probably ... in the late Republic".
* Quarantine, Lazaretto, Lazareti: G. Ravancic 2021 (above: 1377 ordinance and its three rules; Venice orders 1403,
  first stone lazaretto 1423, forty days; Ragusan health office 1397); A. Marinkovic and P. Strunje, "Between Plague and
  Trade. Topography and Typology of the Maritime Lazarettos in Dubrovnik" (2023, iris.unive.it) (Supetar 1429, a
  hospital outside the walls 1466, Lokrum 1534, Ploce: decision 1590, design 1627, works into the 1640s, customs duties,
  five longitudinal bays with lateral warehouses and dwellings round an upper courtyard, caravan road to Constantinople,
  best preserved); en.wikipedia.org Quarantine (Venice 1448 forty days, quarantena), Lazaretto (Nazareth / Lazarus,
  Malta 1592, Philadelphia 1799 after 1793), Lazzaretto Vecchio (1423, 1500 skeletons since 2004).
* Building Codes: Avalon (Hammurabi 229); en.wikipedia.org Fires Prevention (Metropolis) Act 1774 (Taylor and Dance,
  rates, timber ban, parish engines, surveyors, "district surveyor" 1844, returns from 1774), Building code (Rebuilding
  Act; Baltimore code 1891, after the 1904 fire 1908), Tenement House Act of 1901 (1867, 1879, 1901 rules); YP's
  sources for the Rebuilding Act (February 1667, brick and stone).
* Fire Alarm Telegraph: en.wikipedia.org Fire alarm telegraph (1848 demonstration, 1851 authorization, 29 April 1852,
  40 boxes, 19 bells, Court Square, patent 1857, Gamewell rights 1859, 500 cities by 1890, boxes still used), Moses G.
  Farmer (1820-1893).
* Monument: en.wikipedia.org Monument to the Great Fire of London (Hooke and Wren, 1671-77, St Margaret New Fish
  Street, 202 ft, 202 ft from Pudding Lane, Farriner, urn, 311 steps, zenith telescope, 1681 words removed 1830).
* Sea Rescue / lifeboats / RNLI: en.wikipedia.org Henry Greathead (30 January 1790, curved keel, twenty people, 31
  boats), Royal National Lifeboat Institution (1822 appeal, 4 March 1824 London Tavern, Royal 20 March 1824, 1854,
  Lukin 1785, volunteers, legacies and donations, 124 lives 1824, 41,820 by 1900, 238 stations), William Hillary
  (1770-1847, baronet 1805, Douglas 1808, St George 1830, 22 saved), United States Life-Saving Service (1878, more than
  270 stations in 1915, 1899 regulations motto, merger 28 January 1915), SOS (Berlin 1906, Titanic used CQD and SOS),
  International Convention for the Safety of Life at Sea (1914, lifeboats and continuous radio watch, never in force),
  Harold Cottam (the CQD message).
* Civil Defense / Wardens' Post: en.wikipedia.org Air Raid Precautions (1924 subcommittee, Act 22 December 1937, five
  wardens per 4,000-5,000 people, London ten posts per square mile with three to six wardens, 1.4 million wardens,
  blackout from 1 September 1939, sirens, Civil Defence Service 1941, Civil Defence Corps 1949); YS's sources (part
  time, one in six a woman); Federal Civil Defense Administration (Executive Order 10186, 1 December 1950; evacuation
  focus); Interstate Highway System (official name; evacuation as a misconception).
* Delta Works: en.wikipedia.org North Sea flood of 1953 (date, 1,836 dead, 1,365 km2, Zeeland), Delta Works (Delta law
  1958, 1 per 10,000 years, 1954-1997, 13 dams and barriers plus a lock, Oosterscheldekering 1960-1986 as a storm surge
  barrier, ASCE Seven Wonders with the Zuiderzee Works), Johan van Veen (1893-1959, warnings from 1937, secretary of
  the commission of 18 February 1953).
* Emergency Planning College: en.wikipedia.org Emergency Planning College (Hawkhills, Easingwold; 1937 second Home
  Office Anti-Gas School; Civil Defence Corps training; Home Defence College; 1989; short seminars, workshops, courses;
  6,500 delegates by 2003; approved by the Civil Contingencies Secretariat).
* Space weather: en.wikipedia.org Carrington Event (Carrington and Hodgson, aurorae to Cuba and Hawaii, telegraphs),
  Solar storm of August 1972 (between Apollo 16 and the last landing; lethal dose for a moonwalker possible), March 1989
  geomagnetic storm (13 March, nine hours), Space weather (SOHO 1995), Deep Space Climate Observatory (11 February
  2015, L1, 15-60 minutes), Vigil (spacecraft) (L5, planned 2031), Richard Christopher Carrington (1826-1875).
* Existential risk: en.wikipedia.org Doomsday Clock (June 1947, Langsdorf, seven minutes, 17 minutes in 1991, Science
  and Security Board, 85 seconds on 27 January 2026), Martyl Langsdorf (1917-2013, her only cover),
  Russell-Einstein Manifesto (11 signatories, 9 July 1955), Global catastrophic risk (FHI 2005, CSER 2012, FLI 2014,
  Bostrom 2002 paper; remote self-sufficient settlements; a refuge of 100 people), Civil Contingencies Act 2004
  (background, responders, Local Resilience Forums, Community Risk Register, duties).
* Refuges: en.wikipedia.org Svalbard Global Seed Vault (26 February 2008, 130 m, -18 C, 4.5 million samples, ICARDA
  withdrawal 2015).
* Great people: their en.wikipedia.org articles (dates in `gp_names_CU.tsv`); Nicholas Barbon (c. 1640-1698, Insurance
  Office for Houses 1680-81), Jan van der Heyden (1637-1712, hose 1672), James Braidwood (1800-1861), Grace Darling
  (1815-1842, 7 September 1838), Sumner Kimball (1834-1923, Life-Saving Service 1878-1915).

## What I am unsure of / open

* Quarantine quotation is my rendering of a Latin title (see above).
* "Nick Bostrom gave it its name" (2002) and the paraphrase "risks that would end humanity or permanently cripple its
  future": the 2002 paper is cited by Wikipedia's Global catastrophic risk article; its definition text I did not open.
* Not verified and therefore left out: Geng Shouchang as the proposer of 54 BC (only a secondary site names him), the
  2021 "lunar ark" proposal of the plan note, the number of people cut off by the 1989 blackout, the Chicago fire codes.
* Web search ran out during the session (shared budget); everything after that was verified by fetching the
  reference pages directly.
* Balance: the Horrea Galbae's +1 happy per Ever-Normal Granary and the capstone's +1 happy per Surveyor's Office and
  Wardens' Post are permanent, empire-wide; in a 161-city empire that is up to +2 in most cities. Kept because each is
  the "strengthens the thread's buildings" rule; halve by dropping one of the two capstone rows if too strong.
* `PrereqAmountBuildings` on the RNLI (3 Lifeboat Stations) scales with map size (no `bForceNoPrereqScaling`), as live
  NWs do.
* Tool note for `main` / the tools engineer: `tools\rehome_check.py` cannot judge round-8 technologies; my wrapper
  `_work\rehome_r8_cu.py` shows a way (inject the plan rows into `rehome_model.Techs`), others may want it.
