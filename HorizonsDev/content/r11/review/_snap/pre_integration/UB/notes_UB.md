# Batch UB (round 11 "Grandeur") - unit lines, Ancient to Medieval

Author r11-ub, 2026-11-28. Plan: `content\r11\units\UNITS_PLAN_R11.tsv` rows `batch` = UB (21 slots), with
`UNITS_BRIEF_NOTES_R11.md`, `LINES_R11.md` and DECISIONS_R11 7. Generator `_work\gen_ub.py` (ONE table: every name,
number and text); XML is never edited by hand. All 21 planned slots are written; none dropped. Same author, same
method: batch UC (`staging\UC`, its own generator); the one cross-batch edge is Epibatai -> Sea Soldiers.

Files: `Modules\Horizons\Horizons_UB_CIV4UnitInfos.xml` (21 units), `Horizons_UB_CIV4ArtDefines_Unit.xml` (21 defines),
`zDepend_Horizons_UB_CIV4UnitInfos.xml` (24 merge entries = upgrade edges from live units),
`XML\GameText\Modules\Horizons\Horizons_UB_CIV4GameText.xml` (44 keys: 21 names + 21 pedias + 2 Help), `art_UB.tsv`
(21 icons). Tools in `_work` (the UR helpers copied under `_ub` names, then extended): `livexml_ub.py` (live units as the
game merges them), `cols_ub.py` (one technology grid), `gen_ub.py`, `diff_ub.py` -> `diff_ub.txt`, `role_scan_ub.py` ->
`role_scan_ub.txt`, `verify_ub.py`, `peek_ub.py`, `tags_ub.py`, `units_UB.tsv` (generated summary), `factcheck_UB.md`.

## 1. The list (names through `tools\names_r11.py --mine UB ...` first, `--batch UB` at the end: 0 clashes)

Columns are on the ROUND-11 grid (`content\r11\weave\grid_after.tsv`, as UR does); live 1-24 are unchanged.

| slot | Type | name | kind | technology (x, round-11 grid) | upgrades from -> to |
|---|---|---|---|---|---|
| UB01 | UNIT_HZ_CORVEE_LABOURERS | Corvee Labourers | worker | TECH_HZ_CENSUS (33) | Worker -> Industrial Era Worker |
| UB02 | UNIT_HZ_VELITES | Velites | thrown | TECH_HZ_CENSUS (33; review: was Military Training x36, window 5) | Javelineer -> Skirmisher |
| UB03 | UNIT_HZ_KORYNEPHOROI | Korynephoroi | melee (mace) | TECH_ARISTOCRACY (36) | Maceman -> Flailman |
| UB04 | UNIT_HZ_LEGIONARY | Legionary | melee (sword) | TECH_CONSTRUCTION (38; review: was Citizenship x42, window 6) | Light Swordsman -> Swordsman |
| UB05 | ~~UNIT_HZ_HUSCARLS~~ | DROPPED in review | melee (axe) | was TECH_VASSALAGE (48), window 5 | duplicate of the live culture unit UNIT_HUSKARL |
| UB06 | UNIT_HZ_ALMOGAVARS | Almogavars | thrown | TECH_FEUDALISM (49) | Skirmisher -> Musketman |
| UB07 | UNIT_HZ_FIRE_POT_THROWERS | Fire-Pot Throwers | thrown (grenade) | **TECH_HZ_FIRE_LANCES (51)**, draft tech adopted (live fallback TECH_ALCHEMY) | Arsonist -> Grenadier |
| UB08 | UNIT_HZ_FIRE_LANCERS | Fire Lancers | early gunpowder | **TECH_HZ_FIRE_LANCES (51)**, adopted | Ancient Rocketeer -> Arquebusier |
| UB09 | UNIT_HZ_THUNDERCLAP_TREBUCHET | Thunderclap Trebuchet | siege | **TECH_HZ_FIRE_LANCES (51)**, adopted | Trebuchet, Siege Ram, Siege Tower, Hunnic Siege Tower -> Bombard |
| UB10 | UNIT_HZ_FRUMENTARII | Frumentarii | spy (human only) | TECH_HZ_SPYCRAFT (42) | Spy -> Barid Officers |
| UB11 | UNIT_HZ_BARID_OFFICERS | Barid Officers | spy (human only) | TECH_HZ_MERCHANT_INNS (52) | Frumentarii -> Intelligencer |
| UB12 | UNIT_HZ_HIPPIATROI | Hippiatroi | veterinary | TECH_ANCIENT_MEDICINE (39) | Veterinarian -> Horse Leeches |
| UB13 | UNIT_HZ_HORSE_LEECHES | Horse Leeches | veterinary | TECH_HZ_HORSE_COLLAR (49) | Hippiatroi -> Field Veterinarian |
| UB14 | UNIT_HZ_INGENIATORS | Ingeniators | repair | TECH_MACHINERY (43; review: was Engineering x48, window 6) | Siege Engineer -> Gear Mechanic |
| UB15 | UNIT_HZ_VIGILES | Vigiles | law enforcement | TECH_SANITATION (43; review: was Fire Brigades x48, window 7) | Patrols -> Guard |
| UB16 | UNIT_HZ_BORDER_REIVERS | Border Reivers | mounted ruffian | TECH_FEUDALISM (49) | Bandit Rider -> Highwayman |
| UB17 | UNIT_HZ_KHABIR_GUIDES | Caravan Guides (review: was Khabir Guides) | recon | TECH_WEATHER_LORE (43; review: was Surveying x49, window 7) | Explorer, Bematist, Pack Mule -> Adventurer |
| UB18 | UNIT_HZ_GHULAMS | Ghulams | mounted archer | TECH_CIVIL_SERVICE (48) | Horse Archer, Horse Crossbowman -> Cuirassier |
| UB19 | UNIT_HZ_EPIBATAI | Epibatai | marine infantry | TECH_SHIP_BUILDING (36) | - -> Sea Soldiers (batch UC) |
| UB20 | UNIT_HZ_MIDWIVES | Midwives | medic (city health) | TECH_HZ_SURGERY (28); TECH_HZ_MIDWIFERY (x43) NOT adopted: it lies after the target's x39 | - -> Apothecary |
| UB21 | UNIT_HZ_FALCONERS | Falconers | hunter | TECH_FALCONRY (27) | Hunter, Houndsman -> Venator |

Counts by era of the technology: Ancient 3 (Corvee, Midwives, Falconers), Classical 6 (Velites, Korynephoroi, Legionary,
Frumentarii, Hippiatroi, Epibatai), Medieval 12. Kinds: melee 3, thrown 3, gunpowder / siege 2, mounted 2, spies 2,
veterinary 2, repair 1, law 1, recon 1, worker 1, marine 1, medic 1, hunter 1.

Near names (none exact): Corvee Labourers ~ civic "Corvee Labor"; Fire Lancers ~ the round-11 technology "Fire Lances"
(the unit sits AT it); Falconers ~ the live building "Falconer" (singular, another kind; the plan's name kept).

## 2. Method, and every difference from the clone (`_work\diff_ub.txt` prints them; justified here)

Each unit = deep copy of the plan's `clone` AS MERGED IN THE GAME (`livexml_ub.py`), with these common edits on all 21:
Type; Description / Civilopedia keys; `MapCategoryTypes` = `MAPCATEGORY_EARTH` (all clones had it); `UnitUpgrades` = the
plan's `upgrades_to`; `ObsoleteTech` = the technology of the first upgrade target (pack convention); `PrereqTech` (7.2);
`iCost`, `iCombat` per section 3; `iPower` scaled by new / old strength; `Capture` pointing at the clone re-pointed at the
new unit (Worker, Trebuchet); `UnitMeshGroups` = the art donor's groups with group 0's early art = the unit's own define
(the button; Late / Middle tags of group 0 dropped - Worker, Spy). Clone `TechTypes` kept (Bandit Rider's Animal Riding,
earlier). Role union (brief notes 1.2): every `UnitAIs` entry of every live source is added. Per unit:

- **Corvee Labourers**: `iWorkRate` 150 -> 200 (Worker 150, Industrial Era Worker 300); every build of the Worker.
- **Velites**: + COUNTER, RESERVE, CITY_COUNTER of the Javelineer.
- **Korynephoroi**: `PrereqBonuses` bronze or iron wares (its target the Flailman's; copper dropped).
- **Legionary**: iron wares as `BonusType` (the Swordsman's gate; the clone's copper / bronze / iron OR list and its
  production bonuses for them dropped); model of the Praetorian (plan).
- **Huscarls**: + ATTACK_CITY, PILLAGE of the Axeman; model of the Viking Berserker (plan).
- **Almogavars**: `PrereqBonuses` iron wares only; `iWithdrawalProb` 15 -> 20 (light, fast troops).
- **Fire-Pot Throwers**: `BonusType` sulphur instead of the seven lamp-oil resources (gunpowder bombs; sulphur is the
  Grenadier's gate); `iBombardRate` 3 -> 4, `iCollateralDamage` 6 -> 7 (between Arsonist and Grenadier); `iPower` 24 (set:
  scaled it would be 40, near the Grenadier's 43). Arsonist's other targets (flamethrowers) not taken: only the plan's.
- **Fire Lancers**: `DefaultUnitAI` ATTACK_CITY -> ATTACK (the plan: the ATTACK sibling of the Ancient Hand Cannon).
- **Thunderclap Trebuchet**: `BonusType` sulphur (gunpowder bombs; a gate of its target the Bombard); sources' AIs are
  already in the clone. Bombard 16 kept (the Bombard has 10: a cut below 0.6 x would be a lost role).
- **Frumentarii / Barid Officers**: `Help` added (human-only spies, brief notes 1.8). Barid: `bInvestigate` 1 (its target,
  the Intelligencer, investigates).
- **Hippiatroi / Horse Leeches**: heal values and disease manipulators between the Veterinarian (animals 9/0, people 4,
  disease -4/-2) and the Field Veterinarian (13/1, 6, -6/-3): Hippiatroi 10/0, 5, -5/-2; Horse Leeches 11/1, 5, -5/-3 and
  `iMoves` 2 (a riding farrier; the Field Veterinarian has 3). Gates as the Veterinarian.
- **Ingeniators**: heals mechanical units 11/0 (Siege Engineer 9/0, Gear Mechanic 13/1; the clone's aircraft repair
  dropped - Medieval); `iNumHealSupport` 6 -> 5; gates of its source the Siege Engineer (Siege Weapons Workshop, tools)
  instead of the Gear Mechanic's watchmaker / steel.
- **Vigiles**: `PrereqOrBuildings` of its source the Patrols (adds the Town Patrol); `iInvestigation` 22 and crime
  -9/-4 (Patrols 20, -8/-4; Guard 25, -10/-5). No fire effect: no live unit manipulates flammability (searched).
- **Border Reivers**: numbers only. **Khabir Guides**: + the Bematist's / Pack Mule's AIs (all in the clone already),
  `iWithdrawalProb` 60 -> 65 (Bematist 62, Adventurer 70).
- **Ghulams**: + COUNTER of the Horse Crossbowman; `PrereqBonuses` iron wares (armoured horsemen).
- **Epibatai**: `FreePromotions` PROMOTION_AMPHIBIOUS (the Marine's; brief notes, marine line).
- **Midwives**: heals people 5/0 only (Medicine Man 7/0 + animals 4/0: less battlefield healing), disease -7/-3
  (Medicine Man -6/-3, Apothecary -8/-4: more city health). Gates as the Medicine Man.
- **Falconers**: numbers only; the Ranger's hunting sight I-II kept.

Art: every define is a copy of the donor's live define, new Type, Button `Art/Interface/Buttons/Horizons/hz_<name>.dds`
and `fScale` = donor x factor 0.95-1.08 (per unit in `gen_ub.py`, result in `units_UB.tsv`). No re-skins. Donors as the
plan; Fire Lancers share the Ancient Hand Cannon's model at 0.95 x.

## 3. Numbers

Strength and cost are the plan's `strength_note`, except where `verify_ub.py`'s rule (no unit more than 5 percent
stronger per hammer than its best line neighbour; a target stronger than its source) required a change:

| unit | plan | staged | why |
|---|---|---|---|
| Legionary | s9 c205 | s9 c210 | 0.0439 per hammer above 1.05 x the Swordsman's 0.0417 |
| Midwives | s3 c120 | s3 c140 | 0.025 above 1.05 x the Apothecary's 0.0227 (c140 = the Medicine Man's 138 two columns later) |
| Falconers | s4 c135 | s5 c150 | s4 would be no stronger than its source, the Houndsman (s4) |

The generator prints the live median cost of generic land units within two columns (`units_UB.tsv` `median_cost`):
fighting units sit at 0.85-1.25 x of it; the civilians (Corvee 140 vs 205, spies, vets) below, as their live lines are.
Upkeep, asset and XP values: the clone's.

## 4. Sources (every historical claim of the pedias; the web check of 2026-11-28 is in `_work\factcheck_UB.md`)

Web check = plain-text extracts of English Wikipedia fetched directly (scratch tool, 47 pages). "From memory" = standard
reference fact not re-checked on the web.

- `UNIT_HZ_CORVEE_LABOURERS`: Giza workers' town with bakeries, breweries, cemetery (Lehner) and rotating crews (Herodotus'
  three-month shifts; modern 20,000-30,000 workers) - web (Wikipedia "Giza pyramid complex"); Shuihudi Qin texts
  excavated December 1975, Yunmeng, statutes on corvee labour (Yaolu) - web ("Shuihudi Qin bamboo texts"); Inca mit'a -
  web ("Corvee"). 26th century BC for Khufu's pyramid: from memory.
- `UNIT_HZ_VELITES`: Polybius 6.21-22 (equipment, wolf skins) and Livy 26.4 (Capua 211 BC) - web ("Velites": parma 90 cm,
  bending tips, wolf skins, created at Capua 211 BC, disbanded with the Marian reforms); riding behind the cavalry: Livy
  26.4, from memory.
- `UNIT_HZ_KORYNEPHOROI`: Herodotus 1.59 (Peisistratos, mules, club-bearers, Acropolis, c. 561 BC) - web ("Peisistratos");
  three periods of rule - web; Iliad 7.136-150 (Areithous the club-man, iron mace) - from memory.
- `UNIT_HZ_LEGIONARY`: Marius 107 BC and the capite censi (Sallust, Jugurtha 86), ten cohorts, pilum / gladius / scutum,
  "Marius' mules" (Plutarch, Marius 13; Festus), service 16 then 20 years under Augustus (Cassius Dio 54.25, 55.23) -
  from memory, standard.
- `UNIT_HZ_HUSCARLS`: housecarls of Cnut in England, under Harold at Hastings - web ("Huscarl"); Stamford Bridge 25
  September and Hastings 14 October 1066, the Dane axe felling a horse in the Bayeux Tapestry - from memory, standard.
- `UNIT_HZ_ALMOGAVARS`: Desclot's description (tunic, leather leggings, sandals, javelins, two days without food, herbs),
  Peter III after the Vespers 1282, Caltabellotta 1302, Muntaner - web ("Almogavars").
- `UNIT_HZ_FIRE_POT_THROWERS`: Leo VI's Tactica describing grenades of Greek fire - web ("Greek fire"); Wujing Zongyao
  1044 bombs - web ("Thunder crash bomb"); Japanese scroll after the Mongol invasions 1274-1281 showing a bomb - web
  (same). The paper to clay to iron sequence - web ("soft to hard casings").
- `UNIT_HZ_FIRE_LANCERS`: earliest evidence 950; De'an 1132, Chen Gui, rebels of Li Heng, sky bridges, lances held by two
  men - web ("Fire lance", "Siege of De'an"); the Dunhuang banner (Musee Guimet, demons of Mara) and the Heilongjiang
  hand-gun of about 1288 - from memory (standard: Needham, Science and Civilisation in China V.7).
- `UNIT_HZ_THUNDERCLAP_TREBUCHET`: Wujing Zongyao thunderclap bomb, Kaifeng 1126 at night, zhentianlei iron casing, heard
  a hundred li (thirty miles), cowhide screens of the sappers pierced - web ("Thunder crash bomb", quoting the History of
  Jin). Traction trebuchet crews - from memory.
- `UNIT_HZ_FRUMENTARII`: castra peregrina on the Caelian, princeps peregrinorum, disbanded under Diocletian, replaced by
  the agentes in rebus - web ("Frumentarii"); Historia Augusta, Hadrian 11.4 and Aurelius Victor 39.44 - from memory.
- `UNIT_HZ_BARID_OFFICERS`: Umayyad origin (Mu'awiya), reports on governors, judges, prices, treasury to the central
  diwan, Ibn Khurradadhbih's 930 stations, Baybars' Mamluk barid - web ("Barid"); Ibn Khurradadhbih as a director of
  posts and his Book of Roads and Kingdoms, the pigeons of the Mamluk post - from memory.
- `UNIT_HZ_HIPPIATROI`: Hippiatrica compiled probably in the 5th-6th century by an unknown editor, additions in the 10th,
  22 manuscripts, authors Apsyrtus, Eumelus, Hierocles, Theomnestus, Pelagonius, literary forms incl. charms - web
  ("Hippiatrica"). Apsyrtus' service on the Danube in the 4th century and his letters - from memory (the web page fetched
  for "Apsyrtus" was the mythological figure).
- `UNIT_HZ_HORSE_LEECHES`: Giordano Ruffo / Jordanus Ruffus of Calabria in Frederick II's service, De medicina equorum,
  about 173 manuscripts, translations into Italian, Latin, French, German, Catalan, Galician, Occitan, Hebrew - web
  ("Jordanus Ruffus"); London farriers organised 1356 - web ("Worshipful Company of Farriers"). "Leech" = healer - from
  memory (OED).
- `UNIT_HZ_INGENIATORS`: Master James of St George from Savoy, Conwy and Harlech begun 1283, Beaumaris 1295 - web ("James
  of St George"); Maurice the Engineer built the keep of Dover - web ("Dover Castle"); his date (1180s), Ailnoth in the
  Pipe Rolls of Henry II, Villard de Honnecourt's trebuchet (c. 1230) - from memory.
- `UNIT_HZ_VIGILES`: AD 6, seven cohorts each covering two of fourteen regions, freedmen, equestrian prefect, 1,000 men
  per cohort, pumps (siphonarii), quilts (centones) soaked in water, excubitoria - web ("Vigiles"); the excubitorium of
  the 7th cohort in Trastevere with graffiti (found 1866) - from memory.
- `UNIT_HZ_BORDER_REIVERS`: blackmail, truce days, Wardens of the Marches, the Grahams - web ("Border reivers"); the
  families, jacks and steel bonnets, 1603 and the pacification - from memory, standard (G. M. Fraser, The Steel Bonnets).
- `UNIT_HZ_KHABIR_GUIDES`: Sijilmasa February 1352, Taghaza, the Masufa scout sent ahead to Oualata to bring water four
  days out - web ("Ibn Battuta"); the words khabir and takshif and "if the takshif dies the caravan is lost" - from
  memory (the Rihla, tr. Gibb / Hamdun and King).
- `UNIT_HZ_GHULAMS`: al-Mu'tasim, riots of 836 and the move to Samarra, kingmakers of the 860s, Samanids, Ghaznavids,
  Seljuks - web ("Ghilman"); Safavid ghulams and the Mamluks - from memory.
- `UNIT_HZ_EPIBATAI`: 10-20 epibatai per trireme, the Chians' 40 at Lade (Herodotus 6.15), ramming tactics - web
  ("Trireme"); the Troizen stone ("Decree of Themistocles") - web; its figure of ten marines and four archers per ship
  and Thucydides 6.43 (700 thetes as epibatai, 415 BC) - from memory, UNVERIFIED on the web.
- `UNIT_HZ_MIDWIVES`: Kahun Gynaecological Papyrus c. 1825 BC, oldest known Egyptian medical text - web; Soranus at
  Alexandria and Rome under Trajan and Hadrian - web ("Soranus of Ephesus"); Exodus 1.15-21 (Shiphrah and Puah), Plato,
  Theaetetus 149a (Phaenarete), Soranus' qualities of the midwife (Gynaecology 1.3) - from memory.
- `UNIT_HZ_FALCONERS`: De arte venandi cum avibus written in the 1240s, Frederick's own observations against
  Aristotle - web; UNESCO intangible heritage 2010 - from memory.

## 5. Gates of every new upgrade edge (DECISIONS_R11 7.4; `_work\role_scan_ub.txt` lists all 45 edges)

23 edges: the target has no gate the source lacks. 22 edges: the target needs something its source does not; there the
source simply stays trainable longer (later or never hidden), never earlier - acceptable in each case:
- New resource gates of round-11 units (the source keeps training where the resource is missing): Javelineer -> Velites
  (copper or iron, the Javelineer also takes bronze), Maceman -> Korynephoroi (bronze or iron), Light Swordsman ->
  Legionary and Axeman -> Huscarls (iron), Skirmisher -> Almogavars and Horse Archer -> Ghulams (iron), Arsonist ->
  Fire-Pot Throwers, Trebuchet / Siege Ram / Siege Tower / Hunnic Siege Tower -> Thunderclap Trebuchet (sulphur).
- Gates of the live targets (the live line already has them): Midwives -> Apothecary (soap, scrolls, apothecary shop),
  Ingeniators -> Gear Mechanic (steel, tools, watchmaker), Vigiles -> Guard (guard house list without the Town Patrol),
  Horse Leeches -> Field Veterinarian (drugs, horse trainer, field hospital), Khabir Guides -> Adventurer (horse, horse
  trainer), Border Reivers -> Highwayman (firearms, hideout), Ghulams -> Cuirassier, Almogavars -> Musketman, Fire
  Lancers -> Arquebusier (sulphur / firearms), Thunderclap Trebuchet -> Bombard (cannon forge, iron, sulphur), Epibatai
  -> Sea Soldiers (sulphur, firearms - the Musketman's).
The reverse (a source with gates its new target lacks, which hides the source where it could still train) does not
occur on any new edge.

## 6. Checks (last run 2026-11-28, after UC was staged)

- `python tools\names_r11.py --batch UB`: 21 entries, 0 clashes.
- `python tools\validate_r11.py staging\UB`: `ERRORS: 0  WARNINGS: 0` (24 R11-CUT exemptions X4: merge entries that only
  add an upgrade edge). Before UC was staged the one error was the unknown `UNIT_HZ_SEA_SOLDIERS` (Epibatai's target):
  validate UB only together with or after UC.
- `python _work\role_scan_ub.py`: `RESULT: 45 edges, 0 with a role lost, 0 with a target not later, 0 hidden-line
  faults`; 6 losses inherited from the live line (Velites -> Skirmisher COUNTER, Korynephoroi -> Flailman CITY_DEFENSE,
  Huscarls -> Heavy Axeman ATTACK_CITY, Almogavars -> Musketman ATTACK_CITY, Fire Lancers -> Arquebusier ATTACK_CITY,
  Ghulams -> Cuirassier COUNTER: the live source loses the same at the same target). All 24 merged live sources keep
  their live targets and hide at the same column as before (no line end gets its first target in UB).
- `python _work\verify_ub.py`: `VERIFY UB: 0 errors, 0 warnings`.

## 7. Open / unsure

1. **Columns** are the architect's working grid (`weave\grid_after.tsv`); `TECH_PLAN_R11.final` does not exist yet. The
   three Fire Lances units depend on TECH_HZ_FIRE_LANCES staying in the plan between x41-48 and x62; re-run `gen_ub.py`
   after the plan is final (the 7.2 test is re-done at every run).
2. Merge entries into PACK units (Bematist MA, Hunnic Siege Tower MU, Houndsman UA): mechanism as UR's (zDepend sorts
   after `Horizons_*`), UNVERIFIED in the game.
3. Velites are trainable only from x36 to x41 (Skirmisher) - a short life, but the gap they fill is that short on the
   round-11 grid. Legionary x42-48 likewise.
4. Fire Lancers sit one column after the Ancient Hand Cannon (Alchemy x50) and are slightly weaker (s11 vs s12): an
   ATTACK sibling, as planned, not a stronger step.
5. Facts marked "from memory" in section 4 were not re-checked on the web; `_work\factcheck_UB.md` lists what was.

## 8. For other batches

- NB promotions: Shield Wall (Huscarls), Testudo / Pilum Volley (Legionary, Velites), Horse Care (Hippiatroi, Horse
  Leeches), Desert Navigation (Khabir Guides), Boarding Action (Epibatai) - as the units brief notes 6 already lists.
- A Roman "Watch-House of the Seventh Cohort" or a wonder for the Vigiles would suit a Classical wonder batch (PF).

## 9. Review (r11-rev-u1, 2026-11-28)

Reviewed and changed through gen_ub.py; details, sources and open items in _work\review_UB.md (it supersedes the
"from memory" lines of section 4 for every claim it names). In short: Huscarls dropped (window 5 columns, and the live
culture unit UNIT_HUSKARL "Huskarl" is the same subject); Velites, Legionary, Ingeniators, Vigiles and the Khabir Guides
re-timed to live technologies so that each stays trainable for at least 8 columns (DECISIONS_R11 10, general rule);
the Khabir Guides are displayed as "Caravan Guides" (the word khabir could not be confirmed; Type and art id kept);
19 pedias rewritten where the fetched sources did not carry a claim; ole_scan_ub.py now reports windows under 8
columns and erify_ub.py fails on them.
