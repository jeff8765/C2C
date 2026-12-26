# Batch RP - "the Powder" (round 11 "Grandeur"): explosives, firearms science and rocketry as crafts

Author `r11-rp`, 2026-11-28. Generator `_work\gen_rp.py` (ONE table), checker `_work\verify_rp.py`, fact check
`_work\factcheck_RP.md`. Scout page `content\r11\scout\powder.md`.

**Reviewed 2026-11-28 by r11-rev-t1 on the FINAL plan - read `_work\review_RP.md` first; where the sections below
disagree with it, the review holds.** In short: War Rockets and Percussion Ignition are Renaissance in the plan
(x76 / x77, cost column 60); the Mitrailleuse moved to Gunnery (window 9); the Tactical Rocket Battery was dropped
(Solid Propellants x119 comes after Rocket Artillery x112); the capstone Royal Arsenal is trimmed to the capstone
rule (7.3 against 7.1) with `bForceNoPrereqScaling` 1 and its tradition on; the Royal Small Arms Factory trimmed to
1.42 x the Renaissance median; quotations of Nobel, Goddard and Key now as a source prints them. Tone: museum label throughout (AGENT_RULES 10) -
what a thing was and what it changed; no composition, quantities or method of any explosive or propellant.

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RP; T = 7):

| tech | era (draft) | content |
|---|---|---|
| TECH_HZ_FIRE_LANCES Fire Lances | Medieval | Fire-Drug Workshop; re-home proposal Fireworks Shop |
| TECH_HZ_CANNON_FOUNDING Cannon Founding | Renaissance | Boring Mill; WW Tsar Cannon |
| TECH_HZ_GUNNERY Gunnery | Renaissance | Gunnery School; WW Royal Artillery College (Segovia); unit Howitzer |
| TECH_HZ_WAR_ROCKETS War Rockets | Industrial | Rocket Manufactory; WW Srirangapatna Fort; capstone NW Royal Arsenal (BUILDING_HZ_CAPSTONE_POWDER) |
| TECH_HZ_PERCUSSION_IGNITION Percussion Ignition | Industrial | Cartridge Works; WW Royal Small Arms Factory; unit Mitrailleuse |
| TECH_HZ_SOLID_PROPELLANTS Solid Propellants | Atomic | Propellant Casting Plant (Earth: the launch-motor works); unit Tactical Rocket Battery |
| TECH_HZ_EXPLOSIVE_EXCAVATION Explosive Excavation | Nanotech | space: Lunar Excavation Works (LUNAR), Regolith Blasting Rig (orbital) |

Items (Type / name / kind / tech / gates / one-line effect; the generator's summary table is authoritative for numbers):

| Type | name | kind | tech | gates | effect |
|---|---|---|---|---|---|
| BUILDING_HZ_FIRE_DRUG_WORKSHOP | Fire-Drug Workshop | REG Earth | Fire Lances | Sulphur | research, siege production, flammability |
| BUILDING_HZ_BORING_MILL | Boring Mill | REG Earth | Cannon Founding | Cannon Forge in the city | production, siege production |
| BUILDING_HZ_TSAR_CANNON | Tsar Cannon | WW | Cannon Founding | pop, Cannon Forge | culture (doubling), defence, Great Engineer points, tourism |
| BUILDING_HZ_GUNNERY_SCHOOL | Gunnery School | REG Earth | Gunnery | Barracks / Garrison / Military Base | research, siege experience, education |
| BUILDING_HZ_ROYAL_ARTILLERY_COLLEGE | Royal Artillery College | WW | Gunnery | pop, Gunnery School | research, siege experience, Great Scientist points, education |
| BUILDING_HZ_ROCKET_MANUFACTORY | Rocket Manufactory | REG Earth | War Rockets | Sulphur | production, siege production, flammability |
| BUILDING_HZ_SRIRANGAPATNA_FORT | Srirangapatna Fort | WW | War Rockets | pop, river, Rocket Manufactory | defence, culture, siege experience, Great General points |
| BUILDING_HZ_CAPSTONE_POWDER | Royal Arsenal | NW capstone | War Rockets | 2 Boring Mills + 2 Gunnery Schools | strengthens both everywhere; military production, research, Tradition of the Powder |
| BUILDING_HZ_CARTRIDGE_WORKS | Cartridge Works | REG Earth | Percussion Ignition | Ammunitions Workshop or Factory | production, gunpowder-unit production |
| BUILDING_HZ_ROYAL_SMALL_ARMS_FACTORY | Royal Small Arms Factory | WW | Percussion Ignition | pop, river, Cartridge Works | production, military production, Great Engineer points |
| BUILDING_HZ_PROPELLANT_CASTING_PLANT | Propellant Casting Plant | REG Earth | Solid Propellants | power | production, spaceship-part production, missile production |
| BUILDING_HZ_LUNAR_EXCAVATION_WORKS | Lunar Excavation Works | REG space (LUNAR) | Explosive Excavation | Lunar Base | production, research |
| BUILDING_HZ_REGOLITH_BLASTING_RIG | Regolith Blasting Rig | REG space (CISLUNAR + SOLAR_SYSTEM) | Explosive Excavation | Cislunar or Deep Space colony core | production, gold, +3 percent production |
| UNIT_HZ_HOWITZER | Howitzer | unit (siege) | Gunnery | as Mortar | clone Mortar; upgrades to Light Artillery |
| UNIT_HZ_MITRAILLEUSE | Mitrailleuse | unit (siege, volley gun) | Percussion Ignition | as Organ Gun | clone Organ Gun; upgrades to Gatling Gun |
| UNIT_HZ_TACTICAL_ROCKET_BATTERY | Tactical Rocket Battery | unit (siege) | Solid Propellants | as Mobile Artillery | clone Mobile Artillery; upgrades to Rocket Artillery |

Counts: 8 ordinary buildings (6 Earth + 2 space), 4 World Wonders, 1 capstone National Wonder, 3 units, 1 re-home
proposal. Quotas of ROUND11_GUIDE 4.1: T+1 = 8 ordinary (>= 2 space), round(T/2) = 4 WW, 1 capstone, 2-3 units.

Not written (other batches hold them, `units\UNITS_PLAN_R11.tsv`): Fire-Pot Throwers, Fire Lancers, Thunderclap
Trebuchet (UB, prefer Fire Lances), Rocket Troop (UC, prefers War Rockets), Mysore Rocket Corps (UM), Petardiers (UC).
Not written because the live game has the subject: Gun Foundry (= live Cannon Forge, Gunpowder), Arroyo Seco Test
Ground (= the origin of the live Jet Propulsion Laboratory), a launch hall (= live HZ Vehicle Assembly Building),
Needle-Gun Rifleman (= HZ Bolt-Action Rifleman, Military Science; the Dreyse is a bolt action).

## Plan status

2026-11-28 ~05:45: `TECH_PLAN_R11.tsv` (not final; no `TECH_PLAN_R11.final`, no `weave\plan_by_thread_r11.tsv`) holds
three RP rows: Fire Lances (x_new 51, cost_col 45, arrow from Alchemy -> Gunpowder), Gunnery (x 74, cc 60, arrow from
Grand War -> Artillery, Cannon Founding), Cannon Founding (x 75, cc 60, arrow from Gunnery -> Food Preservation). These
three are priced from the plan. **PROVISIONAL** (era middle of the draft era, ROUND11_GUIDE 4.2): War Rockets
(Industrial, cc 66), Percussion Ignition (Industrial, cc 66), Solid Propellants (Atomic, cc 78), Explosive Excavation
(Nanotech, cc 104). Re-run `python _work\gen_rp.py` and `python _work\verify_rp.py` once the plan holds them: prices,
the "it leads to" sentences and the unit windows follow. No spare of RP is placed. If the final plan drops a
technology, `gen_rp.py` warns; move its buildings to the thread neighbour (`tech=`) and delete its `TECHS[...]` entry.
The pedia texts never claim the plan's arrows (Cannon Founding after Gunnery, -> Food Preservation is a placement link).

## 2. Decisions and numbers

- **Tag order**: `gen_rp.py` sorts every BuildingInfo's tags into the order of the live schema
  (`C2C_CIV4BuildingsSchema.xml`, read at run time) and stops on a tag the schema lacks - safer than the model's fixed
  order (e.g. `FreePromoTypes` lands right before `MapCategoryTypes` automatically).
- **No obsolescence** on any RP building (powder works, schools and arsenals stay useful, as the live Cannon Forge
  and Ammunitions Workshop chain); so no XR fold is needed.
- **Gates**: Fire-Drug Workshop and Rocket Manufactory need Sulphur (continuous; tradeable from Ancient Ballistics, so
  live before Fire Lances); Boring Mill and Tsar Cannon need a live Cannon Forge in the city (never obsoletes, never
  replaced); Gunnery School needs the Barracks chain (as RW); Cartridge Works needs the live ammunition chain
  (Ammunitions Workshop -> Factory (Ammunition) -> Military-Industrial Complex, listed whole because a construction-only
  OR gate needs an ACTIVE building); Propellant Casting Plant needs power; WWs need pop 8-10 and the thread building in
  the city; Srirangapatna Fort and the Royal Small Arms Factory a river (both stand on rivers).
- **Tags** all live-used: `UnitCombatProdModifiers` (43 live buildings; shape of Horizons BG / BX), `iSpaceProductionModifier`
  (12), `UnitCombatFreeExperiences` (257), `iMilitaryProductionModifier`, `iDefense`, `iBombardDefense`, `Properties`
  flammability (one-time form, as Cannon Forge), `PropertyManipulators`.
- **Values** (`verify_rp.py`, wonder_rebalance model, per 1,000 hammers): Tsar Cannon 5.50 and Royal Artillery
  College 5.45 (Renaissance median 4.07), Srirangapatna Fort 6.18 and Royal Small Arms Factory 6.59 (Industrial 5.63,
  provisional cost); capstone Royal Arsenal 55.3 against 1.5 x own cost x Industrial median = 12.5 (its prerequisites
  are ordinary buildings, so the capstone_plan rule gives the same target).
- **Capstone** `BUILDING_HZ_CAPSTONE_POWDER` "Royal Arsenal" on War Rockets (4th of 7): needs 2 Boring Mills + 2
  Gunnery Schools (never obsolete; counts scale with map size); every Boring Mill +1 gold +2 research, every Gunnery
  School +3 research. `USE_TRADITION = False` (DECISIONS 9; batch NA not staged): the reviewer switches it on once
  `PROMOTION_HZ_TRADITION_POWDER` exists; the Strategy text already names the tradition.
- **Technology effects** on 2 of 7: Gunnery `iPower:10` (Howitzer), Percussion Ignition `iPower:10` (Mitrailleuse).
  Flavours FLAVOR_MILITARY 4-5 on the military technologies, none on Explosive Excavation.

### Space buildings (ROUND9_GUIDE 5 by hand; the validator's R11-SPACE checks them too)

Both on Explosive Excavation (Nanotech, the thread's last technology); ratings 1/1/1/1, `iHurryCostModifier` 10000,
`iConquestProb` 66, cost = rule_REG at the cost_col. Solid Propellants (Atomic) carries the launch-motor works as an
EARTH building: no space city exists before Nanotech, and a launch-motor works belongs to the launch country.

| building | categories | cap (Nanotech ordinary) | used |
|---|---|---|---|
| Lunar Excavation Works | `MAPCATEGORY_LUNAR` (DECISIONS_R11 10: named world where the thing belongs there), gate `BUILDING_SPACE_COLONY_LUNAR_BASE` as the live FB4 / HZ regolith works | commerce <= 40 / production <= 10 / h+h <= 4 / slots <= 2 / one percent modifier <= 3 / no food / no per-citizen | commerce 6, production 8, nothing else |
| Regolith Blasting Rig | `CISLUNAR` + `SOLAR_SYSTEM` (orbital; a SOLAR_SYSTEM-only first draft drew the validator's R9-M1 warning), gate: a Cislunar or Deep Space colony core (OR) | same | commerce 4, production 7, +3 percent production (one modifier) |

Not duplicated: the live lunar regolith buildings (Regolith Sintering Works, Sintered Regolith Kilns, Lunar Regolith
Smeltery, Regolith Print Yard, Regolith Casemates) PROCESS regolith; RP's two DIG and blast it.

## 3. Units (PRIMER 4.4; DECISIONS_R11 7)

Each is a deep copy of the live unit of the same role with an edit list; `_work\diff_RP.txt` prints every differing
tag. All keep the clone's SubCombatTypes, UnitAIs, gates (bonuses, buildings), FormationType and mesh-group sizes; art
= a live define with a new Type and Button (group 0 = the new define). No merge edges: no live unit gains a target, so
nothing live can be hidden by RP (DECISIONS 7.4 / 7.5: each RP edge is exactly its clone's live edge, already in the
units planner's scan).

| unit | clone | tech | edits | upgrades to | window (new numbering) |
|---|---|---|---|---|---|
| Howitzer | UNIT_MOTAR (Grand War x72, 580, str 26) | Gunnery (plan x74) | iCost 620, iCombat 27; art define of the Heavy Cannon; ObsoleteTech Artillery | UNIT_LIGHT_ARTILLERY (Artillery x87) | 74 -> hidden at 87: 13 columns |
| Mitrailleuse | UNIT_ORGAN_GUN (Explosives x68, 495, str 20) | Percussion Ignition (draft window 72-82) | iCost 640, iCombat 23; art define of the Gatling Gun; ObsoleteTech Semi-Automatic Weapons | UNIT_GATLING_GUN (x84) | 2-12 columns: **WARN** if the architect puts Percussion Ignition at 82 (DECISIONS 10e trap); then the coordinator decides (keep as a short window, or drop) |
| Tactical Rocket Battery | UNIT_MOBILE_ARTILLERY (Semiconductors x105, 1180, str 48) | Solid Propellants (draft window 101-105) | iCost 1150, iCombat 45; art define of the Rocket Artillery; ObsoleteTech Composites | UNIT_ROCKET_ARTILLERY (Composites x112) | 7-11 columns |

Gate check by hand (DECISIONS 7.4): Howitzer = Mortar's gates (Iron Wares, Sulphur, Cannon Forge), target Light
Artillery needs Ammunition and an ammunition works - a target that needs more than the source is never "available"
where the source's gates alone hold, so hiding only happens where both sets hold, as for the live Mortar. Mitrailleuse
= Organ Gun's gates (Iron Wares, Sulphur, Cannon Forge), Gatling needs Iron Wares, Ammunition, Cannon Forge: same
relation as the live Organ Gun -> Gatling edge. Tactical Rocket Battery = Mobile Artillery's gates (Petroleum Products,
ammunition works), Rocket Artillery the same: hidden exactly when Rocket Artillery is trainable, as Mobile Artillery is.
Costs: between the line neighbours (role and strength), not the column median.

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_RP.md`)

Technologies:
- TECH_HZ_FIRE_LANCES: Wikipedia "Fire lance" (Dunhuang 950 representation; first war use 1132, siege of De'an -
  fetched 2026-11-28); Wujing Zongyao 1044 (Needham, Science and Civilisation in China V.7, 1986 - memory);
  thunder-crash bombs at Kaifeng 1232, Mongol invasions of Japan 1274 / 1281 (Takezaki Suenaga scroll), Heilongjiang
  hand cannon c. 1288 (Wikipedia "Heilongjiang hand cannon" - memory). Quote: Bacon, Novum Organum I.129, Spedding /
  Ellis / Heath (1863) - memory, wording VERIFY.
- TECH_HZ_CANNON_FOUNDING: Mons Meg 1449, Mons, Philip the Good, to James II 1457 (Historic Environment Scotland -
  memory); Orban and Mehmed II 1453; Dardanelles Gun 1464 (Royal Armouries - memory); Weald cast-iron guns 1543 (Ralph
  Hogge, Buxted - memory); Wilkinson patent 1774, Watt cylinders 1776 (memory). Tsar Cannon 1586 Chokhov (Wikipedia,
  fetched). Quote: "Ultima ratio regum" cast on the cannon of Louis XIV (Wikipedia "List of Latin phrases (U)", fetched).
- TECH_HZ_GUNNERY: Tartaglia, Nova Scientia 1537 (45 degrees); Galileo, Two New Sciences 1638; Robins, New Principles
  of Gunnery 1742, ballistic pendulum; Euler's German edition 1745 (memory); Royal Military Academy 1741 (Wikipedia
  "Royal Arsenal", fetched); Segovia 1764 (Wikipedia "Alcazar of Segovia", fetched). Quote: Galileo, Third Day opening,
  Crew and de Salvio (1914) - memory, wording VERIFY.
- TECH_HZ_WAR_ROCKETS: Wikipedia "Mysorean rockets" (Pollilur 1780, sieges 1792 / 1799, rocket cases sent to Britain,
  Woolwich programme - fetched); Congreve from 1804, Copenhagen 1807, Fort McHenry 1814 (memory); Hale 1844 (memory);
  Wikipedia "Edward Mounier Boxer" (two-stage rescue rocket 1865, fetched). Quote: Key, "Defence of Fort M'Henry"
  (1814), first stanza (Library of Congress).
- TECH_HZ_PERCUSSION_IGNITION: Howard's fulminates 1800 (Phil. Trans. 1800); Forsyth patent 1807 (memory); copper cap
  1820s; Dreyse needle gun adopted 1841 (memory); rimfire 1840s (Flobert), centrefire 1860s; Nobel blasting cap 1865
  (memory). Quote: Nobel to Bertha von Suttner, 1891 (nobelprize.org "Alfred Nobel's thoughts about war and peace";
  wording of the Nobel Peace Center, "The woman behind the Nobel Peace Prize" - web search 2026-11-28; translations
  differ).
- TECH_HZ_SOLID_PROPELLANTS: GALCIT group, Arroyo Seco tests 31 October 1936, Parsons' castable propellant 1942, JATO
  (JPL history - memory); Polaris first submerged launch 20 July 1960; Minuteman I 1962; Space Shuttle first flight 12
  April 1981, recovered boosters (NASA - memory). Quote: Goddard, graduation oration 1904 (Clark University Goddard
  papers - memory).
- TECH_HZ_EXPLOSIVE_EXCAVATION: Wikipedia "Banska Stiavnica" (gunpowder in a mine 1627, fetched); Project Plowshare,
  Sedan 6 July 1962, programme ended 1977, Soviet "Nuclear Explosions for the National Economy" (memory); Wikipedia
  "Lunar Seismic Profiling Experiment" (Apollo 17 eight charges, fired after departure; Apollo 14 / 16 mortars -
  fetched); Wikipedia "Hayabusa2" (impactor 5 April 2019, sampling 11 July 2019 - fetched); DART impact 26 September
  2022, orbit changed (NASA - memory). Quote: Isaiah 2:4, KJV; Plowshare named after it.

Buildings and wonders:
- BUILDING_HZ_FIRE_DRUG_WORKSHOP: Song state arsenals at Kaifeng; spread to Jin and Mongols (Needham V.7 - memory, kept
  general; no number or date claimed).
- BUILDING_HZ_BORING_MILL: Jean Maritz (France, 18th c.) and Wilkinson patent 1774; Watt cylinders (memory).
- BUILDING_HZ_TSAR_CANNON: Wikipedia "Tsar Cannon" (1586, Chokhov, Cannon Yard, Fyodor Ivanovich, carriage 1835 and
  balls 1834 decorative, never used in war, traces of a firing, Kremlin - fetched).
- BUILDING_HZ_GUNNERY_SCHOOL: general history of artillery schools (no dated claim).
- BUILDING_HZ_ROYAL_ARTILLERY_COLLEGE: Wikipedia "Alcazar of Segovia" (opening 1764, Charles III, Gazzola, fire of 6
  March 1862 - fetched); Proust at Segovia (memory - VERIFY: not on that page); today's Academia de Artilleria in Segovia
  (memory).
- BUILDING_HZ_ROCKET_MANUFACTORY: Mysore rocket corps; Congreve at Woolwich (Royal Arsenal page, fetched); Austrian and
  Russian rocket batteries (memory, kept to "half a century").
- BUILDING_HZ_SRIRANGAPATNA_FORT: Wikipedia "Srirangapatna" (island town, capital of Hyder Ali and Tipu Sultan,
  Daria Daulat Bagh - fetched); Kaveri (memory); four Anglo-Mysore wars, Tipu killed 4 May 1799 (Mysorean rockets
  page, fetched).
- BUILDING_HZ_CAPSTONE_POWDER (Royal Arsenal): Wikipedia "Royal Arsenal" (Royal Laboratory 1695, Brass Foundry 1717,
  RMA 1741, name 1805 on George III's suggestion, Congreve rockets from 1805, close to 80,000 in WWI, factories closed
  1967, MoD left 1994 - fetched; two items from a page summary).
- BUILDING_HZ_CARTRIDGE_WORKS: general history (caps stamped from copper, drawn brass cases after the 1860s, child
  labour, explosions) - memory, no dated claim.
- BUILDING_HZ_ROYAL_SMALL_ARMS_FACTORY: Wikipedia "Royal Small Arms Factory" (Enfield Lock island, River Lea, completed
  1816, American machinery 1856, P1853, Snider 1866, Martini-Henry, Lee-Enfield 1895, closed 1988 - fetched).
- BUILDING_HZ_PROPELLANT_CASTING_PLANT: general (cast in the case, X-ray inspection, segmented boosters by rail, static
  firings) - memory, no dated claim.
- BUILDING_HZ_LUNAR_EXCAVATION_WORKS: extrapolation; Apollo seismic charges (LSPE page, fetched).
- BUILDING_HZ_REGOLITH_BLASTING_RIG: extrapolation; Hayabusa2 (fetched).

Units:
- UNIT_HZ_HOWITZER: Wikipedia "Howitzer" (Czech houfnice, Hussites 1420s-30s, Dutch houwitser, Russian licorne 1758 -
  fetched); Gribeauval system 1765 (memory, VERIFY).
- UNIT_HZ_MITRAILLEUSE: Wikipedia "Mitrailleuse" (Fafschamps 1851, Montigny 1863, Reffye, adopted in secrecy 1866, used
  as artillery 1870, Barbe's battery at Gravelotte - fetched).
- UNIT_HZ_TACTICAL_ROCKET_BATTERY: Wikipedia "MGR-1 Honest John" (in service 1953, truck-mounted, unguided, solid fuel,
  spin rockets - fetched); Soviet Luna / FROG from the late 1950s (memory).

Great people (gp_names_RP.tsv): dates from memory (Wikipedia biographies); none in `names_existing_r11.tsv` (all 12
searched; Tipu Sultan exists already and is not used).

## 5. Re-home (rehome_RP.tsv)

BUILDING_FIREWORKS_SHOP (core, Gunpowder live 57 / new 61) -> Fire Lances (new 51): fireworks grew from the same Song
fire drug. `rehome_check.py BUILDING_FIREWORKS_SHOP TECH_ALCHEMY` (Fire Lances' from-technology; the tool does not know
round-11 technologies): SAFE-EARLIER by 7, nothing stranded; its Firecrackers bonus works only from Gunpowder (idle
before, harmless). Cost columns 51 -> 45 (d = -6, inside -15..+9). Not proposed: Cannon Forge -> Cannon Founding (it
gates the Bombard and its whole line: a later Forge would strand them), Great Bombard (on an upgrade line), Springfield
Armory (its subject is semi-automatic arms).

## 6. Doubts

- Prices of four technologies PROVISIONAL (see Plan status).
- Mitrailleuse window may shrink to 2 columns (verify_rp WARN) if Percussion Ignition lands at 82.
- The plan puts Cannon Founding (x75) AFTER Gunnery (x74) at the end of the Renaissance; history runs the other way
  (bombards 15th century, Wilkinson 1774). The pedia tells the true story without claiming the plan's order.
- Quotes from memory (wording VERIFY by the reviewer): Bacon (Spedding), Galileo (Crew / de Salvio), Goddard 1904,
  Key (standard text), Isaiah 2:4 (KJV, verse shortened at a colon). Nobel's wording varies between translations.
- Proust at Segovia and Gribeauval 1765 are memory facts not confirmed by the fetched pages.
- Capstone value (55) well above its target (12.5) - like RW's (39); the reviewer may trim the GlobalBuildingExtraCommerces.

## 7. For other batches

- Promotions (NA / NB): Range Tables (siege accuracy, Gunnery), Dry Powder (defence in rain/marsh), Rapid Fire
  (Percussion), Clear Field; PROMOTION_HZ_TRADITION_POWDER (NA).
- Units: Bomb Disposal Team (spare Bomb Disposal, Information), Quick-Firing Field Gun and Lebel Rifleman (spare
  Smokeless Powder), Impactor Probe (space; an outcome-mission unit, if anyone writes space probes).
- Projects (JB): Ottawa Mine Ban Treaty (1997), Ryugu crater survey (2019). Corporation (JC): a royal powder company
  (Regie des poudres, 1775 - Lavoisier), consuming Sulphur.
- Improvement / resource (WM / WN): Saltpetre beds (no saltpetre bonus exists in the game; check first).
- Stories (EA-EC): "The Dardanelles Gun" (a founder's masterpiece), "Rocket's Red Glare" (a besieged city holds), "The
  Life-Saving Rocket" (a coast rescue, Boxer 1865).
- Spare technologies if placed: Powder Mills (Waltham Abbey Royal Gunpowder Mills, 1787), Smokeless Powder (Poudrerie
  Nationale de Sevran), Bomb Disposal (Mine Action Centre).
