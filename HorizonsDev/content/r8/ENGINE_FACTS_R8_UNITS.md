# Round 8 - engine facts: units and promotions (research agent r8-res-units, 2026-11-14)

`MOD` = mod root, `HZ` = `MOD\HorizonsDev`, `SRC` = `HZ\engine\c2c\Sources` (line numbers of this build), `R` =
`HZ\content\r8\research\r8-res-units\` (my scripts and tables; all read-only, re-runnable). Nothing was run in the game.
Labels: **READ** = seen in the DLL source or live XML (cited), **RUN** = seen in an earlier real game run (notes file
cited), **GUESS** = inference, not verified. Numbers come from `R\units_survey.py` (-> `units_r8.tsv`,
`survey_summary.txt`), `R\chains.py` (-> `chains_r8.txt`), `R\promo_survey.py` (-> `promo_summary.txt`,
`promos_r8.tsv`), `R\art_survey.py` (-> `art_summary.txt`), `R\variants.py`, `R\reskin\*.py`. All parse the live core +
MLF-enabled module files with comments stripped and module merges applied (the loader model of `HZ\survey\c2c_model.py`).

## 1. Verdict

| # | question | SAFE | RISKY | IMPOSSIBLE without DLL |
|---|---|---|---|---|
| 1 | inventory / gaps | - | 2,053 unit Types; 560 live general+pack units; the Stellar era has ONE buildable combat unit of the mod (Attack Ship) + 2 pack units; Earth lines all stop at Transhuman x129-134 | - |
| 2 | adding units | clone-a-live-entry pattern of batches UA / UN / QP / OU / AX (16+8+9+5+6 units installed, RUN); module file `Horizons_<B>_CIV4UnitInfos.xml`; merge entries may ADD upgrades / free promotions / gates to live units (lists are united) | merge entries must restate `FormationType` (+4 more tags); a unit without `MapCategoryTypes` goes everywhere (Earth tank on Mars) | removing a list item from a live unit by a sparse merge (only `bForceOverwrite` with the whole entry restated) |
| 3 | unit art | new art define reusing any live NIF/KFM, own `fScale`, own button (proven); re-skin = copy a live .nif, byte-patch its texture name, ship a new .dds (offline proof done, see 4.3) | re-skin look and team-colour alpha untested in game; 3,805 unit NIFs live only inside FPKs (extract first) | new animated (skinned) models - no tool |
| 4 | promotions | new `PROMOTION_HZ_*` and `PROMOTIONLINE_HZ_*` in module files (live precedent: Thunderbrd module, 98 promotions); saves store promotions BY TYPE STRING, adding is save-safe; building / unit / trait / outcome / event / Python grants all exist | AI picks only by the effects its 2,500-line value function knows - a promotion with exotic effects only is never chosen; a line's own `OnGameOptions` is NOT enforced (DLL bug) | - |
| 5 | unit combats | new `UNITCOMBAT_HZ_*` in a module `*_CIV4UnitCombatInfos.xml` (Cultures module adds 338); save-safe (by type string) | the validator does not know UnitCombatInfo / PromotionLineInfo / HeritageInfo yet | new UnitAI types (fixed C++ enum) |
| 6 | unique / culture units | the C2C mechanism = culture wonder -> free culture BONUS -> units gated by `BonusType` (tradeable!) | a true civ-unique unit: per civ a free "national" building (civilization `FreeBuildings`) spread to all cities, unit gated on it - mirrors the live Neanderthal / regional C_N/C_AC pattern; old saves never get it | a Python/heritage route (no `setHeritage` in Python) |
| 7 | great people | new names (proven, PJ/AG/SG merge entries); a new GP unit fed by building `GreatPeopleUnitType` | a new GP type needs its own AI (UnitAI values are fixed) - the AI gets it and only uses generic GP actions | a new great-person UnitAI |
| 8 | special roles | property units (crime, disease, education...), healers, hunters, caravans, troupes, workers - each has a live template | property units only drive the AI for `bSourceDrain` properties | - |
| 9 | AI | AI trains a unit for a UnitAI only if domain, capability, `UnitAIs` list and no `NotUnitAIs` all agree (section 10) | MERCHANT / ENGINEER / GENERAL / PROPHET / SPY... UnitAIs are never valued > 0 for training: such units are human-only | - |

Headline for the designer: the mod has plenty of ancient-to-atomic units but **no new Earth military after Transhuman
x134 and almost no space military at all** (Stellar era: Attack Ship x138; pack: Patrol Corvette x131, Assault Lander
x129, Swarm Guardian x140). Three P2K units are tied to `MAPCATEGORY_GALACTIC`, a category the Sol map does not have:
they can never be trained (Worldship Defender, Bracewell Probe, Interstellar Invader). **No promotion line of the mod
touches space units' situation** (no space-terrain promotions). Seven rounds added zero promotions.

## 2. Q1 - Inventory of live units

### 2.1 Totals (READ, `R\survey_summary.txt`)

2,053 merged UnitInfo Types in 30 files (core `XML\Units\*` 10 files; modules LaraCroft, Megafauna (+zDepend), Cultures
(Cultural, Heroes), Pepper2000, AnimalPlacing, Horizons 5 + 8 zDepend). Status per kind:

| kind (file / role) | live | unbuildable (`iCost` -1) | dead (disabled tech / TECH_DUMMY) | no tech (religion / corporation gated) |
|---|---|---|---|---|
| general (core + P2K + Lara Croft) | 516 | 70 | 20 | 56 |
| pack (Horizons) | 44 | 0 | 0 | 0 |
| culture (Cultures_Cultural) | 404 | - | - | - |
| hero (Cultures_Heroes) | 404 | - | - | - |
| subdued / tamed animals | 43 | 217 | - | - |
| animals (wild, Megafauna) | 47 | 198 | - | - |
| Neanderthal | 32 | 2 | - | - |

"No tech" general units: 29 religion missionaries, 23 corporation executives, Ancestral Band, Brute, Stone Thrower,
Entranced Worker - all live (gated by religion / corporation / start). Unbuildable general: 12 great people, 8
Warlord "S" variants, 7 Master hunters, 29 space-mission rewards, captives, militia, treasure (granted, not trained).

**Live general + pack units per era of their tech** (era column ranges of the woven grid, measured on these units:
Pre 1-17, Anc 19-32, Cla 34-41, Med 44-52, Ren 54-65, Ind 67-76, Ato 78-93, Inf 95-109, Nan 111-121, Tra 123-134,
Stellar (engine `C2C_ERA_GALACTIC`) 136-149):

| era | LAND | SEA | AIR | IMMOBILE | total | of which pack |
|---|---|---|---|---|---|---|
| Prehistoric | 39 | 6 | 0 | 0 | 45 | 3 |
| Ancient | 37 | 5 | 0 | 0 | 42 | 3 |
| Classical | 34 | 5 | 0 | 0 | 39 | 3 |
| Medieval | 37 | 8 | 0 | 0 | 45 | 3 |
| Renaissance | 44 | 10 | 0 | 0 | 54 | 3 |
| Industrial | 29 | 9 | 0 | 0 | 38 | 3 |
| Atomic | 74 | 25 | 29 | 1 | 129 | 3 |
| Information | 26 | 10 | 8 | 0 | 44 | 2 |
| Nanotech | 56 | 5 | 6 | 1 | 68 | 2 |
| Transhuman | 29 | 2 | 2 | 1 | 34 | 8 |
| Stellar | 20 | 0 | 0 | 2 | 22 | 11 |
| Cosmic / Transcendent / Future | 0 | 0 | 0 | 0 | 0 | 0 |

(Atomic is inflated by 10 nukes/missiles and the whole WWII air roster.) Culture units: Pre 39, Anc 93, Cla 55,
Med 88, Ren 77, Ind 13, Ato 37, Inf 1, Tra 1. Heroes: Pre 6, Anc 45, Cla 72, Med 89, Ren 122, Ind 35, Ato 35 - **no
hero after the Atomic era**.

By combat class (general + pack live): SIEGE 39, MOUNTED 33, MELEE 31, WOODEN_SHIPS 27, GUN 26, SPACE_WORKER 26,
SETTLER 23, ROBOT 21, HEALTH_CARE 20, TRADE 19, LAW_ENFORCEMENT 17, WORKER 16, ENTERTAINER 15, CRIMINAL 14, DIESEL_SHIPS
13, NUCLEAR_SHIPS 13, DOOM 11, RECON 11, HITECH 11, STEAM_SHIPS 11, HELICOPTER 10, STRIKE_TEAM 10, TRACKED 9, HUNTER 8,
WHEELED 8, SEA_WORKER 8, JET_FIGHTERS 7, ARCHER 7, THROWING 7, SUBMARINE 7, STEALTH 6, SPY 6, ROCKET_LAUNCHER 6, CLONES
5, DREADNOUGHT 5, RUFFIAN 5, others 1-4. By default UnitAI: ATTACK 85, ATTACK_CITY 55, WORKER 42, CITY_DEFENSE 40,
PROPERTY_CONTROL 40, MERCHANT 33, COUNTER 27, RESERVE_SEA 24, ATTACK_SEA 19, HEALER 18, DEFENSE_AIR 17, EXPLORE 15,
SETTLE 14, ATTACK_AIR 13, INFILTRATOR 13, ICBM 12, GENERAL 12, ASSAULT_SEA 11, EXPLORE_SEA 11, CITY_SPECIAL 9, others.

The raw table: **`R\units_r8.tsv`** (one row per Type: name, file, kind, status, combat, domain, AI, tech, era, column,
strength, cost, moves, upgrades, obsolete tech, map categories, building gates, bonus gates, first art define, free
promotions, special tags). Per-class lists and every upgrade chain with column gaps: **`R\chains_r8.txt`**.

### 2.2 Dead content and the Stellar era (READ)

20 dead units (7 Galactic-era FTL, 7 Cosmic, 6 Transcendent): Worldship / Genetic / Alcubierre / Quantum Seedship,
Hyperseedship, Interstellar and Neutronium Battlecruiser, Hyperspace Defender, Chronoforming Ship, Bacteria / Life
Swarm, Interstellar / Von Neumann / Quantum / Interdimensional Probe, Interstellar Workcraft, 4 mission rewards. **No
live unit upgrades into a dead unit** (chains.py checks it).

**Unreachable although "live":** a city can train a unit only if the unit's `MapCategoryTypes` share a category with
the city plot's terrain (`isMapCategory`, `SRC\CvGameCoreUtils.h` 385-404; UN notes). The C2C_Sol map places only
Earth, cislunar, lunar, Venus, Mars, solar-system / Jovian / Titan terrains (`MOD\PrivateMaps\C2C_Sol.py` 747-886, no
TRANSTELLAR / galactic terrain). So the three `MAPCATEGORY_GALACTIC`-only units - **Worldship Defender x139, Bracewell
Probe x143, Interstellar Invader x145** - can never be trained (READ + GUESS that no other route places them).

**What a Stellar player can actually build** (live, x136-149): combat - Attack Ship x138 (SOLAR_SYSTEM only, s180),
pack Swarm Guardian x140 (immobile defender), pack Assault Lander x129 / Patrol Corvette x131 from Transhuman; Warlord
Overlord x146 (a "general" unit, Earth); civilians - Posthuman / Cosmic / Shapeshifting / Hyperintelligent Work Crew,
Cosmic Worker, Energy Swarm (no map category = anywhere), pack Colony Ark, Swarm Seeder, Exodus Fleet, Torch
Freighter, 6 worldships. **Earth gets no new military unit after Nanite Cloud x134**; the last Earth-sea unit is
Fusion Battleship x129, the last Earth-air units Orbital Fighter / Bomber x120.

Space military that exists at all (all P2K except the pack's): Cislunar Infantry x112 (immobile, CISLUNAR), Lunar
Infantry x113, Martian / Venus Infantry x119, Planetary Infantry x124 (SOLAR_SYSTEM), Titan Infantry x127 (pack), Deep
Space Infantry x129 (immobile), Cislunar Invasion Force x116, Attack Ship x138, pack Assault Lander / Patrol Corvette /
Swarm Guardian. None of them upgrades into anything, none has a promotion line of its own, and there is **no space
naval-style line** (no escort / carrier / bombard roles), no space recon, no space healer/repair, no space
law-enforcement (crime in space cities has no unit answer), no space missionary-like or entertainer beyond QP Zero-G.

### 2.3 Upgrade lines (main roles, READ, `R\chains_r8.txt` section 3; `=[n]=>` marks an edge of n >= 12 columns)

* **Foot line (melee -> gun -> mech):** Clubman Pre x4 -> Spiked Clubman x7 -> Stone Maceman x9 -> Obsidian Maceman x13
  =[17]=> Maceman Anc x30 =[14]=> Flailman Med x44 =[14]=> Musketman Ren x58 -> Rifleman x63 =[15]=> Trench Infantry
  Ato x78 -> Infantry x79 -> Marine x81 =[12]=> Modern Marine x93 =[14]=> Hi-Tech Marine Inf x107 -> Power Armored
  Infantry Nan x111 -> Anti-Personnel Mech x116 -> Walker Mech x121 -> Sentinel Tra x129 (END). Sword branch: Sickle
  Swordsman (pack) Anc x24 -> Light Swordsman Cla x34 -> Swordsman Med x44 -> Heavy Swordsman x49 -> Musketman.
  Defensive branch: Mountain Infantry (pack) x80 / Modern Infantry x84 =[23]=> Powered Exoskeleton x107 (Networked
  Infantry, pack, x97, sits in that gap).
* **Robot line:** Walker Robot Inf x102 -> Automated Infantry Nan x113 -> Warbot x116 -> Droid x117 -> Android x119 ->
  Sentroid Tra x124 -> Anthroid x128 -> Hi-Tech Robot x131 (END).
* **Mounted -> air-mobile:** Horseman Pre x17 =[18]=> Mounted Infantry Cla x35 =[15]=> Knight Med x50 -> Cuirassier
  Ren x55 -> Lancer x58 -> Dragoon x59 -> Cavalry x65 =[13]=> Trench Cavalry Ato x78 -> Autogyro x80 -> Attack
  Helicopter x86 -> Gunship x90 -> Stealth Gunship Inf x95 =[13]=> Hybrid Gunship x108 -> Dropship Nan x119 (END).
* **Shock / armour:** Elephant Rider Pre x17 (Tower Elephant, pack, Cla x36) =[14]=> War Elephant Med x50 -> Bombard
  Elephant x59 -> Elephant Gunner Ind x67 =[13]=> Early Tank Ato x80 -> Light Tank x81 -> Main Battle Tank x87 ->
  Modern Armor x93 -> Thermobaric Tank Inf x98 =[17]=> Stealth Armor Nan x115 (END); side ends Droid Tank x119,
  Heavy Levitation Tank x120, Dreadnought Armor Tra x129.
* **Wheeled / APC:** Early Chariot Anc x23 -> Chariot x30 -> Carroballista Cla x37 -> War Wagon x39 =[16]=> Siege
  Wagon Ren x55 =[25]=> Armored Car Ato x80 -> Amphibious APC x84 -> Modern APC x93 =[15]=> Hi-Tech APC x108 ->
  Shockwave APC Nan x114 (END).
* **Siege:** Log Ram Pre x15 -> Battering Ram Anc x22 =[17]=> Siege Ram Cla x39 =[15]=> Bombard Ren x54 -> Falconet
  x55 =[20]=> Light Artillery Ind x75 -> Artillery Ato x80 -> Mobile Artillery x86 -> Rocket Artillery x93 =[14]=>
  NLOS Cannon Inf x107 -> Walker Artillery Nan x117 (END; Levitation Artillery x120 separate).
* **Ranged:** Slinger Pre x5 =[15]=> Archer Anc x20 -> Composite Bowman x30 =[16]=> Longbowman Med x46 ->
  Arquebusier Ren x55 -> Musketman (joins the foot line). Javelin: Atlatlist x12 -> Javelineer x24 -> Skirmisher Cla
  x39 =[19]=> Musketman. Fire: Arsonist Anc x25 =[21]=> Ancient Flamethrower Med x46 =[33]=> Flamethrower Ato x79 ->
  Modern Flamethrower x91 =[21]=> Plasmathrower Nan x112 (END).
* **Navy (Earth):** Raft Pre x10 -> Canoe x13 -> Galley Anc x22 =[23]=> Cog Med x45 -> Fluyt x52 -> Galleon Ren x56 ->
  Paddle Steamer Ind x67 -> Transport x75 -> LST Ato x84 =[27]=> Fusion Transport Nan x111 (END). Warships: Siege
  Quinquereme / Dromon Cla x37 -> Galleass Med x47 -> Sloop of War x52 =[13]=> Man'O'War Ren x65 -> Iron Frigate Ind
  x71 -> Advanced Ironclad x75 -> Destroyer Ato x80 -> Modern Destroyer x86 -> Modern Frigate x93 (END of that line;
  Torpedo Boat x70 =[25]=> Stealth Destroyer Inf x95 =[16]=> Fusion Destroyer Nan x111). Cruisers x78-92 =[24]=> Fusion
  Cruiser x116; subs x80-92 =[23]=> Fusion Submarine x115; carriers x79-90 =[35]=> Fusion Carrier Tra x125; Fusion
  Battleship Tra x129. Explorers: Kayak x13 -> Outrigger x14 =[38]=> Caravel Med x52 (Longship, pack, x45, is a
  separate root - the Outrigger was not re-pointed to it).
* **Air:** Early Fighter x78 -> Propeller Fighter x80 -> Early Jet x86 -> Jet Fighter x88 -> Modern Fighter x93 ->
  Stealth Fighter Inf x95 =[17]=> Hypersonic Fighter Nan x112 -> Orbital Fighter x120 (END). Bombers -> Stealth
  Bomber x97 =[23]=> Orbital Bomber x120 (END). Missiles V1 x81 -> Guided x92 =[16]=> Precision Attack Missile x108.
* **Civilian lines:** Worker Anc x19 / animal workers Anc x25 =[46]=> Industrial Era Worker Ind x71 -> Modern Era
  Worker Ato x82 =[31]=> Clones Nan x113 -> Android Servitor x121 (END). Settler Anc x19 -> Immigrant Cla x36 =[20]=>
  Colonist Ren x56 -> Pioneer x67 =[19]=> Aircraft Settler x86 =[25]=> Cislunar Settler Nan x111 (space settlers do not
  upgrade). Healer line: Wise Woman Pre x3 -> Healer x9 (Bonesetter, pack, x14) =[16]=> Medicine Man Anc x25 =[12]=>
  Apothecary x37 =[12]=> Doctor x49 =[14]=> Surgeon x63 -> Medic x72 -> Ambulance x75 -> Ambulance II x82 =[37]=>
  Medevac Dropship Nan x119 (END). Law: Watcher x3 -> Enforcers x9 =[19]=> Town Watchmen x28 -> Patrols x36 =[15]=>
  Guard x51 -> Marshal x58 -> Sheriff x67 -> Police Squad x73 -> Police APC x81 =[14]=> SWAT x95 =[14]=> Police Mech x109
  =[20]=> Sentinel Tra x129 (END). Crime: Exile x3 -> Thief x9 -> Rogue x14 =[16]=> Burglar x30 -> Assassin x35
  =[12]=> Cutthroat x47 -> Scoundrel x55 =[12]=> Gunfighter x67 -> Thug x72 =[21]=> Street Gang x93 =[34]=>
  Technarchist Tra x127 (END). Spy: Spy Anc x29 =[38]=> Agent Ind x67 =[14]=> Special Agent Ato x81 ... Nanite Spy Tra
  x125 (no upgrade edge; Intelligencer, pack, x55, not linked from the Spy). Trade: Supply / Food Merchant x11 =[14]=>
  Caravan x25 =[19]=> Train Med x44 =[31]=> Freight Ind x75 (END on Earth; pack Air Freighter x86, Cargo Tug x114, Bulk
  Freighter x123, Torch Freighter x138 in space). Entertainers: Story Teller x3 =[29]=> Bard x32 =[15]=> Entertainer
  x47 =[37]=> Celebrity x84 (END); QP troupe line Bone-Flute Band x15 ... Hologram Revue x113, Zero-G Acrobats x125.
  Recon: Wanderer x1 -> Scout x3 =[20]=> Guide x23 =[12]=> Explorer x35 =[17]=> Adventurer x52 =[23]=> Motorcycle x75
  =[33]=> Unmanned Trike Inf x108 (END). Hunter: Houndsman (pack) x16 =[14]=> Ranger x30 =[15]=> Warden x45 -> Game
  Hunter x55 -> Big Game Hunter x63 (END).

Caveat: the chain walker follows the lowest-column successor at a branch; side branches are in the per-class lists
of `chains_r8.txt` section 2.

### 2.4 Ranked gaps (READ from `R\chains_r8.txt`; the ranking is mine)

About 10-15 columns make one era. "Ends" = the last unit of the role is in that era and nothing replaces it.

| rank | role | gap / end | what is missing |
|---|---|---|---|
| 1 | **space warfare** | Attack Ship x138 is the mod's only Stellar combat unit; pack Patrol Corvette x131, Assault Lander x129, Swarm Guardian x140 | escorts, bombard / siege ships, carriers, interceptors, recon probes, space marines that can cross space, any upgrade line (no space unit upgrades into anything) |
| 2 | **space promotions** | Attack Ship and Patrol Corvette qualify for exactly ONE promotion (Aerial Superiority) - `R\promo_reach.py`; P2K hulls carry no `SubCombatTypes` | any promotion line for space hulls |
| 3 | Earth military after Transhuman | every Earth line ends x129-134 (Sentinel x129, Hi-Tech Robot x131, Dreadnought Armor x129, Nanite Cloud x134, Fusion Battleship x129) | a Stellar Earth garrison / home-defence step (Earth still holds most cities) |
| 4 | heroes | none after the Atomic era (404 heroes, last x93) | modern / future heroes (world-limited) |
| 5 | Earth air | ends Orbital Fighter / Bomber Nan x120 | a Transhuman air step (29 columns to the end) |
| 6 | spies | Special Agent Ato x81 -> Nanite Spy Tra x125 (44, no upgrade edge); Spy x29 -> Agent x67 (38; pack Intelligencer x55 not linked from the Spy) | Information / Nanotech spy; link Spy -> Intelligencer by merge |
| 7 | criminals / ruffians | Street Gang x93 -> Technarchist x127 (34); Robber x80 -> Technarchist (47) | Information / Nanotech criminal (the AI fights crime, so both sides matter) |
| 8 | healers | Ambulance (WWII) x82 -> Medevac Dropship x119 (37); none after x119, none in space | Information healer; Transhuman / space medical-repair |
| 9 | law enforcement | Modern Imperial Guard x79 -> Robotic Imperial Guard x119 (40); Police Mech x109 -> Sentinel x129 (20); none in space | space-city police (GUESS: crime sources in space cities not checked) |
| 10 | workers | animal workers Anc x25 -> Industrial Era Worker x71 (46); Modern Era Worker x82 -> Clones x113 (31); workboats 23 / 23 / 34 | Medieval / Renaissance worker, Information worker, sea-worker steps |
| 11 | settlers | Settler x19 -> Colonist x56 (37) via Immigrant x36; Aircraft Settler x86 -> Cislunar Settler x111 (25) | (few by design) |
| 12 | trade / supply | Supply & Food Train Med x44 -> Freight Ind x75 (31); sea trade Clipper x61 -> Liberty x80 (19), ends x85 | Renaissance caravan, Information merchant ship |
| 13 | entertainers | Entertainer x47 -> Celebrity x84 (37), Celebrity ends; QP troupes cover x15-x125 | (QP filled most) |
| 14 | recon | Motorcycle x75 -> Unmanned Trike x108 (33); ends Inf x108 | Atomic / Nanotech scout, any space recon |
| 15 | hunters | role ends Renaissance (Big Game Hunter x63) | Industrial-plus hunter (47 live wild animals, Felis / Canis Superior x124) |
| 16 | sea explorers | Outrigger x14 -> Caravel x52 (38); Longship x45 (pack) not linked | merge an upgrade Outrigger -> Longship |
| 17 | early navy | Galley Anc x22 -> Cog Med x45 (23) | Classical transport / trireme |
| 18 | siege | Falconet / Culverin Ren x55 -> Light Artillery Ind x75 (20); Battering Ram x22 -> Siege Ram x39 (17) | Renaissance / early-Industrial gun |
| 19 | flame | Ancient Flamethrower Med x46 -> Flamethrower Ato x79 (33) | (niche) |
| 20 | tanks / APCs | Thermobaric x98 -> Stealth Armor x115 (17); Siege Wagon x55 -> Armored Car x80 (25) | Information tank, Industrial armoured car |
| 21 | mounted | Camel / Elephant Rider Pre x17 -> Camel Knight / War Elephant Med x50 (33); Horseman x17 -> Mounted Infantry x35 (18) | Classical camel step |

Roles that end early on purpose (they merge into another line): archers and throwers (-> Arquebusier / Musketman),
melee (-> gun). Missionaries and executives are religion / corporation gated, not era lines.

## 3. Q2 - How the pack added units; traps

### 3.1 The proven method (READ: `HZ\staging\UA\notes_UA.md`, `UN\notes_UN.md`, `QP\notes_QP.md`, `OU\notes_OU.md`,
`AX\notes_AX.md`, `PJ\notes_PJ.md`; RUN: troupes, seed ships, liners, worldship departures seen working in game -
memory notes of rounds 3-6)

* **Generator = deep copy of a live entry + a short list of edits**, written by `staging\<B>\_work\gen_<b>.py`, plus a
  `diff_<b>.py` printing every tag that differs from the clone source; each difference is justified in the notes
  (UA 16 units, UN 8, QP 9, OU 5, AX 6 - all installed).
* Files: `Modules\Horizons\Horizons_<B>_CIV4UnitInfos.xml` (root `<Civ4UnitInfos
  xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml"><UnitInfos><UnitInfo>`), `Horizons_<B>_CIV4ArtDefines_Unit.xml`
  (root `<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:noNamespaceSchemaLocation="..\..\Xml\Schema\Caveman2Cosmos.xsd"><UnitArtInfos>`; XSD-validated by the game and by
  `hz_validate.py`; `UnitArtInfo` is an `xs:all`, order free), texts in `XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml`.
  Validator prefixes: `UNIT_HZ_`, `ART_DEF_UNIT_HZ_`, `PROMOTION_HZ_`, `MISSION_HZ_`, `OUTCOME_HZ_`
  (`HZ\tools\hz_validate.py` 166-170). **The validator has no kind for `UnitCombatInfo`, `PromotionLineInfo`,
  `HeritageInfo`, `SpecialistInfo`** (its `KIND_BY_SUFFIX`, 119-162): a round that adds those needs a validator extension.
* Text keys: `Description`, `Civilopedia`, `Help` - C2C units do not use `<Strategy>`; the Help carries the strategy
  note and must spell out Action outcomes, which the game's unit help does not describe (UN notes).
* **Art so far always reuses a live model.** New define = verbatim copy of a live define with new `Type` and
  `<Button>Art/Interface/Buttons/Horizons/hz_<id>.dds</Button>`; buttons are painted by the art pipeline from an
  `art_requests_<B>.tsv` row (item `unit`). The unit's button = **mesh group 0's early art define**
  (`CvUnitInfo::updateArtDefineButton`, `SRC\CvUnitInfo.cpp` 1612-1615), so the new define must be group 0; extra
  figures may point at live defines (UA Houndsman's dogs, Epidemic Response Team's medic).
* Reused so far: UA - Expert Trapper + Master Hunter dogs, Healer, Sumerian swordsman with the Praetorian KFM, Bard,
  Howdah, Worker, Dragon Ship, Middle-East cog (`trader_dhow.nif`), Spy, Explorer, Jules Wijdenbosch (hero art),
  Modern Artist, Infantry, 747 settler, German Special Forces, Lab Tech + Medic. UN / OU - Final Frontier Scout,
  Carrier, Stealth Ship, Colony Ship, Invasion Ship, Starbase (BtS `Mods\Final Frontier` assets), Seedship, Autom and
  Sentroid Infantry. AX - Seedship x 6 at `fScale` 0.85 (all six ships look alike). QP - live performers in mixed mesh groups.
* Existing units were changed only by sparse merge entries (OT added builds to three P2K workers - RUN; PJ / AG / SG
  add great-person names; TX / TY re-homes).

### 3.2 Traps (READ unless marked)

1. **Merge entries** (`UNIT_X` that exists, in `zDepend_Horizons_<B>_CIV4UnitInfos.xml`): read into a new object,
   then `copyNonDefaults(old)` (`SRC\CvXMLLoadUtilitySet.cpp` 1624-1643). **Lists are united, never replaced**
   (`CopyNonDefaultsFromVector`, `CvXMLLoadUtility.h` 679-691; `UnitUpgrades` `CvUnitInfo.cpp` 5307, `PrereqBonuses`
   5309, `PrereqOrBuildings` 5338; `FreePromotions` per index 5281-5287). So a merge can ADD an upgrade target, a free
   promotion, a gate, a build - never remove one. It LOSES `FormationType` (restate `FORMATION_TYPE_DEFAULT`; the
   engine then keeps the live value), `CivilizationNames`, `ExtraHoverText`, `iAttackCombatModifier`,
   `iDefenseCombatModifier` (memory `c2c-merge-entry-losses`; `HZ\tools\R7_TOOLS.md` "Sparse merge entries"; OT notes D,
   RUN). A restated scalar replaces the live value.
2. **`MapCategoryTypes`: an empty list means "anywhere"** (`isMapCategory` returns true when either side is empty,
   `SRC\CvGameCoreUtils.h` 385-397; a city trains a unit only if the unit shares a category with the city's terrain -
   UN notes). Earth units must carry `MAPCATEGORY_EARTH`. Space: CISLUNAR, LUNAR, MARTIAN, VENUSIAN, JOVIAN,
   SOLAR_SYSTEM, TITANIC; never GALACTIC (not on the Sol map). Promotions can carry `MapCategoryTypes` too
   (`CvUnit::canAcquirePromotion`, `SRC\CvUnit.cpp` 19292-19296) - a space-only promotion is possible.
3. **`iMaxGlobalInstances`** counts units EVER created (`CvGame::isUnitMaxedOut`, `SRC\CvGame.cpp` 4979-4990): a dead
   or consumed world unit is never rebuildable. **`iMaxPlayerInstances`** counts living units (`CvPlayer::isUnitMaxedOut`,
   `SRC\CvPlayer.cpp` 13744-13766) and is switched off by `GAMEOPTION_NO_NATIONAL_UNIT_LIMIT` unless `bUnlimitedException`.
4. **Upgrades** need gold, a move left, own territory (or "upgrade anywhere"), not cargo, and a city able to train the
   target (`CvUnit::canUpgrade`, `SRC\CvUnit.cpp` 11598-11650). Upgrading into a unit with a rare gate (culture bonus,
   national building) only works near such a city.
5. **Gate buildings that are obsolete are waived**, AND and OR lists alike (`CvCity::isPlotTrainable`,
   `SRC\CvCity.cpp` 1966-1993); a `SpecialBuildingType` gate is waived by `isSpecialBuildingNotRequired`. Gates are
   checked in the training city (`isActiveBuilding`), not empire-wide.
6. **`Capture`**: what a defeated civilian becomes for the captor. Earth-only captives stranded in space = avoid
   (AX removed `Capture`, a defeated worldship is simply lost).
7. **Outcome missions** (`<Actions>` + `<Python>`): consumed by default (`bKill`), never used by the AI, native effects
   reach only the OWNER's nearest city, Python 2.4 only, comment and exception traps - memory `c2c-outcome-mission-python`
   (RUN, rounds 3-4), checker in `HZ\staging\QP\py_check\`.
8. `iAdvancedStartCost -1` on anything that converts points into goods (freighters, seed ships, national specialists).
9. **Sub-combats decide promotions.** A unit's `SubCombatTypes` (13-23 entries on an ordinary unit) are what promotion
   lines qualify on (e.g. `PROMOTIONLINE_COMBAT` needs `UNITCOMBAT_COMBATANT`, `XML\Units\CIV4PromotionLineInfos.xml`).
   The engine ADDS the era, religion and culture sub-combat automatically (`CvUnitInfo::doPostLoadCaching`,
   `SRC\CvUnitInfo.cpp` 5900-5985). Copy the clone's list; a unit without one (all P2K space hulls) gets almost no
   promotion (2.4 rank 2): Infantry qualifies for ~301 promotions, Attack Ship for 1 (`R\promo_reach.py`, upper bound
   that ignores tech / option / era).
10. **New units are save-safe.** The save holds the `Type` string of every unit (class-mapping table,
    `CvTaggedSaveFormatWrapper::WriteClassMappingTables`, `.cpp` ~1150-1210) and maps them to current indexes on load
    (`getNewClassEnumValue` 1366-1395; `CvUnit::read` `SRC\CvUnit.cpp` 21517). Adding units never shifts an old save.
    **Removing** a unit Type that a save still holds is a hard "Save format is not compatible" error (`ReadClassEnum`
    default `allowMissing = false`, `CvTaggedSaveFormatWrapper.h` 216): uninstall for such saves needs a tombstone entry
    (keep the Type, `iCost -1`), as for techs (ENGINE_FACTS_R7_TECH section 5).
11. **AI**: no `UnitAIs` entry for a role -> never trained for it; MERCHANT / ENGINEER / GENERAL / SPY / PROPHET-type
    UnitAIs are never trained by the AI at all (section 10).
12. Help text: Action outcomes and `iBaseFoodChange`-like effects are not explained by the unit help - write `<Help>`.
13. `EnabledCivilizationTypes` on a unit restricts only NPC civilizations with `isStronglyRestricted` (barbarians,
    Neanderthals; `SRC\CvCity.cpp` 2241-2255) - it is NOT a way to make a player civilization's unique unit.

(The XML templates per unit kind are in section 11.)

## 4. Q3 - Unit art

### 4.1 How a unit finds its model (READ)

`UnitInfo/UnitMeshGroups/UnitMeshGroup/EarlyArtDefineTag` (optional `MiddleArtDefineTag`, `LateArtDefineTag`) ->
`UnitArtInfo` in `*_CIV4ArtDefines_Unit.xml`: `NIF` (the model), `KFM` (Gamebryo keyframe manager = the list of
animation `.kf` files), `SHADERNIF` (the shader twin, usually the same file or a `*_FX.nif`), `fScale`,
`fInterfaceScale`, `ShadowDef`, `fBattleDistance`, `fRangedDeathTime`, `bActAsRanged`, `TrainSound`, `<Button>`
(example `MOD\Assets\Modules\Horizons\Horizons_UA_CIV4ArtDefines_Unit.xml`). Civilisation looks: a civ's
`UnitArtStyleType` (`CIV4UnitArtStyleTypeInfos.xml`) swaps a unit's art define per style - 3,032 of the 4,893 live
defines are used only through art styles (`R\art_summary.txt`). The pack's civilizations reuse existing styles
(e.g. Vietnam `UNIT_ARTSTYLE_ASIAN`).

### 4.2 Counts (READ, `R\art_summary.txt`)

* 4,893 UnitArtInfo Types (core 4,372 + zAnimals 211 + Megafauna 167 + P2K 68 + pack 44 + others); 1,860 referenced by
  a unit mesh group, 3,032 only by art styles, 1 by nothing.
* 3,922 distinct NIF paths; **1,267 distinct NIFs are actually shown by live units**: culture land 376, general land
  346, hero land 313, general sea 76, general air 43, wild animals 38, subdued 35, culture sea 28, pack 8, others 4.
  Per combat class of general units: siege 35, melee 33, mounted 32, gun 29, missionary 29, wooden ships 26, health 21,
  settler 19, worker 18, law 17, entertainer 17, trade 15, robot 14, criminal 14, nuclear / diesel ships 13 each,
  hi-tech 11, steam ships 11, recon 11, helicopter 10, strike team 10, doom 10, tracked 9 ...; space workers 7.
* Files: 5,926 `.nif` under `art/units/` - 3,805 inside the mod FPKs (`C2C0-3.FPK`, `C2CPatch0.FPK`), 1,392 loose BtS,
  446 vanilla FPK, 283 Warlords (`HZ\tools\art_catalog.json`). Nothing is loose in the mod folder: extract with
  `HZ\tools\fpk_extract.py <out> <substring>` (read-only on the FPKs).
* **Re-scaling is routine:** 679 NIFs are used by more than one define, 163 of them with different `fScale` (e.g.
  `art/units/catapult/catapult.nif` 0.55 / 0.65, `galleon.nif` 0.12 / 0.2, Final Frontier `carrier.nif` 0.21 / 0.26 -
  the pack's own Colony Ark). **KFM reuse is the norm:** 4,306 defines take their KFM from another folder than their
  NIF (Sickle Swordsman: Sumerian NIF + Praetorian KFM). 371 defines have a SHADERNIF different from the NIF.

### 4.3 Re-skinning an existing animated model (READ + an offline experiment; appearance not seen in game)

**Firaxis already did it.** BtS `Assets\Art\Units\FinalFrontier_Carrier\` has sub-folders `II\` and `III\`: their
`Carrier.nif` is **byte-identical** to the main folder's, only `Carrier_DIFF.dds` differs; the Final Frontier mod's
art defines point three units at the three folders (`Mods\Final Frontier\Assets\XML\Art\CIV4ArtDefines_Unit.xml`
993-1054). So a texture named by a BARE file name is looked up beside the NIF, and three same-named textures in three
folders coexist. C2C uses none of these variant folders.

**What the unit NIFs contain** (`R\reskin\reskin_probe.py`, PyFFI 2.2.3 vendored in `HZ\art3d\vendor`, on files
extracted to `R\reskin\src\`):
* `Expert_Trapper.nif` (Hunter / Houndsman): 55 blocks, one skinned shape (`NiSkinInstance` 20 bones, `BIP *` biped
  bones), ONE texture `NiSourceTexture` file name `Trapper.dds` (bare name).
* `explorer.nif` (Healer / Bonesetter): 79 blocks, 1 skin (18 bones), textures `TeamColor.bmp` (team-colour helper -
  leave it alone), `Settler_South_America_female.dds` (bare) and `art\units\settler\settler_child_128.dds` (a FULL
  path - such a reference ignores the folder trick and must be renamed to re-skin).
* The KFM names its model (`Expert_Trapper.nif`) and its `.kf` files by bare names (strings in the KFM), but the game
  takes the model from the define's `NIF` tag - the 4,306 cross-folder KFMs prove the KFM's own model name is not used
  for loading (READ by inference from live data).

**Two re-skin recipes, both offline-proven to produce a NIF that PyFFI re-reads with the same 55 / 79 blocks:**
1. **Folder copy (preferred, zero binary editing):** copy the NIF (and SHADERNIF twin if different) unchanged to
   `Art/Units/Horizons/<name>/`, put the new `.dds` under the SAME bare name beside it, define `NIF` / `SHADERNIF` at the
   copy and keep `KFM` at the ORIGINAL folder (live practice). Works only for textures referenced by bare name.
2. **Byte patch** (`R\reskin\bytepatch.py <src.nif> <old> <new> <out.nif>`): NIF 20.0.0.4 stores the texture name inline
   as uint32 length + characters; replacing that one length-prefixed string gives a file that differs from the original
   only there (tested: `Trapper.dds` -> `hz_houndsman_skin.dds`, 1 occurrence, file re-read OK, texture shows the new
   name). Use when the texture is a full path or a unique name is wanted.
   Re-writing through PyFFI also works, but is NOT byte-identical for `Expert_Trapper.nif` (PyFFI re-orders the
   header's block-type table; same content) - prefer the byte patch.
* Textures: unit `.dds` are small (11 KB 128 px DXT for the trapper); the alpha channel of a Civ4 unit texture is the
  team-colour mask (GUESS from common Civ4 practice - test). `HZ\art3d\texkit.py` writes DXT1/3/5 with mips.
* Texture-only variants already in the mod: only 4 groups / 19 files differ purely in texture names inside one folder
  (female CEO logos x many, land mines, naval mines, elephant / elephant_fx; `R\variants.py`). Most C2C look-alikes are
  separately exported models.

**New animated models:** the art3d toolkit writes static `NiTriShape` meshes only (memory `c2c-3d-model-pipeline`; no
skinning, no bones). New skinned figures are out of reach. A **static** model (space hull, probe, satellite, robot
that does not walk) is in reach: art3d mesh + an existing ship / spaceship KFM. Whether a KF that animates node names
the static NIF does not have is silently ignored is untested (GUESS: yes, Gamebryo skips missing targets) - test 3.

## 5. Q4 - Promotions

### 5.1 Files and counts (READ, `R\promo_summary.txt`, `R\promos_r8.tsv`)

* `XML\Units\CIV4PromotionInfos.xml` 1,106 + module `Thunderbrd\Traits\C2C_TB_CIV4PromotionInfos.xml` 98 = **1,203**
  promotions (1 Type defined in both); `CIV4PromotionLineInfos.xml` 262 + TB 72 = **334 lines**. No module patches a
  core promotion. The TB module proves: **module promotion and promotion-line files load** (the generic loader
  enumerates `modules\*_CIV4PromotionInfos.xml` / `*_CIV4PromotionLineInfos.xml`, `SRC\CvXMLLoadUtilitySet.cpp`
  1793-1835; load order UnitCombat -> PromotionLine -> Promotion -> Unit, lines 817-842).
* 942 promotions belong to a line; 261 have none. Line sizes: 3 ranks 137 lines, 5 ranks 50, 2 ranks 19, 4 ranks 19,
  7-13 ranks 18. 598 promotions have a `TechPrereq`; **161 sit behind `TECH_DUMMY`** (dead: culture promotions, "Way of
  the ..." set, Wanted, weather forecast, star signs...).
* Most used tags: `iLinePriority` 944, `PromotionLine` 942, `TechPrereq` 598, `PromotionPrereq` 335, `UnitCombats`
  327, `OnGameOptions` 215, `PromotionPrereqOr1` 179, `iCombatPercent` 151, `UnitCombatMods` 136, capture modifiers
  ~130, `PropertyManipulators` 106, `iNumHealSupport` 94, `iWithdrawalChange` 92, `iRevoltProtection` 78,
  `HealUnitCombatChangeTypes` 78, `NotOnUnitCombatTypes` 65, `SubCombatChangeTypes` 60, `iFirstStrikesChange` 58,
  stealth 57, `iVictoryStackHeal` 48, `NotOnDomainTypes` 44, `TerrainDefenses` 42, `iCityDefense` 39, `iMovesChange` 38,
  `iCityAttack` 36, `iLevelPrereq` 30, `MinEraType` 33, `iStrengthChange` 26, `iCargoChange` 26, `iExperiencePercent` 20,
  `TerrainDoubleMoves` 20, `iUpgradeDiscount` 17, `bStatus` 15, `bLeader` 2.
* Game options: 215 promotions carry `OnGameOptions` - Size Matters 85, Hide & Seek 70, Without Warning 39, Fight or
  Flight 31; lines: Hide & Seek 20, Size Matters 4.
* Line tags: `UnitCombatPrereqTypes` 247, `NotOnDomainTypes` 103, `NotOnUnitCombatTypes` 97, `bBuildUp` 29, `Help` 29,
  `OnGameOptions` 23, `bEquipment` 4, `PrereqTech` 1.

### 5.2 Who may take a promotion (READ, `CvUnit::canAcquirePromotion` `SRC\CvUnit.cpp` 19215-19620,
`CvUnit::isPromotionValid` 19622-19760, `CvPromotionInfo::setQualifiedUnitCombatTypes` `SRC\CvInfos.cpp` 4577-4671)

* **Qualification = the promotion's own `UnitCombats` plus its line's `UnitCombatPrereqTypes`, minus
  `NotOnUnitCombatTypes` of both**; the unit qualifies if it has ANY of them as `Combat` or sub-combat. A promotion
  with no qualifying combat at all can only be given for free (comment at 19706-19708).
* Earned (not free) also needs: `TechPrereq` and the line's `PrereqTech`; the previous rank (a promotion in the same
  line with `iLinePriority` - 1, 19400-19413) unless status / equipment / affliction / critical / build-up;
  `PromotionPrereq`, `PromotionPrereqOr1/2`; `iLevelPrereq`; not obsolete (`ObsoleteTech`); `MinEraType` /
  `MaxEraType` against the unit's era sub-combat; `StateReligionPrereq`; map categories of plot and unit; domain not in
  `NotOnDomainTypes`; terrain / feature / improvement / building / plot-bonus prereqs of the plot; `OnGameOptions` /
  `NotOnGameOptions`; the unit must have `isPromotionReady()` (enough XP: `experienceNeeded`, x1.5 for commanders).
* **For free** (`bForFree`): tech, previous-rank and prerequisite-promotion checks are skipped (19298, 19470,
  19681); qualification, options, domain, map category and obsolescence still apply. A unit's own `FreePromotions`
  bypass almost everything (19667-19671).
* **Bug to respect:** a line's `OnGameOptions` are not enforced - the second loop at 19658-19664 re-reads the
  `NotOnGameOptions` list. Put `OnGameOptions` on every promotion, not only on its line.

### 5.3 How promotions are granted for free (READ)

| source | tag | scope | evidence |
|---|---|---|---|
| unit | `FreePromotions` (933 units) | that unit type, at creation | `CvUnitInfo.cpp` 4370 |
| building | `FreePromoTypes/FreePromoType/PromotionType` (+ optional `FreePromotionCondition` BoolExpr) - 100 buildings | units **built in that city** (`addProductionExperience`), and with `bApplyFreePromotionOnMove` units that stand in the city (`doPromotion`) | `CvCity.cpp` 3277-3292, 20160-20182, 23236-23255 |
| trait | `FreePromotionUnitCombatTypes` (153 traits) | all the owner's units of that combat | `CvUnit.cpp` 33390-33430 |
| outcome | `<PromotionType>` in an OutcomeInfo | the unit that executes it | `CvOutcome::execute`, `CvOutcome.cpp` ~1024-1028 |
| event | `UnitPromotions` of an EventInfo | units chosen by the event | `CvInfos.cpp` 23283 |
| great general | unit `LeaderPromotion` (`PROMOTION_LEADER`) | the unit it attaches to | `CvUnitInfo.cpp` 4372 |
| Python | `CyUnit.setHasPromotion(i, bool)` | any unit | `CyUnit.cpp` 641, `CvPythonUnitLoader.cpp` 162 |
| property | `PropertyPromotions` (min / max value -> promotion) | units by property value | `CvInfos.cpp` 25655-25672 |

Civics have no free-promotion tag in the live XML (0 uses; not searched further in the DLL).

**Upgrade trap found in review (r8-rev-units, batch MU, 2026-11-15):** a city cannot train a unit when it can
already train EVERY unit that unit upgrades into - so an upgrade target at the same or an earlier tech column hides
the unit from the build list (the Cacos could never have been trained). Every upgrade target must come LATER in the
tree than the unit itself. The hiding FOLLOWS CHAINS (`CvCity::canTrain` 2301, `allUpgradesAvailable` 2026-2130): a
live unit whose only target becomes a new, gate-free unit disappears from every city that can train the new unit,
together with every unit whose chain leads into it - so a new target must never lack a role of its source (cargo,
interception, police / crime, carrier, healing), or that role vanishes from the game (Sentinel -> Planetary Guard
would have removed every anti-crime unit on Earth).

**Correction by batch NT (READ, 2026-11-14):** a free grant skips the promotion's tech and prerequisite-promotion
checks (`CvUnit.cpp` 19470 / 19681 - so a `TechPrereq TECH_DUMMY` promotion, the mod's own idiom for
building-only promotions, IS granted), but it does NOT skip the previous-rank check inside a promotion line
(`CvUnit.cpp` 19401): a building can never give rank 2 or higher of a line.

### 5.4 AI choice (READ)

`CvUnitAI::AI_promote` (`SRC\CvUnitAI.cpp` 840-880) loops over every promotion the unit `canPromote`, takes the highest
`CvPlayerAI::AI_promotionValue` (`SRC\CvPlayerAI.cpp` 27146-29621, ~2,500 lines that score known tags per UnitAI) and
**only if that value is > 0**. CORRECTED by batch NV / r8-rev-units (2026-11-15): the function runs to line 31724,
it DOES value `PropertyManipulators` (27781-27843), and any promotion a unit can acquire is floored at value 1
(31711-31713) - so a promotion with exotic effects only is chosen "only when nothing scores higher", not never;
`AIWeightbyUnitCombatTypes` (32 live uses) adds a flat weight per unit combat - use it for such promotions.

### 5.5 Saves (READ)

Units store their promotions as a list of indexes written through the class-mapping table (`CvUnit::read`
`SRC\CvUnit.cpp` 21550-21580 reads "hasPromotion" entries and maps each with
`getNewClassEnumValue(REMAPPED_CLASS_TYPE_PROMOTIONS, i, true)`; the table holds every promotion's Type string,
`WriteClassMappingTable(REMAPPED_CLASS_TYPE_PROMOTIONS)`). So **adding promotions or lines never disturbs an old save**;
an old save simply has no unit with the new ones. Removing a promotion that units in a save have is tolerated for
the unit (allowMissing = true: the promotion is dropped); other references (player free-promotion arrays,
`m_eCurrentBuildUpType` with lines) were not all checked - keep tombstones (GUESS: safest).

### 5.6 UI

The main interface pre-creates one 32 px button per promotion in a scroll panel and lists the selected unit's
promotions there (`Assets\Python\Screens\CvMainInterface.py` 804-811, 4145-4190): no hard cap on the number of
promotions. With 1,203 promotions the pick list is already long; a new line adds buttons only where it qualifies.
Buttons: atlas syntax `,Art/Interface/Buttons/Promotions/X.dds,Art/Interface/Buttons/Promotions_Atlas.dds,8,2` or a
plain path - 745 live promotions use a plain path (`<Button>Art/Interface/Buttons/Promotions/Adherent.dds</Button>`), so
`Art/Interface/Buttons/Horizons/hz_<id>.dds` is the normal pack form (READ).

## 6. Q5 - Unit combats and other unit-side info classes

* **New `UNITCOMBAT_` types are pure XML (SAFE).** `CIV4UnitCombatInfos` loads from modules like every info class
  (`SRC\CvXMLLoadUtilitySet.cpp` 817); live precedent `Modules\Cultures\Cultures_CIV4UnitCombatInfos.xml` adds 338
  (one per culture). Total live: 1,068 (core 723, Subdue Animals 7, Cultures 338). By first word: CULTURE 338, WEAPON 224,
  ATTACK 89, ARMOR 46, ANIMAL 44, MAMMAL 28, SHIELD 27, RELIGION 27, HEALS 17, ERA 14, GROUP 13, MOUNT 12, BIRD 11,
  QUALITY 11, SIZE 10, SIEGE 9, MOTILITY 9, PROMOTED 9, ASSISTED 7 ...
* What they are used for (READ): a unit's `Combat` + `SubCombatTypes`; promotion qualification (5.2); building tags
  (production modifiers, free experience per combat, `FreePromotionCondition` `GOM_UNITCOMBAT`); trait free promotions
  per combat; `GGptsforUnitTypes` (which great-general-like unit the XP of that combat feeds, e.g. naval combats ->
  `UNIT_GREAT_ADMIRAL`, hunter -> `UNIT_GREAT_HUNTER`, `XML\Units\CIV4UnitCombatInfos.xml` 1099, 9135); combat modifiers
  `UnitCombatMods`, targets, defender lists; the unit-combat tags themselves can carry stats (`iWithdrawalChange`,
  visibility, `iCityAttack` ...) that apply to every unit having them; `EraType` / `ReligionType` / `CultureType` make the
  engine auto-assign them (3.2 trap 9); `OnGameOptions` (Combat Equipment 87, Size Matters 34) switch them on per game.
* Minimal entry: `<UnitCombatInfo><Type>UNITCOMBAT_HZ_X</Type><Description>TXT_KEY_UNITCOMBAT_HZ_X</Description>
  <Button>Art/Interface/Buttons/...dds</Button></UnitCombatInfo>` (the Cultures entries carry only these plus
  `CultureType`), root `<Civ4UnitCombatInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml"><UnitCombatInfos>`
  (GUESS for the module root - copy the header of `Cultures_CIV4UnitCombatInfos.xml`).
* Saves: unit combats are remapped by Type string (`REMAPPED_CLASS_TYPE_COMBATINFOS`, `CvTaggedSaveFormatWrapper.cpp`
  708-716; the unit's combat arrays read with allowMissing = true, `CvUnit.cpp` 21655-22104): adding is save-safe.
* UI: sub-combats show in the unit help / pedia as icons (GUESS: the hover lists them - many units already show 15-20).
  Performance: dozens of loops run over all unit combats per promotion check (e.g. `MinEraType`, 19340); 1,068 already,
  +50 is noise (GUESS).
* **UnitAI types are a fixed C++ enum** (`UnitAITypes`, `SRC\CvEnums.h` ~1440-1502, `NUM_UNITAI_TYPES`); a new UnitAI
  is IMPOSSIBLE without a DLL change (and its AI code). Other unit-side classes that DO load from modules:
  `CIV4SpecialUnitInfos` (cargo classes, e.g. `SPECIALUNIT_FIGHTER`, `SPECIALUNIT_PEOPLE`), `CIV4PromotionLineInfos`,
  `CIV4MissionInfos` (pack precedent `MISSION_HZ_PERFORM`, RUN), `CIV4OutcomeInfos` (RUN), `CIV4AutomateInfos` (needs the
  DLL side - QP's Automate Tour was a DLL change), `HeritageInfos` (`Civilizations` folder, 113 live).

## 7. Q6 - Unique and culture units

### 7.1 How C2C does "unique" units today (READ; example = Quechua)

1. Every civilization starts with regional buildings in its `FreeBuildings`: e.g. Vietnam `BUILDING_PALACE`,
   `BUILDING_C_N_ASIAN`, `BUILDING_C_AC_ASIAN` (`Modules\Horizons\Horizons_AP_CIV4CivilizationInfos.xml`). Civilization
   free buildings go into the FIRST city and move with the capital (`SRC\CvCity.cpp` 391-396, `CvPlayer.cpp`
   11454-11461). `BUILDING_C_N_ASIAN` has `<FreeBuilding>BUILDING_C_AC_ASIAN</FreeBuilding>`
   (`XML\Buildings\zCultures_CIV4BuildingInfos.xml` 927-937) = the regional "C_AC" building in EVERY city of the player.
   A `C_AD_` building (palace + 3 `C_L_` buildings) adopts a foreign region the same way (lines 140-160).
2. `BUILDING_C_L_<REGION>` (cost 100, needs `C_AC` in the city) and then **culture wonders** `BUILDING_CULTURE_<X>`
   (`Modules\Cultures\Cultures_CIV4BuildingInfos.xml`, 399 of them): `iMaxGlobalInstances 1`, `bNoLimit`,
   `SPECIALBUILDING_C2C_CULTURE`, a tech, a vicinity bonus / terrain, `PrereqInCityBuildings` = `C_AC_<REGION>` AND
   `C_L_<REGION>` (an AND list: `CvCity.cpp` 2889-2903; some need two regions, e.g. Haitian: North-American + European +
   African), and `ExtraFreeBonuses` -> one **culture BONUS** `BONUS_QUECHUA` (`BONUSCLASS_CULTURE`,
   `Cultures_CIV4BonusInfos.xml` 1041).
3. Units: `UNIT_INCAN_QUECHUA` (Chasquis) has `BonusType BONUS_QUECHUA` (+ copper/bronze/iron wares), tech Bronze
   Working; heroes likewise (`UNIT_ITZCOATL`: `BonusType BONUS_AZTEC`, `iMaxGlobalInstances 1`). The engine adds the
   matching `UNITCOMBAT_CULTURE_QUECHUA` sub-combat automatically (`CvUnitInfo.cpp` 5935-5960). Barbarians and start
   units ignore culture-bonus units (`CvTeam::isUnitBonusEnabledByTech`, `CvTeam.cpp` 1993-2020).
4. **The culture bonus is an ordinary resource: it can be traded** (`CvPlayer::canTradeItem` TRADE_RESOURCES has no
   class exception, `SRC\CvPlayer.cpp` 5286-5306) - so a "culture unit" belongs to whoever owns or imports the bonus,
   not to a civilization. All 404 culture units and all 404 heroes use this gate.

### 7.2 What the pack's 20 civilizations have (READ)

Pack civs: AP 8 (Vietnam, Majapahit, Chola, Nubia, Swahili, Kongo, Phoenicia, Armenia), AQ 8 (Georgia, Hungary,
Venice, Huns, Mapuche, Shawnee, Haiti, Gran Colombia), LD 4 new (Scythia, Tibet, Poland, Benin) + 8 merge entries that
only add leaders to core civs. **No pack civ has a unique unit, building or culture of its own**; each has the
generic regional buildings and an existing art style. The Cultures module already contains a matching culture for 18
of the 20 (each with exactly ONE culture unit and 0-2 heroes):

| civ | culture building (tech) | unit | heroes |
|---|---|---|---|
| Vietnam | VIETNAMESE (Steel) | Vietcong | Quang Trung, Trieu Thi Trinh |
| Majapahit | JAVANESE (Copper Working; Oceanian region - the civ's region) / INDONESIAN (Asian region - not its own) | Taruma Warrior / Silat | Diponegoro / Ken Arok |
| Chola | CHOLA (Aesthetics) | Kallarani | Karikala Chola, Rajaraja Chola I |
| Nubia | NUBIAN (Archery) | Kushite Archer | Taharqa |
| Swahili | SWAHILI (Literature) | Siyu Warrior | Shehe Mvita, Sinbad the Sailor |
| Kongo | KONGOLESE (Copper Working) | Pombos | Lukeni Lua Nimi, Pedro II |
| Phoenicia | PHOENICIAN (Sailing) | Phoenician Bireme | Baal-Eser II, Ithobaal I |
| Armenia | ARMENIAN (Armored Cavalry) | Nakharar | Hayk, Leo I |
| Georgia | GEORGIAN (Pottery) | Monaspa Guard | Vakhtang VI |
| Hungary | HUNGARIAN (Feudalism) | Hussar | Stephen I, Arpad |
| Venice | VENETIAN (Writing) | Galliot | Enrico Dandolo |
| Huns | HUN (Animal Riding) | Tarkan | - |
| Mapuche | MAPUCHE (Heat Treatment) | Ironwood Clubman | - |
| Shawnee | none found | - | - |
| Haiti | HAITIAN (Colonialism; needs N-American + European + African region buildings) | Haitian Rebel | - |
| Gran Colombia | COLOMBIAN (Education; + European region) | Search Bloc | Peter Claver |
| Scythia | SCYTHIAN (Mounted Archery; + European region) | Scythian Horse Archer | - |
| Tibet | TIBETAN (Meditation) | Dob Dob | Gesar, Trisong Detsen |
| Poland | POLISH (Theology) | Winged Cavalry | Jadwiga, Casimir III |
| Benin | BENIN (Feudalism) | Benin Warbow | Ozolua, Ewuare the Great |

Any player of the right region can build those wonders (one per world), so they are not "theirs".

### 7.3 What "a unique unit for each pack civilization" would need

* **Live pattern to mirror (RISKY only in testing, pure XML):** per civ a pair of never-buildable buildings
  `BUILDING_HZ_C_N_<CIV>` (with `<FreeBuilding>BUILDING_HZ_C_AC_<CIV></FreeBuilding>`) and `BUILDING_HZ_C_AC_<CIV>`,
  both added to the civ's `FreeBuildings` (as `C_N_ASIAN` / `C_AC_ASIAN` are); the unique unit gets
  `PrereqAndBuildings BUILDING_HZ_C_AC_<CIV>` -> trainable in every city of that civilization, nowhere else; captured
  cities lose it if the buildings are `bNeverCapture` (as the regional ones). The engine already treats a unit gated on
  a playable civilization's free building as a "civilization unit": excluded from barbarian spawns and from other civs'
  start units (`CvUnitInfo::isCivilizationUnit`, `SRC\CvUnitInfo.cpp` 431-462; `CvGame.cpp` 6893, 11243;
  `CvPlayer.cpp` 1942). The Neanderthal civilization's 33 units use exactly this (gates `C_AC_NEANDERTHAL` +
  `C_L_NEANDERTHAL`).
* The 16 pack civs of AP / AQ / LD are pack files - edit their `FreeBuildings` directly. The 8 core civs that LD
  merges: a merge entry's `FreeBuildings` list is united with the live one (`CvCivilizationInfo::copyNonDefaults`,
  `CvInfos.cpp` 10969 `CopyNonDefaultsFromVector`, READ) - but civilizations were not checked for other merge losses.
* **Old saves:** civilization free buildings are placed only when the first city is founded or the capital moves, so a
  running game never gets them (READ, 7.1 step 1) -> the unique units appear only in new games (or after a capital
  move). Say so in the pedia.
* Alternatives and why not: culture bonus (tradeable, world-unique wonder - not civ-specific); heritage
  (`PrereqAndHeritage` on units works, `CvPlayer.cpp` 6593-6615, but a player only gains heritage through a unit's
  heritage mission and there is no Python `setHeritage`, only `hasHeritage`, `CvPythonPlayerLoader.cpp` 456);
  leader trait + `TrainCondition` `Has GOM_TRAIT` (works per owner, `CvGameObject.cpp` 1239-1243, but every leader of
  the civ needs the trait and traits change AI/leader screens); `EnabledCivilizationTypes` (NPC only).
* Art: a pack civ's unique unit can use a re-skinned model (4.3) or a culture unit's art define of the same people.

## 8. Q7 - Great people and named units

* Great-person units (unbuildable, `iCost -1`, `Combat UNITCOMBAT_PRODIGY`): `UNIT_PROPHET`, `UNIT_ARTIST`,
  `UNIT_SCIENTIST`, `UNIT_MERCHANT`, `UNIT_GREAT_ENGINEER`, `UNIT_GREAT_GENERAL`, `UNIT_GREAT_ADMIRAL`,
  `UNIT_GREAT_HUNTER`, `UNIT_GREAT_SPY`, `UNIT_DOCTOR`, `UNIT_GREAT_STATESMAN`, `UNIT_GREAT_DETECTIVE` (12). Plus the
  Warlord line (8 buildable "Warlord" captains Cla x34 -> Ste x146, `UNITAI_GENERAL`) and the 8 Master hunters.
* **City great people:** specialists and buildings carry `GreatPeopleUnitType` + a rate; the city accumulates points
  per unit type and births a weighted pick (BtS logic). Sources (READ, live XML): specialists - 9 types (Priest ->
  Prophet ... Detective, Statesman, Spy, Doctor; `XML\GameInfo\CIV4SpecialistInfos.xml`); buildings - Scientist 184,
  Artist 161, Engineer 134, Merchant 130, Prophet 117, Spy 31, Doctor 31, Statesman 17, General 12, Admiral 6,
  Detective 2.
* **Military great people from XP:** combat XP of a unit is credited to a great-general type
  (`CvPlayer::setCombatExperience`, `SRC\CvPlayer.cpp` 11753-11790; default `UNIT_GREAT_GENERAL`); unit combats map
  their XP to other types with `GGptsforUnitTypes` (naval -> Great Admiral, hunter -> Great Hunter); the type with most
  points is born when the military threshold is reached (`getGreatGeneralTypetoAssign` 30455, 30427-30435).
* **Names:** `UniqueNames` merge entries (Type + `UniqueNames` + restated `FormationType`), appended to the live list,
  duplicates dropped; at birth a random unused name is taken (PJ notes, `CvUnitInfo.cpp` 5856-5868, `CvUnit.cpp`
  377-394; RUN - PJ / AG / SG installed). 165 + further names added so far.
* **A new great-person type (RISKY):** a new unbuildable unit (clone `UNIT_GREAT_STATESMAN` or `UNIT_DOCTOR`) fed by
  buildings' `GreatPeopleUnitType` (or a new specialist, heavier), with its actions (join city as a great specialist via
  `GreatPeoples`, `Buildings` it can construct, `Actions` outcomes). Constraints: its `DefaultUnitAI` must be one of the
  existing GP UnitAIs (PROPHET / ARTIST / SCIENTIST / MERCHANT / ENGINEER / GENERAL / GREAT_HUNTER / GREAT_ADMIRAL /
  SPY), whose AI code then decides what the AI does with it (GUESS: it joins cities / builds what that AI type knows);
  a building merge entry LOSES `GreatPeopleUnitType` unless restated (memory `c2c-merge-entry-losses`). A military GP
  type: a unit-combat `GGptsforUnitTypes` entry pointing at the new unit (merge on a live unit combat - its merge
  behaviour was not checked: GUESS, test).

## 9. Q8 - Special roles a designer must know

* **Property units (crime, disease, pollution, education, tourism):** a unit's `PropertyManipulators` with
  `PROPERTYSOURCE_CONSTANT`, `GAMEOBJECT_CITY` / `GAMEOBJECT_PLOT`, `RELATION_SAME_PLOT`, `iAmountPerTurn` (UA
  Bonesetter: disease -5 city / -2 plot). 66 live general units carry them: health care 20, law enforcement 14,
  criminals 14, entertainers 6, ruffians 5, strike teams 3, others. Properties (`XML\GameInfo\CIV4PropertyInfos.xml`):
  CRIME AIWeight -150, DISEASE -150, EDUCATION +50, AIR / WATER POLLUTION -50, TOURISM +1 - all `bSourceDrain` 1;
  FLAMMABILITY -50 without `bSourceDrain`. The city AI orders property-control units only for `bSourceDrain` properties
  (`CvCityAI::AI_choosePropertyControlUnit`, calls at `SRC\CvCityAI.cpp` 1535, 2478, 2511, 3400; UA notes: a fire
  brigade would never be built). A unit is "positive" / "negative" by the sign of property value x AIWeight
  (`CvPlayerAI::AI_unitPropertyValue` 10216-10235): PROPERTY_CONTROL needs positive (`AI_unitValue` 10436-10441),
  criminals are negative and are mostly NPC / infiltrator units.
* **Law enforcement vs criminals:** police reduce crime and can investigate (`bInvestigate`, `iInvestigation`,
  UNITAI_INVESTIGATOR); criminals add crime, `bBlendIntoCity` (UNITAI_INFILTRATOR), `bHiddenNationality`; the
  Hide & Seek option adds visibility / invisibility intensities (70 promotions, 20 lines).
* **Healers:** `HealUnitCombatTypes` (per healed class: `UNITCOMBAT_HEALS_AS_PEOPLE`, `HEALS_AS_ANIMALS`, mechanical
  ...; `iHeal`, `iAdjacentHeal`), `iNumHealSupport`; UNITAI_HEALER valid if `AI_unitHealerValue` > 0 (10427-10435);
  the city AI calls `AI_chooseHealerUnit` (3409).
* **Hunters and animals:** hunters (`UNITCOMBAT_HUNTER`, `UNITAI_HUNTER`, `iAnimalCombat`, animal combat mods) kill
  animals; an animal's `KillOutcomes` give `OUTCOME_SUBDUE` with a chance -> a subdued-animal unit
  (`XML\Units\U_Animals_CIV4UnitInfos.xml` 91-115). Subdued animals (`U_Animals_Subdued_CIV4UnitInfos.xml`, 260, most
  `iCost -1`) carry `Buildings` (they can found zoos / taxidermists) and `Heritage` (folklore heritage, 113
  `HeritageInfos`, mission MISSION_HERITAGE consumes the unit, `CvUnit::addHeritage` `CvUnit.cpp` 10112-10125). The AI
  uses outcome missions only for workers and subdued animals (memory `c2c-outcome-mission-python`).
* **Traders / caravans:** gold trade missions (`iBaseTrade`, `iTradeMultiplier`, sea "merchant" ships), hurry
  production (`iBaseHurry` or the `<Actions>` MISSION_HURRY_PRODUCTION_CARAVAN block of Supply Freight), food
  (`iBaseFoodChange`, built-in MISSION_HURRY_FOOD, capped at the growth box). All UNITAI_MERCHANT: human-only (AI does
  not train them; UN notes, 10.1). `iInstanceCostModifier` +n percent per owned copy (`CvPlayer.cpp` 7159-7164).
* **Missionaries / executives:** no `PrereqTech`; gated by religion / corporation (`PrereqReligion`,
  `ReligionSpreads`, `CorporationSpreads`); UNITAI_MISSIONARY valid only while the area needs spreads (10569-10600).
* **Workers by era:** Gatherer Pre x2 -> Worker Anc x19 / animal workers Anc x25 (Dog, Buffalo, Mule, Elephant, Llama,
  Camel) -> Industrial Era Worker x71 -> Modern Era Worker x82 -> Clones x113 -> Android Servitor x121; Bulldozer x75,
  Park Ranger x69 / Ecologist x87; Earth sea: Workboat Pre x14 / Anc x22 / Med x45 / Ind x68, Offshore Platform x80,
  Constructor Ship x102, Extraction Facility x117; space: 26 SPACE_WORKER types from Space Shuttle x93 to
  Hyperintelligent Work Crew x149 (per body: lunar / Martian / Venus workers, construction ship, work crews).
  The AI's worker value = builds x work rate (10312-10318, 10775-10785).
* **Game options that switch whole families** (READ, live XML): units - `GAMEOPTION_ADVANCED_NUKES` (9 units need it),
  `NO_EVENTS` (4 units off), `RELIGION_INQUISITIONS` (1); unit combats - `COMBAT_EQUIPMENT` (87), `COMBAT_SIZE_MATTERS`
  (34); promotions - Size Matters 85, Hide & Seek 70, Without Warning 39, Fight or Flight 31; `NO_NATIONAL_UNIT_LIMIT`
  disables `iMaxPlayerInstances`. Size Matters changes how units read: group / size / quality sub-combats
  (`UNITCOMBAT_GROUP_*`, `SIZE_*`, `QUALITY_*`) then scale strength and cargo (`CvUnitInfo::doPostLoadCaching`
  5986ff); a new unit must carry one of each, copied from its clone.

## 10. Q9 - What makes the AI build and use a unit

### 10.1 Training (READ, `CvPlayerAI::AI_unitValue`, `SRC\CvPlayerAI.cpp` 10237-10760)

For a requested UnitAI the value is 0 unless ALL hold:
1. the unit's domain equals the UnitAI's domain (ICBM excepted, 10245);
2. the UnitAI is not in `NotUnitAIs` (10250);
3. `bFound` units only for UNITAI_SETTLE (10256);
4. a **capability test** per UnitAI passes (10266-10730): ATTACK / PILLAGE / RESERVE need `iCombat` > 0 and not
   `bOnlyDefensive`; ATTACK_CITY also not `bNoCapture`; COLLATERAL needs collateral damage; COUNTER needs a combat
   bonus vs. something; CITY_DEFENSE needs combat and a defensive bonus; HEALER needs heal value; PROPERTY_CONTROL a
   positive property value; INVESTIGATOR `iInvestigation`; INFILTRATOR `bBlendIntoCity`; EXPLORE combat and map
   reveal; WORKER builds; MISSIONARY spreads that the area needs; ICBM nuke range; sea roles combat / cargo; PIRATE_SEA
   always hostile + hidden nationality; air roles air combat / interception / suicide; PARADROP drop range;
5. the unit lists the UnitAI in `UnitAIs` - except HUNTER, HUNTER_ESCORT, ESCORT, EXPLORE, UNKNOWN, where capability
   alone suffices (10733).
**UNITAI_MERCHANT, ENGINEER, GENERAL, PROPHET, ARTIST, SCIENTIST, SPY, GREAT_HUNTER, GREAT_ADMIRAL and
ATTACK_CITY_LEMMING never pass step 4** (10717-10728): the AI never trains units for those roles. Value then =
1 + `iAIWeight` + role-specific scoring (combat value, moves, healer / property value...).

### 10.2 Traps

* **Never built:** missing `UnitAIs` entry; a role whose capability the unit lacks (an attack unit with
  `bOnlyDefensive`, a city defender with `bNoDefensiveBonus`); a domain mismatch (space hulls are `DOMAIN_LAND` and
  use land roles - fine); civilian roles of point 10.1; gates the AI rarely meets (culture bonus, deep building chains -
  the UN Assault Lander's Martian Spaceport); `MAPCATEGORY_GALACTIC` units on the Sol map (2.2). Outcome-mission units
  are useless to the AI even when built (memory).
* **Built too much (GUESS, from the code shape):** the AI asks per UnitAI and takes the best-valued unit, so a new unit
  that is strictly better per hammer than its peers for a common role (CITY_DEFENSE, ATTACK, PROPERTY_CONTROL) will be
  chosen everywhere that role is requested; a large `iAIWeight` does the same. Brakes: `iInstanceCostModifier`,
  `iMaxPlayerInstances`, upkeep, a gate building. Keep new units on the existing strength / cost curve between their
  line neighbours (UA convention).
* **Promotion use:** see 5.4 - give exotic promotions an `AIWeightbyUnitCombatTypes` entry.
* The player's game is big (161 cities, memory `c2c-performance-findings`): every new unit type adds a little to the
  per-city "best unit" search (`AI_bestUnitAI`, `CvCityAI.cpp` 3809) - 100 more units is ~5 percent of 2,053 (GUESS:
  negligible next to the 1,203-promotion loops).

## 11. Author checklist / templates

### 11.1 Units

Rule: **copy the nearest live unit of the same role completely** (its `SubCombatTypes`, `UnitAIs`, `UnitMeshGroups`,
`FormationType`), then change Type, texts, art tag, tech, cost, strength, gates, upgrades, and list every difference in
the notes (UA convention). The skeletons show the tags that must be right; `...` = keep the clone's block.

**(a) Melee / gunpowder land unit** - clone `UNIT_RIFLEMAN` / `UNIT_LIGHT_SWORDSMAN`, or the pack's
`UNIT_HZ_BOLT_ACTION_RIFLEMAN` / `UNIT_HZ_SICKLE_SWORDSMAN` (`Modules\Horizons\Horizons_UA_CIV4UnitInfos.xml`):
```xml
<UnitInfo>
  <Type>UNIT_HZ_X</Type>
  <Combat>UNITCOMBAT_GUN</Combat>
  <SubCombatTypes>...clone's 13-16 entries; UNITCOMBAT_COMBATANT is what most promotion lines need...</SubCombatTypes>
  <Domain>DOMAIN_LAND</Domain>
  <MapCategoryTypes><MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType></MapCategoryTypes>  <!-- never omit -->
  <DefaultUnitAI>UNITAI_CITY_DEFENSE</DefaultUnitAI>
  <Description>TXT_KEY_UNIT_HZ_X</Description>
  <Civilopedia>TXT_KEY_UNIT_HZ_X_PEDIA</Civilopedia>
  <Help>TXT_KEY_UNIT_HZ_X_HELP</Help>
  <Advisor>ADVISOR_MILITARY</Advisor>
  <bMilitaryHappiness>1</bMilitaryHappiness><bMilitarySupport>1</bMilitarySupport>
  <bMilitaryProduction>1</bMilitaryProduction><bPillage>1</bPillage><bMilitaryTrade>1</bMilitaryTrade>
  <UnitUpgrades><UnitType>UNIT_NEXT_STEP</UnitType></UnitUpgrades>
  <UnitAIs>...each role the AI may train it for (ATTACK, CITY_DEFENSE, COUNTER, RESERVE ...)...</UnitAIs>
  <PrereqTech>TECH_X</PrereqTech>
  <PrereqBonuses><BonusType>BONUS_FIREARMS</BonusType></PrereqBonuses>  <!-- OR list; <BonusType> = AND -->
  <iCost>560</iCost><iBaseUpkeep>3</iBaseUpkeep><iMoves>1</iMoves><iCombat>28</iCombat>
  <iXPValueAttack>4</iXPValueAttack><iXPValueDefense>2</iXPValueDefense><iAsset>..</iAsset><iPower>..</iPower>
  <UnitMeshGroups>...clone's sizes; group 0 EarlyArtDefineTag = ART_DEF_UNIT_HZ_X (gives the button)...</UnitMeshGroups>
  <FormationType>FORMATION_TYPE_DEFAULT</FormationType>
  <ObsoleteTech>TECH_of_the_upgrade_target</ObsoleteTech>  <!-- pack convention -->
</UnitInfo>
```
**(b) Mounted** - clone `UNIT_KNIGHT` or `UNIT_HZ_TOWER_ELEPHANT`: `UNITCOMBAT_MOUNTED`, the clone's mount / motility
sub-combats, the animal `BonusType` (`BONUS_HORSE`, `BONUS_ELEPHANTS`) and any trainer-building gate the clone has,
`iMoves 2`, the clone's `FormationType`.
**(c) Ship** - clone `UNIT_HZ_LONGSHIP` (UA): `DOMAIN_SEA`, `MAPCATEGORY_EARTH`, `UNITCOMBAT_WOODEN_SHIPS` (STEAM /
DIESEL / NUCLEAR_SHIPS later), `UNITAI_*_SEA` list, `PrereqAndBuildings` shipyard, `iMinAreaSize`,
`TerrainImpassableTypes` + `TerrainPassableTechs` (ocean by tech), `bRenderBelowWater`, `bMechanized`, `iCargo` +
`SpecialCargo` for transports / carriers, **`FORMATION_TYPE_MACHINE`**.
**(d) Aircraft** - clone `UNIT_JET_FIGHTER` (`XML\Units\U_Air_CIV4UnitInfos.xml`): `DOMAIN_AIR`, `Special
SPECIALUNIT_FIGHTER` (what carriers load), `iMoves 1`, `iAirRange`, `iAirUnitCap 1`, `iAirCombat`, `iAirCombatLimit`,
`iInterceptionProbability` (fighter) / `iBombRate` (bomber), the clone's `bDCMAirBomb1..4` + `bDCMFighterEngage`,
`PrereqOrBuildings` airbase, `TrainCondition <And><Has><GOMType>GOM_BONUS</GOMType><ID>BONUS_AIRCRAFT</ID></Has>...`,
`FORMATION_TYPE_MACHINE`; UnitAIs DEFENSE_AIR / CARRIER_AIR (fighters), ATTACK_AIR (bombers).
**(e) Civilian** - worker: clone `UNIT_WORKER` / `UNIT_HZ_HYDRAULIC_ENGINEERS` (`UNITCOMBAT_WORKER`, `UNITAI_WORKER`,
`Builds`, `iWorkRate`); trader: clone `UNIT_SUPPLY_FREIGHT` or `UNIT_HZ_DHOW` (human-only); performer /
missionary-like: clone a QP troupe (`Horizons_QP_CIV4UnitInfos.xml`, own mission + outcome + Python, RUN) or `UNIT_BARD`;
property civilian (healer, police): clone `UNIT_HEALER` / `UNIT_HZ_BONESETTER` - `Special SPECIALUNIT_PEOPLE`,
`PropertyManipulators` (see 9), `DefaultUnitAI UNITAI_PROPERTY_CONTROL` (+ UNITAI_HEALER), `bOnlyDefensive`,
`bNoCapture`, `HealUnitCombatTypes`, `iNumHealSupport`.
**(f) Space unit (Sol map)** - clone `UNIT_HZ_PATROL_CORVETTE` (`Horizons_UN_CIV4UnitInfos.xml`) or P2K
`UNIT_ATTACKSHIP`:
```xml
<UnitInfo>
  <Type>UNIT_HZ_X</Type>
  <Combat>UNITCOMBAT_NUCLEAR_SPACESHIP</Combat>
  <SubCombatTypes>   <!-- NEW for space: without it the hull takes 1 promotion; give it COMBATANT + a new space class -->
    <SubCombatType>UNITCOMBAT_COMBATANT</SubCombatType>
    <SubCombatType>UNITCOMBAT_HZ_SPACE_HULL</SubCombatType>
  </SubCombatTypes>
  <Domain>DOMAIN_LAND</Domain>   <!-- space is land terrain -->
  <MapCategoryTypes>
    <MapCategoryType>MAPCATEGORY_CISLUNAR</MapCategoryType>
    <MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType>
    <MapCategoryType>MAPCATEGORY_JOVIAN</MapCategoryType>   <!-- + LUNAR MARTIAN VENUSIAN TITANIC to land on bodies -->
  </MapCategoryTypes>
  <DefaultUnitAI>UNITAI_ATTACK</DefaultUnitAI>
  ...texts, Advisor...
  <bCanMoveAllTerrain>1</bCanMoveAllTerrain><bCanMoveImpassable>1</bCanMoveImpassable>
  <UnitAIs>...ATTACK, ATTACK_CITY, COUNTER...</UnitAIs>
  <PrereqOrBuildings><BuildingType>BUILDING_CISLUNAR_DRYDOCK</BuildingType><BuildingType>BUILDING_DEEP_SPACE_DOCKING_BAY</BuildingType></PrereqOrBuildings>
  <PrereqTech>TECH_X</PrereqTech>
  <iCost>4850</iCost><iHurryCostModifier>10000</iHurryCostModifier><iMoves>12</iMoves><iCombat>150</iCombat>
  <UnitMeshGroups>...single ship...</UnitMeshGroups>
  <FormationType>FORMATION_TYPE_DEFAULT</FormationType>
</UnitInfo>
```
Adding `UNITCOMBAT_COMBATANT` lets the generic lines (Combat I-VI ...) apply too; whether that is wanted is a design
choice (test 4). Immobile defender: clone `UNIT_DEEPSPACE_INFANTRY` / `UNIT_HZ_SWARM_GUARDIAN` (`DOMAIN_IMMOBILE`,
`bOnlyDefensive`).
**(g) Hero / world-limited unit** - clone `UNIT_ITZCOATL` (`Modules\Cultures\Cultures_Heroes_CIV4UnitInfos.xml`):
`<iMaxGlobalInstances>1</iMaxGlobalInstances>` right after Type, `Combat UNITCOMBAT_HERO`, a gate (culture
`BonusType`, or `PrereqOrBuildings` / `PrereqAndBuildings` of a wonder as AX's worldships), `LeaderPromotion
PROMOTION_LEADER` (may attach as a warlord), `GreatPeoples` `SPECIALIST_GREAT_MILITARY_INSTRUCTOR` (may settle),
`FreePromotions`, `bMilitaryHappiness`. A lost hero is gone for the game (trap 3).

Art define for any of them: copy the live define, change only `Type` and `<Button>` (and `fScale` / `NIF` for a
re-scale or re-skin, 4.3); keep `KFM` pointing at the live folder.

### 11.2 Promotions

**(a) Ordinary earned promotion** (module file `Modules\Horizons\Horizons_<B>_CIV4PromotionInfos.xml`, root
`<Civ4PromotionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml"><PromotionInfos>` - GUESS for the exact
root: copy the TB module header `Modules\Thunderbrd\Traits\C2C_TB_CIV4PromotionInfos.xml`):
```xml
<PromotionInfo>
  <Type>PROMOTION_HZ_X</Type>
  <Description>TXT_KEY_PROMOTION_HZ_X</Description>
  <Help>TXT_KEY_PROMOTION_HZ_X_HELP</Help>          <!-- optional (34 live) -->
  <Sound>AS2D_IF_LEVELUP</Sound>
  <PromotionPrereqOr1>PROMOTION_COMBAT2</PromotionPrereqOr1>   <!-- optional -->
  <TechPrereq>TECH_X</TechPrereq>
  <iCombatPercent>10</iCombatPercent>               <!-- effects the AI values (5.4) -->
  <UnitCombats>                                     <!-- WHO may take it; without a line this is the only qualifier -->
    <UnitCombat><UnitCombatType>UNITCOMBAT_HZ_SPACE_HULL</UnitCombatType><bUnitCombat>1</bUnitCombat></UnitCombat>
  </UnitCombats>
  <NotOnUnitCombatTypes><NotOnUnitCombatType>UNITCOMBAT_PACIFIST</NotOnUnitCombatType></NotOnUnitCombatTypes>
  <Button>Art/Interface/Buttons/Horizons/hz_x.dds</Button>
</PromotionInfo>
```
(live model: `PROMOTION_FANATIC`, `XML\Units\CIV4PromotionInfos.xml`.)
**(b) Building-granted promotion:** the promotion as (a) (it may have no tech - free grants skip tech and prerequisite
promotions, but it still needs qualifying `UnitCombats`), and on the building:
```xml
<FreePromoTypes>
  <FreePromoType>
    <PromotionType>PROMOTION_HZ_X</PromotionType>
    <FreePromotionCondition><Has><GOMType>GOM_UNITCOMBAT</GOMType><ID>UNITCOMBAT_HZ_SPACE_HULL</ID></Has></FreePromotionCondition>  <!-- optional -->
  </FreePromoType>
</FreePromoTypes>
<bApplyFreePromotionOnMove>1</bApplyFreePromotionOnMove>   <!-- optional: also units that enter the city -->
```
Scope: units BUILT in that city (and, with the flag, units standing there), not empire-wide (5.3). Live: Alamut
(`GreatWonders_CIV4BuildingInfos.xml` 471-475), conditions in `GroupWonders_CIV4BuildingInfos.xml` 1617-1628. A building
merge entry would LOSE `GreatPeopleUnitType` etc. (memory) - put new grants on new buildings.
**(c) A promotion line of 3-5 ranks** (`Horizons_<B>_CIV4PromotionLineInfos.xml`, model `PROMOTIONLINE_COMBAT` and
`PROMOTION_COMBAT1/2`):
```xml
<PromotionLineInfo>
  <Type>PROMOTIONLINE_HZ_X</Type>
  <Description>TXT_KEY_PROMOTIONLINE_HZ_X</Description>
  <Button>Art/Interface/Buttons/Horizons/hz_x1.dds</Button>
  <UnitCombatPrereqTypes><UnitCombatPrereqType>UNITCOMBAT_HZ_SPACE_HULL</UnitCombatPrereqType></UnitCombatPrereqTypes>
  <NotOnUnitCombatTypes><NotOnUnitCombatType>UNITCOMBAT_PACIFIST</NotOnUnitCombatType></NotOnUnitCombatTypes>
</PromotionLineInfo>
<!-- ranks, in the promotion file -->
<PromotionInfo><Type>PROMOTION_HZ_X1</Type>...<PromotionLine>PROMOTIONLINE_HZ_X</PromotionLine><iLinePriority>1</iLinePriority>...</PromotionInfo>
<PromotionInfo><Type>PROMOTION_HZ_X2</Type>...<PromotionPrereq>PROMOTION_HZ_X1</PromotionPrereq>
  <PromotionLine>PROMOTIONLINE_HZ_X</PromotionLine><iLinePriority>2</iLinePriority>...</PromotionInfo>
<!-- ... X3..X5 with priority 3..5; rank n needs a rank of priority n-1 (engine rule) -->
```
Checklist: every rank has `Button`, `Sound`, a TXT key; `OnGameOptions` on each RANK if wanted (line-level is not
enforced); give exotic effects an `AIWeightbyUnitCombatTypes`; `MapCategoryTypes` on the promotion for space-only
effects; keep `iLinePriority` contiguous. The validator knows PromotionInfo but not PromotionLineInfo / UnitCombatInfo
yet (3.1).

## 12. Tests needed in the game

1. **New unit loads and trains** (one Earth, one space unit): pedia entry, button, model at the right size, trainable
   only where its map categories / gates allow; a space unit has no build button in an Earth city.
2. **Re-skin**: a copied NIF with a byte-patched texture name AND a folder-copy re-skin (same bare name, new folder) -
   both show the new texture with team colour; `resmgr.log` clean (memory `bench-pictures`, `c2c-3d-model-pipeline`).
3. **Static art3d hull with a borrowed ship KFM**: idle / move / attack play without errors (missing KF targets ignored).
4. **Space promotions**: a hull with `SubCombatTypes` COMBATANT + `UNITCOMBAT_HZ_SPACE_HULL` gains XP, offers the new
   line (and Combat I..), AI ships pick a rank (`AI_promote`, BBAI log at unit log level > 2).
5. **Promotion button plain path** `Art/Interface/Buttons/Horizons/hz_*.dds` shows (expected, 745 live precedents).
6. **Old save + new units / promotions / unit combats**: the player's save loads, nothing shifted (expected from the
   class-mapping code); new units appear in build lists when their tech is known.
7. **Civ-unique gate** (7.3) in a NEW game: the pack civ's cities can train the unit, another civ cannot, a captured
   city cannot, barbarians never spawn it; and confirm an OLD save never gets it.
8. **AI soak** (autoplay 30+ turns on a late save): the AI trains the new military units for their listed roles and
   does not flood one type; human-only civilians stay human-only.
9. `GAMEOPTION_NO_NATIONAL_UNIT_LIMIT` on/off in the user's game (decides whether `iMaxPlayerInstances` caps work), and
   which Combat options (Size Matters, Hide & Seek, Equipment) are on - they decide which sub-combats / promotions apply.
