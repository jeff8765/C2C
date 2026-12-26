# Batch RU - "the Courier" (round 11 "Grandeur"): post and logistics

Author `r11-ru`, 2026-11-28. Generator `_work\gen_ru.py` (ONE table), checker `_work\verify_ru.py`, fact check
`_work\factcheck_RU.md`, unit diff `_work\diff_RU.txt`, item summary `_work\items_RU.tsv`.

REVIEW 2026-11-28 (r11-rev-t2, `_work\review_RU.md`): the FINAL plan dropped Materials Handling (T = 6). The Pallet
Depot moved to Operations Research; the Speicherstadt World Wonder was removed (quota three, one per technology);
the Orbital Propellant Depot re-home was not made (+14 columns); the capstone was trimmed to its target exactly and
got bForceNoPrereqScaling; the Datini saying was replaced by Proverbs 25:25; Bawdsey Manor +38 research (was 24).
Lines below that describe Materials Handling or the Speicherstadt are the author's history only.

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RU; T = 7; no spare RU row is placed by the plan):

| tech | era | content |
|---|---|---|
| TECH_HZ_MERCHANT_COURIERS Merchant Couriers | Medieval (plan x58, cost_col 49) | Courier House; WW Palazzo Datini (Prato); unit Company Courier |
| TECH_HZ_PUBLIC_POST Public Post | Medieval (plan x59, cost_col 49) | Letter Office |
| TECH_HZ_POSTAL_REFORM Postal Reform | Industrial (PROVISIONAL) | Sorting Office; capstone NW General Post Office (BUILDING_HZ_CAPSTONE_COURIER); WW Universal Postal Union Monument (Bern) |
| TECH_HZ_MATERIALS_HANDLING Materials Handling | Atomic (PROVISIONAL) | Pallet Depot; WW Speicherstadt (Hamburg) |
| TECH_HZ_OPERATIONS_RESEARCH Operations Research | Atomic (PROVISIONAL) | Operational Research Section; WW Bawdsey Manor |
| TECH_HZ_SUPPLY_CHAINS Supply Chains | Information (PROVISIONAL) | Distribution Centre |
| TECH_HZ_ORBITAL_REFUELING Orbital Refueling | Nanotech (PROVISIONAL) | space: Propellant Transfer Bay, Orbital Transfer Vehicle Hangar; unit Propellant Tender; re-home proposal Orbital Propellant Depot |

Counts: 8 ordinary buildings (6 Earth + 2 orbital), 4 World Wonders, 1 capstone National Wonder, 2 units, 1 re-home
proposal, 11 great-person names, 2 hints. By era: Medieval 3 buildings + 1 unit, Industrial 3, Atomic 4, Information 1,
Nanotech 2 + 1 unit.

Effects (the generator's `summary` column in `_work\items_RU.tsv` is authoritative):
- Courier House: +3 gold, +1 espionage, +10 percent trade-route yield.
- Palazzo Datini (WW): +1 trade route, gold, research, culture (doubles), Great Merchant points, tourism; needs pop 6 and a Courier House.
- Letter Office: +1 trade route (precedent: Covered Bridge, Viaduct - Medieval REG), +1 gold / research / culture.
- Sorting Office: +4 gold, +1 research, +1 happiness; needs a Post Office (core, Social Contract x67, construction-only gate).
- General Post Office (capstone NW): every Courier House and every Letter Office +1 gold; own +4 gold, +1 research, +2 culture, +1 trade route, Great Merchant points, Tradition of the Courier.
- Universal Postal Union Monument (WW): culture (doubles), happiness, gold, +1 trade route, +25 percent foreign trade-route yield, Great Statesman points, tourism; needs pop 10 and a Sorting Office.
- Pallet Depot: +3 production, +5 percent production; needs a Modern Warehouse (XR target, never replaced).
- Speicherstadt (WW): production, gold, culture (doubles), +2 trade routes, +25 percent trade-route yield, Great Merchant points, tourism; needs pop 12 and a Pallet Depot.
- Operational Research Section: +4 research, -5 percent maintenance (Atomic precedents: Planning Office, Tabulating Bureau, Computer Network).
- Bawdsey Manor (WW): research, espionage, culture (doubles), -10 percent maintenance in its city, Great Scientist points, education, tourism; needs pop 10 and an Operational Research Section.
- Distribution Centre: +4 production, +6 gold, +15 percent trade-route yield; needs power.
- Propellant Transfer Bay (orbital): +6 production, +14 gold, +6 research, spacecraft heal 10 more in the city (precedent: CV's Orbital Propellant Depot, the same HealUnitCombatTypes line).
- Orbital Transfer Vehicle Hangar (orbital): +8 production, +10 gold, +8 research, -5 percent maintenance; needs a Propellant Transfer Bay.

Units: Company Courier (clone UNIT_HZ_MULE_TRAIN; -> UNIT_FREIGHT), Propellant Tender (clone UNIT_HZ_REPAIR_TENDER;
-> UNIT_HZ_REPAIR_TENDER). Section 3.

Names: every display name passed `tools\names_r11.py --mine RU`; `--batch RU`: 0 clashes. Avoided because taken or too
close: "Post House" (CD, the relay station - so the Public Post building is the town's Letter Office, not a relay),
"Post Office" (core), "Planning Office" (core), "Digital Logistics Center" (core), "Cislunar Refueling Station"
(Pepper2000), "Orbital Propellant Depot" (CV - proposed as a re-home instead), "Propellant Depot" (GO improvement),
"Pulse Tug Depot", "Magsail Tug Flotilla", "The Mass-Driver Tug" (existing tugs - hence "Orbital Transfer Vehicle
Hangar"), "Air Mail Service" (CV), "Mail Order Catalogue" (core), "Solar Postal Union" (BQ), "Tanker Tug" (the draft's
idea; Cargo Tug and Volatiles Tanker exist as units). Great-person names already used and NOT reused: Datini (TY),
Rowland Hill, John Palmer, Heinrich von Stephan, Henry Oldenburg, Robert Watson-Watt (KY / TY). The draft's "Scarsella
Rider" was renamed Company Courier: the 1357 Florentine "Scarsella" service could not be verified (section 6). Not
used: Thurn und Taxis as an item name (a living family and firm), Khorgos Gateway (a living company's dry port),
"Ever Given" (named in no text; "a giant container ship").

## Plan status

2026-11-28 (hand-back): `TECH_PLAN_R11.tsv` holds round-11 rows for 2 of the 7 RU technologies (Merchant Couriers
x58 cost_col 49, arrow from Cryptanalysis, leads to Stock Brokering and Public Post; Public Post x59 cost_col 49, from
Merchant Couriers + Cartography, leads to Journalism - the plan moved Public Post from the draft's Renaissance to
Medieval). `weave\plan_by_thread_r11.tsv` does not exist; `TECH_PLAN_R11.final` does not exist. PROVISIONAL (gen_ru
prints `PROVISIONAL:`): Postal Reform (Industrial middle cost_col 66), Materials Handling and Operations Research
(Atomic 78), Supply Chains (Information 91), Orbital Refueling (Nanotech 104). Expected new-grid windows from the draft
arrows: Postal Reform 81-87, Materials Handling 88-100, Operations Research 98-100, Supply Chains 110-131, Orbital
Refueling 141-152 - all of them at or below the provisional cost_col, so the final prices will be equal or lower and
the World Wonder values (section 2) equal or higher. Re-run `python _work\gen_ru.py` and `python _work\verify_ru.py`
when the plan is complete. A dropped technology: move its buildings to the thread neighbour (`tech=`) and delete its
`TECHS[...]` entry (gen_ru stops with "techs not matching" otherwise).

## 2. Decisions and numbers

- **No obsolescence** on any RU building: posts, sorting offices, depots and research sections stay institutions (no
  XR fold). The Company Courier obsoletes at Motorized Transportation (as its clone, the Mule Train).
- **Gates**: each World Wonder needs pop and the batch's ordinary building of its technology in the city; the Sorting
  Office needs the core Post Office, the Pallet Depot the Modern Warehouse, the Distribution Centre power, the OTV
  Hangar the Transfer Bay (all construction-only except power).
- **Trade routes / maintenance / gold** (the thread's line): +1 trade route on the Letter Office, Palazzo Datini, the
  General Post Office and the UPU Monument, +2 on the Speicherstadt; trade-route yield percent on the Courier House
  (10, as CD's Post House), Distribution Centre (15), Speicherstadt (25), foreign 25 on the UPU Monument (local);
  maintenance -5 on two ordinary buildings (Atomic and Nanotech precedents), -10 on Bawdsey (its city only). The
  only empire-wide effects: the capstone's GlobalBuildingExtraCommerces (+1 gold per copy) and two whitelisted
  technology effects with live precedents (Merchant Couriers iTradeMissionModifier 25 = TECH_INSURANCE; Postal Reform
  iGlobalTradeModifier 5 = TECH_HZ_TURNPIKE_ROADS / CANAL_LOCKS / CYCLER_ORBITS). 2 of 7 technologies carry an effect.
- **Tags** all live-used in buildings: CommerceChanges, YieldChanges, YieldModifiers, iHappiness, iTradeRoutes,
  iTradeRouteModifier, iForeignTradeRouteModifier, iMaintenanceModifier, bPrereqPower, HealUnitCombatTypes,
  CommerceChangeDoubleTimes, GlobalBuildingExtraCommerces, PrereqAmountBuildings, PrereqInCityBuildings,
  PropertyManipulators (TOURISM, EDUCATION), GreatPeopleUnitType (UNIT_MERCHANT, UNIT_GREAT_STATESMAN, UNIT_SCIENTIST).
- **World Wonders** (verify_ru.py, `tools\wonder_rebalance.py` value() per 1,000 hammers vs the core era median, at
  the current partly provisional costs): Palazzo Datini 6.74 (Medieval 6.71), UPU Monument 7.96 (Industrial 5.63),
  Speicherstadt 6.17 (Atomic 5.24), Bawdsey Manor 5.60 (Atomic 5.24).
- **Capstone** General Post Office (`BUILDING_HZ_CAPSTONE_COURIER`) on Postal Reform (3rd of 7): needs 2 Courier
  Houses + 2 Letter Offices (neither obsoletes), strengthens both (+1 gold per copy); value 25.3 vs target 12.5
  (first written at 47.7, trimmed after the RP ruling in DECISIONS 10 that a capstone far above its target is cut back;
  verify_ru.py now warns above 2.5 x the target). `FreePromoTypes
  PROMOTION_HZ_TRADITION_COURIER` immediately before `MapCategoryTypes`; batch NA has staged it (the validator knows it;
  `USE_TRADITION = True`).
- **Technology flavours** 3 per tech, FLAVOR_MILITARY <= 2. Advisors: Economy 4, Science 2, Growth 1.

### Space buildings (ROUND9_GUIDE 5 by hand; verify_ru.py checks them)

Both on Orbital Refueling (Nanotech, the thread's last technology); map categories exactly CISLUNAR + SOLAR_SYSTEM;
ratings 1/1/1/1, `iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.

| building | cap (Nanotech ordinary) | used |
|---|---|---|
| Propellant Transfer Bay | commerce <= 40 / production <= 10 / happy+health <= 4 / slots <= 2 / one percent modifier <= 3 / maintenance -5 / no food / no per-citizen / no trade routes | commerce 20 (14 gold, 6 research), production 6, no percent, heal spacecraft 10 |
| Orbital Transfer Vehicle Hangar | same | commerce 18 (10 gold, 8 research), production 8, maintenance -5, no percent |

## 3. Units (PRIMER 4.4; DECISIONS_R11 7.2-7.5)

| unit | clone | tech | edits (`_work\diff_RU.txt`) | upgrades to | window (new grid) |
|---|---|---|---|---|---|
| Company Courier | UNIT_HZ_MULE_TRAIN (Colonialism x64, 330, str 3, moves 2, trade, needs Trading Post or Shopping District) | Merchant Couriers x58 | iCost 300, iMoves 3, iCombat 2, iBaseTrade 100 (85), hurry-production constant 200 (330); art define cloned from ART_DEF_UNIT_HORSEMAN (a rider, not a mule train) | UNIT_FREIGHT (Motorized Transportation x87) - the clone's own live edge | 58-86 (29 columns); obsolete at x87 = the target's tech |
| Propellant Tender | UNIT_HZ_REPAIR_TENDER (Nanomorphics x160, 5000, str 60, healer, needs Cislunar Drydock x139 or Deep Space Docking Bay) | Orbital Refueling (provisional, 141-152) | iCost 3800, iCombat 40, iBaseUpkeep 4, iNumHealSupport 6, heals spacecraft 15 / adjacent 5 only (clone: 25 / 10 plus machines 15 / 5), ObsoleteTech Nanomorphics | UNIT_HZ_REPAIR_TENDER x160 | about 141-159 (8-19 columns; DECISIONS 10's minimum of 8 holds wherever the plan puts Orbital Refueling, since it cannot pass x152) |

Both are sidegrades / predecessors with no merge edge: no live unit gains or loses a target, so the role scan has
nothing new (the courier's edge equals the Mule Train's live edge to Freight). Gates of the targets (DECISIONS 7.4):
Freight has no building gate (the courier needs a Trading Post / Shopping District, so Freight is "available"
wherever the courier is); the Repair Tender needs the same docks as the tender. Neither unit is in
`units\UNITS_PLAN_R11.tsv` (it holds Destroyer Tender, Fleet Replenishment Ship and Platform Supply Vessel at sea, no
trade or space-support slot). Costs: courier 300 vs the column median 340 (lighter than the Mule Train); tender 3800 vs
median 4750 (cheaper than the Repair Tender it upgrades to). The AI trains trade units for UNITAI_MERCHANT /
ENGINEER and healers for UNITAI_HEALER, as the clones.

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_RU.md`)

Web search was exhausted for the session; pages were fetched directly (Wikipedia / Wikiquote API extracts,
2026-11-28). "memory" = not found in a fetched page, listed for the reviewer.

Technologies:
- TECH_HZ_MERCHANT_COURIERS (review): quote now Proverbs 25:25, KJV, read at en.wikisource "Bible (King James)/Proverbs"; "couriers of several firms on agreed days" removed (memory only). Author's line: Datini in Avignon from 1358, back in Prato 1382, 500 account books and 150,000 papers found 1870 in a stairwell (en.wikipedia "Francesco di Marco Datini"); bills of exchange numerous in the archive (it.wikipedia "Francesco Datini"); couriers of several firms on agreed days (memory: F. Melis on the Datini letters; Origo, The Merchant of Prato, 1957). Quote: attributed to Datini, it.wikipedia "Francesco Datini" ("A Datini viene attribuita la celebre frase: ...nel nome d'Iddio e del guadagno..."); Origo's Italian title "nel nome di Dio e del guadagno"; own translation.
- TECH_HZ_PUBLIC_POST: Taxis relay post from 1490, Janetto at Innsbruck 1489, Brussels line, hereditary postmaster general 1615 (en.wikipedia "Thurn und Taxis", "Thurn-und-Taxis Post"); Master of the Posts 1516, proclamation 31 July 1635 with postage paid by the recipient, horses kept by postmasters, Post Office Act 1660 (en.wikipedia "Royal Mail", "General Post Office"); Oldenburg first secretary, correspondence network, founding editor of the Philosophical Transactions (en.wikipedia "Henry Oldenburg"; 1665 from KY's great-person note and memory). Quote: Witherings' 1635 proposal, en.wikipedia "Thomas Witherings".
- TECH_HZ_POSTAL_REFORM: postage by sheet and distance paid by the receiver, Hill's 1837 pamphlet, pre-paid envelopes and stamps (en.wikipedia "Uniform Penny Post", "Penny Black"); penny rate 10 January 1840, letters more than doubled in 1840, Hill ran his father's school (en.wikipedia "Rowland Hill (postal reformer)"); Penny Black issued 1 May, valid 6 May 1840, half ounce one penny (en.wikipedia "Penny Black"); first rail mail 1830, TPO 1838 (en.wikipedia "Travelling Post Office"); Treaty of Bern 9 October 1874, renamed 1878 (en.wikipedia "Universal Postal Union"). Quote: Auden, Night Mail (1936), text on en.wikiquote "W. H. Auden"; film en.wikipedia "Night Mail".
- (dropped with the technology) TECH_HZ_MATERIALS_HANDLING: Altoona platform trucks 1906, wartime lift trucks, 1917 lift tractors in an American firm's factories (en.wikipedia "Forklift"); Hallowell's 1924 "Lift Truck Platform" patent, pallets with fork-lifts in the late 1930s, Second World War logistics (en.wikipedia "Pallet"). Quote: Rommel, The Rommel Papers (1953), as quoted by Niall Ferguson, The War of the World (2006), p. 520 (en.wikiquote "Logistics").
- TECH_HZ_OPERATIONS_RESEARCH: Bawdsey 1936, Rowe 1937, Blackett's Circus 20,000 -> 4,000 rounds, Coastal Command ORS (depth charges 100 -> 25 feet, white aircraft), Kantorovich 1939, Dantzig simplex 1947 (en.wikipedia "Operations research", "Bawdsey Manor", "Leonid Kantorovich", "George Dantzig"). Quote: Churchman (1970), cited in Assad and Gass, Profiles in Operations Research (2011), p. 181 (en.wikiquote "Operations research").
- TECH_HZ_SUPPLY_CHAINS: Ohno and kanban, applied in the main plant machine shop in 1953 (en.wikipedia "Kanban", "Taiichi Ohno"); EDI and the Berlin airlift 1948, X12 / EDIFACT from the early-to-mid 1980s (en.wikipedia "Electronic data interchange"); term introduced 1982 (en.wikipedia "Supply chain management"); Suez blockage 23-29 March 2021, at least 369 ships queuing (en.wikipedia "2021 Suez Canal obstruction"). Quote: George Herbert, Outlandish Proverbs (1640), en.wikipedia "For Want of a Nail" (modern spelling of "naile").
- TECH_HZ_ORBITAL_REFUELING: Salyut 6 launched 29 September 1977, rear port plumbing for Progress refuelling (en.wikipedia "Salyut 6"); Progress 1 launched 20 January 1978 with fuel (en.wikipedia "Progress 1"); Orbital Express 2007 hydrazine transfer (en.wikipedia "Orbital Express", "Propellant depot"); Robotic Refueling Mission 2011 (en.wikipedia "Robotic Refueling Mission"); a servicing vehicle (MEV-1) docked with Intelsat 901 in February 2020 and kept it operating years past its service life (en.wikipedia "Space tug"); lunar-water depots (en.wikipedia "Propellant depot", EML depots; lunar water as feed: memory / the draft note). Quote: von Braun in Time, 17 February 1958 (en.wikiquote "Wernher von Braun").

Buildings and wonders:
- BUILDING_HZ_COURIER_HOUSE: general description; companies of Florence, Lucca and Venice sharing couriers, copy books of letters, duplicates sent by different couriers (memory: Melis; Origo 1957) - see factcheck.
- BUILDING_HZ_PALAZZO_DATINI: begun 1383, Agnolo Gaddi and Niccolo di Pietro Gerini, 1409 visit of Alexander V and Louis II of Anjou, papers shut in a wall, some 150,000 documents, State Archives of Prato (en.wikipedia "Palazzo Datini"); Avignon 1358, Prato 1382, letters to Margherita over 27 years, death 1410, 500 account books (en.wikipedia "Francesco di Marco Datini"); "most important medieval merchant archive" (it.wikipedia "Francesco Datini", "il piu importante archivio mercantile medievale").
- BUILDING_HZ_LETTER_OFFICE: proclamation "for the settling of the Letter-office of England and Scotland", General Letter Office, post-boys from post-house to post-house, postage from the receiver (en.wikipedia "General Post Office", "Royal Mail"); postmasters keeping the horses (proclamation quoted there); newsletters with the mail (memory, general).
- BUILDING_HZ_SORTING_OFFICE: letters more than doubled in 1840 (en.wikipedia "Rowland Hill (postal reformer)"); sorting on night mails in TPOs (en.wikipedia "Travelling Post Office"); pigeonhole frames, postman's round (general description).
- BUILDING_HZ_CAPSTONE_COURIER: St Martin's Le Grand, Smirke, Ionic porticoes, built 1825-1829, Britain's first purpose-built mail facility, last mail coach from London 6 January 1846 (en.wikipedia "General Post Office"); Dublin GPO, Francis Johnston, foundation stone 12 August 1814, Easter Rising headquarters, Proclamation read outside on 24 April 1916 (en.wikipedia "General Post Office, Dublin").
- BUILDING_HZ_UPU_MONUMENT: Podbielski's proposal at the 1900 jubilee congress, competition 1902-1903, 120 models judged September 1903, Saint-Marceaux, "Autour du monde", unveiled 4 October 1909 on the Kleine Schanze, five continents passing letters around a globe on a cloud column, Berna, emblem of the UPU flag 1967, over 800 stamps by 2009 (de.wikipedia "Weltpostdenkmal").
- BUILDING_HZ_PALLET_DEPOT: Second World War pallets, standard sizes (ISO 6780), millions of pallets lost (en.wikipedia "Pallet"); racks and fork-lifts (en.wikipedia "Forklift"); general description.
- (removed by the review) BUILDING_HZ_SPEICHERSTADT: built 1883-1927 on oak piles, Kehrwieder and Wandrahm cleared, more than 20,000 people moved, Franz Andreas Meyer, entrances from water and land, half destroyed in Operation Gomorrah, rebuilt by 1967, UNESCO 2015 with the Kontorhaus district (en.wikipedia "Speicherstadt"); 1888 customs-union accession and first section, coffee, rubber, palm oil, cocoa and other colonial goods, carpet stores, spice museum (de.wikipedia "Speicherstadt"); 1943 as the year of Operation Gomorrah (memory).
- BUILDING_HZ_OPERATIONAL_RESEARCH_SECTION: Coastal Command ORS 1941, Bomber Command ORS, Admiralty, depth charges and white aircraft (en.wikipedia "Operations research"); post-war industrial OR (en.wikipedia "Operations research", general).
- BUILDING_HZ_BAWDSEY_MANOR: built 1886, enlarged 1895, Quilter, Air Ministry 1936, scientists from February 1936, stables as workshops, wooden and steel towers, first Chain Home station from 1937, training, closed 1991 (en.wikipedia "Bawdsey Manor"); OR begun 1937 by Rowe (en.wikipedia "Operations research").
- BUILDING_HZ_DISTRIBUTION_CENTRE: cross-dock facility, conveyors and sortation, de-palletising (en.wikipedia "Distribution center"); general description.
- BUILDING_HZ_PROPELLANT_TRANSFER_BAY: extrapolation; historical claims Progress / Salyut 6 and RRM 2011 as Orbital Refueling above; boil-off and cryogenic transfer (en.wikipedia "Propellant depot", "Robotic Refueling Mission").
- BUILDING_HZ_ORBITAL_TRANSFER_VEHICLE_HANGAR: extrapolation; NASA 1970s STS space tug, "orbital transfer vehicle" (en.wikipedia "Space tug", which the title "Orbital transfer vehicle" redirects to; the 1980s OTV studies: memory); MEV-1 2020 (en.wikipedia "Space tug").

Units:
- UNIT_HZ_COMPANY_COURIER: scarsella = leather pouch for money or letters (Treccani, vocabolario "scarsella", with Della Casa's example of a letter drawn from the scarsella); routes and letters as Merchant Couriers above; letters annotated with dates of sending and arrival, transit times measured from the Datini letters (memory: F. Melis) - see factcheck.
- UNIT_HZ_PROPELLANT_TENDER: Progress / Salyut 6 1978, Orbital Express 2007 (as Orbital Refueling above); the tender itself is an extrapolation.

Great people (gp_names_RU.tsv): Witherings d. 1651, opened the post 1635 (en.wikipedia "Thomas Witherings"); Francesco de
Tassis, captain of the post of Philip of Burgundy 1502, d. 1517 (en.wikipedia "Thurn und Taxis"); Montgomery Blair, the
1863 Paris conference (en.wikipedia "Universal Postal Union"; life dates 1813-1883 memory); Nathaniel Worsdell's 1838
patent (en.wikipedia "Travelling Post Office"; life dates 1809-1886 memory); Saint-Marceaux 1845-1915 (de.wikipedia
"Weltpostdenkmal"); Franz Andreas Meyer (en.wikipedia "Speicherstadt"; life dates 1837-1901 memory); Rowe 1898-1976
(en.wikipedia "A. P. Rowe"); Blackett 1897-1974 (en.wikipedia "Patrick Blackett"); Kantorovich 1912-1986, Dantzig
1914-2005, Ohno 1912-1990 (their en.wikipedia pages). None is in `names_existing_r11.tsv` or another staged gp file.
Not used: William Dockwra (London penny post 1680 - his page records him as a slave trader; left out on purpose).

## 5. Re-homes (rehome_RU.tsv: none)

The Orbital Propellant Depot proposal was judged on the final plan: `rehome_check_r11.py` SAFE-LATER, but the move
is +11 by the tool and +14 on the new grid (Reusable Launchers x136 -> Orbital Refueling x150), over the +9 limit:
not made.

## 6. Doubts

- Five of seven technologies are PROVISIONAL (Plan status). Prices can only fall when they are placed.
- The draft's "Scarsella" (a joint courier service of Florentine merchant companies, 1357) is not on any page I could
  fetch; the word itself (a leather pouch for money and letters) is verified. The unit is therefore called Company
  Courier and no text names 1357.
- Memory facts (factcheck "memory" lines) need a second source: the merchant couriers' copy books and duplicates, the
  Datini letters' dates of arrival, Lucca among the courier cities, the Speicherstadt's 1943 bombing year, the 1980s
  OTV studies, three great-person life dates.
- The Merchant Couriers quote is an ATTRIBUTION (it.wikipedia says "viene attribuita"); if the reviewer wants only
  verified wording, replace it with Witherings' or a Datini letter.
- The Company Courier's art define is the Horseman's model inside the Mule Train's two-figure mesh group: two riders
  on the map. A re-skin is not needed.

## 7. For other batches

- Projects (JB): Universal Postal Union (team project, + trade routes with members), Penny Black (a national project
  at Postal Reform), Interplanetary Supply Chain (MIT space logistics studies 2004-07, the spare "Space Logistics").
- Civics (ID / IE): Just-in-Time (Economy: production bonus, shortage events), Universal Service (Welfare: a post
  office in every city), Postal Savings (Economy).
- Stories (EA-EC): the Ever Given blockage of March 2021 (trade lost until Supply Chains), the Great Train Robbery of a
  TPO (1963, museum-label tone), Blackett's "Circus", the Pony Express (1860-61), the pneumatic posts (spare Pneumatic
  Post: London 1853, Paris 1866-1984).
- Wonders: the Mount Pleasant mail rail (London, 1927), Paris pneumatic post, Hamburg's Kontorhaus district
  (Chilehaus, 1924), the first bar-code check-out (Troy, Ohio, 1974 - spare Automatic Identification), a drone
  medical delivery hub (spare Drone Delivery; no living company names).
- Units: a Mail Coach (Public Post / Postal Reform; John Palmer 1784) would fit the trade line between Mule Train and
  Freight if a unit batch wants it; a Cargo Drone at the spare Drone Delivery.
