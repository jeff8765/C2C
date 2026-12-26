# Batch MB - units of the Medieval and Renaissance eras (round 8 "Crescendo")

Author: r8-mb, 2026-11-14. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family Units), guide `content\ROUND8_GUIDE.md` section 6 row MB.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_MB_CIV4UnitInfos.xml` | 14 new units (clones of live units + edits) |
| `Modules\Horizons\zDepend_Horizons_MB_CIV4UnitInfos.xml` | 10 sparse merge entries: upgrade edges from live units into the new ones, plus Outrigger -> Longship |
| `Modules\Horizons\Horizons_MB_CIV4ArtDefines_Unit.xml` | 14 art defines (live models, new Type / Button, some fScale) |
| `XML\GameText\Modules\Horizons\Horizons_MB_CIV4GameText.xml` | 42 keys: name, pedia, help per unit |
| `art_MB.tsv` | 14 `icon` requests (unit buttons) |
| `_work\gen_mb.py` | the generator; the table `UNITS` holds every name, number and text |
| `_work\verify_mb.py` | batch checker; also writes `_work\diff_mb.txt` (every leaf that differs from the clone source) |
| `_work\brief.py`, `show.py`, `namecheck.py` | read-only helpers (unit summary, live XML, name collision check) |

Last runs: `hz_validate.py staging\MB` -> `ERRORS: 0   WARNINGS: 0`; `verify_mb.py` -> `0 errors, 2 warnings` (the two
warnings are the two units that end their line on purpose, below).

## What was made

Columns are the live grid columns of `content\r8\tech_tree_r8.tsv` (all technologies live and enabled).

| unit | class / domain | technology (x) | cost | upgrades from -> to | one-line effect |
|---|---|---|---|---|---|
| Grain Barge | TRADE / sea | Civil Service (44) | 240 | (root) -> none | coastal food carrier: +204 food (the Food Train's value) into a city's growth box (MISSION_HURRY_FOOD), used up; human-only |
| Hobelars | MOUNTED | Feudalism (45) | 270 | Mounted Infantry -> Dragoon | light horse, str 11, 30 percent withdrawal, +50 vs archers (clone's) |
| Siege Miners | SIEGE | Surveying (45) | 290 | (root) -> Sappers | str 6, bombard 18 (Trebuchet 16), ignores building defence, no collateral |
| Assarters | WORKER | Crop Rotation (46) | 210 | Worker -> Navvies | worker without draught animals, work rate 240, free Forest Worker I + II, the 64-build pre-industrial list |
| Pontoon Train | WORKER | Leadership (55) | 260 | (root) -> Industrial Era Worker | builds only Road, Paved Road, Fort, at work rate 320; military support |
| Barber-Surgeon | HEALTH_CARE | Battlefield Medicine (56) | 390 | Doctor -> Surgeon | heals people 14/1, animals 10/0, 7 units supported, disease -12 city / -6 plot |
| Mule Train | TRADE | Colonialism (56) | 330 | Supply Train -> Freight | caravan: trade 85, hurry production 330 (Supply Train 60 / 204, Freight 120 / 594); human-only |
| Herring Buss | SEA_WORKER | Mercantilism (58) | 340 | Workboat (Middle Ages) -> Workboat (Modern) | sea worker, work rate 250 (200 / 300 around it), 4 moves |
| Horse Artillery | SIEGE | Cavalry Tactics (59) | 470 | Falconet -> Light Artillery, Rifled Field Gun (MC) | field gun with 2 moves, str 17, 20 percent withdrawal, +50 vs archer / melee / gun (clone's) |
| Navvies | WORKER | Canal Locks (59) | 400 | Assarters -> Industrial Era Worker | work rate 280, free Hill Worker I + II |
| Sappers | SIEGE | Mine Warfare (62) | 515 | Siege Miners -> Light Artillery | str 18, bombard 18 (guns of the era 10-14), city attack +75, no collateral |
| Conestoga Wagon | TRADE | Economics (63) | 450 | Food Train -> Food Freight | food caravan: +380 food (Food Train 204, Food Freight 594); needs horses; human-only |
| Packet Ship | TRADE / sea | Sextant (63) | 420 | Clipper Merchant -> Liberty Merchant, Tramp Steamer (MC) | merchant ship: 5 moves, trade 95 (Clipper 4 / 85, Liberty 5 / 150), 3 per player (clone's cap) |
| Survey Barque | WOODEN_SHIPS / sea | Scientific Expeditions (64) | 470 | Caravel -> Survey Ship (MC) | explorer: 5 moves, str 12, 40 percent withdrawal, carries 2 people units |

Counts: 14 units (4 Medieval, 10 Renaissance); 10 merge entries; 14 art defines; 14 icon requests; 42 text keys.

Brief's "must include" list, row MB: Medieval / Renaissance worker (gap 10) - Assarters, Navvies (and Pontoon Train);
Renaissance caravan (12) - Mule Train, Conestoga Wagon; merchant ship (12) - Packet Ship; siege guns (18) - Horse
Artillery (plus Sappers, Siege Miners); sea explorers (16) - Survey Barque and the merge edge Outrigger -> Longship;
boats of daily life (G37) - Grain Barge, Herring Buss, Packet Ship; sappers and pontoniers (G38) - Siege Miners,
Sappers, Pontoon Train. The 14th slot went to a real 15-column gap of my eras: mounted Mounted Infantry x35 -> Knight
x50 (Hobelars), and the healer gap Doctor x49 -> Surgeon x63 (Barber-Surgeon).

## Merge entries (zDepend file)

Type + `UnitUpgrades` (one new target) + `FormationType` restated as `FORMATION_TYPE_DEFAULT` (engine keeps the live
value). The checker confirms none of the ten live entries has `CivilizationNames`, `ExtraHoverText`,
`iAttackCombatModifier` or `iDefenseCombatModifier` (the generator would copy them if one did). Edges added:
Caravel -> Survey Barque, Clipper Merchant -> Packet Ship, Doctor (UNIT_DR) -> Barber-Surgeon, Falconet -> Horse
Artillery, Food Train (UNIT_FOOD_SUPPLY_TRAIN) -> Conestoga Wagon, Mounted Infantry -> Hobelars, Outrigger ->
Longship (UNIT_HZ_LONGSHIP, batch UA - the brief's sea-explorer wish), Supply Train -> Mule Train, Worker -> Assarters,
Workboat (Middle Ages) -> Herring Buss. All live upgrades of those units stay (lists unite).

## Design decisions (the differences from each clone; full list in `_work\diff_mb.txt`)

* Grain Barge: clone of Carrack Merchant (sea TRADE hull). Trade mission removed, `iBaseFoodChange` added (the Food
  Train's mechanism); the player cap of 3 replaced by `iInstanceCostModifier 15` (Food Train's); coast-only until
  Astronomy (Workboat (Middle Ages) blocks copied); UnitAIs MERCHANT only. Named "Grain Barge", not "River Barge":
  ships cannot sail rivers in this engine, so the unit works the coasts and canals' sea ends.
* Hobelars: clone of Mounted Infantry; numbers only. Upgrades to Dragoon (mounted infantry again), not to Knight.
* Siege Miners: clone of Trebuchet; sub-combat SIEGE_WOODEN removed (no engine), collateral removed (tags + UNITAI_COLLATERAL),
  `bIgnoreBuildingDefense` added (Bombard's tag), art = Siege Engineer figures. Obsolete at Mine Warfare (Sappers).
* Assarters / Navvies / Pontoon Train: clones of Worker (foot figures, no animal gate); Builds = the Work Mule's 64-build
  list (Pontoon Train: Road, Paved Road, Fort only); free worker promotions as the Work Mule / Work Camel carry them
  (Forest Worker / Hill Worker lines qualify on UNITCOMBAT_WORKER, `CIV4PromotionLineInfos.xml`).
* Barber-Surgeon: clone of UNIT_DR (Doctor); heal / support / disease between Doctor and Surgeon; obsolete at Elixirs
  and Tonics (Surgeon's tech).
* Mule Train: clone of Supply Train; sub-combat WHEELED removed; trade and hurry constant raised; art = Work Mule.
* Conestoga Wagon: clone of Food Train; gate changed from the Food Train's castle buildings to the Supply Train's
  Trading Post / Shopping District; `BonusType BONUS_HORSE`; sub-combat WHEELED added; obsolete at Motorized
  Transportation (Food Freight's tech).
* Herring Buss: clone of Workboat (Middle Ages); moves and work rate only. Art = Fluyt at 0.75 scale.
* Horse Artillery: clone of Falconet; sub-combats MOTILITY_FOOT -> MOTILITY_RIDING, SPEED_SLOW -> SPEED_FAST, + MOUNT_HORSE;
  gate Cannon Forge AND Horse Trainer (Dragoon's building gate); `iWithdrawalProb 20` (Light Artillery's value).
* Sappers: clone of Great Bombard; collateral removed, gate Siege Weapons Workshop instead of Cannon Forge, art =
  Grenadier figures (three).
* Packet Ship: clone of Clipper Merchant; sub-combat STEAM_SHIPS (sic, live clipper) -> WOODEN_SHIPS (Carrack's).
* Survey Barque: clone of Caravel; upgrade removed, withdrawal 40 added, cargo 2.

AI: every military unit and both workers keep their clone's UnitAIs. Human-only by design (UnitAIs MERCHANT /
ENGINEER only, as their live peers): Grain Barge, Mule Train, Conestoga Wagon. Merchant ships keep EXPLORE_SEA as the
live ones do.

Costs: between the live neighbours of the same role (checker: dearer than every unit that upgrades into it, cheaper
than its upgrade target). The `median_unit` column of `cost_levels_r8.tsv` is dominated by culture / hero units at
several columns (x45 1240, x56 1760, x62-64 2060-2220); I used the role neighbours instead (minimum column values
220-530 bracket all fourteen).

## Review (r8-rev-units, 2026-11-15): accepted with one fix, applied

* FIX 1: `iBombardRate` of Siege Miners 24 -> 18 and Sappers 28 -> 18 (no live unit from x44 to x80 exceeds 20;
  Trebuchet 16, Artillery 16). Their edge stays in ignoring building defence (Siege Miners) and city attack +75
  (Sappers). Help texts reworded to match.
* Optional note taken: Grain Barge food 240 -> 204, the value of the Food Train at the same column and cost.

## Link pass (coordinator, 2026-11-15)

Three upgrade edges into batch MC's units, written in MB's own entries (existing targets kept): Survey Barque x64 ->
`UNIT_HZ_SURVEY_SHIP` (Oceanography x68, 560); Horse Artillery x59 -> `UNIT_HZ_RIFLED_FIELD_GUN` (Steel x71, 690);
Packet Ship x63 -> `UNIT_HZ_TRAMP_STEAMER` (Screw Propeller x68, 540). verify_mb checks that every staged target sits
at a later live column and costs more. The Survey Barque no longer ends its line; the Grain Barge still does.

## Wishes for other batches / open points

* Batch MA (coordinator's request, 2026-11-14): MA's Classical worker `UNIT_HZ_ROAD_BUILDERS` (Road Building x35, cost
  170, work rate 200, no draught animals) should upgrade into `UNIT_HZ_ASSARTERS` (Crop Rotation x46, cost 210, work
  rate 240, also without animals), the next step of the same line (-> Navvies -> Industrial Era Worker). MA writes that
  edge in its own unit entry; MB writes no merge on another batch's unit.

* Batch MC (Industrial): Survey Barque and Grain Barge END their lines - a steam survey / hydrographic ship and a steam
  cargo or food boat (theme G37 Sternwheeler) could take merge edges from them. Sappers upgrade to Light Artillery (the
  live ATTACK_CITY unit); if MC writes Field Engineers / Tunnelling Company (G38), Sappers -> that unit is the better edge.
  Pontoon Train upgrades to Industrial Era Worker (live); a military engineer of MC would fit better.
* UNVERIFIED (engine read, not seen in game): MISSION_HURRY_FOOD for a SEA unit. `CvUnit::canHurryFood` /
  `CvSelectionGroup` (case MISSION_HURRY_FOOD, `CvSelectionGroup.cpp` 1123, 1803) have no domain test, so a barge in a
  coastal city should show the button; the AI hurry-food code (`CvUnitAI.cpp` 26570) is not used since the barge is
  human-only. Test in game: Grain Barge in an own coastal city -> "hurry food" button.
* UNVERIFIED: whether swapping the Horse Artillery's motility / speed / mount sub-combats changes which promotions it may
  take under the Size Matters / Equipment options (only the ordinary Combat lines were in mind).
* No re-skins and no new models: every define reuses a live model; the 14 buttons are to be painted (`art_MB.tsv`).
* Validator: no error to list (it knew every kind and Type used).

## Sources (every fact in the texts)

All read 2026-11-14 (English Wikipedia unless named otherwise).

* Grain Barge - "Grand Canal (China)": Sui completion 604-609 under Emperor Yang; Ming renovation 1411-1415;
  "121,500 soldiers and officers were needed simply to operate the 11,775 government grain barges" (mid-15th century).
  Medieval European river barges: one general sentence, no names or figures.
* Hobelars - "Hobelar": hobby 12-14 hands; first reference 1296 Ireland; Edward I, 390 in 1302 and 499 in 1303 ("several
  hundred" in the text); scouting, patrols, raids (Lydon); 1319 Berwick 500 of 845 from Cumberland and Westmorland;
  1346 ten pounds of goods; mounted archers replaced them 1335-1350.
* Siege Miners - "Rochester Castle": siege from 11/13 October 1215, letter of 14 October about picks, mine under the
  south-east corner of the keep, letter of 25 November asking for "forty of the fattest pigs of the sort least good for
  eating" (paraphrased in the text, not quoted), surrender 30 November, corner rebuilt as a round tower under Henry III.
* Assarters - "Assart": essarter, total extirpation versus waste, the greatest trespass in a royal forest, assart rents,
  13th-century peak, Cistercians, "ridding" in northern England, Les Essarts place names, Black Death reversal.
* Pontoon Train - "Pontoon bridge": definition; Xerxes 480 BC; Vegetius ("The army always has a number of these boats
  upon carriages"; paraphrased); Parma's bridge of ships over the Scheldt 1584; Worcester 1651, two pontoon bridges over
  Severn and Teme, battle 3 September; Eble's engineers at the Berezina 1812.
* Barber-Surgeon - "Barber surgeon": razors and dexterity, hair to amputation; 1540 union as Company of Barber-Surgeons;
  1745 split. "Ambroise Pare": born 1510, apprenticed to his brother, a barber-surgeon in Paris; egg yolk, rose oil and
  turpentine versus boiling oil; 1545 book on wounds by arquebus and firearms; ligature (1564 treatise); served Henry II,
  Francis II, Charles IX, Henry III.
* Mule Train - "Mule train (transport)": mules carry up to around 90 kg. "Arriero": word and the cork haul of southern
  Spain and Portugal today. "Francis Drake's expedition of 1572-1573": ambush of a treasure mule train near Nombre de
  Dios, April 1573, with Le Testu and Cimarron allies (mule count given as 160 there and 190 elsewhere - left out).
  Camino Real across Panama carrying Peruvian silver to the Caribbean ports: Drake article ("treasure train heading north
  along the Camino Real", Lima train, Panama to Nombre de Dios).
* Herring Buss - "Herring buss": Hoorn c. 1415, last built 1841 Vlaardingen, about 20 m, crews 18-30, gibbing, salting
  and barrelling on board, fleets of 400-500 to Dogger Bank and Shetland, naval escort, 3-4 voyages a season; Tobias
  Gentleman's estimate of 1614 (a thousand busses, 20,000 sailors, end of May) - given in the text as his estimate.
* Horse Artillery - "Horse artillery": Sweden, Thirty Years' War (irregular, Torstensson); Russia early 18th century;
  Frederick the Great's first regular unit 1759; uses (fire support for cavalry, squares, outmanoeuvre foot artillery,
  rearguard).
* Navvies - "Navvy": navigator, navigations, late 18th century; railways from 1830; 250,000 at the apex; Irish workers
  on the Erie Canal by 1818; three deaths per mile; hand tools supplemented with explosives.
* Sappers - "Sapper": saper, saps, zig-zag approaches, Vauban. "Siege of Maastricht (1673)": opened 13 June, three
  parallels, guns in the trenches, tunnels under the hornwork, d'Artagnan killed 25 June, surrender 30 June (about 18
  days), standard method until the early 20th century.
* Conestoga Wagon - "Conestoga wagon": Conestoga River valley; James Logan's purchase 31 December 1717 ("Conestogoe
  Waggon"); curved bed; four to six horses; up to 8 short tons; 1750-1850; flour and iron ore to Philadelphia, return
  loads of lead, gunpowder, rum, salt; canals and railways; the extinct Conestoga horse. White cover on hoops: common
  knowledge of the type (pictured in the article).
* Packet Ship - "Packet boat": mail, passengers, freight on schedule; Black Ball Line from 1 January 1818, monthly
  New York - Liverpool with four ships; packets as the information link of 19th-century commerce. "Left on a fixed day
  whether full or not": the meaning of a scheduled line (general).
* Survey Barque - "HMS Endeavour": Whitby 1764, collier Earl of Pembroke; bought 1768, commissioned 26 May 1768 as His
  Majesty's Bark Endeavour; sailed Plymouth 26 August 1768; transit of Venus 3 June 1769; New Zealand 1769; Australia
  sighted 19 April 1770, Botany Bay 29 April; returned July 1771.

No quotations are used in the texts (two contemporary phrases are paraphrased, see above).
