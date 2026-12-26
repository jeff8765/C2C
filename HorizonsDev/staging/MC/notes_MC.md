# Batch MC (round 8 "Crescendo") - fourteen units of the Industrial and Atomic eras

Author: agent r8-mc, 2026-11-14. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family Units), `content\ROUND8_GUIDE.md` section 6
row MC, `content\r8\ENGINE_FACTS_R8_UNITS.md` sections 1-3, 10, 11.1, model batch `staging\UA`.

## Files

| file | what |
|---|---|
| `Modules/Horizons/Horizons_MC_CIV4UnitInfos.xml` | the 14 units |
| `Modules/Horizons/zDepend_Horizons_MC_CIV4UnitInfos.xml` | 15 sparse merge entries: upgrade edges from live units INTO the MC units |
| `Modules/Horizons/Horizons_MC_CIV4ArtDefines_Unit.xml` | 14 art defines, each a copy of a live define (new Type, Button, sometimes fScale) |
| `XML/GameText/Modules/Horizons/Horizons_MC_CIV4GameText.xml` | 42 keys: name, `_PEDIA`, `_HELP` per unit |
| `art_MC.tsv` | 14 `icon` rows (`hz_<name>`) |
| `_work/gen_mc.py` | the generator: ONE table (clone source + edits, TEXT, ART_REQ); writes everything above and `_work/units_MC.tsv` |
| `_work/verify_mc.py` | batch checker (rules R1-R10 in its docstring); writes `_work/diff_out.txt` (tag-by-tag diff of each unit against its clone source) |
| `_work/brief.py`, `show.py`, `artfind.py`, `bonusinfo.py`, `promo.py` | read-only survey helpers |

Proof (last runs): `python tools/hz_validate.py staging/MC` -> `ERRORS: 0   WARNINGS: 0`;
`python staging/MC/_work/verify_mc.py` -> `MC CHECK: 0 errors` (one note: the Long-Range Patrol's OR list holds Biofuel,
which comes later; Petroleum Products in the same OR list is available - the Motorcycle has the same list).

No new missions, outcomes, promotions, unit combats, builds or Python. No live unit is changed except by the 15 merge
entries, which only ADD an upgrade target (lists are united).

## The units

Columns are the round-8 grid (`content\r8\tech_tree_r8.tsv`); all technologies are live and enabled. Strength / cost:
the new unit, then the line neighbours. Cost rule: placed on the strength / cost curve between the live neighbours of the
same role (ROUND8_GUIDE 1.4, UA convention).

| unit | tech (x) | role, class | gap filled (ENGINE_FACTS 2.4) | clone / model | s / cost | from -> to |
|---|---|---|---|---|---|---|
| Motor War Car | Combustion (71) | armoured car, WHEELED | 20: Siege Wagon x55 =[25]=> Armored Car x80 | Armored Car / RollsRoyce.nif at 0.36 | 30 / 760; Siege Wagon 13/360, Armored Car 36/1025 | Siege Wagon (merge) -> Armored Car |
| Rifled Field Gun | Steel (71) | field artillery, SIEGE | 18: Culverin / Falconet x55, Heavy Cannon x64 -> Light Artillery x75 | Heavy Cannon (UNIT_CANNON) / German-style cannon crew (Prussian_Foot.nif) | 28 / 690; Heavy Cannon 25/555, Light Artillery 30/830 | Culverin, Falconet, Heavy Cannon (merge) -> Light Artillery |
| Flame Pioneers | Firefighting (70) | flame, SIEGE | 19: Ancient Flamethrower x46 =[33]=> Flamethrower x79 | Flamethrower / German-style flamethrower | 28 / 680; Ancient 12/290, Flamethrower 37/890 | Ancient Flamethrower (merge) -> Flamethrower |
| Market Hunters | Railroad (68) | hunter, HUNTER | 15: hunters end at Big Game Hunter x63 | Big Game Hunter / Game Hunter art (frontiersman) | 18 / 540; BGH 15/455 | Big Game Hunter (merge) -> Wildlife Capture Team |
| Wildlife Capture Team | Ecology (87) | hunter that captures, HUNTER | 15 (second step; end of line) | Big Game Hunter / Park Ranger + Ecologist figures | 24 / 950 | Market Hunters -> none |
| Polar Party | Food Preservation (68) | explorer, RECON | recon: Adventurer x52 / Survey Party x62 -> Motorcycle x75 | Explorer / Norwegian Ski Patrol figure + 2 dogs (Master Hunter dog) | 13 / 450; Adventurer 9/285, Survey Party 12/400, Motorcycle 18/630 | Adventurer (merge) -> Motorcycle |
| Long-Range Patrol | Logistics (82) | Atomic scout, RECON | 14: Motorcycle x75 =[33]=> Unmanned Trike x108 | Motorcycle / Willys jeep (African style define) | 32 / 1050; Motorcycle 18/630, Lunar Rover 30, Unmanned Trike 50/2150 | Motorcycle (merge) -> Unmanned Trike |
| Detective Squad | Computer Networks (90) | police, investigator, LAW_ENFORCEMENT | 9: Police APC x81 =[14]=> SWAT Team x95; Police Car x76 =[33]=> Police Mech | Police Car / Special Agent figures | 45 / 1300; Police Car 30/780, Police APC 60/975, SWAT 100/1825 | Police Car (merge) -> SWAT Team |
| Motor Torpedo Boat | Coast Guard (80) | fast attack boat, STEAM_SHIPS | Torpedo Boat x70 =[25]=> Stealth Destroyer x95 | Torpedo Boat / elster.nif at 0.40 | 42 / 950 (review FIX 1: was 48, best sea unit per hammer at x78-80); Torpedo Boat 40/710, WW1 Destroyer 46/1150, Stealth Destroyer 80/2030 | Torpedo Boat (merge) -> Stealth Destroyer |
| Tramp Steamer | Screw Propeller (68) | sea merchant, TRADE | 12: Clipper Merchant x61 =[19]=> Liberty Merchant x80 | Clipper Merchant / Transport.nif at 0.72 | 12 / 540, trade 110; Clipper 8/372 (85), Liberty 17/773 (150) | Clipper Merchant (merge) -> Liberty Merchant |
| Survey Ship | Oceanography (68, pack tech) | sea explorer, STEAM_SHIPS | sea explorers end at Sloop / Brigantine x55 | Sloop / Advanced Ironclad frigate.nif at 0.16 | 16 / 560; Sloop 12/450, Coast Guard Cutter 43/1200 | Sloop (merge) -> Coast Guard Cutter |
| Mounted Rifles | Imperialism (73) | mounted rifles, MOUNTED | Cavalry x65 =[13]=> Trench Cavalry x78 | Cavalry / Outlaw rider | 30 / 700; Cavalry 27/525, Trench Cavalry 33/860 | Cavalry (merge) -> Trench Cavalry |
| Trench Sniper | Trench Warfare (78) | sniper, STRIKE_TEAM | Sniper x67 =[21]=> Modern Sniper x88 | Sniper / WW1 soldier (English trench infantry define) | 34 / 900; Sniper 23/725, Modern Sniper 70/1410 | Sniper (merge) -> Modern Sniper |
| Francs-Tireurs | Military Science (67) | irregulars, RUFFIAN | Partisan x63 =[17]=> Guerrilla x80 | Partisan / Boer-war irregular figure | 28 / 640; Partisan 24/540, Guerrilla 60/1250 | Partisan (merge) -> Guerrilla |

Must-includes of the guide's row MC: Industrial armoured car (Motor War Car), hunters after the Renaissance (Market
Hunters, Wildlife Capture Team), an Atomic scout (Long-Range Patrol), early-industrial artillery (Rifled Field Gun), a
flame step (Flame Pioneers), healers and police where a 12-column gap remains (Detective Squad). **Healers: no 12-column
gap remains in my eras** (Medic x72 -> Ambulance x75 -> Ambulance II x82 -> Medevac x86 -> Modern Medevac x90; Hospital
Ship x75 -> x84; vets and mechanics dense), so no healer was added. The other six fill line gaps of
`chains_r8.txt` inside x67-93.

Every bonus gate is revealed no later than the unit's column (verify R7): STEEL_WARES x50, PETROLEUM_PRODUCTS x70,
AMMUNITION x61, CHEMICALS x61, DOG x16, PHARMACEUTICALS x72, AUTOMOBILES x75, TIRES x75, COAL x51, IRON_WARES x34.
Every ObsoleteTech equals the tech of the upgrade target (pack convention); the Wildlife Capture Team, end of the hunter
line, has none (like the Big Game Hunter).

AI: every unit keeps its clone's UnitAIs (all trainable roles) except the Motor Torpedo Boat (see below). The Tramp
Steamer is MERCHANT + EXPLORE_SEA exactly like the live Clipper Merchant it clones, i.e. mostly a human unit, as its live
neighbours are.

## Every difference from the clone source (the rest of `_work/diff_out.txt` is Type, texts, mesh, art)

Common to all 14: `Type`; `Description` / `Civilopedia` own keys; `Help` own key (added, or replacing the clone's shared
help); `PrereqTech`; `UnitMeshGroups` re-pointed at the new art define (clone's fMaxSpeed / fPadTime kept); `iCost`,
`iCombat`, `iPower` (and `iAsset` where named) set between the line neighbours.

* **Motor War Car** (UNIT_ARMORED_CAR): BonusType Automobiles -> Steel Wares (automobile goods only arrive x75; the car
  was armour on a car chassis); PrereqBonuses Petroleum OR Biofuel -> Petroleum (Biofuel is x98); UnitUpgrades BTR80 ->
  Armored Car; ObsoleteTech Armored Vehicles added.
* **Rifled Field Gun** (UNIT_CANNON): Capture -> itself; BonusType Iron Wares -> Steel Wares (steel guns), PrereqBonuses
  Sulphur -> Ammunition (cartridge shells); collateral 100/60/7 -> 90/55/5, bombard 12 -> 13, combat limit 80 -> 85
  (between Heavy Cannon and Light Artillery 75/50/4, 14, 85); ObsoleteTech Artillery added. Cannon Forge gate kept.
* **Flame Pioneers** (UNIT_FLAMETHROWER): UnitUpgrades Modern Flamethrower -> Flamethrower; ObsoleteTech Automatic Weapons;
  collateral 100/30/3 -> 75/25/2 (a weaker early device). Gates Chemicals + Petroleum kept (both revealed by x70).
* **Market Hunters** (UNIT_BIG_GAME_HUNTER): UnitUpgrades added (Wildlife Capture Team); ObsoleteTech Ecology;
  iAnimalCombat 125 -> 135, animal combat mod 25 -> 30.
* **Wildlife Capture Team** (UNIT_BIG_GAME_HUNTER): PrereqBonuses Pharmaceuticals added (darting drugs); iAnimalCombat
  150, animal mod 40; FreePromotions + Entrapment I and II (each +10 to the OUTCOME_SUBDUE chance,
  `GameInfo\CIV4OutcomeInfos.xml` ExtraChancePromotions; `PROMOTIONLINE_ENTRAPMENT` admits UNITCOMBAT_HUNTER,
  `Units\CIV4PromotionLineInfos.xml` 2416-2423 - READ); asset 2 -> 3; two figures (ranger + ecologist).
* **Polar Party** (UNIT_EXPLORER): SubCombatTypes: the Explorer's crossbow-and-shield weapon set replaced by the Big Game
  Hunter's rifle set, plus UNITCOMBAT_ASSISTED_DOG (the dog class the UA Houndsman uses); BonusType Dog; UnitUpgrades
  Adventurer -> Motorcycle; ObsoleteTech Motorized Transportation; withdrawal 60/35 -> 70/40, animal combat 25 -> 50;
  iPower 3 added; FreePromotions + Cold I-III (taiga / tundra / permafrost: double moves, +20 attack, +50 defence, no
  terrain damage; `PROMOTIONLINE_COLD` admits EXPLORER and RECON - READ); three figures: skier + 2 dogs.
* **Long-Range Patrol** (UNIT_MOTORCYCLE): TechTypes Semi-Automatic Weapons -> Radio; BonusType Tires -> Automobiles;
  ObsoleteTech Military Robotics (the Unmanned Trike's tech); animal combat 25 -> 40.
* **Detective Squad** (UNIT_POLICE_CAR): TechTypes Motorized Transportation -> Criminology; UnitUpgrades Police Mech ->
  SWAT Team; ObsoleteTech Forensics; the car's cargo (SpecialCargo, SMNotSpecialCargo, DomainCargo, iCargo) dropped -
  detectives do not carry troops; moves 4 -> 3; disguised / political visibility 7/1 -> 9/3; iInvestigation 100 -> 150;
  crime -25/-13 -> -34/-18 (Police APC -30/-16, SWAT stronger); upkeep 10 -> 11.
* **Motor Torpedo Boat** (UNIT_TORPEDO_BOAT): **UnitAIs / NotUnitAIs**: the live Torpedo Boat lists RESERVE_SEA both as
  allowed and as forbidden (and forbids ATTACK_SEA, ESCORT_SEA) - contradictory; the MTB has UnitAIs ATTACK_SEA,
  RESERVE_SEA, PIRATE_SEA, EXPLORE_SEA and no NotUnitAIs. **PrereqOrCivics dropped**: the Torpedo Boat needs one of
  Mercantilism / Nationalist / Feudal / Monarchy / Despotism, a gate with no reason for a 1940s boat. Moves 5 -> 6,
  withdrawal 25 -> 40, coast attack 25 -> 35, attack mods +50 re-aimed at Dreadnought, Battleship (WW2), Cruiser, Heavy
  Cruiser (the ships of its era); ObsoleteTech Stealth.
* **Tramp Steamer** (UNIT_CLIPPER_MERCHANT): BonusType Coal and PrereqBonuses Iron OR Steel Wares added (a steamer);
  moves 4 -> 5, trade 85 -> 110. Kept: iMaxPlayerInstances 3, Shipwright gate, ObsoleteTech Submarine Warfare (= Liberty).
* **Survey Ship** (UNIT_SLOOP): Combat Wooden Ships -> Steam Ships; sub-combat backup light crossbow -> backup handgun;
  UnitAIs reduced to EXPLORE_SEA, ESCORT_SEA, RESERVE_SEA (no attack / assault roles for a survey vessel); UnitUpgrades
  Frigate -> Coast Guard Cutter; ObsoleteTech Coast Guard; TechTypes (Astrolabe), attack / defence mods vs Galleon and
  the timber / hemp production modifiers dropped; BonusType Iron -> Coal, PrereqBonuses Sulphur -> Iron OR Steel; bombard
  5 -> 0; moves 5 -> 6.
* **Mounted Rifles** (UNIT_CAVALRY): **bNoDefensiveBonus dropped** - they fought dismounted, so they keep terrain
  defence; ObsoleteTech Trench Warfare. Everything else is the Cavalry's.
* **Trench Sniper** (UNIT_SNIPER): asset 8 -> 9. Everything else is the Sniper's (ObsoleteTech Laser = Modern Sniper).
* **Francs-Tireurs** (UNIT_PARTISAN): only Type, texts, tech, numbers, art. They keep the Partisan's character:
  bAlwaysHostile, bHiddenNationality, no city defence, crime +15 city / +25 plot (the live Partisan's values).

## Merge entries (`zDepend_Horizons_MC_CIV4UnitInfos.xml`)

UNIT_ADVENTURER, ANCIENT_FLAMETHROWER, BIG_GAME_HUNTER, CANNON, CAVALRY, CLIPPER_MERCHANT, CULVERIN, FALCONET, MOTORCYCLE,
PARTISAN, POLICE_CAR, SIEGE_WAGON, SLOOP, SNIPER, TORPEDO_BOAT: each Type + UnitUpgrades (one MC unit) +
`FormationType FORMATION_TYPE_DEFAULT`. None of the 15 live units has CivilizationNames, ExtraHoverText,
iAttackCombatModifier or iDefenseCombatModifier, so nothing else needed restating (the generator copies them verbatim if
present; verify R10 compares). Lists are united, so each live unit keeps its old upgrade too.

## For other batches / the coordinator (wishes, overlaps)

* MB (Renaissance siege guns, sea explorers): a Renaissance gun or explorer ship can upgrade into the Rifled Field Gun /
  Survey Ship once MC is accepted; until then they will point at Light Artillery / live ships.
* Answer to MB's wishes (coordinator message, 2026-11-14; MC writes no edges into other round-8 batches - link pass is
  the coordinator's): Survey Barque (x64, s12/470, explorer) -> **UNIT_HZ_SURVEY_SHIP** (x68, s16/560, steam explorer,
  same EXPLORE_SEA role) fits exactly. Sappers (x62, s18, ATTACK_CITY siege) -> **UNIT_HZ_RIFLED_FIELD_GUN** (x71, s28,
  ATTACK_CITY siege, upgrades on to Light Artillery) is a possible edge, but it is a gun, not an engineer. No MC unit
  fits Grain Barge (food carrier; the Tramp Steamer does trade missions, not food delivery) or Pontoon Train (route
  builder); MC has no field engineer / tunnelling company - the batch is at its quota of 14.
* MD (Information police, spies, criminals): the Detective Squad upgrades to the live SWAT Team; if MD adds an Information
  police step before x95 the edge Detective Squad -> that unit is a one-line change here.
* Overlaps accepted: Flame Pioneers vs the live Flamethrower pedia (which mentions WWI generally; MC's text is the
  pre-war development and first use); Polar Party reuses the Norwegian culture unit Ski Patrol's figure; Mounted Rifles
  reuse the Outlaw's rider figure; Motor War Car reuses the Armored Car model at a smaller scale.
* Upkeep in the player's 161-city game: none of these units is a building or a per-city effect; nothing fires popups.

## Doubts / UNVERIFIED

* Whether the AI uses the Wildlife Capture Team's extra subdue chance is not tested; it is still a full hunter.
* fScale choices (Motor War Car 0.36, MTB 0.40, Tramp Steamer 0.72, Survey Ship 0.16) are reasoned from the clones'
  values (0.40, 0.52, 0.92, 0.18), not seen in the game.
* The Wildlife Capture Team text dates Harthoorn's experiments "1960 and 1961" from the Natal Parks Board report for
  1960-61 (seen as a search result, not opened). The number of rhinos moved is given only as "hundreds" (Wikipedia),
  because the totals found elsewhere disagree (1,109 for 1961-1972 in a Pachyderm obituary; more than 4,000 in another).

## Quotations

* "Mounted rifles are half cavalry, mounted infantry merely specially mobile infantry." - Encyclopaedia Britannica, 11th
  edition (1911), article "Mounted Infantry"; quoted in Wikipedia "Mounted infantry".

## Sources (all fetched 2026-11-14)

* Motor War Car: Wikipedia "Armoured car (military)" (Simms, Vickers Sons and Maxim, Crystal Palace April 1902, 6 mm,
  two Maxims in turrets, 16 hp Daimler, 9 mph, crew 4; Charron 1902 Brussels Hotchkiss; Austro-Daimler 1904; Belgian
  Minerva cars Aug-Sep 1914); "Motor Scout" (1898-99 quadricycle, Maxim, iron shield).
* Rifled Field Gun: Wikipedia "Armstrong gun" (adopted 1858, wrought-iron tube with shrunk-on coils, Second Opium War,
  Britain reverted to muzzle-loaders 1865); "Franco-Prussian War" (Krupp steel breech-loaders, contact shells, longer
  range and higher rate than French bronze muzzle-loaders with time fuses); "Battle of Sedan (1870)" (1-2 September,
  774 German guns, bombarded from all sides, Napoleon III taken).
* Flame Pioneers: Wikipedia "Flamethrower" (Fiedler 1901; Reddemann, officer and former fireman, converted steam fire
  engines, demonstrated 1907; together from 1908, experimental pioneer company; accepted 1911; first used 26 February
  1915; Hooge 30 July 1915).
* Market Hunters: Wikipedia "Market hunting" (definition, factory-like groups, waterfowl, bison); "Bison hunting"
  (railroads, 1.5 million shipped east winter 1872-73, machine belts, clothing, rugs, fewer than 100 wild by late
  1880s); "Passenger pigeon" (cheap food; Martha died 1 September 1914, Cincinnati Zoo); "Lacey Act of 1900" (crime to
  sell game poached in one state in another; signed 25 May 1900).
* Wildlife Capture Team: Wikipedia "Hluhluwe-iMfolozi Park" (believed extinct by 1895, 20-100 survived, about 400 by the
  1950s, Ian Player, Operation Rhino); "Ian Player"; "Etorphine" (first prepared 1960, darts, reversal by diprenorphine);
  search results: Natal Parks Board 13th report 1960-61 (Harthoorn's experimental stages at Umfolozi), Pachyderm
  obituary (programme ran 1961-1972); "close to two tonnes" from Player's own 1960s account quoted in the search
  (rhinos of 800 to 4,000 lb captured).
* Polar Party: Wikipedia "Fridtjof Nansen" (1888: six men, skis, east to west, 15 August - 3 October, Godthaab; Fram
  1893-96, 86 degrees 14 minutes); "Amundsen's South Pole expedition" (Netsilik clothing of reindeer and wolf skins,
  skis and dogs, five men, four sledges, 52 dogs, left 19 October 1911, pole 14 December 1911, about five weeks before
  Scott).
* Long-Range Patrol: Wikipedia "Long Range Desert Group" (Bagnold, Libyan Sands 1935, sun compass on every truck,
  stripped trucks, June 1940 under Wavell, road watch Tripoli-Benghazi, guiding SAS and agents, raids, disbanded
  1 August 1945).
* Detective Squad: Wikipedia "National Crime Information Center" (14 February 1967, FBI, person and property files);
  "Police National Computer" (live 1974, stolen vehicles index first).
* Motor Torpedo Boat: Wikipedia "Motor Torpedo Boat" (petrol boats before/during WWI, MAS, WWII British MTBs, German
  S-boats called E-boats, PT = patrol torpedo, 55-75 ft, 30-40 knots); "MAS (boat)" (Wien, Trieste, December 1917;
  10 June 1918, Luigi Rizzo, MAS 15 in Rome); "SMS Szent Istvan" (review FIX 2: Rizzo commanded the MAS unit of two
  boats, MAS 15 hit her at 3:25 am, she capsized off the island of Premuda; Armando Gori commanded MAS 15).
* Tramp Steamer: Wikipedia "Tramp trade" (no fixed schedule vs liner, Britain mid-19th century, coal demand, coal grain
  ore, bulk carriers); "SS Agamemnon (1865)" (Alfred Holt, compound engine, Liverpool-Hong Kong 65 days 1866, two or
  three times a clipper's cargo, Suez 1869, clippers lost dominance).
* Survey Ship: Wikipedia "United Kingdom Hydrographic Office" (Dalrymple 1795, Beaufort 1829-1855); "Challenger
  expedition" (1872-1876, steam for dredging and station-keeping, 68,890 nmi = 127,580 km, 492 soundings, 8,184 m on
  23 March 1875 between Guam and Palau, 50 volumes, about 4,700 new species).
* Mounted Rifles: Wikipedia "Mounted infantry" (Britannica 1911 quote, Victorian Mounted Rifles 1885 own horses, Cape
  Mounted Rifles, Imperial Light Horse, Imperial Yeomanry, Australian Light Horse and NZ Mounted Rifles Brigade,
  4th Light Horse Brigade at Beersheba).
* Trench Sniper: Wikipedia "Hesketh Hesketh-Prichard" (five men a day, calibrated sights, armoured double loophole,
  dummy heads, First Army School of Sniping, Observation and Scouting, August 1916, Linghem; George Gray's estimate of
  3,500 lives; Sniping in France, 1920).
* Francs-Tireurs: Wikipedia "Francs-tireurs" (free shooters, rifle clubs around the 1867 Luxembourg crisis, no uniforms,
  elected officers, Fontenoy-sur-Moselle bridge 22 January 1871, executions, "murderers and highwaymen", reprisals).
