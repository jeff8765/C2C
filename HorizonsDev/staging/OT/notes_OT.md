# Batch OT - tile improvements for open space (round 3 "Orbitals")

Validator: `staging\OT` ERRORS 0, WARNINGS 0 (after the review fix below).
Own cross-checks: `_work\check_ot.py` PROBLEMS 0; `_work\ai_paths.py` (AI tile choices in every research order).
`DLL` below = `HZ\engine\c2c\Sources` (the installed build). Yields are always food / production / commerce.
Every tag and number is as installed and tested in run `r3final` (2026-11-12 03:33). After that run only display texts changed.

**Name of the top habitat stage: Habitat Flotilla.** Until the review of 2026-11-12 it was displayed as "Habitat Archipelago", which
read too much like OH's building "Cylinder Archipelago". Only display texts changed: the Types (`IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO`,
`BUILD_HZ_HABITAT_ARCHIPELAGO`), the art define and the button id (`hz_habitat_archipelago`) keep the old word, and no number moved.
These notes and the printed labels of the helper scripts say "Flotilla" throughout. Text keys changed by the review fix:
`TXT_KEY_IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO` (the name), `TXT_KEY_IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO_PEDIA`,
`TXT_KEY_BUILD_HZ_HABITAT_ARCHIPELAGO`, `TXT_KEY_BUILDING_HZ_TETHER_COMMONS_PEDIA`, `TXT_KEY_BUILDING_HZ_TETHER_COMMONS_STRATEGY`, and
- for the growth condition (a stage grows only while a city works the tile AND only once the next stage's own technology is known) -
`TXT_KEY_IMPROVEMENT_HZ_HABITAT_OUTPOST_PEDIA` and `TXT_KEY_IMPROVEMENT_HZ_HABITAT_CLUSTER_PEDIA`. The three module files that named
the stage in a header comment had that one comment line changed; nothing else in them was touched. `check_ot.py` now fails if a
shown text says "archipelago" or "Assembly Hall" (OH's hall is the Habitat Council Hall now; no OT text ever named it), or if a
growing stage's pedia does not name the next stage, its technology and the working city.

## Read this first: automated and AI workers

**1. Versions.** The first in-game run `r3a` (02:47) loaded the first draft of the improvement file (staged 02:35). The final file
(03:10) has different tech rungs for the Flotilla and the Mirror Swarm (and one rung moved on the Outpost and Cluster); base yields
of the habitat line, techs, terrains, upgrade times and the capstone totals (26/4/24, 0/34/20) are the same, the values in between
are not, and the Mirror Swarm's base is 0/11/4 instead of 0/10/4. With every tech except the last and the terrain's 1 commerce
included, r3a measured Outpost 4/0/6, Cluster 10/1/12, Flotilla 21/3/22, Mirror Swarm 0/29/17; **the final file gives 4/0/6,
10/1/12, 19/3/18 and 0/29/15, and that is what run `r3final` measured.** The guide page of batch OG quotes the base yields, the
names and the two Strategy sentences; `tools\gen_og.py` (a step of `assemble.py`) regenerates it from the staged files.

**2. Why: the first draft made automated and AI workers tear tiles down and rebuild them.** The worker AI of this DLL values a
tile at 10 x food + 8 x production + 6 x commerce with the techs of the moment and replaces whatever is worth less (section "What AI
workers and automated workers will do"). `python _work\ai_paths.py --first-draft` reproduces the first draft: in cislunar space
`SolarArray > Flotilla > SolarArray > Flotilla > SolarArray` (arrays replaced by flotillas at Astroengineering, 286 against
256, and built again at Stellar Engine), up to five rebuilds of one tile in deep space, eleven distinct flip-flops. The staged
ladders have none in cislunar space and the inner system, and one in a rare research order in outer space; wherever the order of two
candidates matters, an OT improvement is now at least 12 points away from its neighbour.

**3. What remains, and cannot be fixed in XML.** The same formula means that an automated worker never chooses a habitat once an
array, concentrator, mirror swarm or arcology moon is available for the tile (before that - deep space from x108 to about x120 - it
does build Outposts and Clusters), and **replaces habitats the player placed by hand**: in cislunar space always with a Space Solar
Array, in deep space with a Mirror Swarm / Concentrator / Arcology Moon until the capstone tech (table below). A city with the Tether
Commons loses free specialists when that happens. It is what automation already does to every hand-placed improvement in this mod:
the player option "Automated Workers Leave Old Improvements" (`PLAYEROPTION_SAFE_AUTOMATION`, **default OFF**) stops it
(`CvUnitAI::AI_bestCityBuild` 1387-1388), and the per-city switch `isAutomatedCanBuild` (`CvUnit::canBuild` 11138-11147) can forbid
automated arrays in one city. The Tether Commons strategy text now says so. Consequences: AI civilizations only get Flotillas at
the capstone (so no Tether Commons before it), and the "space fills with habitats" picture is a human player's deliberate choice,
not something automation produces. A habitat line that the AI wants is not reachable with the briefed end values (same section).
Automation also spends gold on the line while it is the best thing a tile can carry: from Orbital Flight an automated space worker
puts an Outpost (200 gold at Normal speed) on every empty deep-space tile of its cities, from Orbital Megastructures it builds a
Cluster over each Outpost (500 gold, 4500 work) instead of letting it grow - the choice knows nothing about growth - and from x117 /
x121 it replaces them with Mirror Swarms / Concentrators (500 / 400 gold). Same pattern as the live chains and prices inside the live
range, but it is spending that did not exist before x121. The pure-cottage variant (section C) removes the Cluster step.
**Order of work** (read from the code after run `r3final`, see "In-game results"): replacing an improvement is the last thing a
worker does. A city's plots are taken highest gain first, and an empty tile counts at the full value of its best build (458 for an
array, 410 for an Arcology Moon with every tech but the last) against the difference for a tile that already carries something
(on cislunar tiles Outpost 382, Cluster 278, Flotilla 136; a Mirror Swarm under an Arcology Moon 88). A worker improves a city
while it has an empty tile worth improving
(`CvWorkerService::ShouldImproveCity`) or needs workers, then goes to another city that needs workers (`AI_nextCityToImprove`), and
only when nothing of the kind is left does it fall through to `AI_improveCity` for the city it stands in (`CvUnitAI.cpp` 2273) and
start replacing. Growing stages are not spared by any rule (`CvPlot::canBuild` 3331-3337 only refuses the same improvement).

**4. Nothing found that could stall or loop a worker.** A worker skips a plot whose best build it cannot perform or pay for
(`CvUnitAI::AI_bestCityBuild` 1392-1398; gold is checked in `CvPlayer::canBuild` 7651), every OT build is under the 10000 `iTime` limit,
the Python build callbacks ignore the new Types, and the merge only adds builds to the three workers. An endless A-B-A-B rebuild
between two near-equal improvements cannot happen: the improvement in place competes as a candidate at its plain value
(`CvWorkerService::GetFastestBuildForImprovementType` is called with `includeCurrentImprovement` = true, `CvWorkerService.h` 17 and
`.cpp` 181), and `CvCityAI.cpp` 10232 drops the result when the winner is what already stands there. The pick is therefore always the
highest plain value (ties go to the lower improvement index, live before OT), and it changes only when a tech changes the numbers.
What the tile adds by itself (terrain yield from buildings, golden age, event yield, trait yield thresholds: `CvPlot::calculateYield`
8172-8231, all applied before the improvement) counts for the tile as it stands but for no candidate, so a bonus only makes the
improvement in place harder to replace, and a penalty changes nothing except between exactly equal values. On plain open space that
extra is the golden-age commerce (+1, 6 points) and nothing else: all 31 mentions of an open-space terrain in the installed and
staged building files are `PrereqOrTerrain` requirements, no trait or civic names one (`_work\terrain_bonus.py`), and apart from a
guide-page link nothing outside the P2K files names the live open-space improvements. The gaps of 12 and more are margin against a
future plus or minus 1 on one improvement, not a safety requirement.

**In-game results** (coordinator; logs in `bench\out\r3a`, `r3final`, `r3final2`).
*r3a, first draft:* `canHaveImprovement` right on all terrains (habitat line on the four open-space terrains only, mirror swarm on
inner-system space only); the unit merge gives 9 / 21 / 22 builds with everything else intact; both buildings buildable only with
their improvement in reach; the game's own help for the Tether Commons reads "+1 Free Specialist per (name of the top stage) /
Requires (name) In City Vicinity"; no Python error.
*r3final, final files:* plot yields 4/0/6, 10/1/12, 19/3/18, 0/29/15 as computed; Tether Commons 0 -> 1 free specialist with one
Flotilla in reach; the hand-placed Outpost became a Cluster between turns 20 and 24 (growth works in real turns).
`getUpgradeTimeLeft` returned 16 and 32 turns for `iUpgradeTime` 15 and 30: `CvGame::getImprovementUpgradeTime` gives exactly
15 / 30 at Normal speed (`getHammerCostPercent` = speed percent = 100, every era's improvement percent 100), so the tested player
must progress at 94-96 a turn instead of 100 (`CvPlayer::getImprovementUpgradeProgressRate` 7892: a modifier of -5 or -6 from a
trait or civic). Not a defect. A Flotilla counts for the city that is the plot's working city (`countNumImprovedPlots` tests
`getWorkingCity() == this`), so where two cities overlap it counts for one of them only.
*Automation in r3final* (three AI-run Nanoworkers in a megacity, one tile each of Outpost, Cluster, Flotilla and Mirror Swarm placed
by script beside it; the city seems to work 20 plots, since 28 of the 48 counted tiles stayed empty to the end): the Flotilla tile
was a Space Solar Array after one turn; 16 empty tiles became 9 more arrays and 7 Arcology Moons by turn 12; the Outpost, the
Cluster and the Mirror Swarm were still there at turn 24. How I read it from the code - this is NOT a rule that spares the lower
stages:
1. A city's list of best builds is rebuilt once a turn, in `CvCityAI::AI_doTurn` (247; also at founding and on a culture-level
   change), and the first turn of a game has no `doTurn` (`CvPlayer::setTurnActive` 12271). When the workers first moved, the megacity's list still dated from before
   the script placed the four improvements: every cislunar tile, the Flotilla's included, was listed as an empty tile wanting an
   array (458). The Flotilla stood on city plot 1 (offset 0,+1, the first plot `AI_bestCityBuild` scans, and ties go to the first),
   so the first worker took exactly that tile. A cached decision, not a comparison of Flotilla against array.
2. From the next turn the list was right and the order of work above applied: empty tiles first. When they were done the megacity
   had no empty tile and - working no plots at all in this test - needed no workers, so the three workers left for the other
   cities of the scenario (inference from `AI_workerMove` 2229-2278; the log does not show unit positions).
3. So the three survivors are last in line, not safe: with nothing else to do anywhere, workers come back and replace them
   (gains 382 / 278 / 88). The same cache can also cost a freshly hand-built habitat in the turn it is finished, if an automated
   worker of the same player moves before the next `AI_doTurn` - a quirk of the engine for any improvement.
4. A third run, `r3final3` (04:07, with the renamed texts installed: all six OT files "SUCCEEDED" in `xml.log`, `PythonErr.log`
   empty, yields and builds unchanged), placed the same four tiles and the same three workers - and there no tile of the megacity
   was touched in 20 turns, the Flotilla and the 44 empty tiles included. Same content, opposite outcome: what the workers do in
   this scenario hangs on the state of the city's list at their first move and on a megacity that asks for no workers, not on the
   values of the improvements.

A cleaner test of the prediction: a city that works its tiles, every tile of its radius improved, the habitats placed, one turn
passed, then one automated worker left with nothing else to do. Expected with default options: arrays over all cislunar habitats,
Arcology Moons over deep-space ones; with "leave old improvements" on: nothing changes.

## What is in the batch

| kind | Type | name | tech | what it is |
|---|---|---|---|---|
| improvement | `IMPROVEMENT_HZ_HABITAT_OUTPOST` | Habitat Outpost | Orbital Flight x108 | 1/0/3, ends 6/1/7; grows into a Cluster in 15 worked turns, counted only once Orbital Megastructures is known |
| improvement | `IMPROVEMENT_HZ_HABITAT_CLUSTER` | Habitat Cluster | Orbital Megastructures x115 | 3/0/5, ends 14/2/14; grows into a Flotilla in 30 worked turns, counted only once Colony Arcology is known |
| improvement | `IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO` | Habitat Flotilla (top stage) | Colony Arcology x124 | 6/1/8, ends 26/4/24 |
| improvement | `IMPROVEMENT_HZ_MIRROR_SWARM` | Statite Mirror Swarm | Photonic Satellites x117 | inner solar system only; 0/11/4, ends 0/34/20 |
| build | `BUILD_HZ_HABITAT_OUTPOST` / `_CLUSTER` / `_ARCHIPELAGO` | Build ... | as the improvement | 2000 / 4500 / 8000 work, 200 / 500 / 900 gold |
| build | `BUILD_HZ_MIRROR_SWARM` | Build Statite Mirror Swarm | Photonic Satellites | 3000 work, 500 gold |
| unit merge | `UNIT_SOLARSAIL_WORKER`, `UNIT_MAGSAIL_WORKER`, `UNIT_NANOWORKER` | (live units) | - | each gets the four builds added; nothing else changes |
| building | `BUILDING_HZ_TETHER_COMMONS` | Tether Commons | Colony Governance x127, 12055 | 1 free specialist per Habitat Flotilla in the work radius; +2 happy, +15 culture, 6 slots; needs a Flotilla nearby |
| building | `BUILDING_HZ_MIRROR_FURNACE_WORKS` | Mirror Furnace Works | Asteroid Extraction x119, 6855 | +30 production, +10 percent production, 3 engineer slots; needs a Mirror Swarm nearby |

Habitat line: valid on `TERRAIN_CISLUNAR_SPACE`, `_INNER_SOLAR_SYSTEM`, `_OUTER_SOLAR_SYSTEM`, `_TRANSNEPTUNIAN_SPACE`, own territory only
(no `bOutsideBorders`, like the Satellite Station). Mirror swarm: `TERRAIN_INNER_SOLAR_SYSTEM` only, `bOutsideBorders` 1 like the Solar
Concentrator. Validity is by terrain, not by city type: any city whose work radius reaches open-space tiles (a Mars or Luna colony,
for instance) can have habitats there, exactly as it can have arrays or concentrators today; the two buildings are orbital-only.
No new unit, no unit art define, no OH Types referenced, no core-file change. Revert = delete the six files.

## D. Who builds them: merge entries on the three live workers (no new unit)

`Modules\Horizons\zDepend_Horizons_OT_CIV4UnitInfos.xml` re-declares the three units with `Type`, `Builds` (the four OT builds) and
`FormationType` only. Confirmed in the game (9 / 21 / 22 builds). Evidence in the DLL of this build:

1. **A module entry whose Type exists is merged, not replaced.** `CvXMLLoadUtilitySet.cpp` `SetGlobalClassInfo` (1528), case 5-2
   (1624-1637): the new entry is `read()`, then `pClassInfo->copyNonDefaults(aInfos[uiExistPosition])` unless `bForceOverwrite`, then
   it takes the old entry's slot. Module unit files are found by suffix through the MLF list (`LoadGlobalClassInfo` 1786;
   line 502 writes ModularLoading 0, so only `bLoad 1` module folders are read - `P2K_Multimaps_Test`, which also declares
   these units, is `bLoad 0`).
2. **`<Builds>` is united.** `CvUnitInfo::read` (4209) fills `m_workerBuilds` with `SetOptionalVector`; `CvUnitInfo::copyNonDefaults`
   (5334) calls `CvXMLLoadUtility::CopyNonDefaultsFromVector(m_workerBuilds, old)` which (`CvXMLLoadUtility.h` 679-691) appends every
   element of the old list that the new list lacks and sorts. Result: the P2K builds plus the four OT builds (5+4, 17+4, 18+4).
   The union is symmetric, so the outcome does not depend on which file loads first (Pepper2000 is before Horizons in the MLF).
3. **Nothing else of the three units is lost.** I read all of `copyNonDefaults` (4995-5874) against all of `read` (4036-4993).
   Every tag these three units use is restored when the new entry leaves it at its default: `iMaxPlayerInstances` (5008, default -1;
   the Solar Sail Workcraft keeps its limit of 1), `Capture` (CvInfoUtil enum wrapper, `CvInfoUtil.h` 184-221), `Combat` 5012,
   `SubCombatTypes` 5539, `Domain` 5013, `MapCategoryTypes` 5543, `BonusType` 5341, `bCanMoveAllTerrain` / `bCanMoveImpassable` 5042-5043,
   `DefaultUnitAI` 5014, `Description` / `Civilopedia` / `Help` (CvInfoBase, `CvInfos.cpp` 185-224), `Advisor` 5019, `bIgnoreTerrainCost`
   5045, `UnitAIs` 5096-5105, `Actions` (5800-5808: the outcome-mission pointers are moved to the new entry and nulled in the old one, so the
   inline Python of MISSION_CAPTURE_ASTEROID is neither lost nor registered twice), `PrereqAndBuildings` / `PrereqOrBuildings`
   5337-5338, `PrereqTech` 5340, `iCost` 5344, `iHurryCostModifier` 5345, `iAdvancedStartCost` 5346, `iBaseUpkeep` 5398, `iMoves` 5348,
   `iWorkRate` 5353, `iAsset` 5399, `UnitMeshGroups` (5810-5852, taken from the entry with the larger group size). Pending
   delayed resolutions are re-registered for the new object and removed by the old object's destructor (`CvGlobals.cpp` 2854,
   `CvUnitInfo.cpp` 334-409).
4. **Known gaps of `copyNonDefaults`, none of which touches these units** (checked by `check_ot.py`): `ExtraHoverText`,
   `iAttackCombatModifier`, `iDefenseCombatModifier` and `CivilizationNames` are read (4060, 4451-4452, 4407) but never copied, and
   `FormationType` is only restored when the new entry holds the literal `FORMATION_TYPE_DEFAULT` (4362 leaves it empty when the tag is
   absent, 5854). The three units use none of the first four and all use `FORMATION_TYPE_DEFAULT`, which the merge entries restate
   (same fix as PJ, review R2). A merge entry must never restate anything else: a restated tag replaces the P2K value.
5. **Why no Habitat Tender.** With the merge every worker that can build a live open-space improvement can build the new ones, so the
   city's "best build" (which is computed per player, not per unit: `CvCityAI::AI_findBestImprovementForPlot`) is always something the
   worker on the spot can do. A separate unit as the only builder would leave Magsail / Nano workers standing on tiles whose best build
   they cannot perform (`CvUnitAI::AI_bestCityBuild` 1396 skips such plots). A redundant fourth worker adds nothing.
   Fallback if the merge file ever has to be pulled: copy `UNIT_MAGSAIL_WORKER` from `P2K_CIV4UnitInfos.xml` as
   `UNIT_HZ_HABITAT_TENDER` with its own text and `ART_DEF_UNIT_HZ_HABITAT_TENDER` (clone of `ART_DEF_UNIT_MAGSAIL_SHIP`), `<Builds>` = the
   four OT builds, `iHurryCostModifier` 10000. Not built, not staged.
6. `UNIT_COSMIC_WORKER` (Phasing x135) also carries open-space builds but needs one of three interstellar starports, all dead content,
   so it cannot be trained in the Sol endgame and is left alone. The work crews (`UNIT_*_WORK_CREW`) have no `<Builds>`.
   If batch OU adds a worker that builds open-space improvements, it should list the four `BUILD_HZ_` types (OU was told; as staged
   when I finished, OU has five settler / transport units, no worker and no merge entry for these three units).

## C. Builds: every stage has one (the live chains do)

The brief asked to check whether live chains give the grown stages a build. They all do: core cottage line (`BUILD_COTTAGE`,
`_HAMLET`, `_VILLAGE`, `_TOWN`, `_SUBURBS`), Space Station LV1-3, Lunar Base / Outpost / Habitation Complex, Colony Habitat
Small-Huge, Satellite Station / Arcology Moon. There is an engine reason behind the house style:

* `CvCityAI::AI_findBestImprovementForPlot` (`CvCityAI.cpp` 10111-10237), which decides what AI workers and automated workers build,
  only looks at improvements that have a build whose tech is known (`CvPlot::canBuildImprovement` 2858) and values them by their yield
  NOW - it knows nothing about growth. A stage without a build is invisible to it.
* So the Cluster and the Flotilla have their own builds, with the stage's tech. Unlike the live chains I did **not** make the
  lower builds obsolete: the cheap Outpost stays buildable for good, so "plant it and let it grow" is always available, and direct
  construction of a Cluster / Flotilla is the expensive shortcut (4500 / 8000 work against 2000; a Magsail worker does 500 a turn).
  Growth from Outpost to Flotilla takes 15 + 30 worked turns at Normal speed and costs nothing (each stage's turns only count once
  the next stage's technology is known: Orbital Megastructures, then Colony Arcology).
* `iTime` is kept below 10000 on purpose: `CvWorkerService::GetFastestBuildForImprovementType` (`CvWorkerService.cpp` 169-194) starts its
  search with `fastestTime = 10000` and never returns a slower build. (Live finding, not touched: `BUILD_SPACE_STATION_LV3` has
  `iTime` 12000, so the AI and automated workers never build a level-3 station directly; it can still grow from level 2.)
* **Pure-cottage variant, if preferred:** delete the `BUILD_HZ_HABITAT_CLUSTER` and `BUILD_HZ_HABITAT_ARCHIPELAGO` entries, their two
  text keys and the two `BuildType` lines in each of the three merge entries. Growth is unaffected (it does not use builds). The AI then
  judges the whole line by the Outpost's yield alone.

## What the DLL does with each mechanism

**Loading.** `CvXMLLoadUtilitySet.cpp` `LoadPreMenuGlobals`: improvements (809) load before buildings (826), builds (829) and units (835),
each call including the module files, so a build can name a module improvement, a unit a module build, a building a module
improvement. Improvement art defines load in `SetGlobalArtDefines` (608) and are XSD-validated (the header and element order are those
of `P2K_CIV4ArtDefines_Improvement.xml`; the validator runs the same schema). `ImprovementUpgrade` / `ImprovementPillage` are read with
delayed resolution (`CvImprovementInfo::read` 916-917), so the forward references inside the file are fine.

**Where an improvement may stand** - `CvPlot::canHaveImprovement` (2874-3066): not on a city; needs the improvement's own `PrereqTech`
(2900, unless asked "potentially"); map categories only matter if the improvement lists any (none of the 78 live space improvements
does, nor do these); the plot must not be water or peak; then `TerrainMakesValid`. Open-space plots are land (the live space
improvements have no `bWaterImprovement` either) and yield 0/0/1. The space features (asteroids, ring, Oort cloud, sednoid, small moon)
do not have `bNoImprovement`, so the new improvements can also stand on such plots, like the Solar Concentrator.

**Building it** - `CvPlot::canBuild` (3231-3456) and `CvPlayer::canBuild` (7630-7715): build tech, gold on hand >= `iCost` (scaled by
game speed, charged once when work starts: `CvUnit::build` 11191), `canHaveImprovement`, and for an improvement without
`bOutsideBorders` the plot must belong to the builder's team and lie in the culture range of one of the owner's cities (3354).
`CvPlot::canBuildFromPython` answers 0 while the player neither owns nor can train a unit with that build
(`CvPlayer::canHaveBuilder` 28928, cache cleared every turn) - true for anyone with a space worker. The Python callbacks only react to
`IMPROVEMENT_BONUS_*`, `IMPROVEMENT_GROW_FOREST`, `IMPROVEMENT_FARM` and `BUILD_BONUS_*` names (`CvEventManager.onImprovementBuilt` 1160,
`CvGameUtils.canBuild`), so the new Types pass through untouched. Automated workers obey the per-player and per-city
`isAutomatedCanBuild` arrays, which start as "allowed" for every build (`CvCity.cpp` 929-932, `CvPlayer.cpp` 1318-1325).

**Yields** - `CvPlot::calculateImprovementYieldChange` (8068): `YieldChanges` plus the team's accumulated tech rungs
(`CvTeam::processTech`, `CvTeam.cpp` 6091-6097, adds `getTechYieldChanges(tech, yield)` times 1 for every improvement when the tech is
acquired). In `CvImprovementInfo::read` (770-807) a second rung on the same tech would overwrite the first; no ladder repeats a tech.
Side effect: `CvPlayerAI.cpp` 4727 gives a tech some research value for every improvement rung on it, as the live ladders do.

**Growth** - `CvPlot::doTurn` (644-655) calls `doImprovementUpgrade` each turn while the plot is owned, `isImprovementUpgradable()` and
`isBeingWorked()`. `setImprovementType` (7358-7364) marks a plot upgradable when the improvement has an `ImprovementUpgrade` and
`CvGame::getImprovementUpgradeTime` (3181: `iUpgradeTime` x game speed x era improvement percent, 100 in every era) is above 0.
`doImprovementUpgrade` (863-990) adds progress only when `canHaveImprovement(upgrade, team, false, true)` holds - **this is how a later
tech gates growth: the upgrade's own `PrereqTech`.** While the tech is missing the plot is "frozen"
(908) until the team's cache stamp changes, which `CvTeam::processTech` (6118-6146) does whenever a tech is acquired that is the
`PrereqTech` of any build or improvement - both are true for Orbital Megastructures and Colony Arcology. Progress is 100 a turn
(`CvPlayer::getImprovementUpgradeProgressRate` 7892, civics and traits can change it) against 100 x upgrade time; with a single upgrade
target the plot then changes by itself for humans and AI alike (935-938). Pillaging steps down one stage (`ImprovementPillage`).
The city governor counts a tile's growth when it chooses tiles to work (`CvCityAI.cpp` 9930-9983: the yield difference to the final
stage, plus 200 minus the turns left), so outposts tend to get worked even though they yield little.

**Tether Commons** - `ImprovementFreeSpecialists` is applied in `CvCity::processBuilding` (4982) and counted in
`CvCity::totalFreeSpecialists` (5843-5875) as count x `countNumImprovedPlots(improvement)`; `countNumImprovedPlots` (1838) counts every
plot whose working city is this city and that carries the improvement - **worked or not**. So a Flotilla gives its free specialist
as soon as it exists inside the radius of a city with the Commons. Free specialists are not citizens: they eat nothing. They still need
a slot (or become plain citizens), hence the six slots on the building. `setImprovementType` (7473-7480) re-assigns the city's workers
when such a tile appears or disappears. Shape copied from the 8 live uses (1 per improvement everywhere).

**PrereqOrImprovement** (both buildings) - `CvCity::isValidTerrainForBuildings` (20278-20294): some plot in the city's work radius, owned
by the city's team, carries one of the listed improvements. It is only called from `isValidBuildingLocation` (18289), i.e. when
construction is checked (`CvCity.cpp` 2685) and when a free building is placed (14749) - not by the continuous `checkBuildings`. Losing
the tile later leaves the building standing (the Commons then simply counts fewer flotillas). A live building combines both tags
(Fishing Boats, `Regular_CIV4BuildingInfos.xml` 15199 / 15217).

## Yield tables (improvement only; terrain adds 0/0/1; every tech of the column and before)

| column | Habitat Outpost | Habitat Cluster | Habitat Flotilla | Statite Mirror Swarm |
|---|---|---|---|---|
| x108 Nanotech | 1/0/3 | - | - | - |
| x111 Transhuman | 2/0/3 | - | - | - |
| x115 Transhuman | 2/0/3 | 3/0/5 | - | - |
| x117 Transhuman | 2/0/3 | 3/0/5 | - | 0/11/4 |
| x121 Transhuman | 2/0/3 | 3/0/5 | - | 0/13/6 |
| x122 end Transhuman | 3/0/4 | 4/0/6 | - | 0/15/7 |
| x124 Stellar | 3/0/4 | 4/0/6 | 6/1/8 | 0/15/7 |
| x126 Stellar | 3/0/4 | 4/0/6 | 6/1/8 | 0/15/7 |
| x129 Stellar | 3/0/4 | 5/1/7 | 7/1/10 | 0/19/8 |
| x132 Stellar | 4/0/5 | 7/1/8 | 11/1/11 | 0/22/10 |
| x133 Stellar | 4/0/5 | 7/1/8 | 11/1/11 | 0/23/10 |
| x134 Stellar | 4/0/5 | 8/1/9 | 14/2/14 | 0/23/10 |
| x135 Stellar | 4/0/5 | 10/1/11 | 19/3/17 | 0/29/14 |
| x137 capstone | 6/1/7 | 14/2/14 | 26/4/24 | 0/34/20 |

Live improvements, same reading (computed by the same script from the installed P2K file; the end values match the brief):

| column | Space Solar Array | Cislunar Expansion Module | Solar Concentrator | Solar Trading Post | Satellite Station | Arcology Moon |
|---|---|---|---|---|---|---|
| x108 | 0/5/5 | - | - | 0/0/8 | - | - |
| x115 | 5/9/9 | 1/1/6 | - | 0/0/9 | - | - |
| x122 | 5/10/11 | 1/1/6 | 0/12/6 | 0/0/9 | - | - |
| x124 | 5/10/11 | 1/1/6 | 0/12/6 | 0/0/9 | 1/1/8 | - |
| x129 | 5/10/11 | 2/2/6 | 0/14/8 | 0/0/12 | 2/2/8 | - |
| x132 | 6/14/14 | 3/4/10 | 0/17/10 | 0/1/16 | 3/4/12 | 4/11/10 |
| x134 | 7/17/17 | 3/4/10 | 0/20/12 | 0/1/16 | 3/4/12 | 8/19/16 |
| x135 | 13/23/23 | 4/6/14 | 0/20/12 | 0/2/20 | 4/6/16 | 10/23/20 |
| x137 | 21/31/31 | 4/6/14 | 0/20/12 | 0/2/20 | 4/6/16 | 10/23/20 |

Ladders (base at the improvement's tech, then rungs):

* **Outpost** 1/0/3 Orbital Flight x108; +1/0/0 Artificial Photosynthesis x111; +1/0/1 Extraterrestrial Agriculture x122; +1/0/1 Star
  Lifting x132; +2/1/2 Kardashev Ascension x137.
* **Cluster** 3/0/5 Orbital Megastructures x115; +1/0/1 Extraterrestrial Agriculture x122; +1/1/1 Molecular Assembly x129; +2/0/1 Star
  Lifting x132; +1/0/1 Artificial Stars x134; +2/0/2 Stellar Engine x135; +4/1/3 Kardashev Ascension.
* **Flotilla** 6/1/8 Colony Arcology x124; +1/0/2 Molecular Assembly x129; +1/0/0 Ecosynthesis x132; +3/0/1 Star Lifting x132;
  +3/1/3 Artificial Stars x134; +5/1/3 Stellar Engine x135; +7/1/7 Kardashev Ascension.
* **Mirror Swarm** 0/11/4 Photonic Satellites x117; +0/2/2 Solar Ordnance x121; +0/2/1 Planetary Megastructures x122; +0/4/1 Molecular
  Assembly x129; +0/3/2 Star Lifting x132; +0/1/0 Astroengineering x133; +0/6/4 Stellar Engine x135; +0/5/6 Kardashev Ascension.

Reading for a human player:

* Before Stellar a habitat tile is the weak sibling of the array (end of Transhuman: Cluster 4/0/6 against Array 5/10/11), but in deep
  space it is the only food tile there is, and from x108 the only thing most deep-space tiles can carry at all (Concentrator x121,
  Satellite Station x124; the Trading Post has a unique range of 2).
* The Flotilla has more food than the array at every column from x124 on (6-26 against 5-21), about a tenth of its production, and is
  never above it in total. Its second reason to exist is the Tether Commons: a free specialist who eats nothing.
* The Mirror Swarm is the best production tile of open space at every column (x132: 22 against Array 14, Concentrator 17, Arcology Moon 11;
  x135: 29 against 23 / 20 / 23; end: 34 against 31 / 20 / 23). Against the Solar Concentrator it replaces near the Sun it is ahead
  in production, in total yield and in the AI's valuation at every column; its commerce is 2 lower at x134 only (the Concentrator's
  Artificial Stars rung, 10 against 12), equal from x126 to x133 and higher otherwise.
* An upgrade never loses yield in any of the three, at any column (checked).

## What AI workers and automated workers will do

`AI_findBestImprovementForPlot` values a candidate at `OutputRatios::CalculateOutputValue` = **10 x food + 8 x production + 6 x commerce**
(`OutputRatios.cpp` 65-68; the weights are static, the city's own ratios are computed but not used) minus the same value of the
tile as it is, and a worker only acts on a value above 0 (`CvUnitAI::AI_bestCityBuild` 1390-1392). Values by column:

| column | Outpost | Cluster | Flotilla | Mirror Swarm | Solar Array | Concentrator | Arcology Moon |
|---|---|---|---|---|---|---|---|
| x108 | 28 | - | - | - | 70 | - | - |
| x115 | 38 | 60 | - | - | 176 | - | - |
| x117 | 38 | 60 | - | 112 | 182 | - | - |
| x122 | 54 | 76 | - | 162 | 196 | 132 | - |
| x124 | 54 | 76 | 116 | 162 | 196 | 132 | - |
| x129 | 54 | 100 | 138 | 200 | 196 | 160 | - |
| x132 | 70 | 126 | 184 | 236 | 256 | 196 | 188 |
| x133 | 70 | 126 | 184 | 244 | 256 | 196 | 258 |
| x134 | 70 | 142 | 240 | 244 | 308 | 232 | 328 |
| x135 | 70 | 174 | 316 | 316 | 452 | 232 | 404 |
| x137 | 110 | 240 | 436 | 392 | 644 | 232 | 404 |

(The array and the mirror swarm never share a tile: array = cislunar terrain, swarm = inner-system terrain.)

`_work\ai_paths.py` walks every reachable set of the relevant techs (using the real prerequisites from `CIV4TechInfos.xml`) and follows
a tile through every research order. Output in `_work\ai_paths_out.txt`:

* **Cislunar space:** Space Solar Array, always - exactly as today. The array leads every OT improvement by 42 or more at every
  moment.
* **Inner system:** Outpost, Cluster (x115), Mirror Swarm (x117), Arcology Moon (Artificial Planets x133), Flotilla (capstone). One
  history in all research orders, no tile is ever rebuilt. Today's game has a flip there (see below) which the swarm removes.
* **Outer / trans-Neptunian:** Outpost, Cluster, Solar Concentrator (x121), Arcology Moon (x132-133), Flotilla (capstone).
  One OT-related exception: if a player reaches Colony Arcology (x124) before Solar Ordnance (x121; not a prerequisite), the
  Flotilla is the best thing available, gets built, and is replaced by the Concentrator when Solar Ordnance arrives.
* The Flotilla is deliberately kept below Concentrator / Arcology Moon / Array in that formula until the capstone, with its
  rungs on the same techs that raise those (Molecular Assembly, Star Lifting, Artificial Stars, Stellar Engine), so the order of
  research cannot open a window; the Mirror Swarm is kept above the Concentrator and the early Arcology Moon and below the
  Moon from Artificial Planets on. Smallest gaps involving an OT improvement: 12 (Concentrator over Flotilla, Mirror Swarm over
  Arcology Moon), 14, 18.
* **An AI-attractive Flotilla is impossible with the briefed end values.** Around x133-134 the Arcology Moon is worth more to the
  AI than the Solar Array (258 / 328 against 256 / 308), so anything that beats the Moon in deep space also replaces arrays in
  cislunar space for two columns and is replaced back at Stellar Engine (array 452). That is exactly what the first draft did.
* **Hand-placed habitats under automation** (default options; every tech up to the column):

| column | cislunar Outpost / Cluster / Flotilla | inner Flotilla | inner Mirror Swarm | outer Flotilla |
|---|---|---|---|---|
| x124 | replaced by Solar Array (196 against 54 / 76 / 116) | by Mirror Swarm (162 > 116) | kept | by Concentrator (132 > 116) |
| x129 | by Solar Array (196 against 54 / 100 / 138) | by Mirror Swarm (200 > 138) | kept | by Concentrator (160 > 138) |
| x132 | by Solar Array (256 against 70 / 126 / 184) | by Mirror Swarm (236 > 184) | kept | by Concentrator (196 > 184) |
| x133 | by Solar Array (256) | by Arcology Moon (258 > 184) | by Arcology Moon (258 > 244) | by Arcology Moon (258 > 184) |
| x135 | by Solar Array (452 against 70 / 174 / 316) | by Arcology Moon (404 > 316) | by Arcology Moon (404 > 316) | by Arcology Moon (404 > 316) |
| x137 | by Solar Array (644 against 110 / 240 / 436) | kept (436) | by Flotilla (436 > 392) | kept (436) |

* **Live finding, independent of OT** (baseline run of the same script without the OT improvements): if Planet Engineering is researched
  before Star Lifting (both x132), the AI builds Arcology Moons over Solar Concentrators (188 against 160), rebuilds the Concentrators
  when Star Lifting arrives (196 against 188) and builds the Moons again at Artificial Planets (258).
* More open-space tiles now have a "best build" from x108 on, so AI cities will ask for more space workers earlier
  (`CvCityAI` workers-needed count, 11228-11330). Intended, but worth a look in a soak.

## Decisions

* **Techs.** Outpost at Orbital Flight (x108, the column of OH's Stanford Torus; it implies Magnetic Sails, so the Magsail worker
  exists). Cluster at Orbital Megastructures (x115: live O'Neill Cylinders, wider work radius, Deep Space Docking Bay). Flotilla at
  Colony Arcology (x124: first Stellar column, Satellite Station, OH's Habitat Constellation) - so the top stage is a Stellar-era thing.
  Mirror Swarm at Photonic Satellites (x117) with its first rung at Solar Ordnance (x121, where the Concentrator appears). All enabled.
* **Build tech = improvement tech** for every stage, as in all live chains.
* **Gold costs** are kept low (200-900; live range 250-800 for space tiles) because the AI buys builds without planning; the price of
  the shortcut is worker time.
* **Tether Commons** counts Flotillas only (integers only: if Clusters counted too there would be no reason to grow), and requires
  one in reach, so it never sits in a build list where it would do nothing. With 36 workable plots the theoretical maximum is 36 free
  specialists; a realistic city that also wants arrays or mirror swarms will have far fewer. If the AI should be able to build it
  earlier, add `IMPROVEMENT_HZ_HABITAT_CLUSTER` to its `PrereqOrImprovement` (it still pays only per Flotilla).
* **Mirror Furnace Works** lists both orbital categories as briefed, but only a city with inner-system tiles in its radius can ever
  meet its requirement. +10 percent production is the low end of live orbital modifiers (10 / 15 / 20 on comparable buildings,
  100-300 on the FB7 chain). `CvCity::getYieldRate100` (11125) multiplies only the base rate - worked plots, trade, free city
  yield (`getBaseYieldRate` 23292) - while flat building yields and specialist yields are "extra yield" added afterwards
  (`changeExtraYield`, 5243 and 18921), so the 10 percent act on the production of worked tiles and grow with the number of mirror
  swarms worked. Costs are the FutureBuildings12 column values (x119 6855, x127 12055).
* **Art.** Habitat line = the Starbase model (`Art/Units/FinalFrontier_Starbase/Starbase.nif` + kfm) that the live Space Station (scale
  1.0) and Satellite Station (0.25) use, at 0.15 / 0.4 / 0.7. Mirror swarm = the solar array model (`Solar/soltown.nif`) at 1.35 (live
  array and concentrator: 1.0). All paths are in the art catalogue. The `II` and `III` Starbase variants exist on disk but no live art
  define uses them, so I did not. Buttons: `Art/Interface/Buttons/Horizons/hz_habitat_outpost.dds`, `hz_habitat_cluster.dds`,
  `hz_habitat_archipelago.dds`, `hz_mirror_swarm.dds` (each used by the improvement's art define and by its build), plus the two
  building icons; six rows in `art_requests_OT.tsv` (`item` = `button` x4, `building` x2).
* **Text.** 18 keys. Improvement pedias 95-108 words, grounded in Bernal 1929, O'Neill 1974-76, Cole and Cox 1964, Forward 1989;
  Mirror Furnace Works cites the Odeillo solar furnace (1970). No `Help` / `Strategy` on improvements or builds (no live use).

## Suggested loading-screen hints / guide lines (not staged; for whichever batch carries them)

* A Habitat Outpost grows into a Cluster and then a Flotilla, but only while one of your citizens works the tile and only once
  you know Orbital Megastructures and Colony Arcology.
* Automated workers judge a tile by its yield alone. If you plant habitats by hand, switch on Automated Workers Leave Old
  Improvements, or they will be replaced with solar arrays.
* The Tether Commons gives a free specialist for every Habitat Flotilla around the city, and a free specialist eats nothing.
* A Statite Mirror Swarm can only hang in the inner solar system, where sunlight is strong; it is the best production tile of open space.

## Not sure about

* **Looks.** I cannot see models. Three sizes of one station model may read as "small / medium / large station" rather than as a
  growing settlement, the Outpost (0.15) may be hard to spot, and the 1.35 mirror field may overlap the neighbouring plots.
* **Pace.** 15 + 30 turns of growth and 4500 / 8000 work for the direct builds are guesses against an unknown Stellar-era turn count.
  Both scale with game speed.
* **The Commons' weight.** A free specialist costs no food; at megacity sizes (a 340th citizen eats about 72 food) twenty of them
  are worth more than twenty tiles of yield. I think that is the right reward for giving up array tiles, but it is the number to watch.
* **Whether "human choice only" is what you want** for the top habitat stage (point 3 at the top). The alternative needs other end
  values or a change to the live Space Solar Array ladder; `ai_paths.py` evaluates any variant in about a minute.
* **Old saves.** Tech rungs are added to a team when the tech is acquired; in a game saved before the install the new improvements
  start without the rungs of techs already known unless the game recalculates modifiers. Fresh game, as for the rest of the pack.
* **Facts I hedged in the pedia:** O'Neill's "some three thousand times the land area of Earth" (his 1974 estimate for asteroid
  material); the statite areal density "about a gram and a half per square metre" (the value at which light pressure equals solar
  gravity for an ideal sail; a tilted mirror needs to be lighter); Odeillo "fifty-four metres high", "sixty-three" heliostats, "1970".
* The AI tables assume the formula above is all there is; a future civic or event that changes improvement yields would shift them.

## To test in the running game

1. Load: no XML error from the four new kinds of file (done in r3a for the first draft; the final improvement file has the same shape).
2. Pedia: the four improvements show yields, tech rungs, "upgrades to ... (N turns)"; the three workers list their old builds plus the
   four new ones and are otherwise unchanged (name, cost, 24 moves, work rate, the Capture Asteroid action, Solar Sail limit of 1).
3. With Orbital Flight: a Magsail worker on an owned cislunar and on a deep-space tile offers "Build Habitat Outpost"; not on Earth,
   Luna or a city tile. With Photonic Satellites: "Build Statite Mirror Swarm" only on inner-solar-system terrain.
4. Growth: an Outpost that a city works turns into a Cluster after about 15 turns once Orbital Megastructures is known (and does not
   before), a Cluster into a Flotilla after about 30 once Colony Arcology is known; an unworked one does not grow. Pillage steps down.
5. Yields with every tech but the last, terrain included: Outpost 4/0/6, Cluster 10/1/12, Flotilla 19/3/18, Mirror Swarm 0/29/15.
6. Tether Commons: cannot be built without a Flotilla in reach (done); with it, the city's free-specialist count rises by one per
   Flotilla tile assigned to the city (worked or not) and falls when one is pillaged.
7. Mirror Furnace Works: only with a Mirror Swarm in reach (done).
8. Automation (see the test described at the top) and an AI soak on the Sol map into the Stellar era: space workers keep working, no
   worker stuck on a habitat tile, cislunar arrays are not replaced, AI treasuries are not drained by builds.
9. Looks of the four improvements on the map (see "Not sure about").

## Files

`Modules\Horizons\Horizons_OT_CIV4ImprovementInfos.xml`, `Horizons_OT_CIV4BuildInfos.xml`, `Horizons_OT_CIV4ArtDefines_Improvement.xml`,
`Horizons_OT_CIV4BuildingInfos.xml`, `zDepend_Horizons_OT_CIV4UnitInfos.xml`; `XML\GameText\Modules\Horizons\Horizons_OT_CIV4GameText.xml`;
`art_requests_OT.tsv`; this file. `_work\`: `check_ot.py` (cross-checks and the tables above), `ai_paths.py` (AI tile histories over all
research orders, a live-only baseline, the hand-placed table, and `--first-draft` for the ladders that r3a tested), `terrain_bonus.py`
(every building, trait and civic tag that names an open-space terrain), `techtree.py`, `envelope.py`, `q.py`, `dump_refs.py`,
`dump_bpaths.py`, `gen_art_tsv.py` and their outputs.
