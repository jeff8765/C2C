# Batch RG - "the Guild" (round 11 "Grandeur"): crafts and the organisation of work

Author `r11-rg`, 2026-11-28. Generator `_work\gen_rg.py` (ONE table), checker `_work\verify_rg.py`, fact check
`_work\factcheck_RG.md`. Status of the plan: PARTLY PLACED (see "Plan status").

REVIEW 2026-11-28 (r11-rev-t2, `_work\review_RG.md`): plan final, all 7 technologies placed, no PROVISIONAL price.
Capstone trimmed to its target exactly (bForceNoPrereqScaling, Tradition of the Guild on); Telerobotic Rover without
upgrade (its target is earlier on the final grid); Fabri carry WN's four reachable land builds (BUILD_HZ_SUMMER_PASTURE,
_VILLAGE_TANK, _TUNTIAN, _SALTPETRE_BEDS - so RG and WN must be installed and removed together, validator R11-F4
warnings accepted as DECISIONS_R11 15 orders); both re-homes SAFE and kept; Piazzale, Mill Village and Telerobotics
texts rewritten where only memory stood. International Labour Office's +1 health and +1 happy in all cities: live
Atomic precedents BUILDING_HUMAN_RIGHTS_DECLARATION (+1 happy, +1 health in all cities) and BUILDING_CARHENGE (the same).

## 1. The list (written first; every name passed through `names_r11.py --mine RG`: all free)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RG; T = 7):

| tech | era | content |
|---|---|---|
| TECH_HZ_COLLEGIA Collegia | Classical (plan x45, cost_col 40) | Collegium Schola (REG); WW Piazzale delle Corporazioni; unit Fabri (worker) |
| TECH_HZ_ARSENAL_PRODUCTION Arsenal Production | Medieval (plan x57, cost_col 49) | State Arsenal (REG); re-home Venetian Arsenal (core WW); PA's Tersane-i Amire NW also sits here |
| TECH_HZ_PUTTING_OUT_SYSTEM Putting-Out System | Medieval (plan x60, cost_col 49) | Weavers' Cottages (REG); WW Lavenham Guildhall; re-home Cottage Industry |
| TECH_HZ_FACTORY_SYSTEM Factory System | Renaissance (PROVISIONAL cost_col 55) | Mill Village (REG); WW Cromford Mill |
| TECH_HZ_SCIENTIFIC_MANAGEMENT Scientific Management | Industrial (PROVISIONAL 67) | Time-Study Office (REG); capstone NW Central Institute of Labour (BUILDING_HZ_CAPSTONE_GUILD) |
| TECH_HZ_OCCUPATIONAL_SAFETY Occupational Safety | Atomic (PROVISIONAL 79) | Safety Inspectorate (REG); WW International Labour Office |
| TECH_HZ_TELEROBOTICS Telerobotics | Nanotech (PROVISIONAL 105) | space: Teleoperation Deck, Supervisory Control Room; unit Telerobotic Rover (lunar worker) |

Counts: 8 ordinary buildings (6 Earth + 2 orbital), 4 World Wonders, 1 capstone National Wonder, 2 units, 2 re-home
proposals. Quotas of ROUND11_GUIDE 4.1: T+1 = 8 ordinary (>= 2 space, on the last technology), round(7/2) = 4 WW (one
per technology at most), 1 capstone on a middle technology (5th of 7), 2 units.

Effects in one line each (the generator's summary column is authoritative):
- Collegium Schola: +2 production, +1 gold, +1 culture, 1 Engineer slot, crime -3; only its city trains the Fabri.
- Piazzale delle Corporazioni (WW): coastal, pop 6, Collegium Schola; +1 trade route, +25 percent trade-route yield,
  +5 gold, +4 culture, +2 production, +1 happy, Great Merchant points, tourism 3.
- State Arsenal: coastal, Shipyard / Drydock / Naval Yard; +2 production, +20 percent ship production, +10 percent
  military production, flammability +5 (one-time form).
- Weavers' Cottages: needs wool, cotton, silk or flax (PrereqBonuses, continuous); +2 production, +3 gold, +1 culture.
- Lavenham Guildhall (WW): pop 6, Weavers' Cottages; +2 happy, +6 gold, +6 culture (doubles), +10 percent
  production, Great Merchant points, tourism 4.
- Mill Village: +3 production, +1 happy, crime -5.
- Cromford Mill (WW): river, pop 7, Mill Village; +25 percent production, +4 production, +4 gold, +2 research,
  Great Engineer points, tourism 2.
- Time-Study Office: +10 percent production, +3 research, education 3.
- Central Institute of Labour (capstone NW): needs 2 Mill Villages + 2 Time-Study Offices (neither ever obsoletes);
  every Mill Village +2 gold, every Time-Study Office +1 gold +2 research; +15 percent production, +6 research,
  +3 culture, Great Engineer points, education 10; Tradition of the Guild behind the switch (section 2).
- Safety Inspectorate: +2 health, +1 happy, +1 production, disease -5, flammability -10 (one-time form).
- International Labour Office (WW): pop 10, Safety Inspectorate; +1 health and +1 happy in every city, +4 research,
  +6 culture, Great Statesman points, tourism 3.
- Teleoperation Deck (orbital): +8 production, +4 gold, +6 research, 1 Engineer slot.
- Supervisory Control Room (orbital): needs a Teleoperation Deck; +4 production, +3 percent production, +12
  research, 1 Scientist slot.

## Plan status

2026-11-28 (last generator run): `TECH_PLAN_R11.tsv` holds Collegia (x45, cost_col 40), Arsenal Production (x57,
49) and Putting-Out System (x60, 49 - the plan moved it to the MEDIEVAL era; Lavenham Guildhall is therefore judged
against the Medieval median). `TECH_PLAN_R11.final` does not exist; `weave\plan_by_thread_r11.tsv` does not exist.
PROVISIONAL prices (middle cost_col of the draft era's live technologies, printed by the generator): Factory System
55, Scientific Management 67, Occupational Safety 79, Telerobotics 105. Re-run `python _work\gen_rg.py` and
`python _work\verify_rg.py` when the plan grows: prices, the technologies' "leads to" sentences and the unit window
follow automatically. If the plan DROPS a technology, `gen_rg.py` stops with "technologies not matching": move its
buildings to the thread neighbour (change `tech=`) and delete its `TECHS[...]` entry. Spare rows (Factory Acts,
Basic Income) are not placed; a placed spare stops the generator the same way (then give it texts and one building).

## 2. Decisions and numbers

- **No obsolescence** on any RG building (workshops, offices and houses of work stay useful, as the live Guild Hall
  and Labor Union do), so no XR fold is needed.
- **Capstone** Central Institute of Labour (`BUILDING_HZ_CAPSTONE_GUILD`) on Scientific Management (5th of 7): value
  50.0 against the capstone target 1.5 x own cost x Industrial median = 13.0 (verify_rg.py, wonder_rebalance model).
  `FreePromoTypes PROMOTION_HZ_TRADITION_GUILD`: the generator emits the block only when the promotion exists
  (installed game or a staged PromotionInfos file; `tradition_known()`, the RY switch). Batch NA is not staged, so
  the block is OUT today and the validator has no unknown-identifier error; re-run gen_rg.py after NA is staged
  (DECISIONS_R11 9: the reviewer turns it on).
- **World Wonders** per 1,000 hammers (verify_rg.py, at today's prices): Piazzale 9.98 (Classical median 7.97),
  Lavenham 8.48 (Medieval 6.71), Cromford Mill 7.78 (Renaissance 4.07), International Labour Office 10.91 (Atomic
  5.24). Gates as core wonders: population, an own building in the city, coast (Piazzale), river (Cromford).
- **Tags**, all live-used in building XML (counts across Assets\XML and Assets\Modules BuildingInfos):
  iTradeRoutes 245, iTradeRouteModifier 200, DomainProductionModifiers 70, iGlobalHealth 77, iGlobalHappiness 93,
  bRiver 91, bWater 456, PrereqBonuses 1778, one-time `<Properties>` 442 (flammability only in that form, PRIMER
  4.1), PropertyManipulators (crime, disease, education, tourism) as RW / RY.
- **Technology effects**: none (flavours only; 0 of 7).
- Ordinary buildings are of the size of their live neighbours: Guild Hall (332: +15 percent production, +1 research
  +1 culture), Cooperative Store (770: +1 happy, +2 gold), Union Hiring Hall (950: +1 happy, +5 percent trade).

### Space buildings (ROUND9_GUIDE 5 by hand; the validator does not check round-11 space caps)

Both on Telerobotics (Nanotech, the thread's last technology); map categories exactly CISLUNAR + SOLAR_SYSTEM;
ratings 1/1/1/1, `iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.

| building | cap (Nanotech ordinary) | used |
|---|---|---|
| Teleoperation Deck | commerce <= 40 / production <= 10 / happy+health <= 4 / slots <= 2 / one percent modifier <= 3 / no food / no per-citizen | commerce 10, production 8, h+h 0, 1 slot, no percent modifier, no food |
| Supervisory Control Room | same | commerce 12, production 4, h+h 0, 1 slot, one percent modifier (production +3), no food |

Not a duplicate of live orbital content: FutureBuildings' "Teleoperation Command Loft" is a Transhuman building
(Binary Psychokinesis); the Horizons Canadarm (In-Space Assembly) is a single arm, not a work centre.

## 3. Units (PRIMER 4.4; DECISIONS_R11 7)

Each is a deep copy of a live unit with an edit list; `_work\diff_RG.txt` prints every differing tag. Both keep the
clone's SubCombatTypes, UnitAIs, FormationType; Builds = the UNION of the clone's live entries (round-10 merge
entries included); art = a live define with a new Type and Button.

| unit | clone | tech | edits (justified) | upgrades to | from |
|---|---|---|---|---|---|
| Fabri | UNIT_WORKER (x19, 90, work 150) | Collegia (x45) | iCost 200, iWorkRate 225 (Dog Worker 225, Road Builders 200 at 170, Assarters 240 at 210); PrereqAndBuildings Collegium Schola; UnitUpgrades -> Industrial Era Worker only; ObsoleteTech Nitroglycerin kept (the target's tech, as the Worker) | UNIT_WORKER_INDUSTRIAL (x75) | none (no merge edge) |
| Telerobotic Rover | UNIT_LUNAR_WORKER (x132, 2000, work 500) | Telerobotics (draft window x121-125) | iCost 1600 (Lunar Bulldozer 1700 at x125), iWorkRate 400, iMoves 2, Lunar Droid Factory gate removed, one vehicle on screen (group size 1), map LUNAR as the clone | UNIT_LUNAR_WORKER (x132) | none |

Neither is in `units\UNITS_PLAN_R11.tsv` (checked: the plan's worker slots are Corvee Labourers x33, Steam Shovel
Crew, Combat Engineer Vehicle, Tunnel Boring Crew, Swarm Builders, Utility Fog Crew, Nanofactory Crew; its fire unit
is Vigiles on the law line - so the scout's "Fabri Fire Brigade" became a builder unit, not a fire brigade).

**Upgrade hiding** (CvCity.cpp 2301): no merge edge is written, so no live unit gains a target. Fabri is hidden only
when the Industrial Era Worker is trainable (x75): open x45-74 in cities with a Collegium Schola. The rover's single
target, the Lunar Worker, needs a Lunar Droid Factory (and Androids, x132); a lunar city without that factory keeps
the rover for the rest of the game (DECISIONS_R11 7.4: a target with a building gate the source lacks is not
"available"). Role scan: no new edge, so nothing to scan; each unit's own edge is a worker -> worker edge of its
clone's role.

Art donors: ART_DEF_UNIT_WORKER (Fabri), ART_DEF_UNIT_LUNAR_ROVER (the Pepper2000 Lunar Rover model, a Lunokhod-like
vehicle).

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_RG.md`)

Web note: this session's web-search budget ran out after two searches (shared by all agents); the remaining checks
were made by fetching reference pages directly (Wikipedia, Wikisource, Avalon Project, marxists.org, Thayer's
LacusCurtius). Project Gutenberg was down for maintenance. Statements checked only from memory are marked so in the
fact check.

Technologies:
- TECH_HZ_COLLEGIA: Plutarch, Numa 17 (Perrin 1914, penelope.uchicago.edu) - the eight trades, gatherings and rites;
  Wikipedia "Collegium (ancient Rome)" (lex Iulia under Caesar, reaffirmed by Augustus; all but the oldest
  dissolved; Senate or emperor approval); Wikipedia "Shreni" (Jatakas, Arthashastra, deposits and loans, ivory
  carvers of Vidisha and the southern gateway at Sanchi). Quote: Numa 17.2, Perrin.
- TECH_HZ_ARSENAL_PRODUCTION: Wikipedia "Venetian Arsenal" (begun by tradition 1104, Arsenale Nuovo 1320, some
  16,000 workers in the early 16th century, standard parts); Dante, Inferno XXI 7-15 (Longfellow 1867, Wikisource);
  arsenal < Arabic dar al-sina'a (standard etymology, from memory); Barcelona Drassanes 13th-14th c. (scout page);
  Ottoman Imperial Arsenal on the Golden Horn (PA's notes cite Wikipedia "Imperial Arsenal"). Quote: Longfellow.
- TECH_HZ_PUTTING_OUT_SYSTEM: Wikipedia "Putting-out system" (merchant distributes materials, domestic system,
  proto-industrialisation, Verlagssystem in Switzerland from the early 16th century); proto-industrialisation term
  from Franklin Mendels, J. Economic History 1972 (scout page; "since the 1970s"); Florence's Arte della Lana and the
  English clothiers (scout page, general reference); Lyon silk fabrique and the Jacquard loom (scout page). Quote:
  Adam Smith, Wealth of Nations I.8 (Wikisource).
- TECH_HZ_FACTORY_SYSTEM: Wikipedia "Factory system" (Lombe's Derby silk mill by 1721; Boulton's Soho Manufactory
  1766; Owen and New Lanark; mill bell); Wikipedia "Cromford Mill" (1771, two twelve-hour shifts from 1772, housing,
  women and children); New Lanark founded 1786 by David Dale (with Arkwright) - from memory. Quote: Ure, Philosophy
  of Manufactures (1835) as quoted in Capital I ch. 15 (marxists.org).
- TECH_HZ_SCIENTIFIC_MANAGEMENT: Wikipedia "Frederick Winslow Taylor" (Midvale 1878, Bethlehem 1898-1900 with
  Maunsel White, Shop Management 1903, Principles 1911, Watertown strike and the 1912 congressional inquiry); chief
  engineer of Midvale - from memory; Wikipedia "Frank Bunker Gilbreth Sr." (motion study, with Lillian Gilbreth);
  Wikipedia "Aleksei Gastev" (Central Institute of Labour 1920). Quote: Taylor, Principles, Introduction
  (Wikisource, 1913 printing).
- TECH_HZ_OCCUPATIONAL_SAFETY: Wikipedia "Bernardino Ramazzini" (De Morbis Artificum Diatriba 1700, more than fifty
  occupations, the added question "What is your occupation?"); Treaty of Versailles Part XIII (Avalon Project:
  protection of the worker against sickness, disease and injury); Wikipedia "Alice Hamilton" (Hull House, lead,
  first woman on the Harvard faculty 1919); Industrial Poisons in the United States (1925) - scout page / from
  memory; Wikipedia "Radium Girls" (Orange NJ, Ottawa IL, lip pointing, lawsuits 1928); "first limits for radium in
  the body" (the 1941 US standard) - scout page / from memory. Quote: Versailles Part XIII preamble (Avalon).
- TECH_HZ_TELEROBOTICS: Wikipedia "Lunokhod 1" (Luna 17, landed 17 November 1970 in Mare Imbrium, eleven lunar
  days, 10.54 km) and "Lunokhod programme" (control at the Simferopol tracking centre; Lunokhod 2 1973); Wikipedia
  "Telerobotics" (Lunokhod driven in real time with a 2.5-second delay; Dextre; Robonaut); Wikipedia "Canadarm2";
  master-slave manipulators of the late 1940s (Wikipedia "Raymond Goertz": Argonne, patent filed 1949); ISS-to-ground robot experiments of
  the 2010s (ESA METERON) - from memory, stated without names or dates. Quote: Norbert Wiener 1960 (Wikiquote).

Buildings and wonders:
- BUILDING_HZ_COLLEGIUM_SCHOLA: scholae of collegia (Bollmann, Roemische Vereinshaeuser, 1998, cited by Wikipedia
  "Collegium (ancient Rome)"); the Lanuvium burial society's rules of 136 AD (CIL XIV 2112: entrance fee, monthly
  dues, funeral) - from memory; member lists (alba) - general reference.
- BUILDING_HZ_PIAZZALE_CORPORAZIONI: Wikipedia "Piazzale delle Corporazioni" (behind the theatre, 61 rooms, temple in
  the middle, black-and-white mosaics naming the associations); Carthage and Sabratha among the mosaic ports and the
  date around 200 AD - scout page ("mosaics c. 200 CE") and memory (see fact check).
- BUILDING_HZ_STATE_ARSENAL: general history of state arsenals (Venice, Barcelona Drassanes, the Ottoman Tersane,
  Toulon, Portsmouth, Kronstadt dockyards) - general reference; no dated claim except the Drassanes (scout page).
- BUILDING_HZ_WEAVERS_COTTAGES: handloom weavers' cottages with long top-floor windows in the Pennine valleys
  (general reference, e.g. the listed weavers' cottages of the Colne and Holme valleys) - from memory; putting-out
  practice (Wikipedia "Putting-out system").
- BUILDING_HZ_LAVENHAM_GUILDHALL: Wikipedia "Lavenham" (blue broadcloth, more tax than York and Lincoln in the late
  15th century, the Spring family, Guildhall of Corpus Christi 1529, Dutch refugees in Colchester, decline by 1600,
  National Trust); Wikipedia "Lavenham Guildhall" (built 1529, Corpus Christi the most important of four guilds of
  the merchant families, a bridewell by 1689, workhouse from 1787, National Trust 1951); the Reformation's end of
  religious guilds (Chantries Act 1547) - from memory.
- BUILDING_HZ_MILL_VILLAGE: Wikipedia "Cromford Mill" (housing for workers, "first factory housing development");
  North Street's weaving top floors - from memory; New Lanark under Dale and Owen (Wikipedia "Factory system").
- BUILDING_HZ_CROMFORD_MILL: Wikipedia "Cromford Mill" and "Richard Arkwright" (water frame patent 1769, Cromford
  Sough and Bonsall Brook, 1771, shifts from 1772, 200 workers, youngest seven, Derwent Valley Mills WHS); Arkwright a
  barber and wig maker from Preston - Wikipedia "Richard Arkwright"; WHS inscription 2001 - from memory.
- BUILDING_HZ_TIME_STUDY_OFFICE: Taylor's planning department, instruction cards and functional foremen (Wikipedia
  "Scientific management"; Taylor, Shop Management 1903) - general reference.
- BUILDING_HZ_CAPSTONE_GUILD (Central Institute of Labour): Wikipedia "Aleksei Gastev" (founded 1920 with Lenin's
  encouragement, "last work of art", Ustanovka from 1928, died 15 April 1939 at Kommunarka); arrested during the
  purges (1938) - from memory; the hammer-and-chisel training - Figes as cited there and general reference.
- BUILDING_HZ_SAFETY_INSPECTORATE: Factory Act 1833 and its four inspectors (Wikipedia "Factory Acts"); later
  inspection and industrial hygiene - general reference.
- BUILDING_HZ_INTERNATIONAL_LABOUR_OFFICE: Wikipedia "International Labour Organization" (1919, tripartite, London
  then Geneva in summer 1920, purpose-built headquarters by the lake designed by Georges Epitaux, inaugurated 1926,
  seat until 1974/75, now the WTO's Centre William Rappard; Albert Thomas director 1919-1932; Nobel Peace Prize
  1969).
- BUILDING_HZ_TELEOPERATION_DECK, BUILDING_HZ_SUPERVISORY_CONTROL_ROOM: extrapolations; the term supervisory control
  and Thomas Sheridan, Telerobotics, Automation, and Human Supervisory Control (MIT Press, 1992) - reference list of
  Wikipedia "Supervisory control" (year from memory).

Units:
- UNIT_HZ_FABRI: collegium fabrum and the fire service of the "tria collegia" (fabri, centonarii, dendrophori) -
  general reference; Pliny the Younger, Letters 10.33-34 (Nicomedia, no more than 150 men, Trajan's refusal) - from
  memory, a standard passage.
- UNIT_HZ_TELEROBOTIC_ROVER: Wikipedia "Lunokhod 1" and "Lunokhod programme" (see Telerobotics above).

Great people (gp_names_RG.tsv): dates from the Wikipedia biographies fetched (Taylor, Gilbreth, Gastev, Hamilton,
Ramazzini, Arkwright page for Lombe / Boulton context) and general reference (Boulton 1728-1809, Dale 1739-1806, Owen
1771-1858, Albert Thomas 1878-1932). Present already and therefore NOT used: Richard Arkwright, Jakob Fugger,
Lillian Gilbreth.

## 5. Re-homes (rehome_RG.tsv)

- BUILDING_VENETIAN_ARSENAL (core WW, Gunpowder x57) -> Arsenal Production (plan x57, cost_col 49). rehome_check
  against TECH_COMPASS (the plan's OR prerequisite, cost column 49): SAFE-EARLIER by 2, nothing stranded. It IS the
  subject; PA's Tersane-i Amire (NW) also sits on Arsenal Production, so RG does not add a third arsenal wonder
  (the scout's Drassanes Reials became the State Arsenal's text instead).
- BUILDING_COTTAGE_INDUSTRY (core, Replaceable Parts, cost column 59) -> Putting-Out System (plan cost_col 49):
  SAFE-EARLIER by 10 (checked against TECH_BANKING); it still waits for its Foundry.
Not proposed: Guild Hall / Apprentice Workshop (Guilds x49 - civic-gated core buildings of the right era already),
Labor Union, Textile Mill, Maudslay's Workshop (their technologies are their true homes).

## 6. Doubts

- Prices of Factory System, Scientific Management, Occupational Safety and Telerobotics are PROVISIONAL.
- Tradition promotion block is off until NA is staged (no validator error either way).
- The Piazzale's mosaic ports (Carthage, Sabratha) and the "around 200 AD" date rest on the scout page and memory;
  the fact check lists them.
- Fabri needs its Collegium Schola: an AI that never builds the Schola never trains Fabri (harmless).
- The Telerobotic Rover is useful only once a lunar city exists (Lunar Colonization, x125); if Telerobotics lands at
  x121-124 it waits a few columns.

## 7. For other batches

- Civics (IE / ID) that could strengthen RG buildings: CIVIC_HZ_CRAFT_COLLEGIA (Workforce, Collegia) - Collegium
  Schola, Weavers' Cottages; CIVIC_HZ_TELEOPERATED_LABOR (Workforce, Telerobotics) - Teleoperation Deck,
  Supervisory Control Room; CIVIC_HZ_TRIPARTISM (Power, Occupational Safety; it already names BUILDING_LABOR_UNION)
  - Safety Inspectorate, Mill Village; a Putting-Out or Factory Discipline civic (scout idea) - Weavers' Cottages,
  Mill Village, Time-Study Office.
- Promotions (NA / NB): PROMOTION_HZ_TRADITION_GUILD (NA); the scout's "Hard Hat" line for workers.
- Projects (JB): International Labour Conference (Washington 1919, the first ILO conference) at Occupational Safety.
- Stories (EA-EC): the Ten Hours Movement (Factory Acts, spare); "a galley in a day" at the Venetian Arsenal (the
  1574 visit of Henry III - VERIFY); the Watertown Arsenal strike.
- Units: Mine Rescue Team (Occupational Safety) and a CISLUNAR telerobotic work crew were the scout's other ideas;
  RG stays at two units.
- Spares: Factory Acts (Factory Inspectorate, Saltaire is already live as BUILDING_HZ_SALTAIRE), Basic Income.
