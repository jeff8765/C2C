# Batch MA (round 8 "Crescendo") - fourteen units of the Prehistoric, Ancient and Classical eras

Author: agent r8-ma, 2026-11-14. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family Units), guide `content\ROUND8_GUIDE.md`
section 6 row MA, facts `content\r8\ENGINE_FACTS_R8_UNITS.md` (sections 1-3, 10, 11.1), model batch `staging\UA`.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_MA_CIV4UnitInfos.xml` | the 14 units (copies of live units + edits) |
| `Modules\Horizons\zDepend_Horizons_MA_CIV4UnitInfos.xml` | 14 sparse merge entries: upgrade edges from live units INTO the MA units |
| `Modules\Horizons\Horizons_MA_CIV4ArtDefines_Unit.xml` | 14 art defines (live models, new buttons, 4 rescaled) |
| `XML\GameText\Modules\Horizons\Horizons_MA_CIV4GameText.xml` | 42 keys: name, `_PEDIA`, `_HELP` per unit |
| `art_MA.tsv` | 14 `icon` requests (`hz_<name>`, button path `Art/Interface/Buttons/Horizons/hz_<name>.dds`) |
| `_work\gen_ma.py` | generator: ONE table `UNITS` holds every name, number, edit and text; writes all files above |
| `_work\verify_ma.py` | checker of the batch's rules (12 rules, listed in its docstring); `-v` prints the line-neighbour table |
| `_work\diff_ma.py` -> `_work\diff_out.txt` | every top-level tag in which a unit differs from its clone source |
| `_work\show.py` | read-only survey helper (prints a live unit / art define) |

Last runs (2026-11-14):
* `python HZ\tools\hz_validate.py HZ\staging\MA` -> `files: 4 (TEXT x1, UnitArtInfo x1, UnitInfo x2) ... ERRORS: 0   WARNINGS: 0`
* `python _work\verify_ma.py` -> `verify_ma: 14 units, 14 merge entries, 14 art defines, 42 text keys -> 0 errors`

No new missions, outcomes, promotions, unit combats, builds or Python. Live units are touched only by the 14 merge
entries, which ADD one upgrade target each (lists are united, ENGINE_FACTS_R8_UNITS 3.2 trap 1).

## Choice of the fourteen (gaps of ENGINE_FACTS_R8_UNITS 2.3 / 2.4 in my eras)

Survey: `content\r8\research\r8-res-units\units_r8.tsv` filtered to live general + pack units at columns 0-55
(Prehistoric 1-18, Ancient 19-32, Classical 33-42 of the woven grid). Must-includes of the guide, and what fills them:

| gap (guide / facts rank) | live edge before | filled by |
|---|---|---|
| Classical camel step (21) | Camel Rider x17 -> Camel Knight x50 (33 columns) | Dromedarius x34 |
| elephant step (21) | Elephant Rider x17 -> War Elephant x50; the pack's Tower Elephant x36 was not reachable by upgrade | Elephant Archers x30 -> Tower Elephant (+ edge Elephant Rider -> Elephant Archers) |
| Classical transport (17) | Galley x22 -> Cog x45 (23) | Horse Transport x34 |
| Classical war galley (17) | Quinquereme x34 / Deceres x35 / Dromon x37 -> Galleass x47 | Corvus Galley x35 (boarding role; the Liburnian was dropped: the Cultures module already has `UNIT_LIBURNA`) |
| early siege (18) | Battering Ram x22 -> Siege Ram x39 (17) | Covered Ram x30 |
| gatherers | Gatherer x2 -> Worker x19 (17) | Wild Harvesters x9 |
| workers (10) | Worker x19 -> Industrial Era Worker x71 for civilizations without draught animals | Road Builders x35 |
| a recon step | Scout x3 -> Guide x23 (20); Explorer x35 -> Adventurer x52 (17) | Trailblazer x11, Bematist x37 |

Further gaps of my eras, chosen for the remaining five places:

| gap | live edge | filled by |
|---|---|---|
| law (9) | Enforcers x9 -> Town Watchmen x28 (19) | Medjay x21 |
| criminals (7) | Rogue x14 -> Burglar x30 (16) | Tomb Robbers x23 (pairs with the Medjay; the AI fights crime, so both sides matter) |
| hunters (15) | Ranger x30 -> Warden x45 (15) | Venator x36 |
| flame (19) | Arsonist x25 -> Ancient Flamethrower x46 (21) | Flame Engine x39 |
| ranged | Composite Bowman x30 -> Longbowman x46 (16) | Cretan Archers x34 |

Dropped: an Ancient horse step (Horseman x17 -> Mounted Infantry x35; the chariots of x23 / x30 already serve the
mounted role in the Ancient era), a Classical caravan (Supply Caravan x25 -> Supply Train x44; the Cultures module has
Myrrh / Resin / Meione caravans of the same idea, and a MERCHANT unit would be human-only).

## The units

Columns are iGridX of `content\r8\tech_tree_r8.tsv`; every technology is live and enabled (round-7 techs
`TECH_HZ_SIGNALING`, `TECH_HZ_GEOGRAPHY` included). Cost / strength: the new unit, then the line neighbours
(from -> to); all between the neighbours (verify_ma rule 5). Column median unit costs (`cost_levels_r8.tsv`): x9 45,
x11 47, x21 85, x23 130, x30 160, x34 260, x35 900 (inflated by culture units), x36 235, x37 245, x39 215 - each unit
is set against its line neighbours of the same role, which is the stronger rule (guide 1.4).

| unit | class | era / tech (x) | role, one-line effect | copy of | cost / str | from -> to |
|---|---|---|---|---|---|---|
| Wild Harvesters | WORKER | Pre / Composite Tools (9) | gatherer step, work rate 125 (Gatherer 100, Worker 150) | Gatherer | 32 / 0 | Gatherer 12 x2 -> Worker 90 x19 |
| Trailblazer | RECON | Pre / Signaling (11) | scout step, Woodsman I free | Scout | 45 / 3 | Scout 15/2 x3 -> Guide 105/4 x23 |
| Medjay | LAW_ENFORCEMENT | Anc / Caste System (21) | police: crime -5 city / -2 plot, investigation 10 | Enforcers | 85 / 4 | Enforcers 40/3 x9 -> Town Watchmen 150/5 x28 |
| Tomb Robbers | CRIMINAL | Anc / Mummification (23) | criminal: crime +14 / +7, espionage 120 | Rogue | 100 / 4 | Rogue 68/4 x14 -> Burglar 155/5 x30 |
| Elephant Archers | MOUNTED | Anc / Bronze Working (30) | shock elephant with first-strike chance | Elephant Rider | 180 / 10 | Elephant Rider 95/8 x17 -> Tower Elephant 235/11 x36 |
| Covered Ram | SIEGE | Anc / Bronze Working (30) | ram, breakdown 28 percent / 5 | Battering Ram | 180 / 4 | Battering Ram 125/4 x22 -> Siege Ram 240/5 x39 |
| Dromedarius | MOUNTED | Cla / Military Training (34) | camel cavalry, +50 vs mounted (clone) | Camel Rider | 210 / 9 | Camel Rider 90/6 x17 -> Camel Knight 320/12 x50 |
| Horse Transport | WOODEN_SHIPS | Cla / Ship Building (34) | transport, cargo 4 | Galley | 200 / 5 | Galley 145/4 x22 -> Cog 280/6 x45 |
| Corvus Galley | WOODEN_SHIPS | Cla / Ancient Machinery (35) | warship, +50 vs wooden ships | Quinquereme | 245 / 7 | Quinquereme 240/7 x34 -> Galleass 360/9 x47 |
| Road Builders | WORKER | Cla / Road Building (35) | worker without animals, work rate 200 | Worker | 170 / 0 | Worker 90 x19 -> Industrial Era Worker 600 x71 |
| Bematist | RECON | Cla / Geography (37) | explorer step, + Sentry | Explorer | 210 / 7 | Explorer 170/6 x35 -> Adventurer 285/9 x52 |
| Venator | HUNTER | Cla / Combat Sports (36) | hunter, animal combat 150 | Ranger | 205 / 6 | Ranger 155/5 x30 -> Warden 265/7 x45 |
| Flame Engine | SIEGE | Cla / Siege Warfare (39) | fire engine, city attack +40 | Ancient Flamethrower | 215 / 8 | Arsonist 125/5 x25 -> Ancient Flamethrower 290/12 x46 |
| Cretan Archers | ARCHER | Cla / Currency (34) | mercenary archers, first strike + chance, upkeep 2 | Composite Bowman | 185 / 6 | Composite Bowman 145/5 x30 -> Longbowman 250/8 x46 |

Era split: Prehistoric 2, Ancient 4, Classical 8. AI: every unit keeps its clone's `UnitAIs` (WORKER, EXPLORE,
PROPERTY_CONTROL / INVESTIGATOR, INFILTRATOR / PILLAGE, ATTACK / COUNTER, ATTACK_CITY, ASSAULT_SEA, ATTACK_SEA,
HUNTER, CITY_DEFENSE ...); none is human-only (verify_ma rule 6). All carry `MAPCATEGORY_EARTH`.

### Upgrade edges

From (merge entries in `zDepend_Horizons_MA_CIV4UnitInfos.xml`): Gatherer -> Wild Harvesters, Scout -> Trailblazer,
Enforcers -> Medjay, Rogue -> Tomb Robbers, Elephant Rider -> Elephant Archers, Battering Ram -> Covered Ram, Camel
Rider -> Dromedarius, Galley -> Horse Transport, Quinquereme (`UNIT_QUINQUEREME2`) -> Corvus Galley, Worker -> Road
Builders, Explorer -> Bematist, Ranger -> Venator, Arsonist -> Flame Engine, Composite Bowman -> Cretan Archers.
Each entry: `Type`, `UnitUpgrades` (one new target, united with the live list), `FormationType` restated as
`FORMATION_TYPE_DEFAULT` (the engine then keeps the live value - OT precedent; Galley, Quinquereme and Battering Ram
are `FORMATION_TYPE_MACHINE` live and stay so). None of the 14 live units has `CivilizationNames`, `ExtraHoverText`,
`iAttackCombatModifier` or `iDefenseCombatModifier` (checked against the full entry plus every live zDepend merge;
the generator would restate them). The Megafauna module's merge on `UNIT_WORKER` (adds Work Mammoth) and ours unite.

To: every MA unit upgrades into ONE live unit (table above). The live units keep their old edges too (a merge cannot
remove one), so a player may still jump Gatherer -> Worker, Scout -> Guide etc.

**Link pass 2026-11-15 (coordinator):** Road Builders upgrade into the live Industrial Era Worker AND into batch MB's
`UNIT_HZ_ASSARTERS` (Medieval worker, Crop Rotation x46, later than x35). verify_ma checks the staged target in
`staging\MB` and its column; `validate_r8.py staging\MA` -> ERRORS 0, WARNINGS 0 (it reads MB, no unknown Type).
Corvus Galley and Horse Transport upgrade into the live Galleass and Cog; if MB adds a Medieval transport or galley
between x45 and x52, MB may add a merge edge from mine.

### Every difference from the clone source (full list in `_work\diff_out.txt`)

Common to all 14: `Type`; `Description` / `Civilopedia` own keys; `Help` added (C2C units have no `<Strategy>`);
`UnitMeshGroups` re-pointed at the unit's own art define in group 0 (button source, `CvUnitInfo::updateArtDefineButton`),
clone's `fMaxSpeed` / `fPadTime` kept; `UnitUpgrades` = the next live step only (Neanderthal-variant upgrades and
`SupersedingUnits` of the base units dropped, as UA did - Neanderthal plumbing belongs to the base units).

* **Wild Harvesters** (Gatherer): tech Gathering -> Composite Tools (sickle = flint blades set in a haft); cost 12 -> 32;
  work rate 100 -> 125; same 21 consumed gathering builds; ObsoleteTech Sedentary Lifestyle kept (= Worker's tech).
* **Trailblazer** (Scout): tech Trails -> Signaling (round-7 tech of trail and fire signals); cost 15 -> 45; str 2 -> 3;
  withdrawal 40/25 -> 45/28; Woodsman I free (moving through forest); ObsoleteTech Writing -> Exploration (= Guide's tech).
* **Medjay** (Enforcers): tech Conduct -> Caste System (a hereditary guard class); cost 40 -> 85; str 3 -> 4; crime
  -4/-2 -> -5/-2 (Watchmen -6/-3); investigation 5 -> 10 (Watchmen 15); enclose / dynamic defence 4 -> 5 (Watchmen 6);
  gate list unchanged (Sentry Post or later police buildings).
* **Tomb Robbers** (Rogue): tech Nocturnalism -> Mummification (rich burials to rob); cost 68 -> 100; crime 12/6 ->
  14/7; espionage points 100 -> 120; base trade 25 -> 30; ObsoleteTech Matchlock -> Locks (= Burglar's tech);
  Civilopedia own key instead of the shared espionage concept page; gate Thieves' Hideout kept.
* **Elephant Archers** (Elephant Rider): tech Animal Riding -> Bronze Working (the Ancient military hub: Chariot,
  Axeman, Composite Bowman, Ranger sit there); cost 95 -> 180; str 8 -> 10; `iChanceFirstStrikes` 1 added (the archers);
  elephant trainer, `BONUS_ELEPHANTS` and the Elephant Domestication AND-tech kept.
* **Covered Ram** (Battering Ram): tech The Wheel -> Bronze Working; cost 125 -> 180; withdrawal 10 -> 15 (the roof);
  breakdown 25/4 -> 28/5 (Siege Ram 30/5); str 4 kept (Siege Ram 5); carpenter gate kept.
* **Dromedarius** (Camel Rider): tech Animal Riding -> Military Training (standing professional armies); cost 90 -> 210;
  str 6 -> 9; upkeep 1 -> 2; `PrereqBonuses` OR Bronze / Iron Wares added (the Mounted Infantry's metal gate; both
  bronze and iron wares exist before x34); camel trainer and `BONUS_CAMEL` kept.
* **Horse Transport** (Galley): tech Sailing -> Ship Building; cost 145 -> 200; str 4 -> 5; cargo 3 -> 4 (Cog 4);
  ocean impassable / seas open with Seafaring kept (Seafaring x31 is before x34, so seas are open from the start).
* **Corvus Galley** (Quinquereme): tech Ship Building -> Ancient Machinery (pole and pulley of the boarding bridge);
  cost 240 -> 245; `UnitCombatMods` +50 vs WOODEN_SHIPS added (boarding); upgrade Deceres -> Galleass (the next line step
  above the Classical galleys).
* **Road Builders** (Worker): tech Sedentary Lifestyle -> Road Building; cost 90 -> 170; work rate 150 -> 200 (animal
  workers 225-260 need animals and trainers; the step is for civilizations without them); full worker build list kept;
  ObsoleteTech Nitroglycerin kept (= Industrial Era Worker's tech); Late art define dropped with the new mesh.
* **Bematist** (Explorer): tech Road Building -> Geography (round-7 tech; Eratosthenes); cost 170 -> 210; str 6 -> 7;
  withdrawal 60/35 -> 62/37 (Adventurer 70/40 per UA notes); Sentry added to the free promotions (sight).
* **Venator** (Ranger): tech Bronze Working -> Combat Sports (the arena); cost 155 -> 205; str 5 -> 6; animal combat
  125 -> 150; pursuit 40 -> 45; ObsoleteTech Feudalism kept (= Warden's tech).
* **Flame Engine** (Ancient Flamethrower): tech Alchemy -> Siege Warfare; cost 290 -> 215; str 12 -> 8; upkeep 3 -> 2;
  city attack 20 -> 40, city defence 20 -> 0 (a siege engine); vs melee / animals +100 -> +50; `BONUS_TAR` (pitch)
  and siege workshop kept; upgrade Flamethrower -> Ancient Flamethrower.
* **Cretan Archers** (Composite Bowman): tech Bronze Working -> Currency (paid mercenaries); cost 145 -> 185; str 5 -> 6;
  upkeep 1 -> 2 (mercenary pay); `iChanceFirstStrikes` 1 added; ObsoleteTech Flintlock kept; Civilopedia own key.

## Art (`Horizons_MA_CIV4ArtDefines_Unit.xml`, `art_MA.tsv`)

Every define is a verbatim copy of a live define with a new Type and Button; the model, KFM, shader and shadow stay
live (all checked by hz_validate against the art catalogue). Sources: Wild Harvesters `WORKER_ANCIENT_MEAST`,
Trailblazer `WANDERER_MEAST` (Harappan scout), Medjay `PEDRO` (hero art, Nubian archer), Tomb Robbers `TRACKER_EGYPTIAN`,
Elephant Archers `ELEPHANT_RIDER_INDIA`, Covered Ram `ASSYRIA_RAM` (scale x0.9: the Siege Ram uses the same model),
Dromedarius `CAMEL_KNIGHT` (x0.95), Horse Transport `WARGALLEY` (x1.1; the War Galley's model), Corvus Galley
`QUINQUEREME` (x1.1; the Quinquereme's model), Road Builders `WORKER_GREEK`, Bematist `GUIDE_GREEK`, Venator
`TRACKER_AFRICAN` (Greco-Roman scout), Flame Engine `ANCIENT_FLAMETHROWER_MEAST`, Cretan Archers `HUNTER_GREEK`.
Most are art-style variants of live units: a player of that style sees the same figure on the live unit.
Never seen in the game for these units: scale and look are untested (cosmetic only).

## Sources of the texts

* Wild Harvesters - Natufian culture, 15,000-11,500 BP, Levant; first sickle blades with sickle gloss; ground-stone
  mortars, storage, round stone houses at Ain Mallaha: Wikipedia "Natufian culture" (fetched 2026-11-14). Bone hafts
  of sickles: standard archaeological description (e.g. the carved bone sickle hafts from Kebara and el-Wad) - from my
  knowledge, the fetched page did not cover hafts; the text only says "a handle of bone or wood".
* Trailblazer - Ammassalik wooden maps: carved by Kunit of Umivik, bought by Gustav Holm in 1885 (8 Feb and 21 Mar),
  now in the Greenland National Museum, Nuuk: Wikipedia "Ammassalik wooden maps" (fetched). "Blaze" = mark cut in bark:
  dictionary sense.
* Medjay - Weni's autobiography under Pepi I; Kamose's war against the Hyksos; New Kingdom police with own captains;
  guarding royal palaces and tombs of Thebes; term disappears after the 20th Dynasty: Wikipedia "Medjay" (fetched).
* Tomb Robbers - Abbott Papyrus: year 16 of Ramesses IX, c. 1100 BC; Paser (east bank) vs Pawero (west bank); tomb of
  Sobekemsaf II found violated: Wikipedia "Abbott Papyrus" (fetched). Papyrus Leopold II: eight men, Amenpanefer
  (Amenpnufer), gold stripped from king and queen, beatings, impalement as the penalty: Wikipedia "Papyrus Leopold II"
  (fetched). The text says "death", not the method.
* Elephant Archers - Darius III's 15 elephants at Gaugamela 331 BC (Arrian, Anabasis 3.8.6) and Porus at the Hydaspes
  326 BC: standard facts, from my knowledge (not fetched); four men per elephant, the driver and three bowmen:
  Strabo, Geography 15.1.52, citing Megasthenes (search 2026-11-14 found the Loeb wording "the driver and three
  bowmen"). "Army of four arms" (chaturanga): standard.
* Covered Ram - Assyrian wheeled rams with roof and turret on the Nimrud reliefs of Ashurnasirpal II (c. 865 BC,
  British Museum) and the Lachish reliefs of Sennacherib (701 BC, British Museum): from my knowledge (British Museum
  collection), not fetched. UNVERIFIED detail: "defenders threw burning torches" (as I remember the Lachish reliefs).
* Dromedarius - Cyrus' camels before Sardis: Herodotus 1.80 (my knowledge); Arab camel riders at Magnesia 190 BC: Livy
  37.40 (my knowledge); Trajan's thousand-strong ala of dromedarii in Syria, dromedarii in Cohors XX Palmyrenorum at
  Dura-Europos: Wikipedia "Dromedarii" (fetched).
* Horse Transport - Darius' order for warships and horse transports: Herodotus 6.48, arriving 6.95 (search 2026-11-14,
  Macaulay translation note); Pericles 430 BC, 100 ships, 4,000 hoplites, 300 cavalry in horse transports "then for the
  first time made out of old galleys": Thucydides 2.56 (Crawley wording, search 2026-11-14); Caesar's eighteen cavalry
  transports driven back by a storm, 55 BC: Caesar, Gallic War 4.22 and 4.28 (search 2026-11-14).
* Corvus Galley - Polybius' description (1.2 m x 10.9 m, beak-shaped spike), Mylae 260 BC under Duilius (30 ships
  captured), Ecnomus 256 BC, not mentioned after, stability debate: Wikipedia "Corvus (boarding device)" (fetched).
  First Punic War from 264 BC: standard.
* Road Builders - Royal Road Sardis-Susa with stations: Herodotus 5.52-53 (my knowledge; length about 2,700 km in
  modern estimates, the text says "more than two thousand"); Via Appia begun 312 BC by Appius Claudius Caecus; Qin
  Straight Road (Zhidao) by Meng Tian from 212 BC, about 700-800 km: standard facts, my knowledge (not fetched).
* Bematist - Amyntas, Baeton, Diognetus, Philonides; accuracy and the odometer hypothesis (Engels); Pliny NH 6.61-62;
  Strabo 11.8.9 following Eratosthenes: Wikipedia "Bematist" (fetched).
* Venator - about 9,000 animals killed at the inaugural games of the Flavian Amphitheatre, AD 80: Wikipedia "Venatio"
  (fetched; Cassius Dio 66.25 / Suetonius, Titus 7). Piazza Armerina "Great Hunt" mosaic, Villa Romana del Casale,
  early 4th century, capture and shipping of animals: my knowledge (UNESCO site), not fetched.
* Flame Engine - Delium 424 BC, the Boeotian engine (beam sawn and hollowed, iron-plated, cauldron of coals, sulphur and
  pitch, bellows, wall of wood and vines set on fire): Thucydides 4.100 (Smith translation via search 2026-11-14). The
  text describes it at museum level, as Thucydides does; no proportions or method beyond his.
* Cretan Archers - Clearchus brought 200 Cretan bowmen to Cyrus the Younger, 401 BC: Xenophon, Anabasis 1.2.9 (search
  2026-11-14; "the Cretans were the most famous archers of antiquity" is the Perseus note on Book 3). Cretans with
  Alexander, the Hellenistic kings and Rome: standard.

No quotations are used (no `_QUOTE` keys for units).

## Not sure / for the reviewer

1. **Tomb Robbers** is a criminal unit about a real crime; written as a museum label (what the papyri record). If the
   coordinator prefers no crime units in a historical batch, swap it for the Ancient horse step.
2. **Elephant Archers at Bronze Working** shares the column with the Covered Ram, Chariot, Composite Bowman and Ranger;
   the history of war elephants before the Greek accounts is thin, and the text says so.
3. **Corvus Galley** is close to the live Quinquereme (x34) and Deceres (x35) in column; its role is the +50 against
   wooden ships, not a new column.
4. **Bematist** sits two columns after the Explorer (x35 -> x37); the gap it fills is Explorer -> Adventurer (x52).
5. **Road Builders vs animal workers**: 200 work at 170 hammers is worse per hammer than a Work Mule (250 / 150), so the
   AI should prefer animals where it has them (ENGINE_FACTS 10.2 "built too much"); untested.
6. **Medjay art** is the hero define of Pedro (a Nubian archer); a law unit with an archer animation set is cosmetic.
7. Untested in game (no launch allowed): models at new scale, upgrade buttons from the live units, AI training.
