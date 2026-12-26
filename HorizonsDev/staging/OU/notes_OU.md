# Batch OU - seed ships and liners (round 3 "Orbitals", 5 units)

Files (all below `HorizonsDev\staging\OU\`):

| file | content |
|---|---|
| `Modules\Horizons\Horizons_OU_CIV4UnitInfos.xml` | 5 units, each with one `<Actions>` block carrying embedded Python |
| `Modules\Horizons\Horizons_OU_CIV4ArtDefines_Unit.xml` | 5 art defines (live models, own buttons); XSD-valid |
| `Modules\Horizons\Horizons_OU_CIV4MissionInfos.xml` | ONE new mission, `MISSION_HZ_SETTLE_PASSENGERS`, for the liners (why: see "Liners") |
| `XML\GameText\Modules\Horizons\Horizons_OU_CIV4GameText.xml` | 17 keys (name / `_HELP` / `_PEDIA` per unit, 2 for the mission) |
| `art_requests_OU.tsv` | 5 `icon` rows |
| `py_check\` | the 5 Python blocks as `.py`, `check_py.py`, `stub_test.py`, `run_py24.ps1`, outputs, `variant.txt` |
| `_work\gen_ou.py` | generator of everything above (`python gen_ou.py`, then `python ..\py_check\check_py.py`) |

Validator, after the review fixes of 2026-11-12 (below):
`staging\OU` -> `files: 4 (MissionInfo x1, TEXT x1, UnitArtInfo x1, UnitInfo x1)` ... **ERRORS: 0   WARNINGS: 0**.
Whole tree `staging` -> `files: 81` ... **ERRORS: 0   WARNINGS: 2** (both are batch LD's leader names, none is OU's).
No complaint about OH Types (they only occur inside Python strings); `check_py.py` section 4b compares them with
staged OH instead: all twelve exist, are named in my help texts as OH names them, and none would arrive switched off.

No existing file is changed. No new outcome info, promotion, combat class, build or building.
The three seed-ship Types are referenced by batch OW (Orbital Migration Authority: faster training) - do not rename.
A copy of the batch is installed in `Assets\Modules\Horizons\` by the coordinator for the in-game runs; it can lag the
staged files (`check_py.py` ignores it when it looks for PythonName clashes).

## The units

| Type | tech (x) | cost | built in | works on | effect |
|---|---|---|---|---|---|
| UNIT_HZ_HABITAT_SEEDSHIP | TECH_ORBITAL_MEGASTRUCTURES (115) | 9,000 | city with Cislunar Spaceport or Deep Space Docking Bay | unowned / own plot of `TERRAIN_CISLUNAR_SPACE`, `_INNER_SOLAR_SYSTEM`, `_OUTER_SOLAR_SYSTEM` where the player can found | founds a city with population 20 and Bernal Sphere, Stanford Torus, Slag Shield Shell, Radiator Vane Array |
| UNIT_HZ_COLONY_ARK | TECH_COLONY_ARCOLOGY (124) | 16,000 | same | the three + `TERRAIN_TRANSNEPTUNIAN_SPACE` | population 50 and those four + Cylinder Archipelago, Comet Cistern, Spindle Workshops, Ring Colleges |
| UNIT_HZ_SWARM_SEEDER | TECH_ASTROENGINEERING (133) | 28,000 | same | the four | population 100 and those eight + Ring Bazaar, Zero-G Assembly Halls, Freefall Institutes, Inter-Habitat Exchange |
| UNIT_HZ_EMIGRANT_LINER | TECH_PLANETARY_TRADE (111) | 7,000 | Earth city with Commercial Spaceport or Space Station | inside the owner's own city on one of the four open-space terrains, not in disorder / occupation, and only if the city can feed 3 more | +3 population, unit consumed |
| UNIT_HZ_EXODUS_FLEET | TECH_FUSION_SPACECRAFT (126) | 20,000 | same | same, 10 more | +10 population, unit consumed |

All five: `iHurryCostModifier` 10000, `iAdvancedStartCost` -1 (not purchasable in an advanced start: a seed ship there
would be a megacity for points), `bFood` 1 (as every live settler and the Immigrant: the building city's food surplus
goes into the ship and the city does not grow meanwhile - "people leave"), 24 moves, `Capture` UNIT_CAPTIVE_CIVILIAN,
`Combat` UNITCOMBAT_SETTLER, no `bFound`, no upgrades, no ObsoleteTech.

## Decisions taken after the first staging (coordinator, 2026-11-12) - all in the staged files

1. **Head-start buildings one rung beyond the brief** (4 / 8 / 12 instead of 1 / 4 / 8), because OH's `NewCityFree`
   already gives the brief's lists for the first two ships at their own techs. Details in the next section.
2. **Starting population 20 / 50 / 100** instead of 6 / 15 / 30: growth takes several steps a turn, so a new colony
   core reaches 6 / 15 / 30 by itself in one to three turns; the new cities can feed about 85 / 130 / 170 at the
   ships' technologies (coordinator's figures).
3. **Liners have a food ceiling** (review, MAJOR): without one a stack of liners could lift a city to any size, and
   from 1,028 citizens the engine's food arithmetic overflows (int x int in `CvCity::getFoodConsumedByPopulation`,
   CvCity.cpp:6018) so that the city would feed itself. See "Liners".
4. **The Habitat Seedship can cross trans-Neptunian space with Solar Ordnance** like the other two (it was
   impassable for it without a tech, so one built in a trans-Neptunian city could never have moved). It still cannot
   FOUND there: its Python terrain list is unchanged.
5. Display names changed elsewhere (OH "Habitat Assembly Hall" -> "Habitat Council Hall", OT "Habitat Archipelago" ->
   "Habitat Flotilla"): no OU text names either; "Cylinder Archipelago" and "Zero-G Assembly Halls" keep their names.

## Head-start table

A seed ship sets the new city's population (only upwards) and adds every building of its list that the city does not
have yet. Staged OH already puts some of these into EVERY new orbital city (`NewCityFree`): Bernal Sphere + Slag
Shield Shell from `TECH_ORBITAL_MEGASTRUCTURES`, Stanford Torus + Radiator Vane Array from `TECH_COLONY_ARCOLOGY`,
Spindle Workshops + Ring Colleges + Ring Bazaar from `TECH_PLANET_CRACKING` (x130). The lists therefore contain the
free buildings as insurance and reach one rung past them. What a ship really adds over an O'Neill settler (4,850):

| unit | cost above a settler | whole list | added at the ship's own tech | later |
|---|---|---|---|---|
| Habitat Seedship | 4,150 | 4 buildings, 21,320 hammers | Stanford Torus + Radiator Vane Array (11,310) and 19 population | from Colony Arcology all four are free anyway: population only (the Colony Ark takes over) |
| Colony Ark | 11,150 | 8 buildings, 46,840 | Cylinder Archipelago, Comet Cistern, Spindle Workshops, Ring Colleges (25,520) and 49 population | from Planet Cracking: Cylinder Archipelago + Comet Cistern (15,410) |
| Swarm Seeder | 23,150 | 12 buildings, 73,360 | with Planet Cracking known (usual): Cylinder Archipelago, Comet Cistern, Zero-G Assembly Halls, Freefall Institutes, Inter-Habitat Exchange (37,075) and 99 population; without it also Spindle Workshops, Ring Colleges, Ring Bazaar (52,040) | these five never become free |

Each ship is worth most while its tech is new and fades as OH's free starter buildings catch up - which also keeps the
three tiers apart. No Stellar hull (Habitat Constellation and later) is in any list: `changeHasBuilding` would bypass
their one-time population gate (`ConstructCondition`). Costs, techs and everything else are as briefed.

*Historical note.* The brief's original table was population 6 / 15 / 30 with Bernal Sphere / the first four / the
first eight. The coordinator's in-game run r3a (below) was made with that table. `python _work\gen_ou.py --brief`
still regenerates it (Python, help texts, XML comments, `py_check\variant.txt`; it gets the liner ceiling and the
Habitat Seedship's passability fix too); a plain run or `--shift` gives the staged table. `stub_test.py` restates both
tables and tests the one named in `variant.txt` (the historical one last passed in a scratch copy, 208 checks).

## In-game result so far (coordinator's run `bench\out\r3a`, 2026-11-12 02:47, real game, C2C_Sol, all techs but the last)

Made with the FIRST staging (the brief's table, no food ceiling); the code path is the same.
Everything that was tried worked; `PythonErr.log` of the run is empty and the game wrote help text for all five units.
* Seed ships (created with `initUnit`, mission pushed through `MISSION_PLANET_LAND`): `canStartMission` True on
  cislunar / inner / outer space and False on the lunar surface; cities of 6 / 15 / 30 founded; the Swarm Seeder's
  Cylinder Archipelago and Comet Cistern were added to the buildings OH's `NewCityFree` had already placed (so the
  "only what is missing" branch ran in the real game); the unit was gone afterwards; the cities were intact a turn
  later (population unchanged, 8,400 to 9,500 food, no error).
* Liners (`MISSION_HZ_SETTLE_PASSENGERS` resolved and usable): in a 340-citizen cislunar city 340 -> 343 and
  340 -> 350, both units consumed; `canStartMission` False for both in a lunar surface city.
* This settled three doubts: the new MissionInfo loads and works; `iPopulationBoost` next to a Python `isPossible`
  works (the False in the lunar city can only come from the Python - the OutcomeInfo alone allows any own city); and
  all five blocks compile in the real game. Engine fact from the same session: `CyCity` has no `isNone()` in this
  build and `getPlotCity()` returns `None` - the blocks test `city is None` only.
Not yet run in game: the shifted lists, the new populations, the food ceiling, the Habitat Seedship's new passability
and the points of "Still to check" at the end.

## Seed ships = UNIT_ONEILLSETTLER, tag for tag, except
* `Type`, text keys (own `Civilopedia` instead of the shared settler pedia), art define, `PrereqTech`, `iCost`,
  `iAdvancedStartCost` 100 -> -1.
* First `SubCombatType`: SOLAR_SAIL_SPACESHIP kept for the Habitat Seedship; NUCLEAR_SPACESHIP for Ark and Seeder (the
  Stellar propulsion class of the Attack Ship; same swap as the Torch Freighter of batch UN).
* `MapCategoryTypes` (all eight), `TerrainImpassableTypes` (Sun, Titan, trans-Neptunian space) and
  `TerrainPassableTechs` (Titan with Abyss Colonization, trans-Neptunian space with `TECH_SOLAR_ORDNANCE`) are
  verbatim for all three: the ship moves exactly like the live deep-space settler and may shelter in a Luna or Mars
  city on the way, but its action never lights up there (Python terrain test). The trans-Neptunian gate is kept
  because the ships' own techs do not imply Solar Ordnance and new content must not open that zone before the
  ordinary settler can. `CvUnit::canEnterPlot` (CvUnit.cpp:5821) enforces unit-specific impassable terrain even with
  `bCanMoveImpassable`; a terrain without a passable tech is closed for good, which is why the Habitat Seedship now
  has the entry too (`check_py.py` checks that every impassable terrain except the Sun opens with a tech).
* Where they found is decided by the Python list alone: Habitat Seedship cislunar / inner / outer space; Colony Ark
  and Swarm Seeder also trans-Neptunian space.
* The Action is the live one - `MISSION_PLANET_LAND`, zero `iCost`, `OUTCOME_UPGRADE_TO_PLANET_SETTLER`, chance 100 -
  with a new `PythonName` and Python. Both live infos are reused unchanged; their texts fit ("Land" / "Build a city",
  "Found a City", message "City founded!").

## Liners = hull of UNIT_CISLUNARSETTLER + action of UNIT_IMMIGRANT
The best live pattern for "unit enters a city and is consumed for population" is not the settlers' Python but core
**UNIT_IMMIGRANT**: `MISSION_JOIN_CITY_POPULATION` / `OUTCOME_JOIN_CITY_POPULATION` with `<iPopulationBoost>` (3 live
uses). `CvOutcome::execute` (CvOutcome.cpp:1087-1154) then does `findCity(unit x, y, owner, same area)` ->
`changePopulation(n)` in the DLL and prints "Join City ( Joins the city, adding 3 Population to <city> )". So:
* **The effect is pure XML** (`<iPopulationBoost>3</iPopulationBoost>` / `10`); the liners have NO `doOutcome`.
* Python is used only for the condition (`isPossible`): the plot's city exists, belongs to the unit's owner, is not in
  disorder (`CyCity.isDisorder()` = occupation or the owner's anarchy, CvCity.cpp:5384) nor under occupation, can feed
  the newcomers, and the plot's terrain is one of the four. With that guaranteed, `CvMap::findCity` (CvMap.cpp:807,
  nearest city of the owner) returns the plot's own city (distance 0).
* **Food ceiling** (review fix): directly after the disorder test,
  `if city.foodConsumption(False, 3) > city.getYieldRate(0): return False` (10 for the Exodus Fleet; 0 = YIELD_FOOD).
  No second copy is needed: there is no `doOutcome`, and the DLL re-runs `isPossible` before it applies the boost -
  `CvUnit::doOutcomeMission` (CvUnit.cpp:10497) and again `CvOutcome::execute` (CvOutcome.cpp:994) - once per unit, so
  every liner of a stack is tested against the population the earlier ones left behind (stub-tested: of five, exactly
  two unload in a city with food for two loads). `check_py.py` checks that the number in the test equals the unit's
  `iPopulationBoost`. What the test measures, from the source (CvCity.cpp:5994-6027):
  - `foodConsumption(False, n)` = (population + n) x the per-citizen rate, plus ill health of the larger city, plus
    food wastage. Wastage is switched off in this mod (`WASTAGE_START_CONSUMPTION_PERCENT` -1 in
    A_New_Dawn_GlobalDefines.xml); if somebody enables it, the test refuses earlier, never later.
  - The per-citizen rate is the one of the CURRENT population (`getFoodConsumedByPopulation(iExtra)` multiplies the new
    head count by the old rate), so the newcomers' real need is under-counted by about 0.2 x n x (population + n)
    food - about 680 for an Exodus Fleet at 340 citizens. The last load can therefore leave a small deficit, which
    ordinary starvation trims over the following turns; it cannot run away, because the next liner is tested at the
    new, higher rate. The yield side is the city's present food yield (the newcomers are not working yet).
  - The overflow at 1,028 citizens is out of reach: the test would have to pass at about 1,000 citizens, i.e. with a
    food yield of about 200,000.
* `OUTCOME_JOIN_CITY_POPULATION` is reused unchanged (`bCity` 1, friendly territory only; texts "Join City").
* **One new MissionInfo**, `MISSION_HZ_SETTLE_PASSENGERS`, instead of the live `MISSION_JOIN_CITY_POPULATION`, for
  two reasons: its help line is "Increases the population of the city by one" (wrong for +3 / +10 and shown on the
  button), and its `EntityEventType` is the great-person animation `ENTITY_EVENT_GREAT_EVENT`, which the shuttle model
  has never been asked to play - every Pepper2000 ship mission uses `NONE`. The new entry is the tag set of the core
  mission with `EntityEventType` NONE and the same live button (`Art/Interface/Buttons/Missions/JoinCity.dds`).
  Module mission files are live practice (`P2K_CIV4MissionInfos.xml`, 40 missions); it loaded and worked in run r3a.
* Hull: `MapCategoryTypes` EARTH + CISLUNAR + SOLAR_SYSTEM only - a liner can be trained on Earth and can reach every
  city it can serve, and it cannot land on Luna, Mars, Venus or Titan at all. `TerrainImpassableTypes` the Sun only;
  no trans-Neptunian gate (a city there exists only if somebody could settle it). `bIgnoreTerrainCost` as the live
  Earth-built space craft (Space Work Crew, Heavy Rocket). `bCanMoveAllTerrain` / `bCanMoveImpassable` as all of them.
* **Earth-only**: `PrereqOrBuildings` BUILDING_COMMERCIAL_SPACEPORT (gate of live UNIT_SPACE_WORK_CREW and
  UNIT_HEAVY_ROCKET) or BUILDING_SPACE_STATION (the Earth branch of the live Cislunar / Lunar / Planetary settlers).
  Both are `MAPCATEGORY_EARTH` only, neither obsoletes nor is replaced. Two because the gate needs an ACTIVE building
  (CvCity.cpp:1981-1995) and the spaceport has continuous requirements (power, rocket fuel, nanotubes) that can switch
  it off; the Space Station has none.
* `DefaultUnitAI` / `UnitAIs` UNITAI_MERCHANT as the installed UN freighters (see "AI").
* Exodus Fleet: mesh group of live UNIT_SPACE_SHUTTLE (3 shuttles, `iRequired` 1), so it reads as a fleet.

## Engine questions (source: `HorizonsDev\engine\c2c\Sources`)

**1. Is the unit removed after `doOutcome`, and how?** Yes, by the *mission*, not by `found` and not by the outcome.
`CvPlayer::found(iX, iY, CvUnit* pUnit = NULL)` (CvPlayer.cpp:6401) uses the unit only as an argument of the
`cityBuilt` Python event; `CyPlayer::found(x, y)` passes none (CyPlayer.cpp:368; C2C's `onCityBuilt` copes with
`None`, CvEventManager.py:2361). `CvOutcome::execute` kills only if the Outcome has `<bKill>1` (CvOutcome.cpp:1329;
the settlers have none). The `<Action>` (`CvOutcomeMission`) has `m_bKill(true)` by default (CvOutcomeMission.cpp:26,
read at :217), and `CvUnit::doOutcomeMission` (CvUnit.cpp:10471) runs `isPossible` -> `execute` (gold cost, outcome
list, `finishMoves`) -> `NotifyEntity` -> `if (isKill()) kill(true)` (delayed death; a second kill is ignored,
CvUnit.cpp:1471). **The live settlers do not leak a unit**, and neither do mine: no `bKill` tag anywhere, the default
consumes all five. The kill does not depend on the outcome's success - which is why `isPossible` must be exact.

**2. Is the city guaranteed on the plot right after `found`? What if `found` refuses?** `found` returns silently only
when `!canFound(iX, iY)` (CvPlayer.cpp:6405) - the very predicate my `isPossible` evaluated a moment earlier in the
same call chain (`CvOutcome::execute` re-runs `isPossible` first, :994; nothing changes state in between because the
outcome has no other effect). Otherwise `initCity` -> `CvCity::init` sets `pPlot->setPlotCity(this)` (CvCity.cpp:273)
before `found` grants NewCityFree buildings, start-era buildings, bonus population, autobuild (the colony core) and
fires `cityBuilt`. So `plot.getPlotCity()` is the new city. My `doOutcome` still does not rely on it: it compares
`player.getNumCities()` before and after and requires a city on the plot owned by the unit's owner; if no city was
created it returns at once and touches nothing (stub-tested for "no city" and for "an older own city stands there").
The ship is then lost (default kill) - accepted, because that path needs a different `canFound` answer within one call.

**3. Does population set this way starve or get work?** `CvCity::setPopulation` (CvCity.cpp:6907) updates the area /
player / team / game totals, runs `checkBuildings()`, marks maintenance dirty and calls `AI_makeAssignWorkDirty()`;
`CvGame::update` calls `AI_updateAssignWork()` on every slice (CvGame.cpp:2292 -> CvCityAI.cpp:454 ->
`AI_assignWorkingPlots`), so the newcomers are assigned before the turn ends; it is skipped only while a human has a
city screen open, which is impossible during a unit action. What the DLL does for a building with
`iPopulationChange` is different - `changeFood(growthThreshold(), true)` once per citizen, then `AI_updateAssignWork()`
(CvCity.cpp:14422) - but Python cannot do that: `CyCity.changeFood` calls `changeFood(i)` without `bHandleGrowth`
(CyCity.cpp:862), which only fills the food box, and no assign-work function is bound for `CyCity`
(CvPythonCityLoader.cpp). `setPopulation` / `changePopulation` is also what the mod itself does at founding:
`onCityBuilt` gives settler units with extra people `CyCity.changePopulation(iPop)` (CvEventManager.py:2389), and the
DLL's own `iPopulationBoost` is `changePopulation`. I use `setPopulation(N)` only when the city is below N (era or
civic bonus population is never reduced). Food: orbital cities eat from buildings, not tiles. Consumption is about
pop x (3.6 + 0.2 pop) (OH's in-game measurement): 152 / 680 / 2,360 at 20 / 50 / 100, against the 85 / 130 / 170
citizens the new cities can feed at the ships' technologies (coordinator's figures; in run r3a the three cities stood
at 8,400 to 9,500 food with all techs but the last). The seed ships make NO food test: a player who lacks the food
techs the figures assume (for the deep-space core everything hangs on Artificial Photosynthesis, x111, +900; before
it the core gives 10) gets a city that starves back to what it can feed, one citizen per empty food box - the
ordinary rule, no error. Liners test food before they unload (see "Liners").

**4. Does `changeHasBuilding` behave like a construction?** Yes for everything that matters here. A finished build
order calls exactly `changeHasBuilding(e, true)` (CvCity.cpp:15775); that is `setHasBuilding(e, true, owner, year)`
with `bFirst` defaulting to true (CvCity.h:1136), so `setupBuilding` applies the first-time effects (population change,
capital, free tech, golden age ...) and `processBuilding(+1)` all ordinary effects, counts and the replacement logic.
Not done: the `buildingBuilt` Python event (wonder movies, Python-scripted buildings), the "completed" message, the
production overflow bookkeeping and the per-building can-construct cache flush - none relevant for ordinary OH
buildings in a city seconds old. NOT checked by `changeHasBuilding`: tech, in-city prerequisites, `ConstructCondition`.
So `check_py.py` section 4b checks the lists against staged OH instead: every in-city prerequisite stands earlier in
the same list (Bernal -> Stanford -> Cylinder Archipelago; Slag -> Radiator -> Comet Cistern; Spindle Workshops ->
Zero-G Assembly Halls; Ring Colleges -> Freefall Institutes; Ring Bazaar -> Inter-Habitat Exchange), none has
`iPrereqPopulation`, a `ConstructCondition` or a continuous requirement (bonus, power, water), and none replaces
another - nothing arrives switched off. C2C's own `onCityBuilt` uses the same call on a new city
(CvEventManager.py:2377).

**5. AI.** An AI player never trains and never uses these units - exactly as it never uses the four live space
settlers. Training: `CvPlayerAI::AI_unitValue` returns 0 for UNITAI_SETTLE unless the unit has `bFound`
(CvPlayerAI.cpp:10304 and :10733) and 0 for UNITAI_MERCHANT (:10724), and `AI_bestUnitAI` only takes positive values.
Use: `AI_outcomeMission` is called from `AI_workerMove` (CvUnitAI.cpp:2158) and `AI_subduedAnimalMove` (:6334) only;
`AI_settleMove` (:1775) wants `CvUnit::canFound`, which needs `bFound`, and `AI_merchantMove` (:6174) finds nothing to
do and retreats to a city. `getAIValue` (1 for seed ships, 50 per citizen for liners - the DLL's own weight for
`iPopulationBoost`) is therefore only read by the unit-trade valuation (CvPlayerAI.cpp:26717), which calls
`isPossible` with the owner's capital plot - my functions take any plot. Nothing in the Python is player-specific
(no popup, no active-player test), so an AI that did run the action would get the same city. One inherited wart: if a
human owner is put under AI autoplay, `AI_settleMove` may `scrap()` an idle seed ship after about ten turns when the
AI sees no city site (:1919) - true of the live space settlers too; the liners (MERCHANT) are not scrapped.

## The embedded Python - rules found in the source, and how they are met

* `CvOutcome::read` (CvOutcome.cpp:1511) -> `preparePython` strips the indentation of the first code line from every
  line and drops the last line (the one before `</Python>`); `compilePython` does `Py_CompileString` +
  `PyImport_ExecCodeModule(<PythonName>)` and keeps `isPossible`, `doOutcome`, `getDisplay`, `getAIValue`.
* **`<PythonName>` is a module name in `sys.modules`**: two outcomes with one name share one module dictionary, and a
  name like an existing module would overwrite it. Mine are `HzSeedHabitat`, `HzSeedArk`, `HzSeedSwarm`,
  `HzLinerEmigrant`, `HzLinerExodus` (checked against every `.py` under Assets\Python, the standard module names and
  all live PythonNames other than the installed copy of this batch).
* **A comment before the first code line breaks the block** (`preparePython`: after `#` the next letter is taken for
  code and the line is cut there) - no comments at all in the blocks. No `<` or `&` either (XML): comparisons are
  written with `>`, `==`, `!=`, `in`.
* **A block that fails to compile leaves the outcome without any function**: `isPossible` is then skipped, the action
  is offered wherever the OutcomeInfo's flags allow, does nothing and still consumes the unit. Run r3a shows the
  blocks of the first staging compile in the real game; the present ones compile under the game's python24.dll.
* **An exception must not leave `isPossible`**: the DLL does `extract<bool>(pyResult)` on a NULL result
  (CvOutcome.cpp:586). An exception leaving `doOutcome` is not cleared by the DLL (`Py_XDECREF` only, :1319). So both
  are one `try` / bare `except`: `isPossible` answers False, `doOutcome` writes the traceback to PythonErr.log and
  returns. `getDisplay` returns a `u"..."` literal (`extract<std::wstring>`), `getAIValue` an int.
* Python 2.4: no conditional expression, `with`, `as`, `finally`, `print`, `any` / `all`, `format`; tabs only; the
  last line is an indented `return` because the DLL compiles the text without a final newline (as the live blocks).
* API used (each looked up in the binding tables, argument count compared with the C++ declaration):
  `CyGlobalContext.getInfoTypeForString/1`, `.getPlayer/1`; `CyUnit.getOwner`; `CyPlot.getTerrainType`, `.getX`,
  `.getY`, `.getPlotCity` (returns None without a city, CyPlot.cpp:433); `CyPlayer.canFound/2`, `.found/2`,
  `.getNumCities`; `CyCity.getOwner`, `.getPopulation`, `.setPopulation/1`, `.hasBuilding/1`, `.changeHasBuilding/2`,
  `.isDisorder`, `.isOccupation`, `.foodConsumption/2` (bool, int), `.getYieldRate/1` (int, 0 = food).
* Missing things: a Type that does not exist gives -1 and is skipped (one line in `Xml_MissingTypes.log` per use, no
  popup: CvGlobals.cpp:2658); a terrain lookup of -1 can never match because terrain -1 is refused first.

### `py_check` - what was run (2026-11-12, on the staged files after the review fixes) and the result

`python py_check\check_py.py` -> `py_check\check_output.txt` (318 lines; 75 static / run checks and 208 stub checks,
0 failures, exit code 0). The stub test ran twice: under Python 3 and **inside the game's own `python24.dll`**
(Python 2.4.1, loaded into a 32-bit PowerShell process with the runner pattern of `mapfix\py24run`; the game is not
started). There the blocks are compiled from the exact string the DLL would compile and executed as modules, as
`compilePython` does. Output without the 283 "ok" lines (the per-unit "ok" lines are summarised in brackets and the
three informational lines of 4b are shortened; the full text is `py_check\check_output.txt`):

```
== 1. blocks in Modules\Horizons\Horizons_OU_CIV4UnitInfos.xml
      (per unit: one Action; PythonName + Python; code and </Python> on their own lines; XML indentation 8 tabs;
       block identical to py_check\<PythonName>.py after the port of preparePython(); module name free)
== 2. Python 2.4 screen
      (per block: nothing newer than Python 2.4, XML-safe, tab-indented, isPossible / doOutcome guarded)
== 3. API calls against the DLL binding tables
  calls used: CyCity.changeHasBuilding/2, CyCity.foodConsumption/2, CyCity.getOwner/0, CyCity.getPopulation/0,
  CyCity.getYieldRate/1, CyCity.hasBuilding/1, CyCity.isDisorder/0, CyCity.isOccupation/0, CyCity.setPopulation/1,
  CyGlobalContext.getInfoTypeForString/1, CyGlobalContext.getPlayer/1, CyPlayer.canFound/2, CyPlayer.found/2,
  CyPlayer.getNumCities/0, CyPlot.getPlotCity/0, CyPlot.getTerrainType/0, CyPlot.getX/0, CyPlot.getY/0, CyUnit.getOwner/0
== 4. Action / Outcome structure
      (seed ships: MISSION_PLANET_LAND + OUTCOME_UPGRADE_TO_PLANET_SETTLER; liners: MISSION_HZ_SETTLE_PASSENGERS +
       OUTCOME_JOIN_CITY_POPULATION + iPopulationBoost 3 / 10; chance 100; default bKill everywhere;
       liners: food ceiling foodConsumption(False, n) > getYieldRate(0) with n = iPopulationBoost;
       seed ships: impassable Sun, Titan (Abyss Colonization), trans-Neptunian space (Solar Ordnance); liners: Sun)
== 4b. head-start buildings against the staged OH batch
      (per seed ship: Types exist in OH; help text names each as OH does; no population gate; no continuous
       requirement; prerequisites earlier in the list; no replacement inside the list)
        HzSeedHabitat: 4 buildings worth 21320 hammers; free in any new orbital city (NewCityFree): Bernal Sphere, Slag Shield Shell at TECH_ORBITAL_MEGASTRUCTURES, Stanford Torus, Radiator Vane Array at TECH_COLONY_ARCOLOGY
        HzSeedArk: 8 buildings worth 46840 hammers; free ...: those four, Spindle Workshops, Ring Colleges at TECH_PLANET_CRACKING
        HzSeedSwarm: 12 buildings worth 73360 hammers; free ...: those six, Ring Bazaar at TECH_PLANET_CRACKING
== 5. stub test (fake unit / plot / city / player objects)
  host: embedded interpreter: Python 2.4.1 (#65, Mar 30 2005, 09:13:57) [MSC v.1310 32 bit (Intel)]
  host: PyRun_SimpleString returned 0
  ok    Python 3 run: RESULT: all 208 checks ok
  ok    game's python24.dll run: RESULT: all 208 checks ok
  ok    that run really was Python 2.4: interpreter: Python 2.4.1
  ok    Python 2.4 and Python 3 result files are identical apart from the interpreter line
-- stub test output (python24.dll) --
head-start table: shift
== HzSeedHabitat (seed ship: 20 population, 4 buildings)
== HzSeedArk (seed ship: 50 population, 8 buildings)
== HzSeedSwarm (seed ship: 100 population, 12 buildings)
== HzLinerEmigrant (liner: +3 population by iPopulationBoost)
== HzLinerExodus (liner: +10 population by iPopulationBoost)
RESULT: all 208 checks ok
CHECK RESULT: all checks passed
```

Stub scenarios per seed ship (42 checks each): `isPossible` on twelve terrains (true only on its own list, even when
the player could found on Mercury, the Moon, Mars, an asteroid, Titan, the orbit tile or the Sun; the Habitat
Seedship False on trans-Neptunian space), where the player cannot found, with terrain -1, with the space terrains
missing from the game, and with an object that has no API at all (False, no exception); `doOutcome` normal
(population, buildings in order), **all head-start buildings missing**, only the last one missing, a building already
present from NewCityFree (not added again), start population already higher (not reduced), **`found` refusing with no
city** (nothing else is called) and with an older own city on the plot (untouched), and an API call that raises
(caught, logged once, nothing propagates). Per liner (41 checks): **no city**, own city on each of twelve terrains,
another player's city, disorder, occupation, **food ceiling** (exactly enough food -> True, with the calls
`foodConsumption(False, n)` and `getYieldRate(0)` recorded; one food short -> False; a stack of five in a city with
food for two loads -> exactly two unload), terrain -1, terrains missing, and that no `doOutcome` exists. The fakes
have only the methods of the real API and log any other attribute.
Limits of this test: the fakes are my reading of the bindings; boost's type conversion, the real `found` and the
real food arithmetic are not exercised - that needs the game.

## Art

| unit | model (live use) | define cloned from | scale notes |
|---|---|---|---|
| Habitat Seedship | `Art/Units/Seedship/ColonyShip` (C2C FPK) | core ART_DEF_UNIT_SEEDSHIP, unchanged values | - |
| Colony Ark | Final Frontier Carrier (core UNIT_FUSION_CARRIER) | element set of P2K ART_DEF_UNIT_CISLUNAR_WORKER, values of the staged UN tanker | `fScale` 0.26 against 0.21, to look larger than the tanker |
| Swarm Seeder | Final Frontier Starbase (core UNIT_SUBMERGED_TOWN_PLATFORM, a unit that moves) | core ART_DEF_UNIT_SUBMERGED_TOWN_PLATFORM without water wake and destroyer sounds | `fScale` 0.35, `fInterfaceScale` 0.25, `bActAsAir` after the Final Frontier mod's own starbase define (0.45 / 0.25) |
| Emigrant Liner | shuttle of the live space settlers | core ART_DEF_UNIT_SPACECRAFT_SETTLER, unchanged | - |
| Exodus Fleet | same shuttle, three of them | P2K ART_DEF_UNIT_SPACE_SHUTTLE, unchanged | - |

Every NIF / KFM / shader NIF / shadow NIF exists in the art catalogue; the file validates against Caveman2Cosmos.xsd.
The shuttle, the Carrier and the Starbase are shown by live core / Pepper2000 units; the Seedship model is in the mod's
FPK (the Worldships before the endgame redesign, the installed Torch Freighter of batch UN now). Buttons:
`Art/Interface/Buttons/Horizons/hz_<id>.dds`, requested in `art_requests_OU.tsv`.

## Text

Pedia 96 to 111 words each, ASCII, no percent sign: Habitat Seedship - O'Neill's 1974 plan in which each generation of
colonies builds the next; Colony Ark - the mass driver studied as a reaction engine by O'Neill's group; Swarm Seeder -
the 1980 NASA summer study of a self-replicating lunar factory; Emigrant Liner - Aldrin's 1985 Earth-Mars cycler;
Exodus Fleet - extrapolation. The pedia texts describe the idea, not the numbers, and did not change with the
decisions above ("several thousand volunteers", "tens of thousands of settlers" still fit). Help texts say where the
action works, what the city starts with, where the unit is built and the trans-Neptunian rule, because the game shows
no button at all where the action is impossible (`CvOutcomeMission::isPossible` ignores `bTestVisible`). The seed
ships' help text, the button text and the XML comments are generated from the table. As staged:
* Habitat Seedship: "Can found a city in open space: Cislunar Space, the Inner Solar System or the Outer Solar System
  (not on a planet, moon or asteroid, and not in Transneptunian Space, which it cannot enter before Solar Ordnance)" /
  "The new city starts with 20 population and four habitat buildings: Bernal Sphere, Stanford Torus, Slag Shield
  Shell and Radiator Vane Array" / "The ship is used up. Build it in a city with a Cislunar Spaceport or a Deep Space
  Docking Bay". Colony Ark and Swarm Seeder alike with 50 / eight and 100 / twelve, four terrains, and the bullet
  "Cannot enter Transneptunian Space before Solar Ordnance".
* Liners: "Can settle its passengers in one of your own cities in open space (...): the city gains 3 population and
  the ship is used up" / "Not possible while that city is in disorder or occupied, or when it could not feed the
  newcomers, and not in cities on a planet, moon or asteroid" / "Can be built only in Earth cities with a Commercial
  Spaceport or a Space Station".
The wording says what the city starts with, which is true whether a building came from the ship or from OH's
`NewCityFree`. Button hover (from the DLL): mission name and help, "Will consume the unit", "100%: Found a City ( an
orbital city with 20 population and four habitat buildings )" / "100%: Join City ( 3 population settle in this
orbital city )".

## Not sure about / decisions to review

1. **Strength of the seed ships.** They now hand over 11,310 / 25,520 / 37,075 hammers of buildings and 19 / 49 / 99
   citizens for 4,150 / 11,150 / 23,150 above a settler. That is the intended "replace many turns of growth and
   construction", but the Habitat Seedship is the best bargain of the three while its tech is new (and adds only
   population again once Colony Arcology makes its four buildings free). If it proves too good: Stanford Torus only.
2. **Happiness and health of a city born at 20 / 50 / 100.** With about 1.09 unhappiness and 1.01 ill health per
   citizen (OH's measurement) the colony core covers 50 and 100 at the Ark's and Seeder's techs, but a Habitat
   Seedship city at 20 sits near the edge when only Artificial Photosynthesis (+15 / +15) is known and Organic Cities
   (+30 / +30, the same column) is not: a few citizens may start angry or sick. Worth a look in the scenario.
3. **The seed ships make no food test** (the liners do). At the ships' own techs the cities feed far more than the
   head start (coordinator's figures); a player without the food techs gets a city that starves back.
4. **Food ceiling of the liners is an estimate**: exact with this mod's settings up to the under-count described
   under "Liners" (one load can overshoot by a few hundred food at megacity size), stricter if food wastage is ever
   switched on. `isDisorder()` is also true during the owner's anarchy, so liners cannot unload in a revolution.
5. **Seed ships can enter planets, moons and (with Abyss Colonization) Titan** like the live settler, but never found
   there. If that confuses, reduce `MapCategoryTypes` to CISLUNAR + SOLAR_SYSTEM (the liners already do the like).
6. **Models**: the Starbase as a 24-move unit and the Carrier at 0.26 are untested by eye; a wrong value is cosmetic.
   The Exodus Fleet's three shuttles copy UNIT_SPACE_SHUTTLE's mesh block exactly.
7. **Balance of the liners**: about 2,300 / 2,000 hammers per citizen, now limited by what the receiving city can
   feed - they speed a city up to its food limit and cannot lift it beyond.
8. **`UNITCOMBAT_SETTLER` on the liners** (Immigrant and settlers both have it) with UNITAI_MERCHANT: I found no code
   keyed on that pair; human-only units in practice.
9. The cislunar ring has `TERRAIN_ORBIT` tiles (foundable flag, but impassable terrain): `canFound` refuses them and
   they are not in my lists, so neither ship type works there.
10. On an Earth-only map a liner can be built (Earth gate) and is useless; the help text says where it works. The
    seed ships cannot be built there at all.
11. **The lists name OH Types and, in the help text, OH's English names.** If OH renames or drops one of the twelve,
    the ship silently skips that building (by design) and the help text goes stale; `check_py.py` 4b catches both.

## Still to check in the running game - proposals for `bench\scenarios\orbitals_check.py`, part G

Run r3a covered founding, head start, consumption of the unit, the liners' effect and the surface refusals for the
first staging. Not yet covered, in order of value (every API name below is bound in this build - looked up in
`CvPython*Loader.cpp`):

0. **The staged table**: repeat the three foundings; expect population 20 / 50 / 100. With all techs but the last
   (r3a's setting) OH's free buildings are all present, so expect the Habitat Seedship's city to show its four (none
   added by the ship), the Ark's city Cylinder Archipelago + Comet Cistern added, the Seeder's city Cylinder
   Archipelago, Comet Cistern, Zero-G Assembly Halls, Freefall Institutes and Inter-Habitat Exchange added. To see
   the ships add the others, found once WITHOUT `TECH_COLONY_ARCOLOGY` (Habitat Seedship must add Stanford Torus +
   Radiator Vane Array) and once without `TECH_PLANET_CRACKING` (Ark must add Spindle Workshops + Ring Colleges,
   Seeder also Ring Bazaar). A turn later: population unchanged, `foodDifference(True)` not negative,
   `angryPopulation(0)` and the health figures logged (point 2 of "Not sure").
1. **Food ceiling of the liners**: `canStartMission` True while `foodConsumption(False, n) <= getYieldRate(0)` and
   False above; a stack of several liners pushed together stops by itself and the surplus liners survive; after the
   last accepted load `foodDifference(True)` is at worst slightly negative (the under-count) and nothing overflows.
2. **Build gates** with `CyCity.canTrain(iUnit, False, False)` (r3a created the units with `initUnit`): a cislunar city
   with BUILDING_CISLUNAR_SPACEPORT and a deep-space city with BUILDING_DEEP_SPACE_DOCKING_BAY -> True for the three
   seed ships, False for both liners; the same cities without the building -> False; an Earth city with
   BUILDING_SPACE_STATION -> True for both liners, False for the seed ships; an Earth city with neither -> False for
   all five. The gate is tested only with `bTestVisible` False and needs an ACTIVE building
   (`CvCity::isPlotTrainable`, CvCity.cpp:1952-1995), so force-add the Space Station for the script: a force-added
   Commercial Spaceport can be switched off by its own power / rocket fuel / nanotube requirements.
3. **Trans-Neptunian rule** with `CyUnit.canEnterPlot(plot, False, False, True)` on a `TERRAIN_TRANSNEPTUNIAN_SPACE`
   plot: all three seed ships False without `TECH_SOLAR_ORDNANCE`, True with it; both liners True. And
   `canStartMission(MISSION_PLANET_LAND, ...)` for units placed there with `initUnit`: Habitat Seedship False (terrain
   list), Colony Ark / Swarm Seeder True. On a `TERRAIN_SUN` plot `canEnterPlot` is False for all five; on a lunar
   plot False for the liners (no LUNAR category), True for seed ships.
4. **Other liner refusals**: own orbital city after `city.setOccupationTimer(3)` -> `canStartMission` False, True
   again after `setOccupationTimer(0)`; another player's orbital city -> False; an open-space plot without a city ->
   False.
5. **Seed-ship refusals**: on `TERRAIN_MERCURY` / `TERRAIN_ASTEROID_SURFACE` (foundable terrain, not on the list) ->
   False; a second seed ship on the plot next to a city just founded -> False (city distance) and it must still exist
   afterwards; two seed ships in ONE stack pushed together -> exactly one city, one ship left.
6. **City state after a seed founding**: `city.isActiveBuilding(i)` True for every head-start building;
   `getWorkingPopulation()`, `getSpecialistPopulation()` and `angryPopulation(0)` logged after one turn (no unassigned
   citizens).
7. **AI**: after any autoplay soak, the number of the five unit types owned by AI players is 0 (my reading of
   `AI_unitValue`), and a human-owned idle seed ship may have been scrapped by the settler AI.
8. **Needs eyes**: the "Land" / "Settle Passengers" buttons and their hover text; the Starbase model of the Swarm
   Seeder and the Carrier of the Colony Ark at their scales; three shuttles for the Exodus Fleet; the city-naming
   popup after a seed founding; the long building list in the Swarm Seeder's help text; save / reload with all five
   unit types alive.
