# Batch RO - "the Harbor" (round 11 "Grandeur"): ports and coastal works

Author `r11-ro`, 2026-11-28. **REVIEWED by r11-rev-t3 on the FINAL plan (`_workeview_RO.md` overrides this file where they differ):** Steam Dredging was dropped - its Dredge Yard and Steam Tug sit on Free Ports (Industrial, column 95); the capstone needs 2 Wet Docks + 2 Harbor Moles and is trimmed to the rule; re-homes: only the Delta Works (Free Port and Suez Canal refused); Livornina and Afsluitdijk quotations now as printed. Generator `_work\gen_ro.py` (ONE table), checker `_work\verify_ro.py`, web answers used
for the fact check `_work\web_answers_RO.md`, fact check `_work\factcheck_RO.md`.

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RO; T = 7):

| tech | era | content |
|---|---|---|
| TECH_HZ_ARTIFICIAL_HARBORS Artificial Harbors | Classical | Harbor Mole; WW Cothon of Carthage (left free for RO by the wonder authors) |
| TECH_HZ_FREE_PORTS Free Ports | Renaissance | Bonded Warehouse; WW Porto Mediceo (Livorno and the Livornine); re-home proposal: core Free Port |
| TECH_HZ_ENCLOSED_DOCKS Enclosed Docks | Renaissance | Wet Dock; capstone NW West India Docks (BUILDING_HZ_CAPSTONE_HARBOR); unit Revenue Cutter |
| TECH_HZ_STEAM_DREDGING Steam Dredging | Industrial | Dredge Yard; unit Steam Tug; re-home proposal: Suez Canal (pack HI) |
| TECH_HZ_COASTAL_ENGINEERING Coastal Engineering | Atomic | Storm Surge Barrier; WW Afsluitdijk; re-home proposal: Delta Works (pack CU) |
| TECH_HZ_OCEAN_LAUNCH_PLATFORMS Ocean Launch Platforms | Information | Offshore Launch Pad (Earth, coastal); WW San Marco Platform |
| TECH_HZ_LUNAR_LANDING_FIELDS Lunar Landing Fields | Nanotech | space: Sintered Landing Pad (MAPCATEGORY_LUNAR, a named-world building), Lander Berth (orbital: CISLUNAR + SOLAR_SYSTEM) |

Counts: 8 ordinary buildings (6 Earth + 2 space), 4 World Wonders, 1 capstone National Wonder, 2 units, 3 re-home
proposals. By era: Classical 2 buildings; Renaissance 4 buildings + 1 unit; Industrial 1 building + 1 unit; Atomic 2;
Information 2; Nanotech 2.

One-line effects (the generator's `summary` column in `_work\items_RO.tsv` is authoritative):
- Harbor Mole: coastal; +10 percent sea-unit production, +10 percent trade-route yield, +1 gold.
- Cothon of Carthage: coastal; +50 percent sea-unit production, +4 experience for ships, a trade route, gold, culture, happiness, Great Merchant points; needs pop 5 and a Harbor Mole.
- Bonded Warehouse: coastal; +15 percent foreign trade, gold, a Merchant slot.
- Porto Mediceo: coastal; a trade route, +50 percent foreign trade, gold, culture (doubles), happiness (the Livornine's welcome to every nation and faith), Great Merchant points; needs pop 6 and a Bonded Warehouse.
- Wet Dock: coastal; +15 percent sea-unit production, ships heal faster, gold, less crime.
- West India Docks (capstone): coastal; a trade route, gold, sea-unit production, less crime; every Wet Dock and Bonded Warehouse +2 gold; Tradition of the Harbor; needs 2 Wet Docks and 2 Bonded Warehouses.
- Dredge Yard: coastal; production, +10 percent trade-route yield, +10 percent sea-unit production, a little water pollution.
- Storm Surge Barrier: coastal; +2 health, +1 happy, +1 production.
- Afsluitdijk: coastal; health, happiness, production, culture (doubles), Great Engineer points; every Storm Surge Barrier +1 happy; needs pop 10 and a Storm Surge Barrier.
- Offshore Launch Pad: coastal Earth; space units +15 percent production (the live Booster Landing Zone pattern), research, gold.
- San Marco Platform: coastal; space units +40 percent production, research, culture, happiness, Great Scientist points; needs pop 10 and an Offshore Launch Pad.
- Sintered Landing Pad (Moon cities): production, gold, health.
- Lander Berth (orbital cities): production, gold, research, a Merchant slot.

Units: Revenue Cutter (customs patrol ship, clone of UNIT_FRIGATE, upgrades to the live Coast Guard Cutter), Steam
Tug (repairs ships; clone of UNIT_HOSPITAL_SHIP made a repair ship the way UR made its Destroyer Tender; no upgrade).
Neither is in `units\UNITS_PLAN_R11.tsv`; UR's Urinatores, Bucket Dredger and Platform Supply Vessel are not duplicated.

Names: every display name passed `python tools\names_r11.py --mine RO` (all free); `--batch RO`: 0 clashes. Avoided
because they exist: Free Port, Customs Office, Seawalls, Dutch Dike, Delta Works, Drydock, Harbor, Port, Commercial
Port, Booster Landing Zone, Lunar Launch Site, Lunar Space Port, Thames Marine Police Office, Canal Basin, Guild of
Harbour Pilots, Free Port Charter. "Sea Launch Platform" avoided (Sea Launch was a company) - "Offshore Launch Pad".
Not taken: Portus (on the tech pedia only; one wonder per technology, and the cothon was left to RO), Old Dock
(Liverpool), Clyde Navigation, a "Fleet Train" National Wonder suggested by UR (naval logistics of the 1940s; no RO
technology is its home - see 7).

## Plan status

2026-11-28 (hand-back): `TECH_PLAN_R11.tsv` holds round-11 rows for 2 of the 7 RO technologies (Artificial Harbors
x45 cost_col 40, Enclosed Docks x75 cost_col 60); `weave\plan_by_thread_r11.tsv` and `TECH_PLAN_R11.final` do not
exist yet. Free Ports, Steam Dredging, Coastal Engineering, Ocean Launch Platforms and Lunar Landing Fields are
PROVISIONAL (gen_ro.py prints `PROVISIONAL:` and uses the middle cost_col of the draft era: Renaissance 55,
Industrial 66, Atomic 78, Information 91, Nanotech 104). No spare RO row (Pilotage) is placed. Re-run
`python _work\gen_ro.py` and `python _work\verify_ro.py` when the plan is complete: prices, values and the unit windows
follow. A dropped technology: move its buildings to the thread neighbour (`tech=`) and delete its `TECHS[...]` entry
(gen_ro stops with "techs not matching" otherwise). Technology strategy texts name only what the technology brings
(no "leads to", THREAD_NOTES 3).

## 2. Decisions and numbers

- **Coast gate**: every Earth building has `bWater 1` (the construction-only coast rule of every live harbour
  building: Harbor, Port, Free Port, Customs Office, Seawalls, Suez Canal); verify_ro.py checks it.
- **No obsolescence** on any RO building: moles, bonded stores, wet docks, dredge yards and barriers stay in use, so
  nothing needs an XR fold, and the capstone's prerequisites never obsolete (an obsolete prerequisite would be waived).
- **Gates**: each World Wonder needs pop and the batch's ordinary building of its technology in the city (Cothon -
  Harbor Mole, Porto Mediceo - Bonded Warehouse, Afsluitdijk - Storm Surge Barrier, San Marco - Offshore Launch Pad).
- **Tags** all live-used: CommerceChanges, YieldChanges, iHappiness, iHealth, iTradeRoutes, iTradeRouteModifier,
  iForeignTradeRouteModifier (Harbor / Port / Free Port), DomainProductionModifiers and DomainFreeExperiences
  (Port, Drydock, Harbormaster's Office), HealUnitCombatTypes UNITCOMBAT_HEALS_AS_NAVAL (Commercial Port, Drydock),
  UnitProductionModifiers on space units (BUILDING_HZ_BOOSTER_LANDING_ZONE's list), BuildingHappinessChanges (Delta
  Works), SpecialistCounts, CommerceChangeDoubleTimes, GlobalBuildingExtraCommerces, PrereqAmountBuildings,
  PropertyManipulators (TOURISM, CRIME, WATER_POLLUTION), GreatPeopleUnitType (UNIT_MERCHANT, UNIT_GREAT_ENGINEER,
  UNIT_SCIENTIST).
- **Empire-wide effects** (THREAD_NOTES 9): only the capstone's GlobalBuildingExtraCommerces (every capstone of
  rounds 7, 8, 11) and the Afsluitdijk's +1 happy in every Storm Surge Barrier (precedent: BUILDING_HZ_DELTA_WORKS
  gives +1 happy to every Levee / Seawalls / floodwall of the empire, same era). Nothing adds population or food.
- **World Wonders** (verify_ro.py, `tools\wonder_rebalance.py` value() per 1,000 hammers vs the core era median, at
  the current partly provisional costs): Cothon 9.1 (Classical 8.0), Porto Mediceo 9.3 (Renaissance 4.1), Afsluitdijk
  9.7 (Atomic 5.2), San Marco 4.0 (Information 3.5; research raised from 16 to 20 for a margin against a
  higher final cost_col).
- **Capstone** West India Docks (`BUILDING_HZ_CAPSTONE_HARBOR`) on Enclosed Docks (3rd of 7, x75): needs 2 Wet Docks
  + 2 Bonded Warehouses (neither obsoletes; counts scale with map size as in round 8), +2 gold on each of them; value
  37.1 vs the 1.5 x target 7.1. `FreePromoTypes PROMOTION_HZ_TRADITION_HARBOR` (staged by NA: +10 heal per turn in
  friendly lands for wooden, steam, diesel, nuclear ships and submarines) immediately before `MapCategoryTypes`.
- **Technology effects**: none on all 7. Flavours 2-3 per tech, FLAVOR_MILITARY <= 2 (there is no FLAVOR_NAVAL).

### Space buildings (ROUND9_GUIDE 5 by hand; verify_ro.py prints the sums)

Both on Lunar Landing Fields (Nanotech, the thread's last technology); ratings 1/1/1/1, `iHurryCostModifier` 10000,
`iConquestProb` 66, cost = rule_REG at the cost_col.

| building | map categories | cap (Nanotech ordinary) | used |
|---|---|---|---|
| Sintered Landing Pad | LUNAR only (a pad on the Moon is a named-world building, DECISIONS_R11 10 / brief) | flat commerce <= 40, production <= 10, happy+health <= 4, slots <= 2, one percent modifier <= 3, no food, no per-citizen, no trade routes | commerce 12, production 4, health 1, no percent, no food |
| Lander Berth | CISLUNAR + SOLAR_SYSTEM | same | commerce 18 (14 gold, 4 research), production 3, 1 Merchant slot, no percent, no food |

The validator reports the LUNAR category as allowed ("R11-SPACE ... allowed in round 11 by DECISIONS_R11 10").

## 3. Units (PRIMER 4.4; DECISIONS_R11 7.2-7.5)

| unit | clone | tech | edits (`_work\diff_RO.txt`) | upgrades to | window (round-11 grid) |
|---|---|---|---|---|---|
| Revenue Cutter | UNIT_FRIGATE (Navigation x64 + Naval Cannon x64, 350 hammers, str 18, 5 moves, needs a Shipwright, iron wares, sulphur) | Enclosed Docks (x75) | iCost 470, iCombat 16, iMoves 6, PrereqTech, UnitUpgrades -> UNIT_CG_CUTTER | UNIT_CG_CUTTER (Coast Guard x99) | x75-x98 |
| Steam Tug | UNIT_HOSPITAL_SHIP (Motorized Transportation x87, 830, str 14, 3 moves) | Steam Dredging (provisional, between x79 and x85) | heals ships only (HEALS_AS_NAVAL 10, adjacent 3); dropped PrereqOrBuildings (drydock), both TrainConditions (hospital; ammunition + firearms), PropertyManipulators (disease), DomainCargo, UnitUpgrades; SubCombatTypes minus HEALS_PEOPLE and HEALTH_CARE; UnitAIs and DefaultUnitAI UNITAI_HEALER_SEA; iCost 600, iCombat 8, iMoves 4 | none | open-ended |

Upgrade hiding (CvCity.cpp 2301): no merge edge is written, so no live unit gains a target. The Revenue Cutter's one
edge goes to a later unit (x99); its gates (steel wares + petroleum products for the target, iron wares + sulphur
for the source) only make the target LESS often available, so the cutter is hidden no earlier than x99 (DECISIONS
7.4). The Steam Tug has no upgrade and is never hidden. Role scan: no new edge into a live unit, nothing to scan.
The Revenue Cutter keeps the Frigate's Shipwright requirement and Naval Cannon AND tech. Art: the clones' live
defines (ART_DEF_UNIT_FRIGATE, ART_DEF_UNIT_HOSPITAL_SHIP) with a new Type and Button; buttons requested in art_RO.tsv.
Costs: between the live neighbours (Frigate 350 -> CG Cutter 1200; Hospital Ship 830 / UR Destroyer Tender 1250 for
larger repair ships).

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_RO.md`)

Web answers of 2026-11-28 are in `_work\web_answers_RO.md` (W = confirmed there, with its URL); "memory" = standard
reference fact not re-checked on the web this session (listed for the reviewer in factcheck_RO.md).

Technologies:
- TECH_HZ_ARTIFICIAL_HARBORS: Heptastadion joined Pharos to the mainland and divided Alexandria's two harbours (W, Wikipedia "Heptastadion"); Carthage's two inner harbours, commercial and naval (W, Wikipedia "Carthage"); Caesarea 22-10/9 BC, pozzolana from Puteoli (W, Wikipedia "Caesarea Maritima"); Portus by Claudius, Trajan's inland basin of 103 (W, Wikipedia "Portus"); Tiber mouth too shallow for grain ships (memory; Suetonius Claudius 18-20). Quote: Suetonius, Claudius 20, Rolfe trans. (W, penelope.uchicago.edu LacusCurtius) - exact.
- TECH_HZ_FREE_PORTS: Livornine 19 February 1591 and 10 June 1593 by Ferdinando I, freedom of worship for Jews, rights for merchants of every nation (W, it.wikipedia "Leggi livornine"); Pisa's harbour silted (memory); Marseille free port 1669 (memory; Colbert's edict of March 1669); Singapore and Hong Kong founded as free ports (memory). Quote: opening of the 1593 Livornina, "a tutti Voi Mercanti di qualsivoglia Nazione, Levantini, Ponentini, Spagnuoli, Portughesi, Grechi ..." (W), own translation, cut after "Greeks".
- TECH_HZ_ENCLOSED_DOCKS: Howland Great Wet Dock 1696-1699, a refitting base for East India ships (W); Old Dock, Thomas Steers, opened 31 August 1715, the first commercial wet dock (W); Marine Police 1798 (W, Wikipedia "Thames River Police"); West India Docks opened 27 August 1802 (W). Quote: honest epigraph - the title of Colquhoun's book of 1800 (W, title given on Wikipedia "Patrick Colquhoun").
- TECH_HZ_STEAM_DREDGING: Golborne's advice of 1768, rubble jetties, scour (W, Wikipedia "River Clyde"); the Bertha, chain dredger designed by Brunel, built 1844, oldest operational steam vessel in Britain as of 2009 (W, Wikipedia "Dredging"); Suez opened 17 November 1869, forced labour until 1864 (W, Wikipedia "Suez Canal"); dredgers of Borel and Lavalley did most of the excavation 1864-1869 (UR's web check, notes_UR.md: Wikipedia "Alexandre Lavalley"); Kiel and Panama dug by machines (memory). Quote: "Aperire terram gentibus", motto of the Suez Canal Company - VERIFY (not on the two Wikipedia pages read; memory: on the company's seal, shares and medals).
- TECH_HZ_COASTAL_ENGINEERING: Zuiderzee Act 14 June 1918 (W); Lorentz 1918-1926, numerical model of the Wadden Sea water levels, remarkably accurate (W, Wikipedia "Hendrik Lorentz"); Afsluitdijk closed 1932 (W); flood of 31 January - 1 February 1953, 1,836 dead in the Netherlands, 307 in England (W); Delta Works, Thames Barrier (W, see buildings); Kansai International Airport opened 4 September 1994 on an artificial island in Osaka Bay (W). Quote: inscription on the Afsluitdijk monument, "Een volk dat leeft, bouwt aan zijn toekomst" - VERIFY (not on the Wikipedia page read; memory), own translation.
- TECH_HZ_OCEAN_LAUNCH_PLATFORMS: San Marco a former oil platform off Malindi, Kenya; Santa Rita controlled the launches; Luigi Broglio; Scout B with San Marco 2 on 26 April 1967; Uhuru 12 December 1970, first comprehensive X-ray sky survey (W, Wikipedia "Broglio Space Center", "Uhuru (satellite)"); Sea Launch: former oil drilling rig, first launch 27 March 1999, equator at 154 W (W, Wikipedia "Sea Launch"); booster landed on an uncrewed barge 8 April 2016 (memory: Falcon 9 CRS-8); equatorial launch advantage (physics). Quote: honest epigraph - the satellite's name, Swahili for freedom (W).
- TECH_HZ_LUNAR_LANDING_FIELDS: Surveyor 3 landed 20 April 1967; Apollo 12 landed 19 November 1969 within walking distance, 535 feet (163 m) from the probe; parts returned incl. the TV camera; the landing blasted Surveyor with dust (W, Wikipedia "Surveyor 3", "Apollo 12"); pads of paved volcanic rock and sintered simulant tested by engineers (memory, worded generally - the 2015 PISCES pad in Hawaii was NOT confirmed and was taken out). Quote: Conrad at 110:29:20 (W, Apollo Lunar Surface Journal, apollojournals.org/alsj/a12/a12.landing.html; three exclamation marks reduced to one).

Buildings and wonders:
- BUILDING_HZ_HARBOR_MOLE: Roman underwater concrete of lime and Puteoli ash (Vitruvius, De architectura 5.12 - memory; pozzolana from Puteoli at Caesarea W); Roman moles at Caesarea and Portus (W pages above).
- BUILDING_HZ_COTHON_OF_CARTHAGE: Appian, Punica 96 (220 ship sheds, two Ionic columns each, admiral's house on the island, view out but not in) and 121-123 (Scipio's mole 147 BC, new channel and fleet) - memory of the primary source (Horace White trans., Loeb 1912); Wikipedia "Carthage" (W) confirms the two inner harbours, room for up to 220 ships, the central island with the admiral's raised cabin; city fell 146 BC (W); excavations of the 1970s (British team under Henry Hurst, UNESCO campaign) dating the circular harbour to the 2nd century BC - memory.
- BUILDING_HZ_BONDED_WAREHOUSE: Walpole's excise scheme 1733, system adopted 1803, duty paid on removal, re-export free (W, Wikipedia "Bonded warehouse"); whisky matured in bond (memory).
- BUILDING_HZ_PORTO_MEDICEO: Cosimo I, Francesco and Ferdinando built Livorno (memory); Fortezza Vecchia 1518-1534 (W); Livornine 1591/1593, freedom of worship for Jews (W); Bandini's statue of Ferdinando 1599, Tacca's four Moors 1622-1626 (W, Wikipedia "Livorno"); free port lost after the unification of Italy (W; the year it was declared is disputed between pages - text avoids it); Jewish community among the most important in Europe (memory).
- BUILDING_HZ_WET_DOCK: Howland 1696-1699, Old Dock 1715 by Steers, first commercial wet dock, closed 1826 and filled in, excavated site opened to the public May 2010 (W, Wikipedia "Old Dock", "Howland Great Wet Dock").
- BUILDING_HZ_CAPSTONE_HARBOR (West India Docks): Act of 1799 (royal assent 12 June 1799), opened 27 August 1802, William Jessop, Robert Milligan, brick wall 20 feet, 21 years of the West India trade, closed about 1980 (pages say 1980 and 1981 - text says "the start of the 1980s"), Museum of London Docklands in an original warehouse (W, Wikipedia "West India Docks"); thefts from lighters (memory; Colquhoun 1800).
- BUILDING_HZ_DREDGE_YARD: general description; bucket dredgers of the 19th century (W, Wikipedia "Dredging"); Glasgow, Rotterdam, Hamburg as dredged river ports (memory).
- BUILDING_HZ_STORM_SURGE_BARRIER: 1953 flood (W); Oosterscheldekering completed June 1986, 62 steel gates (W); Thames Barrier operational 1982, rotating gates (W); Maeslantkering 1991-1997, gates that float, on 237 m steel arms (W).
- BUILDING_HZ_AFSLUITDIJK: 32 km; built from 1927; closed 28 May 1932 with a final bucket of till; opened 25 September 1933; Lely's plan (1891), the 1916 flood, the 1918 Act; Dudok's monument at the closing place; IJsselmeer still salty at first (W, Wikipedia "Afsluitdijk", "Zuiderzee Works"); Lorentz committee (W, "Hendrik Lorentz"); polders Wieringermeer 1930, Noordoostpolder 1942, Flevoland 1957/1968 (W).
- BUILDING_HZ_OFFSHORE_LAUNCH_PAD: general description; San Marco (W, above).
- BUILDING_HZ_SAN_MARCO_PLATFORM: as Ocean Launch Platforms (W); Broglio an engineer of the University of Rome, Scout rockets from NASA (memory); 12 December = Kenya's independence day, 1963 (memory); last orbital launch 25 March 1988, Scout G-1 (W).
- BUILDING_HZ_SINTERED_LANDING_PAD, BUILDING_HZ_LANDER_BERTH: extrapolations; the only historical claim (Apollo 12 and Surveyor 3) as Lunar Landing Fields; landers kept in space and refuelled from orbital depots in recent lunar plans (memory, worded generally).

Units:
- UNIT_HZ_REVENUE_CUTTER: Revenue-Marine established 4 August 1790 at Hamilton's urging, ten vessels; merged 28 January 1915 with the Life-Saving Service into the Coast Guard (W, Wikipedia "United States Revenue Cutter Service"); British customs cutters and smugglers' luggers in the 18th century (memory).
- UNIT_HZ_STEAM_TUG: Charlotte Dundas, Symington's engine design (hull John Allan, engine Carron Company), March 1803 trial: two 70-ton barges, about 19 miles (30 km) in nine and a quarter hours against a strong head wind; laid up for fear the wash would erode the banks (W, Wikipedia "Charlotte Dundas"); paddle tugs and salvage (memory, general).

Great people (gp_names_RO.tsv): dates from memory (Britannica / Wikipedia biographies; reviewer to confirm);
searched in `names_existing_r11.tsv` and the staged gp files: none of the ten is used (Patrick Colquhoun and Johan van
Veen are, so they are not repeated; Samuel Bentham was dropped with his unverified dredger).

## 5. Re-homes (rehome_RO.tsv; manual verdicts - rehome_check.py cannot judge round-11 targets yet)

| type | from | to | verdict | why |
|---|---|---|---|---|
| BUILDING_FREE_PORT (core) | Economics x71 | Free Ports (provisional, between Full-Rigged Ships x62 / Banking x55 and Toleration x66) | SAFE-EARLIER, d about -5 to -16 | the free port is the subject; still needs a Port and the Free Market civic (no effect before that civic) |
| BUILDING_HZ_SUEZ_CANAL (pack HI) | Foreign Policy x87 | Steam Dredging (provisional, x80-x84) | SAFE-EARLIER, d about -3 to -7 | the canal was dug by steam dredgers; the World Wonder keeps its Port gate |
| BUILDING_HZ_DELTA_WORKS (pack CU) | Civil Defense x111 | Coastal Engineering (provisional, x86-x133) | SAFE only if the plan puts Coastal Engineering at x96 or later (d >= -15), else RISKY | the Delta Works are Coastal Engineering's subject; a World Wonder |

Not proposed: Seawalls / Dutch Dike (Steam Power x79 is before or at Steam Dredging - no gain, and the Dutch Dike is a
national wonder with a river gate), Thames Marine Police Office (round 8 CH, its own Modern Policing subject), Panama
Canal (pack HI at Civil Engineering x85: Steam Dredging is at most 6 columns earlier and Civil Engineering is the
Panama's own home in the draft), Customs Office (the opposite of a free port).

## 6. Doubts

- Five of seven technologies are PROVISIONAL (see Plan status). San Marco's value (4.0 per 1,000 hammers vs
  3.5) is the thinnest margin: if Ocean Launch Platforms gets a cost_col above about 100, re-run verify_ro.py.
- Two technology quotations are marked VERIFY in techs_RO.tsv (the Suez Canal Company motto, the Afsluitdijk
  inscription): both are well known, but neither was on the pages read; if the reviewer cannot confirm them, use
  honest epigraphs (the Zuiderzee Act's title, the Suez concession's title).
- Two quotations are honest epigraphs (Colquhoun's title, the name Uhuru): weak but true.
- Cothon details (Ionic columns, the admiral's view, 1970s dating) rest on Appian and memory of Hurst's excavations;
  the Wikipedia page "Ports of ancient Carthage" no longer exists.
- The Steam Tug as a repair ship follows UR's Destroyer Tender; a reviewer may point its upgrade at
  UNIT_HZ_DESTROYER_TENDER (UR) once UR is fixed (another batch's new Type, not referenced now).
- `iMoves 6` on the Revenue Cutter equals the Coast Guard Cutter's; it is weaker (16 vs 43).

## 7. For other batches

- Improvements (WN): Breakwater (water improvement, Artificial Harbors), Polder (coastal land improvement, Coastal
  Engineering), Seamarks / buoys (water), Landing Pad (lunar improvement, Lunar Landing Fields).
- Projects (JB): "Ship Canal" team project; "Seabed 2030" (UR's idea).
- Stories (EA-EC): the North Sea flood of 1953 (Coastal Engineering ends the chain), the Marine Police and the
  plunder of the Thames (1798), Apollo 12 and Surveyor 3, the Bertha dredger, Scipio's mole and the Carthaginian
  breakout (147 BC).
- Civics (ID): "Free Port" in the Foreign category (more foreign trade), as the scout proposed.
- Units: UR's Bucket Dredger and Platform Supply Vessel prefer Steam Dredging / Offshore Engineering (Fathom); the
  "Fleet Train" National Wonder that UR suggested has no home in RO (naval logistics of the 1940s: the Sword or the
  Courier, or a PF/PG wonder of the Atomic era).
- Wonders: Portus (Ostia, 42-112) and Old Dock (Liverpool, 1715) are free subjects for a wonder batch that wants them.
