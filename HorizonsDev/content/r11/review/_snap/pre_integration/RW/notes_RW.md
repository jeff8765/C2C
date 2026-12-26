# Batch RW - "the Sword" (round 11 "Grandeur"): the art of war as knowledge

Author `r11-rw`, 2026-11-28. Generator `_work\gen_rw.py` (ONE table), checker `_work\verify_rw.py`.
Status of the plan: FINAL (`TECH_PLAN_R11.final`); reviewed by `r11-rev-t1` - read `_work\review_RW.md` first.

**After the review (2026-11-28) the batch is:** 7 technologies (Operational Art DROPPED by the plan, DECISIONS_R11
18: its texts are gone; Army Group Headquarters and the Frunze Military Academy moved to General Staff), 9 ordinary
buildings (7 Earth + 2 orbital), 4 World Wonders, the capstone (trimmed to the capstone rule, value 14.7 = target
14.7; `bForceNoPrereqScaling` 1), NO units (all three failed the 8-column rule on the final grid: Condottieri 5,
Line Infantry on Flintlock 5, Mechanized Corps 7 - the generator keeps them as `DROPPED_UNITS`), the Sun Tzu
re-home (SAFE-LATER by 7 on the final plan). Sections 1-3 below are the author's original text; where they
disagree with this paragraph, this paragraph holds. Strong empire-wide effect: the Frunze academy's +1 experience
in every city (`iGlobalExperience` 1); live precedents: Brandenburg Gate (Military Tradition, Renaissance, 1) and The
Pentagon (Logistics, Atomic, 2) - the Industrial era lies between them, so it stays.

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RW; T = 8):

| tech | era (draft) | content |
|---|---|---|
| TECH_HZ_MILITARY_TREATISES Military Treatises | Classical | Hall of Strategists; WW Campus Martius; re-home proposal Sun Tzu's Art of War |
| TECH_HZ_FREE_COMPANIES Free Companies | Medieval | Condotta Office; WW Equestrian Statue of Gattamelata; unit Condottieri |
| TECH_HZ_PIKE_SQUARES Pike Squares | Medieval | Pike Yard |
| TECH_HZ_MILITARY_DRILL Military Drill | Renaissance | Drill Ground; WW Duytsche Mathematique; unit Line Infantry (+ Flintlock) |
| TECH_HZ_GENERAL_STAFF General Staff | Industrial | Kriegsspiel Room; capstone NW Kriegsakademie (BUILDING_HZ_CAPSTONE_SWORD) |
| TECH_HZ_OPERATIONAL_ART Operational Art | Atomic | Army Group Headquarters; WW Frunze Military Academy; unit Mechanized Corps (+ Armored Vehicles) |
| TECH_HZ_NETWORK_CENTRIC_WARFARE Network-Centric Warfare | Information | Joint Operations Centre |
| TECH_HZ_SPACEPOWER_DOCTRINE Spacepower Doctrine | Nanotech | space: Orbital Command, Orbital Tactics School |

Counts: 9 ordinary buildings (7 Earth + 2 orbital), 4 World Wonders, 1 capstone National Wonder, 3 units,
1 re-home proposal. Quotas of ROUND11_GUIDE 4.1: T+1 = 9 ordinary (>= 2 space), round(T/2) = 4 WW, 1 capstone,
2-3 units (RW: 3, the upper bound, as the coordinator asked).

Effects in one line each (numbers are the generator's; the summary table it prints is authoritative):
- Hall of Strategists: research, culture, +2 experience for units trained, education; needs a Barracks / Garrison / Military Base.
- Condotta Office: military production, Great General rate, costs gold; needs a Barracks / Garrison / Military Base.
- Pike Yard: experience for melee units, city defence, less war weariness.
- Drill Ground: experience for gunpowder and mounted units, less war weariness.
- Kriegsspiel Room: research, experience for all units, Great General rate, education.
- Army Group Headquarters: experience for tracked, wheeled and gunpowder units, military production.
- Joint Operations Centre: experience for land, sea and air units, defence, research, espionage; needs power.
- Orbital Command (orbital): experience for space warships and space infantry, defence, research, espionage, production.
- Orbital Tactics School (orbital): research, culture, espionage, experience, a Scientist slot; needs an Orbital Command.
- WWs and the capstone: see the generator table.

Units: Condottieri (mounted, clone UNIT_KNIGHT), Line Infantry (gunpowder, clone UNIT_MUSKETMAN), Mechanized Corps
(tracked, clone UNIT_TANK). None of them is in `content\r11\units\UNITS_PLAN_R11.tsv` (checked 2026-11-28: the plan
has Catalan Company and White Company (UM), Loyal Wingman (UR), Space Guard Cutter (UE) - the scout's other unit
ideas for this thread - so RW does not write those).

## Plan status

2026-11-28: `TECH_PLAN_R11.tsv` holds no round-11 rows yet (316 rows, rounds 7 and 8) and
`weave\plan_by_thread_r11.tsv` does not exist. Every price is PROVISIONAL: the generator prints
`PROVISIONAL: <type>` for all eight technologies and uses the middle cost_col of the draft era's live technologies
(Classical 36, Medieval 45, Renaissance 55, Industrial 66, Atomic 78, Information 91, Nanotech 104). Re-run
`python _work\gen_rw.py` once the plan has RW rows: prices, the technologies' "leads to" sentences and the unit
column windows follow automatically. If the plan DROPS a technology, `gen_rw.py` stops with "techs not matching";
then move its buildings to the thread neighbour (change `tech=`) and delete its `TECHS[...]` entry.
(The architect's work file `weave\_place_last.txt` showed, at the time of writing, Military Treatises with an arrow
from Machinery and Free Companies / Pike Squares in the Medieval era; four of the eight had "no cell" yet. Nothing
here depends on that.)

## 2. Decisions and numbers

- **No obsolescence** on any RW building: military schools and training grounds stay useful (as the live Barracks,
  Military Academy); so no XR fold is needed (PRIMER 4.1 rule applies only to buildings that obsolete).
- **Gate**: every Earth military building needs `BUILDING_BARRACKS` / `GARRISON` / `MILITARY_BASE` (OR, the live
  chain the Parade Grounds and Military School use, so a replaced Barracks never locks the line out).
- **Tags** are all live-used in buildings (counts in the live XML): `iExperience` 557, `UnitCombatFreeExperiences`,
  `DomainFreeExperiences` 76, `iMilitaryProductionModifier` 113, `iGreatGeneralRateModifier` 39, `iGlobalExperience`
  7, `iDefense`, `iWarWearinessModifier`, `iPower`, `GreatPeopleUnitType UNIT_GREAT_GENERAL` (13 live buildings).
- **Ordinary buildings** compare with the live Fencing Academy (440: +1 happy, +1 gold +1 culture, melee +3 XP, gun
  +1, war weariness -10), Firing Range (580: gun +4, archer +3 ...), Parade Grounds (216: +1 happy, +2 XP),
  Military School (216: +25 percent military production, research / culture, education 12): RW's are of the same
  size.
- **World Wonders** pass the core era median per 1,000 hammers in `tools\wonder_rebalance.py`'s model (verify_rw.py
  prints the table): Campus Martius 9.6 (Classical 8.0), Gattamelata 8.0 (Medieval 6.7), Duytsche Mathematique 5.6
  (Renaissance 4.1), Frunze 6.0 (Atomic 5.2) - at the provisional costs; a different plan cost changes the ratio.
- **Capstone** Kriegsakademie (`BUILDING_HZ_CAPSTONE_SWORD`) on General Staff (5th of 8 technologies): needs 2 Drill
  Grounds + 2 Kriegsspiel Rooms (neither ever obsoletes; counts scale with map size as round 8's capstones),
  strengthens both (`GlobalBuildingExtraCommerces`, <= 2 per copy), value 39 against the capstone target 1.5 x own
  cost x Industrial median = 12.5. `FreePromoTypes PROMOTION_HZ_TRADITION_SWORD` behind `USE_TRADITION = True`,
  immediately before `MapCategoryTypes` (ROUND8_GUIDE 4.3). **The validator does not know that promotion yet** (batch
  NA is not staged): this is the one validator ERROR, a tool / order gap, not a content fault (ROUND11_GUIDE 4.1 says
  "the validator knows it").
- **Technology effects** on 2 of 8 (Military Drill `iPower:10`, Operational Art `iPower:10` - both bring a unit;
  live neighbours Flintlock 10, Matchlock 12, Armored Vehicles 10). Flavours: FLAVOR_MILITARY 6-7 (these ARE
  military technologies; live neighbours use 5-10).

### Space buildings (ROUND9_GUIDE 5 by hand; the validator does not check round-11 space caps)

Both on Spacepower Doctrine (Nanotech, the thread's last technology); map categories exactly CISLUNAR + SOLAR_SYSTEM;
ratings 1/1/1/1, `iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.

| building | cap (Nanotech ordinary) | used |
|---|---|---|
| Orbital Command | flat commerce <= 40 / production <= 10 / happy+health <= 4 / slots <= 2 / one percent modifier <= 3 / no food / no per-citizen | commerce 16 (6 research, 10 espionage), production 4, h+h 0, slots 0, no percent modifier, no food |
| Orbital Tactics School | same | commerce 26 (15 / 5 / 6), production 0, happy 1, 1 Scientist slot, no percent modifier, no food |

Unit-combat experience (`UNITCOMBAT_EARLY_SPACESHIP` - the Cislunar Invasion Force x129 -, `NUCLEAR_SPACESHIP`
x143-156, `ROBOT` - the space infantry) and `iDefense 10` are the same kind of effect BM's Militia Drill Hall and
Picket Fleet Academy carry (round 9). Neither duplicates BM / CH / CR content (checked against their 90 buildings:
BM's Screened Command Post is a shielded post with defence / espionage defence; Picket Fleet Academy is a Stellar NW).

## 3. Units (PRIMER 4.4; ENGINE_FACTS_R8_UNITS 3 and 11.1)

Each is a deep copy of the live unit of the same role with an edit list; `_work\diff_RW.txt` prints every differing
tag. All keep the clone's SubCombatTypes, UnitAIs, gates, FormationType, mesh-group sizes; art = a live define with
a new Type and Button (group 0 = the new define).

| unit | clone | tech (+ AND) | edits (justified) | upgrades to | from |
|---|---|---|---|---|---|
| Condottieri | UNIT_KNIGHT (x52, 320, str 14) | Free Companies | iCost 335, iCombat 15 (between Knight 14 and Cuirassier 16, 380); ObsoleteTech Matchlock (the target's tech, pack convention) | UNIT_CUIRASSIER (x58) | none (no merge edge) |
| Line Infantry | UNIT_MUSKETMAN (x61, 342, str 20) | Military Drill + Flintlock | iCost 370, iCombat 22 (Rifleman 402 / 26); TechTypes Flintlock (flintlock and bayonet are what the line carried); ObsoleteTech Rifling | UNIT_RIFLEMAN (x66) | none |
| Mechanized Corps | UNIT_TANK (Medium Tank, x89, 1200, str 50) | Operational Art + Armored Vehicles | iCost 1150, iCombat 45 (between Early Tank 36 / Light Tank 40 and Medium Tank 50; ready at x88, one column before the medium tank); ObsoleteTech Advanced Rocketry | UNIT_ARMOR_M60 (x95) | none |

Art donors: ART_DEF_UNIT_KNIGHT_ROME (Italian look), ART_DEF_UNIT_MUSKETMAN_GERMAN (the redcoat2 model, Prussian
blue), ART_DEF_UNIT_TANK_RUSSIAN. Column median unit costs (`cost_levels_r8.tsv`): 390 / 475 / 1045 at the
provisional cost columns; the role neighbours decide (guide 1.4 of round 8: "adjusted by strength against live
units of the same role").

**Upgrade hiding** (CvCity.cpp 2301): no merge edge is written, so no live unit gains a target and nothing live can
be hidden by RW. Each RW unit is hidden only when its single live target is trainable - Cuirassier x58 > Free
Companies' window 50-57; M60 x95 > 88. **Open:** Line Infantry's column is max(Military Drill, 61); Military Drill's
draft window is 61-67 (after Leadership 58 / Printing Press, before Military Tradition 68), so if the architect puts
Military Drill at column 66 or 67 the Line Infantry would be hidden by the Rifleman at once (verify_rw.py WARNs; at
the scout's column 59 it is trainable from 61 to 65). If that happens, the coordinator decides between moving the
unit to Flintlock as main technology (it then stays a Flintlock-era unit) and dropping it. Gate
check by hand (DECISIONS_R11 7.4): each target needs the same kind of gates as the source (Cuirassier: horse trainer,
sulphur; Rifleman: ammunition, firearms; M60: tanks, petroleum / biofuel) - no new edge, so no new gate question.
The role scan (`content\r8\review\_work\r8-rev-units\role_scan.py`) needs a merge edge to judge; with none, the
roles are those of the clones (ATTACK knight, ATTACK musketman, ATTACK tank). DECISIONS_R11 7.5 (role scan): each
RW unit's own edge is exactly its clone's live edge (Knight -> Cuirassier, Musketman -> Rifleman, Medium Tank ->
M60), which the units planner's scan (`units\role_scan_r11.txt`) already covers as live edges; a reviewer may still
add the three units to that scan once it reads thread batches.

## 4. Sources (every historical claim; second sources in `_work\factcheck_RW.md`)

Technologies:
- TECH_HZ_MILITARY_TREATISES: Sunzi bingfa and the Yinqueshan slips (1972, Linyi, Shandong; with Sun Bin) - Britannica "Sunzi", Wikipedia "Yinqueshan Han Slips"; Aeneas Tacticus, How to Survive under Siege (mid 4th c. BC) - Loeb ed. (Illinois Greek Club 1923); Arthashastra books on war (7, 9, 10) - Kangle ed.; Frontinus, Strategemata (c. 84-96 AD); Vegetius, Epitoma rei militaris (c. 383-450) - Milner trans. (1993). Quote: Sun Tzu I.18, Giles 1910.
- TECH_HZ_FREE_COMPANIES: Catalan Company 1303 (Roger de Flor, Andronikos II); peace of Bretigny 1360; White Company into Italy 1361, Hawkwood captain 1363 or January 1364 (Wikipedia "White Company"; Britannica "Sir John Hawkwood" - sources differ, text says "1363 or 1364"); condotta terms (Mallett, Mercenaries and their Masters, 1974); Francesco Sforza duke 1450; compagnies d'ordonnance 1445 (Ordonnance of Louppy-le-Chateau). Quote: The Prince XII, Marriott 1908.
- TECH_HZ_PIKE_SQUARES: Courtrai 11 July 1302 and the spurs in the Church of Our Lady (Verbruggen, The Battle of the Golden Spurs, 2002); Bannockburn 23-24 June 1314; Laupen 1339; Sempach 1386; Burgundian Wars 1474-1477; Cerignola 1503; tercios "the 1530s" (1534 units, 1536 Genoa ordinance - Wikipedia "Tercio"; written as "1530s" because sources differ). Quote: The Prince XII, Marriott (marxists.org copy).
- TECH_HZ_MILITARY_DRILL: William Louis's letter of 8 December 1594 (G. Parker, "The Limits to Revolutions in Military Affairs: Maurice of Nassau, the Battle of Nieuwpoort", J. Military History 71, 2007); de Gheyn, Wapenhandelinghe (1607); Gustavus Adolphus; Prussian drill. Quote: Vegetius I, opening, Clarke 1767 (Wikiquote; archive.org text).
- TECH_HZ_GENERAL_STAFF: Scharnhorst / Gneisenau reform after 1806; war school 15 October 1810; Reisswitz Kriegsspiel 1824; Moltke chief of staff 1857-1888; 1866, 1870 rail mobilisation (Wikipedia "German General Staff"; Britannica "Helmuth von Moltke"). Quote: Moltke 1871, Hughes and Bell 1993 (Quote Investigator 2021-05-04).
- TECH_HZ_OPERATIONAL_ART: Svechin, Strategy (2nd ed. 1927); Triandafillov 1929; Provisional Instructions 1933 and PU-36 (Wikipedia "Deep operation"); purges (Tukhachevsky shot 1937, Svechin 1938); US FM 100-5 (1982). Quote: Svechin, via Glantz 1991 (DTIC ADA232954 and Lee ed. 1992).
- TECH_HZ_NETWORK_CENTRIC_WARFARE: Cebrowski and Garstka, USNI Proceedings January 1998; Hammes's reply "War Isn't a Rational Business", July 1998 (usni.org); Link 16; Gulf War 1991. Quote: the sentence of the first section that ends "nations make war the same way they make wealth" (review: read verbatim in the usni.org article, Wayback snapshot 2026-09-17, Proceedings 124/1/1,139; it is not the opening sentence).
- TECH_HZ_SPACEPOWER_DOCTRINE: Dolman, Astropolitik (2002); Chinese ASAT test 11 January 2007, Fengyun-1C, more than 3,000 tracked fragments (NASA Orbital Debris Quarterly News 11/2, 2007); French Commandement de l'espace 3 September 2019; US Space Force 20 December 2019; Space Capstone Publication "Spacepower" (August 2020). Quote: Outer Space Treaty Art. IV (nasa.gov SP-4225; nti.org).

Buildings and wonders:
- BUILDING_HZ_HALL_OF_STRATEGISTS: Plato, Laches 178a-184c (display of fighting in armour); Xenophon, Memorabilia III.1 (Dionysodorus); Asclepiodotus, Aelian (Tactica); Seven Military Classics c. 1080 under Shenzong for the military examinations (Wikipedia "Seven Military Classics"; Sawyer, The Seven Military Classics of Ancient China, 1993).
- BUILDING_HZ_CAMPUS_MARTIUS: Vegetius I.10 (Milner; archive.org Clarke text); Strabo, Geography V.3.8; comitia centuriata on the Campus Martius; Theatre of Pompey (55 BC), Pantheon (Agrippa 27-25 BC, rebuilt under Hadrian).
- BUILDING_HZ_CONDOTTA_OFFICE: Mallett, Mercenaries and their Masters (1974); a 1363 Florentine condotta fixing men, arms and pay (Leeson, "The Golden Age of Mercenaries"); musters and commissioners (Mallett and Hale, The Military Organization of a Renaissance State, Venice 1984). The text names no single magistracy (the Florentine "Ufficiali della condotta" exist as an archive series, but their exact role could not be verified).
- BUILDING_HZ_GATTAMELATA: Britannica "Gattamelata" and "Donatello - Paduan period" (finished 1447-50, installed 1453); Smarthistory (first large bronze equestrian since antiquity); Erasmo da Narni from a poor family, died in Padua 1443 (Wikipedia "Erasmo of Narni"; Treccani DBI vol. 43); Verrocchio's Colleoni (Venice, 1480s-1496).
- BUILDING_HZ_PIKE_YARD: pike length 5-6 m (Oman, A History of the Art of War in the Sixteenth Century, 1937); Flemish guild militias (Verbruggen 2002); Swiss universal service.
- BUILDING_HZ_DRILL_GROUND: Potsdam Lustgarten made a drill and parade ground under Frederick William I (potsdam.de "1713 - The Garrison City", "Along the Breite Strasse": part of the pleasure ground turned into a drill field in 1714).
- BUILDING_HZ_DUYTSCHE_MATHEMATIQUE: Stevin's Instruction of 9 January 1600; van Ceulen and Simon Fransz van Merwen appointed January 1600; taught in Dutch, no degree (Krueger, "A first mathematics curriculum: Stevin's instruction for engineers", Utrecht research portal; Leiden Special Collections blog "The early years of mathematics education at Leiden University 1575-1645").
- BUILDING_HZ_KRIEGSSPIEL_ROOM: Wikipedia "Kriegsspiel" and "Georg von Reisswitz" (1824 demonstration to the king and Mueffling, "this is schooling for war"); Wintjes, "When a Spiel is not a Game", Vulcan 5 (2017).
- BUILDING_HZ_CAPSTONE_SWORD (Kriegsakademie): opened 15 October 1810, the day Berlin University opened; Clausewitz director 1818-1830; renamed 1 October 1859 (Wikipedia "Prussian Staff College"; Deutsche Biographie "Clausewitz, Carl von"); Versailles art. 160 dissolved the Great General Staff.
- BUILDING_HZ_ARMY_GROUP_HQ: general history of army groups and Soviet fronts (Glantz and House, When Titans Clashed, 1995).
- BUILDING_HZ_FRUNZE_ACADEMY: ordered 7 October 1918, opened 8 December 1918; Military Academy of the RKKA 1921; named after Frunze (commandant 1924-1925) in 1925; Svechin professor there (Wikipedia "Frunze Military Academy", "Alexander Svechin").
- BUILDING_HZ_JOINT_OPERATIONS_CENTRE: generic description of joint / combined operations centres (no dated claim).
- BUILDING_HZ_ORBITAL_COMMAND, BUILDING_HZ_ORBITAL_TACTICS_SCHOOL: extrapolations (no historical claim beyond orbital mechanics).

Units:
- UNIT_HZ_CONDOTTIERI: lances of three (Mallett 1974); captains named; Machiavelli's criticism (The Prince XII); French invasion 1494.
- UNIT_HZ_LINE_INFANTRY: socket bayonet c. 1700; three ranks; platoon firing; Mollwitz 10 April 1741 (Britannica "Battle of Mollwitz").
- UNIT_HZ_MECHANIZED_CORPS: 11th (Leningrad) and 45th (Ukraine) mechanized corps 1932; tank corps 1938; disbanded 1939; re-formed 1940-41; destroyed 1941; tank and mechanized corps from 1942 (Wikipedia "Mechanised corps (Soviet Union)"; Glantz, generalstab.org essay "Through the furnace of war").

Great people (gp_names_RW.tsv): dates from Britannica / Wikipedia biographies; none in `names_existing_r11.tsv`
(searched: Vegetius, Hawkwood, Sforza, Nassau, Stevin, Scharnhorst, Gneisenau, Clausewitz, Moltke, Svechin,
Triandafillov; present already and therefore NOT used: Sun Tzu, Aeneas Tacticus, Frontinus, Gustavus II Adolphus,
Mikhail Tukhachevsky).

## 5. Re-home (rehome_RW.tsv)

BUILDING_SUN_TZUS_ART_OF_WAR (core World Wonder, Military Training x35) -> Military Treatises: it IS the subject.
`rehome_check.py` cannot judge a round-11 technology; run against TECH_LITERATURE (the treatises' from-technology):
SAFE-LATER, nothing stranded. Military Training (x35) is after the cut-off and unowned in the player's game
(DECISIONS_R11 3). No new building of the same subject is made (the Hall of Strategists is a different thing).
Not proposed: pikemen / mercenary units (on upgrade lines - risky), Mercenaries civic (civics never re-home), The
Pentagon (not the subject of network-centric warfare).

## 6. Doubts

- Validator ERROR: `PROMOTION_HZ_TRADITION_SWORD` unknown (batch NA not staged; the guide says the validator knows
  it). Switch `USE_TRADITION = False` in gen_rw.py only if the coordinator wants a clean run before NA exists.
- All prices provisional (no plan rows). Line Infantry may be hidden at once if Military Drill lands at 66-67.
- The Mechanized Corps comes one column before the Medium Tank (x88 vs x89) and is weaker; the AI will build it
  briefly, then tanks. Intended as a short window, as Early Tank has.
- Quotes from translations (Giles, Marriott, Clarke, Hughes / Bell, Lee); exact English wording follows those
  editions. The Svechin and Cebrowski lines were checked against secondary quotations only (DTIC Glantz study;
  a Taylor and Francis chapter), not the first printing.
- Gattamelata's title: "commander" of Venice's armies (sources differ on "captain-general"); the text says
  "command the armies".

## 7. For other batches

- Promotions (NA / NB): Stratagems (after Frontinus), Hedgehog (pike vs mounted), Volley Fire, Mobilisation Plan,
  Deep Battle, Sensor Fusion, Orbital Mechanics - the scout's list; and PROMOTION_HZ_TRADITION_SWORD (NA).
- Civics (IC Doctrine): Drilled Line, Staff System, Condotta (hire armies for gold), Space Guard.
- Projects (JB): Moscow-Washington Hotline (1963) if Nuclear Strategy is placed (spare).
- Stories (EA-EC): "Kriegsspiel" (a general who wins three war games); the golden spurs of Courtrai; Hawkwood and
  the friars (Sacchetti, Trecentonovelle 181 - wording to be checked).
- Units: the spare techs Air Power Doctrine / Human-Machine Teaming / Nuclear Strategy, if placed, would carry the
  scout's Air Ministry, Bentley Priory, Diefenbunker ideas; Loyal Wingman stays with UR.
