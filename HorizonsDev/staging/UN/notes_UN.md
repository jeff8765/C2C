# Batch UN - space-age units (8)

Files: `Modules/Horizons/Horizons_UN_CIV4UnitInfos.xml`, `Modules/Horizons/Horizons_UN_CIV4ArtDefines_Unit.xml`,
`XML/GameText/Modules/Horizons/Horizons_UN_CIV4GameText.xml`, `art_UN.tsv`. Validator: ERRORS 0, WARNINGS 0.
`_work/` holds only my read-only helper scripts and their text dumps (no XML); `_work/diff_units.py` prints the
tag-by-tag comparison of every unit and art define with its clone source and can be re-run after any edit.

No new missions, outcomes, promotions, unit-combat classes or Python. Only core + Pepper2000 identifiers are
referenced (no FutureBuildings dependency). No unit upgrades into or out of the new units, no ObsoleteTech.

## Facts from the DLL that the design rests on (checked in the source, not assumed)

* A plot's map categories are those of its TERRAIN (`CvPlot::getMapCategories`). A unit may only enter a plot, and a
  city may only train a unit, if the unit's `MapCategoryTypes` share a category with that terrain
  (`CvUnit::canEnterPlot`, `CvPlot::canTrain`). Earth terrain is EARTH-only, so a unit without MAPCATEGORY_EARTH can
  neither be built in an Earth city nor moved onto Earth. That is what keeps Earth industry out of space freight.
* Terrain categories: cislunar space = CISLUNAR; Moon = LUNAR; Mars = MARTIAN; Venus = VENUSIAN; Titan = TITANIC only;
  inner / outer / transneptunian space = SOLAR_SYSTEM; Mercury, asteroids, the giants, their other moons and Kuiper
  objects = SOLAR_SYSTEM + JOVIAN. On the C2C_Sol map the rings are concentric (Earth disc, cislunar ring with the Moon,
  inner system, outer system), so a unit with all seven space categories reaches every space city without touching Earth.
* `bNoNonTypeProdMods` removes the domain / unit-combat / military production modifiers when the unit is built
  (`CvCity::getProductionModifier`), so those cannot make a freighter cheaper than its payload.
* `iInstanceCostModifier` 15: +15 percent cost per unit of the same type already owned (`CvPlayer::getProductionNeeded`).
* `iAdvancedStartCost` -1 = not purchasable in an advanced start (`getAdvancedStartUnitCost`); 58 live units use -1.
* Food units: `iBaseFoodChange` enables the built-in MISSION_HURRY_FOOD in one of your own cities; food added =
  min(growth threshold - stored food, iBaseFoodChange x game-speed hammer percent); the unit is killed
  (`CvUnit::getHurryFood / canHurryFood / hurryFood`). So one tanker never adds more than one growth box.
* Unit help text lists `iBaseFoodChange` automatically but does NOT list Action outcomes, hence the `<Help>` lines.
* AI: nothing in the city AI trains UNITAI_MERCHANT units and `AI_merchantMove` does not call `AI_outcomeMission`
  (checked on the public master source; the installed DLL may differ slightly). The freight units are therefore
  human-only tools, exactly like live UNIT_FREIGHT's hurry action. The AI will not waste hammers on them.

## The units

| Type | tech (era, gridX) | categories | cost | strength / cargo | gate (any one of) |
|---|---|---|---|---|---|
| UNIT_HZ_CARGO_TUG | TECH_INTERNAL_SHOCKWAVE_ENGINE (Nanotech, 103) | 7 space | 3000 | 2100 production | port list (below) |
| UNIT_HZ_BULK_FREIGHTER | TECH_PLANETARY_TRADE (Transhuman, 111) | 7 space | 5500 | 3850 production | port list |
| UNIT_HZ_TORCH_FREIGHTER | TECH_FUSION_SPACECRAFT (Stellar, 126) | 7 space | 9000 | 6300 production | port list |
| UNIT_HZ_VOLATILES_TANKER | TECH_KUIPER_BELT_EXPLORATION (Transhuman, 112) | 7 space | 2000 | 1400 food | port list |
| UNIT_HZ_TITAN_INFANTRY | TECH_ABYSS_COLONIZATION (Transhuman, 115) | TITANIC | 4850 | 140 | BUILDING_SPACE_COLONY_TITAN_BASE (AND) |
| UNIT_HZ_SWARM_GUARDIAN | TECH_NANOMORPHIC_TROIDS (Stellar, 128) | 7 space | 5500 | 200, immobile, defence only | none |
| UNIT_HZ_ASSAULT_LANDER | TECH_ADVANCED_WARMACHINES (Transhuman, 117) | LUNAR, MARTIAN, VENUSIAN, TITANIC | 4850 | 150 | LUNAR_SHIPYARD, MARTIAN_SPACEPORT, VENUS_CARBONWORKS, TITAN_AIRPORT |
| UNIT_HZ_PATROL_CORVETTE | TECH_PLANETARY_DEFENSES (Transhuman, 119) | CISLUNAR, SOLAR_SYSTEM, JOVIAN | 4850 | 150, 12 moves | CISLUNAR_DRYDOCK, DEEP_SPACE_DOCKING_BAY |

Port list (PrereqOrBuildings, one per body, each restricted to its own category): BUILDING_CISLUNAR_DOCKING_BAY,
BUILDING_LUNAR_LAUNCH_SITE, BUILDING_MARTIAN_FACTORY, BUILDING_VENUS_CARBONWORKS, BUILDING_DEEP_SPACE_DOCKING_BAY (also
serves Jovian-system, Mercury and asteroid cities: their terrain is SOLAR_SYSTEM too), BUILDING_TITAN_AIRPORT. All are
live; I resolved every in-city prerequisite chain down to the auto-built colony core and found no dead link, no
replacement building and no obsolescence (`_work/chains.py`). Cislunar Docking Bay, Martian Factory, Venus Carbonworks
and Deep Space Docking Bay are already unit gates of live P2K units; Lunar Launch Site and Titan Airport are not.
Each port has its own tech (gridX 100 cislunar, 101 Luna, 104 Mars / Venus, 115 deep space and Titan), so a body can
RECEIVE freight as soon as it has a city but can only SEND once its port exists - e.g. deep-space colonies (from 111)
cannot build freighters before 115. `_work/final_check.py` asserts the batch-specific rules (no EARTH category, payload
exactly 70 percent, Actions block identical to UNIT_FREIGHT apart from the constant, every category has a live gate).

### Freight (Cargo Tug, Bulk Freighter, Torch Freighter)
Blend of two live units. Role tags taken verbatim from UNIT_FREIGHT: `iInstanceCostModifier` 15, `Capture` (self),
`Combat` UNITCOMBAT_TRADE, `DefaultUnitAI` / `UnitAIs` (MERCHANT, ENGINEER), `NotUnitAIs` (EXPLORE), `bNoNonTypeProdMods`,
`bNoCapture`, `bRivalTerritory`, `iBaseUpkeep` 1, `iAsset` 1, and the whole `<Actions>` block (core
MISSION_HURRY_PRODUCTION_CARAVAN / OUTCOME_HURRY_PRODUCTION_CARAVAN, production in the second `<iYield>` with
ADAPT_BUILDING_AND_UNIT_COSTS) - only the `<Constant>` differs.
Hull and movement tags from live space civilians: `bCanMoveAllTerrain`, `bCanMoveImpassable`, `bIgnoreTerrainCost`,
`iMoves` 24, `iHurryCostModifier` 10000 as UNIT_NANOWORKER / UNIT_MAGSAIL_WORKER (no terrain restrictions);
`SubCombatTypes` verbatim from UNIT_CONSTRUCTION_SHIP (tug) and UNIT_ONEILLSETTLER (bulk; the Torch Freighter swaps
SOLAR_SAIL_SPACESHIP for NUCLEAR_SPACESHIP, the Stellar tier used by Attack Ship / Posthuman Work Crew);
single-ship `UnitMeshGroups` + FORMATION_TYPE_DEFAULT as the settlers / Attack Ship.
Changed or added against UNIT_FREIGHT, and why:
* `MapCategoryTypes`: the seven space categories, no EARTH (the design constraint).
* Dropped `iBaseTrade` / `iTradeMultiplier` (no gold trade mission: it would turn space hammers into gold),
  `iCombat` / `iAnimalCombat` / `bOnlyDefensive` (no combat strength asked for), `bMilitarySupport` (space civilians do not have it).
* `Flavors`: FLAVOR_PRODUCTION only (FLAVOR_GOLD belonged to the trade mission).
* `Advisor` ADVISOR_ECONOMY (as the space workers), `PrereqOrBuildings` port list, `PrereqTech`, `iCost`.
* Added `iAdvancedStartCost` -1 so advanced-start points cannot be converted into shipped production.
* Added `<Help>` (new keys `TXT_KEY_UNIT_HZ_<X>_HELP`, same pattern as `TXT_KEY_UNIT_ONEILLSETTLER_HELP`) because the game
  does not describe Action outcomes in unit help. This is one text key per freight unit beyond the name / pedia pair
  in the brief; delete the four `<Help>` tags and keys if unwanted.
* Payload = 70 percent of `iCost` (2100 / 3850 / 6300); live Freight is 594 / 660 = 90 percent.
* Deliberately NO `UnitUpgrades` between the three: an upgrade is paid in gold and would be a way to buy payload,
  which `iHurryCostModifier` 10000 is there to prevent. For the same reason none obsoletes; all three stay buildable.
* No `BonusType`: some early P2K craft need BONUS_ROCKET_FUEL, later ones do not; a bonus gate could silently make the
  unit unbuildable in an unconnected colony.

### Volatiles Tanker
Same hull / movement / gate set as the Bulk Freighter; role tags from UNIT_FOOD_FREIGHT, which has no `<Actions>`:
its food delivery is the classic `iBaseFoodChange` tag. Mirrored exactly: `iBaseFoodChange` 1400 (70 percent of cost;
Food Freight is 594 / 660), `Advisor` ADVISOR_GROWTH as Food Freight, FLAVOR_GROWTH instead of Food Freight's
(copy-pasted) gold / production flavours, `iAIWeight` dropped (4 live uses only; no AI code path builds these).
Sized small on purpose: the food is capped at what the city still needs to grow (124 + 25 per population at normal
speed, about 1400 at population 52), so a bigger tank would mostly be wasted. Cost 2000 matches the cheap Transhuman
space civilians (Solar Workship, Captured Asteroid). Reviewer: confirm 1400 / 2000 feels right against real space-city sizes.

### Titan Infantry
UNIT_MARTIAN_INFANTRY verbatim; changed only `MapCategoryTypes` (TITANIC), `PrereqAndBuildings`
(BUILDING_SPACE_COLONY_TITAN_BASE, the auto-built colony core - the Venus Infantry pattern, so every Titan city can
garrison itself), `PrereqTech` (TECH_ABYSS_COLONIZATION: the tech that opens TERRAIN_TITAN and carries all P2K Titan
buildings), `iCombat` 140 (between Planetary Infantry 130 at gridX 112 and Deep Space Infantry 150 at 117), text keys, art tag.

### Swarm Guardian
UNIT_DEEPSPACE_INFANTRY verbatim (DOMAIN_IMMOBILE + `bOnlyDefensive`, so it can never attack or wander between bodies);
changed only `MapCategoryTypes` (all seven), `PrereqTech`, `iCost` 5500, `iCombat` 200, text keys, art tag, and dropped
`PrereqAndBuildings` (BUILDING_DEEP_SPACE_MAGLEV exists for SOLAR_SYSTEM only; UNIT_PLANETARY_INFANTRY is the live
precedent for a space defender with no building gate). In a city: 200 +25 percent = 250 against the Attack Ship's 180 +10
percent = 198. `iMoves` 3, `iPower` 500 and the free PROMOTION_BLITZ are inherited oddities of the clone source, kept.
Immobile defenders are live in CISLUNAR and SOLAR_SYSTEM cities only; on Luna / Mars / Venus / Titan it is the first one.
I found nothing in `CvPlot::canTrain` that treats DOMAIN_IMMOBILE differently, but it is untested there.

### Assault Lander
UNIT_ATTACKSHIP verbatim (identical tag set to UNIT_CISLUNAR_INVADER except the combat class); changed
`MapCategoryTypes`, gate (`PrereqAndBuildings` -> `PrereqOrBuildings`, one yard per body), `PrereqTech`
(TECH_ADVANCED_WARMACHINES, the successor of the Invasion Force's TECH_WARMACHINES), `iMoves` 6 (as the Invasion Force),
`iCombat` 150, `Advisor` ADVISOR_MILITARY (the P2K attack ships say ADVISOR_GROWTH, a copy-paste from the settlers;
harmless either way), text keys, art tag.
IMPORTANT consequence of the four surface-only categories: the lander cannot cross space. It is built on a body and
fights on that body. On Luna, Mars and Venus (multi-plot discs on C2C_Sol) that works as intended. Titan is only a
few TITANIC plots on Saturn's rim, so a Titan-built lander can reach at most an adjacent Titan plot, and no unit in the
game can attack a Titan city from outside (the Corvette has no TITANIC). If interplanetary invasion is wanted, add
MAPCATEGORY_CISLUNAR and MAPCATEGORY_SOLAR_SYSTEM to the lander - a deliberate design decision I did not take.

### Patrol Corvette
UNIT_ATTACKSHIP verbatim; changed `MapCategoryTypes` (CISLUNAR, SOLAR_SYSTEM, JOVIAN - JOVIAN adds no terrain beyond
SOLAR_SYSTEM but was asked for), gate (CISLUNAR_DRYDOCK = the Invasion Force's gate, DEEP_SPACE_DOCKING_BAY for deep
space / Jovian cities), `PrereqTech`, `iCombat` 150, `iMoves` 12 (Attack Ship 10), `Advisor`; general purpose =
`DefaultUnitAI` UNITAI_ATTACK with `UnitAIs` ATTACK, ATTACK_CITY, COUNTER, and `iCityAttack` 10 dropped.
Balance note: in cislunar space the only defender is Cislunar Infantry (80, +25 percent in a city), so between gridX 119
and the Swarm Guardian at 128 a corvette beats a cislunar garrison comfortably (the 120 Invasion Force already did).

## Art defines
All eight pass the game's schema (Caveman2Cosmos.xsd; `UnitArtInfo` is an `xs:all`, order is free but kept).
Every NIF / KFM / SHADERNIF and every ShadowNIF was checked in the art catalog.
* Cargo Tug, Volatiles Tanker, Patrol Corvette: element set and order of P2K's ART_DEF_UNIT_CISLUNAR_WORKER (the live P2K
  entry that uses a Final Frontier model); model = Final Frontier Scout / Carrier / Stealth Ship; `fScale`,
  `fInterfaceScale`, shadow NIF and `fBattleDistance` are the values of the Final Frontier mod's own define for that
  model (read from `Mods/Final Frontier/Assets/XML/Art/CIV4ArtDefines_Unit.xml`, which ships with BtS). The corvette
  also has `iDamageStates` 4 as that define and the live Attack Ship entry do.
* Bulk Freighter: clone of core ART_DEF_UNIT_SEEDSHIP with the three model paths pointed at the base-game Final Frontier
  Colony Ship (the seedship define already carries exactly that model's Final Frontier settings).
* Torch Freighter: clone of ART_DEF_UNIT_SEEDSHIP, model unchanged (Art/Units/Seedship, in the mod FPK; since the
  endgame redesign no live unit uses it).
* Assault Lander: Final Frontier Invasion Ship with the values of core ART_DEF_UNIT_FUSION_TRANSPORT (live, same model)
  minus its water-wake `TrailDefinition`, naval `fExchangeAngle` and destroyer sounds; spaceship sounds as P2K.
* Titan Infantry: clone of ART_DEF_UNIT_AUTOM_INFANTRY (what all seven live space infantry use).
* Swarm Guardian: clone of ART_DEF_UNIT_SENTROID_INFANTRY; UNIT_SENTROID_INFANTRY has the same mesh group and
  FORMATION_TYPE_RANGED as the Deep Space Infantry, so unit + art is a live combination.
Not verifiable without the game: Scout, Colony Ship, Carrier-as-space-unit and Stealth Ship have never been shown by
C2C (they are stock BtS assets with the same file layout as the Final Frontier models C2C does use). `bActAsAir` is set
only on the two colony-ship hulls (inherited from the seedship define, as the live shuttle settlers have it); the
others sit at ground level like every P2K Construction Ship craft. A wrong path would show as an invisible unit, not a crash.
The Final Frontier Scout define's patrol sound (AS3D_UN_FF_FIGHTER_PATROL) does not exist in C2C and was left out.

## Things a reviewer should double-check
1. The lander's surface-only categories (see IMPORTANT above) - is "local attacker" the intended reading?
2. Tanker size (1400 food / 2000) and the three freight payloads against real late-game build costs.
3. Tech choices: Cargo Tug at TECH_INTERNAL_SHOCKWAVE_ENGINE (an engine tech; FutureBuildings' "Pulse Tug Depot" sits on
   the same tech) - TECH_MAGNETIC_SAILS or TECH_PLANETARY_MANUFACTURING (both gridX 104) would also fit; Swarm Guardian at
   TECH_NANOMORPHIC_TROIDS (the robot line's Stellar tech, two columns after the Attack Ship).
4. Martian Spaceport (lander gate on Mars) needs Martian Metropolis <- Martian City; Lunar Shipyard needs Lunar Assembly
   Plant. Chains are live, but they are deeper than the infantry gates. Swap in BUILDING_MARTIAN_ELECTRONICS_FACTORY /
   BUILDING_LUNAR_MANUFACTURING_PLANT (the infantry gates) if landers should come easier.
5. A captured freighter stays a freighter for the captor (`Capture` = itself, as UNIT_FREIGHT and the space workers).
6. All map-category gating relies on terrain categories, as for every live P2K unit: a plot whose terrain has no
   category at all would accept any unit. The only terrains without categories are TERRAIN_PEAK / TERRAIN_HILL /
   TERRAIN_NONE and two plague-water terrains; in the DLL the first two are data holders consulted together with the
   plot type (`isHills() && ...TERRAIN_HILL`), not a plot's own terrain. The port gate is a second lock in any case.
