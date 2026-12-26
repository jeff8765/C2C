# Round 10 "Strata" - engine map, part CORE (state, rules, effects, save, XML, texts, Python)

Agent `r10-eng-core`, 2026-11-16. Read only; nothing outside `HZ\content\r10` was written.
Source read: `HZ\engine\c2c\Sources` (v44.BETA.8419 + our patches; `git diff --stat` = 21 files, none in the
improvement core). Line numbers are of that tree today. "UNVERIFIED" marks every claim not read in a file.
Helper scripts and their outputs: `R10\research\eng_core\` (`rawsites.py` -> `rawsites.txt` raw grep of 1,794
improvement-related lines; `grouped.py` -> `grouped.txt` = the 337 core accessor sites in 162 functions;
`hunkcheck.py` -> `hunkcheck.txt` = the modmod's diff hunks against our live files; `families.py` ->
`families.txt`; `python_sites.txt` = the 83 Python lines that read or write a plot's improvement).

Words used below: **layer 0** = the primary place (today's `m_eImprovementType`), **layers 1, 2** = the two
complementary places (new). "Option on" = `GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` set in the game.

Classification codes of section A:

- **P** PRIMARY ONLY, as today (no change, or only a rename).
- **ANY** exists-test over all layers ("does any layer have / do X").
- **SUM** sum over layers.
- **MAX** / **MIN** best of the layers.
- **EACH** do the thing once per layer (counters, events, upgrade timers, culture pushes).
- **TGT** pillage-style target: newest complementary first, then the other, then the primary (guide rule 7).
- **ALL** a test every layer must pass.
- **SPECIAL** explained in the row.
- **AI** / **GFX**: hand-over to the other two papers (`ENGINE_MAP_AI.md`, `ENGINE_MAP_GFX.md`); my
  classification is given so that the semantics agree.

---------------------------------------------------------------------------------------------------------------

## A. Inventory

Count: 337 sites of `getImprovementType / setImprovementType / m_eImprovementType / (get|set)RevealedImprovementType`
in 162 functions of 33 files (`grouped.txt`; the brief's "about 300 in 23 files" is the same order). Callers of
the derived plot predicates (`isActsAsCity` 31 call sites, `isGoody` 30, `isCity(true` 86, `defenseModifier` 31,
`isBombardable` 15, `getDefenseDamage` 35, `isCanMoveSeaUnits` 15, `isInFortControl` 13, `canHaveImprovement` 22,
`isBonusExtracted` 5, ...) are NOT listed one by one: they inherit the semantics of the definition, which is
classified here. The rule therefore is: **change the definition, not its callers**, unless a row says otherwise.

### A.1 State, accessors, save (CvPlot.h / CvPlot.cpp)

| site | today | with layers |
|---|---|---|
| CvPlot.h 719-720 `DllExport getImprovementType()`, `setImprovementType()` | primary getter (exported, the exe calls it) / setter | getter **P**, unchanged forever (exe). Setter: see A.2 row 7296 |
| CvPlot.h 824-825 `get/setRevealedImprovementType` | per-team memory of the primary | **P**; new layer-aware siblings (B.3) |
| CvPlot.h 953 `m_iUpgradeProgress`, 959-961 `m_iImprovementUpgradeHash`, `m_iCurrentRoundofUpgradeCache`, `m_iImprovementCurrentValue`, 1168 `m_bImprovementUpgradable`, 967 `m_iDefenseDamage` | primary's upgrade timer / cache / AI value / bombard damage | upgrade members **P** (layer 0); same set again per complementary place (B.3). Defence damage stays ONE per plot (SPECIAL, D.6) |
| CvPlot.h 987 `m_eImprovementType`, 1032 `m_aeRevealedImprovementType` | primary + per-team memory | **P**, layout untouched |
| CvPlot.h 1186 `fn::getImprovementType` functor | used by `bind` sites (CvCity 20287, CvMapGenerator 172, CvPlot 12911/12946, CvPlayerAI 24273) | **P**; add functor `hasImprovement` / `hasAnyImprovement` for the ANY sites |
| CvPlot.cpp 97 ctor, 201 `uninit`, 273 `reset` | init / free of primary + revealed array | **EACH**: init / free the new members too |
| CvPlot.cpp 7279 `getImprovementType` | returns primary | **P** |
| CvPlot.cpp 9610-9625 `getRevealedImprovementType` | revealed primary (debug = real) | **P**; sibling for layers 1-2 |
| CvPlot.cpp 9628-9653 `setRevealedImprovementType` | lazy array, `updateSymbols` + `setLayoutDirty` for the active team | **P**; sibling per layer must do the same dirtying (GFX) |
| CvPlot.cpp 9552-9595 `setRevealed` | un-reveal clears, reveal copies real, map trade copies when giver's memory == truth | **EACH** layer (map trade compares per layer) |
| CvPlot.cpp 10965, 11105-11111 `read`; 11440, 11585-11593 `write` | primary as remapped class enum; revealed array with count | **P** unchanged; new block at the end (B.4) |
| CvPlot.cpp 11246-11249 / 11663-11666 read/write of upgrade cache + AI value | primary | **P**; new members in the new block |
| CvTeam.cpp 432 `resetPlotAndCityData` | clears this team's revealed primary | **EACH** (clear revealed layers too) |
| CvTeamAI.cpp 1552-1553 `AI_mapTradeVal` | map is worth more if the other team knows the real primary | **EACH** (AI, cheap: compare per layer) |
| CyPlot.cpp 413-420, CyPlot.h 120-121, CvPythonPlotLoader.cpp 104-105 | Python get/set | SPECIAL, E.3 |

### A.2 Mutation (who changes a tile's improvement)

| site | today | with layers |
|---|---|---|
| CvPlot.cpp 7296-7485 `setImprovementType(eNew)` | THE mutator: area / player counters (7328-7338, 7394-7408), feature change (7341-7349), bonus change (7350-7357), upgrade timer reset (7358-7366), sight bracket (7368 / 7409), `bChangeRemove` (7370), plot-group bonus bracket (7374-7384), revealed copy (7386-7392), culture push (7403-7406), zobrist toggle (7411-7418), plot group update (7420-7427), irrigation (7429), yield (7430), city happiness / health / best-build stale (7432-7449), unit check for acts-as-city (7453-7456), Python events (7463-7471), free specialists (7473-7481), AI value (7482) | SPECIAL: body becomes `changeImprovementInLayer(iLayer, eNew)` (C.6); the public `setImprovementType(e)` keeps meaning "primary" but redirects a complementary type to `placeImprovement` when the option is on (C.6) |
| CvPlot.cpp 9849-9854 `changeBuildProgress` | finished build sets its improvement unless the build is a feature/terrain-change pseudo build | `placeImprovement(e)` (layer chosen by the type; destroys conflicting complementaries if rule G1 is taken) |
| CvPlot.cpp 12773-12786 `changeBuildProgress(PlayerTypes)` | military structure completion claims the plot | unchanged (works for a complementary watchtower too) |
| CvPlot.cpp 937, 986 `doImprovementUpgrade` | upgrade in place | **EACH** layer with its own timer (C.5) |
| CvPlayer.cpp 30479-30486 `upgradePlot` (popup answer, net message CvMessageData.cpp 2004) | `setImprovementType(eUpgrade)` | `placeImprovement(eUpgrade)`: the family finds the layer (C.3) |
| CvPlot.cpp 539 `erase` | clear | `clearImprovements()` (all layers) |
| CvPlot.cpp 1458 `nukeExplosion` | fallout clears improvement | `clearImprovements()` |
| CvPlot.cpp 855-857 `doBonusDepletion` | remove primary if no longer valid after depletion | **EACH**: re-validate every layer with `canHaveImprovement`, remove the invalid ones |
| CvPlot.cpp 5062-5065 `removeGoody` | `setImprovementType(NO_IMPROVEMENT)` | **P** (goodies are primary, C.4) |
| CvPlot.cpp 7066-7072 `setFeatureType` | remove an improvement that `isRequiresFeature` when the feature goes | **EACH** layer that requires a feature |
| CvPlot.cpp 12236 / 12241 `applyEvent` | event places / removes improvement | place: `placeImprovement`; remove: SPECIAL (G7) |
| CvCity.cpp 271 `CvCity::init` | founding clears the tile | `clearImprovements()` |
| CvCity.cpp 1178 `CvCity::kill` | city ruins (primary) | **P** (layers already empty) |
| CvCity.cpp 18666-18669 `CvCity::applyEvent`, CvPlayer.cpp 22363-22366 `CvPlayer::applyEvent` | event destroys a city-plot improvement | **TGT** (one per event) |
| CvGame.cpp 6523, 6585 `doGlobalWarming` | terrain change clears improvement | `clearImprovements()` (or re-validate each layer; G11) |
| CvMap.cpp 1228 / 1232 | inside a comment block (1224-1233) | nothing |
| CvMapGenerator.cpp 797 `addGoodies` | goody placement | **P** |
| CvPlayer.cpp 17139, 17330, 17339-17350 `doAdvancedStartAction`; 17894-17899 `getAdvancedStartImprovementCost` | buy / sell improvement in advanced start | **P** for complementary types refused (G10); city removal 17139 = `clearImprovements()` |
| CvUnit.cpp 8380 `airBomb`, 8877 + 8969 `pillage`, 9195 `sabotage`, 25398 `airBomb1`, 26520 `bombardRanged`; CvPlayer.cpp 16693, 16706 `doEspionageMission` | `setImprovementType(info(current).getImprovementPillage())` | **TGT**: `pillageImprovement()` (C.7). Note: the marauder branch downgrades twice (8877 and again 8969) - pre-existing bug, fix in passing |
| Python: CyPlot.setImprovementType (55 Python lines, `python_sites.txt`) | Python mutation | E.3 |

### A.3 Rules (legality)

| site | today | with layers |
|---|---|---|
| CvPlot.cpp 2874-3066 `canHaveImprovement` | terrain / feature / tech / bonus / irrigation / river rules of ONE type, independent of what stands there except 2914-2920 (upgrade must not lose bonus access) and 3053 (river-side uniqueness against the neighbour's primary) | own rules unchanged (guide rule 5). 2914-2920: SPECIAL - the access is lost only if NO remaining layer trades the bonus (the upgrade replaces one layer). 3053: **ANY** layer of the neighbour |
| CvPlot.cpp 3231-3456 `canBuild` | 3311 canHaveImprovement; 3318-3329 unique range against neighbours' primary final upgrade; 3331-3337 refuse the same improvement again; 3339-3378 borders + military-structure race | 3318-3329 **ANY** layer of neighbours; 3331-3337 replaced by the layer test (C.2); the rest unchanged |
| CvPlot.cpp 3143-3217 `canBuildFromPython` (round-3 shortcut) | answers -1 for every build that is not `BUILD_BONUS_*` or on a plot with a bonus / water | unchanged: `Assets\Python\CvGameUtils.py` 30-50 `canBuild` never looks at improvements (read), so the shortcut stays exact |
| CvPlayer.cpp 7630-7721 `CvPlayer::canBuild` | plot rules, cost, tech, terrain/feature tech, national / global improvement count (7702-7712) | unchanged; national/global: `getImprovementCount` counts EACH layer (A.5), so it works. `CvGame::changeImprovementCount` is never called (grep: only CvPlot.cpp 6384/6434/7336/7402 call the PLAYER one) - `bGlobal` improvements are not enforced today (pre-existing bug, G12) |
| CvPlayer.cpp 27514 `canBuild(plot, improvement)` | any build of the type | unchanged |
| CvUnit.cpp 11141-11166 `CvUnit::canBuild` | unit has the build, automation filters, player rules, domain | unchanged |
| CvPlot.cpp 863-990 `doImprovementUpgrade` | candidates via `canHaveImprovement(..., bUpgradeCheck)` | + the layer test for the target in the same layer (an upgrade may carry a new land-use mark), **EACH** |
| CvDLLButtonPopup.cpp 2947-3005 `launchImprovementUpgradeOptionsPopup` | lists upgrades of `data1` | unchanged (data1 = the layer's type; family finds the layer) + same layer test |
| CvPlot.cpp 5355-5383 `canHaveFeature` | improvement must have `FeatureMakesValid` for the new feature | **ALL** layers must accept the feature |
| CvPlot.cpp 12160-12193 `canApplyEvent` | feature change needs no improvement; improvement change needs a different / an existing one | feature: **ANY** blocks (as today with primary); place: layer test; remove: **ANY** present |
| CvPlot.cpp 12053-12063 `canTrigger` (ImprovementsRequired) | primary must be in the list | **ANY** layer |
| CvSelectionGroup.cpp 3878-3895 `groupBuild` safe automation | refuses a build that would destroy an improvement | AI hand-over: a complementary build that destroys nothing must pass |

### A.4 Yields

| site | today | with layers |
|---|---|---|
| CvPlot.cpp 8145-8264 `calculateYield` (8239-8262 improvement + route) | adds `calculateImprovementYieldChange(primary)`; display uses revealed primary | **SUM** over layers (display: revealed layers), D.1 |
| CvPlot.cpp 8068-8142 `calculateImprovementYieldChange` | one type: base, river, irrigated, route (or best route), tech/civic or player+team change, bonus yield, clamp to -nature | unchanged (per type); callers sum |
| CvPlot.cpp 7979-8015 `updateYield` | recompute, push the DIFFERENCE to the working city | unchanged; must be called after every layer change (it is, inside the mutator 7430) |
| CvPlot.cpp 11928-11994 `getYieldWithBuild` | nature + the NEW improvement (+ route delta of the existing primary) | SPECIAL: + layers that stay (D.1); AI uses it (CvCityAI 7348/7438/7557, CvUnitAI 21368/21401) |
| CvPlot.cpp 7226-7272 `setImprovementCurrentValue` | AI value of the primary (yields, defence) | **P** (AI hand-over: decide if comps count) |
| CvPlayer.cpp 7805-7820 `calculatePlotRouteYieldDifference` | route yield change of the primary | **SUM** over layers |
| CvDLLWidgetData.cpp 3204-3230 (route branch of `parseActionHelp`) | same, for the help text | **SUM** |
| CvPlayerAI.cpp 23930-23934 `AI_bestAdvancedStartRoute` | same | **SUM** (AI) |
| CvDLLWidgetData.cpp 2706-2716 build preview | + new, - current primary | SPECIAL: subtract only the layer(s) the build replaces / destroys (E.2) |
| CvCity.cpp 10827-10839 `getYieldChangeAt` | plot-type / terrain / river city changes | not improvement-related, unchanged |

### A.5 Counters (by difference - the dangerous kind)

| site | today | with layers |
|---|---|---|
| CvPlot.cpp 7330-7337, 7396-7402 (mutator) area + player counts | -1 old / +1 new | **EACH** layer change |
| CvPlot.cpp 6382-6384, 6432-6438 `setOwner` | owner change moves the player count + culture push | **EACH** layer |
| CvPlot.cpp 10772-10774 `processArea` | area count when the plot's area changes | **EACH** layer |
| CvArea.cpp 1109-1121 `get/changeNumImprovements` | per type | unchanged (counts tiles per type; a type is at most once per tile) |
| CvPlayer.cpp 13568-13580 `get/changeImprovementCount` | per type | unchanged |
| CvGame.cpp 7993 (hash of player state) | sums improvement counts | unchanged |
| CvGame.cpp 11593-11605 `CvGame::get/changeImprovementCount` | never changed by anyone | G12 |
| CvCity.cpp 1840-1863 `countNumImprovedPlots` | worked plots with type e / with any improvement | `e`: **ANY** (`hasImprovement(e)`); none: **ANY** (`hasAnyImprovement()`) - a tile counts once |
| CvCity.cpp 5845-5856 free specialists per improvement | `countNumImprovedPlots(e)` | inherits (a type is counted on either layer) |
| CvPlot.cpp 1581-1624 `updatePlotGroupBonus` + 7374-7384 bracket | -1 before / +1 after for the extracted bonus | bracket around EVERY layer change; `isBonusExtracted` ANY => a bonus counts once |
| CvPlot.cpp 7411-7418 zobrist toggle; 7176-7189 `setBonusType`; CvPlotGroup.cpp 94, 137, 742; CvGameCoreUtils.cpp 3686 `countPlotGroup` | predicate `isCity() || (improvement && bonus)`, XOR-toggled when it flips | all seven sites use ONE predicate `hasAnyImprovement()`; the mutator toggles only when "any layer present" flips (D.2) |

### A.6 Bonus access, irrigation, terrain interplay

| site | today | with layers |
|---|---|---|
| CvPlot.cpp 1626-1652 `isBonusExtracted` | primary trades the bonus | **ANY** layer trades it |
| CvPlot.cpp 7420-7427 `updatePlotGroup` trigger | primary trade status changed | compare "ANY layer trades" before / after |
| CvPlot.cpp 5131-5149 `isHasValidBonus` (vicinity bonus) | primary provides | **ANY** |
| CvPlot.cpp 11820-11851 `getVisibleBonusState` | revealed primary trades -> bonus drawn "improved" | **ANY** revealed layer (GFX) |
| CvPlot.cpp 692-707 `doBonusDiscovery` | primary's discover odds | SPECIAL: smallest positive odds of the layers (= best chance; `iOdds` is a 1-in-N, 726-752) |
| CvPlot.cpp 801-860 `doBonusDepletion` | primary trades -> depletion odds | the trading layer with the smallest positive depletion odds; afterwards EACH layer re-validated |
| CvPlot.cpp 1822-1832 `isPotentialIrrigation` | primary carries irrigation | **ANY** |
| CvPlot.cpp 1835-1851 `canHavePotentialIrrigation` | any type that could | unchanged |
| CvPlot.cpp 6138-6178 `updateIrrigated` | state-based recompute | unchanged (safe: not by difference) |
| CvPlot.cpp 10610-10640 `doFeature` | growth only on unimproved plots; neighbour's improvement growth odds | blocks: **ANY**; neighbour odds: primary if present, else layer 1 (cosmetic choice) |
| CvPlot.cpp 5392-5399 `isCanMoveSeaUnits` (canals) | primary | **ANY** (cache flag, hot: 15 callers, pathing) |
| CvPlot.cpp 13023-13026 `getTerrainTurnDamage` | improved tile halves damage | **ANY** |

### A.7 Sight, defence, military

| site | today | with layers |
|---|---|---|
| CvPlot.cpp 2377-2393 `seeFromLevel`; 2409-2419 `getElevationLevel` | + primary SeeFrom | **MAX** (G2) |
| CvUnit.cpp 11986-12000 `visibilityRange` | + primary VisibilityChange | **MAX** (G2) |
| CvUnit.cpp 35952, 36016, 36095 visibility / invisibility intensity | + `extraVisibleImprovement(type)` of primary | **MAX** per invisible type (G2) |
| CvPlot.cpp 7368 / 7409 `updateSight(false/true)` bracket | sight counts by difference | bracket around EVERY layer change (D.5) |
| CvPlot.cpp 4290-4325 `defenseModifier` | + primary DefenseModifier - damage (help uses revealed) | **SUM** (G2), revealed layers for help |
| CvPlot.cpp 3870-3888 `isBombardable`; 3906-3917 `changeDefenseDamage` | primary bombardable, cap = primary defence | ANY bombardable; cap = SUM (clamp damage after a layer change, D.6) |
| CvUnit.cpp 8712-8717 `bombard` messages | primary name / defence | name: the bombardable layer; value: SUM |
| CvUnitAI.cpp 17653 `AI_bombardCity` | primary defence | SUM (AI) |
| CvPlot.cpp 12766-12770 `isActsAsCity`; 5068-5085 `isCity(bCheckImprovement)`; 1113-1140 `checkFortRevolt` | primary | **P** if G3 is taken (acts-as-city types stay primary) - recommended; otherwise ANY with a cached flag |
| CvPlot.cpp 12896-12955 `isInFortControl`, `controlsAdjacentZOCSource` | primary ZOC source | **P** under G3 |
| CvUnit.cpp 7742-7743 `canAirliftAt`, 8256-8258 `canAirBombAt`, 25976 `canAirBomb4At`, 15507-15525 `setXY` fort capture, CvSelectionGroup.cpp 3289-3290 `calculateIsStranded`, CvPlayerAI 25416-25609 airbase / canal / choke values, CvUnitAI 12270-12451 fort guards, 26282 / 26416 forts | acts-as-city / military primary | **P** under G3 (AI rows: AI paper) |
| CvUnit.cpp 8338-8394 `airBomb`, 25377-25443 `airBomb1`, 26502-26526 `bombardRanged`, CvPlot.cpp 7285-7291 `isImprovementDestructible` | destroy primary if AirBombDefense > -1 | **TGT** among layers with AirBombDefense > -1 |
| CvUnit.cpp 8750-8790 `canPillage`, 8793-8975 `pillage`, 9168 `canSabotage`, 9195 `sabotage`, 15635 pillage-on-move | primary, then route | **TGT** (C.7) |
| CvUnit.cpp 5922 `canEnterPlot` (animals) | improved tile refused | **ANY** |
| CvUnit.cpp 19559 `canAcquirePromotion`, 31427 `canKeepPromotion` | prereq improvement = primary | **ANY** (`hasImprovement`) |
| CvGameObject.cpp 1405-1409 unit `hasGOM`, 1508-1511 plot `hasGOM` (properties / BoolExpr `GOM_IMPROVEMENT`) | primary == id | **ANY** |

### A.8 Culture, health, happiness, properties, events

| site | today | with layers |
|---|---|---|
| CvPlot.cpp 10682-10685 `doCulture` -> 3958 `doImprovementCulture` | per turn culture of the primary | **EACH** (watchtowers carry culture 2-20, census lines 647-675) |
| CvPlot.cpp 3920-3956 `pushCultureFromImprovement` (from 6437, 7405) | push when built / acquired | **EACH** |
| CvCity.cpp 9340-9372 `updateFeatureHappiness` | full recompute over plots, primary | **SUM** per layer (safe: full recompute) |
| CvCity.cpp 19708-19745 `updateImprovementHealth` | full recompute, primary | **SUM** per layer (safe) |
| CvCity.cpp 6432-6445 `calculateCultureDistance` | unimproved feature costs +1 | **ANY** |
| CvCity.cpp 20280-20292 `isValidTerrainForBuildings` (PrereqOrImprovements) | a city plot has the type | **ANY** |
| CvGameObject.cpp 719-740 `foreachManipulator` | primary's property manipulators | **EACH** (solver instantiates every solve, CvPropertySolver.cpp 309: no cache by difference) |
| CvPlot.cpp 7463-7471 `improvementBuilt` / `improvementDestroyed` events | per change | **EACH** layer change (E.3: Python handlers) |
| CvPlot.cpp 12515-12535 `getSoundScriptId` | primary's soundscape | primary, else layer 1 (cosmetic) |
| CvPlayer.cpp 21380 `initTriggeredData` (text of the event's improvement) | primary name | name of the improvement that matched the trigger (ANY; first matching layer) |

### A.9 Texts and interface (CvGameTextMgr, CvDLLWidgetData, CvGameInterface)

| site | today | with layers |
|---|---|---|
| CvGameTextMgr.cpp 9218-9330 `setPlotHelp` improvement block | name, irrigation, upgrade progress of revealed primary | **EACH** revealed layer (E.2) |
| CvGameTextMgr.cpp 9121 `setPlotHelp` bonus line | "not provided by the improvement" | **ANY** |
| CvGameTextMgr.cpp 9386 `setPlotHelp` best build | hide if already built | **ANY** (`hasImprovement`) |
| CvGameTextMgr.cpp 8266-8285 `setPlotHelp` debug AI values | primary | primary + layers (debug only) |
| CvGameTextMgr.cpp 24588 `setBadHealthHelp`, 24788 `setGoodHealthHelp` | per type, plots with type | `hasImprovement(type)` |
| CvGameTextMgr.cpp 33173-33176 `setEventHelp` | name of the removed improvement | the target of G7 |
| CvGameTextMgr.cpp 33693-33695 `setEspionageCostHelp` | name of the destroyed improvement | **TGT** |
| CvGameTextMgr.cpp 29185 `setImprovementHelp` | improvement info help (pedia + hover) | + layer, family, marks, refusals (E.2) |
| CvDLLWidgetData.cpp 2157-2167 pillage action help | primary name | **TGT** name |
| CvDLLWidgetData.cpp 2690-2730, 2950-2960 build action help | yield delta, "will destroy" primary | SPECIAL (E.2) |
| CvGameInterface.cpp 60-80, 205-215 `updateColoredPlots` | AI "replace" circles | AI / UI hand-over |
| CvPlayer.cpp 12615-12627 `setCurrentEra` | layout dirty where a revealed primary stands | **ANY** revealed layer (GFX) |
| CvPlayer.cpp 16165-16175 `getEspionageMissionBaseCost`, 16684-16710 `doEspionageMission` | primary | **TGT** |
| CvPlayer.cpp 4128-4140 `doTurnUnits` (guardable resources), 4778-4795 `countUnimprovedBonuses` | primary trades | **ANY** |

### A.10 AI and graphics (hand-over list; my semantic in brackets)

- Workers / city AI (`ENGINE_MAP_AI.md`): CvUnitAI.cpp 1393 `AI_bestCityBuild` and 20713-20721 `AI_improveLocalPlot`
  (safe automation skips improved plots - a complementary build must pass) [ANY + layer test]; 2182-2183
  `AI_workerMove` [ANY trades]; 20960 `AI_irrigateTerritory` [ANY carries]; 21070 `AI_fortTerritory` [P];
  21259 / 21393 `AI_improveBonus` [ANY trades]; 22018-22019 `AI_connectBonus` [ANY]; 22141 `AI_routeTerritory`
  (hot, round-3 path) [ANY]; 10759 `AI_InfiltratorMove`, 25057-25068 `AI_pillageValue` [TGT, SUM of values];
  24056 / 25118 nukes [ANY]; 25954-25960 `AI_RbombardPlot` [ANY destructible]; 12270-12451 fort guards [P];
  20414 carriers [P]. CvCityAI.cpp 5912 / 13525 [ANY]; 7198-7202 `AI_totalBestBuildValue` [ANY]; 7239-7270
  `AI_clearFeatureValue` [ANY trades / ANY requires feature]; 7805 `AI_getImprovementValue`, 9928-9979
  `AI_plotValue`, 10119 `AI_findBestImprovementForPlot`, 10570 `AI_getPlotMagicValue`, 11240
  `AI_updateWorkersNeededHere` [per layer; the AI paper decides]; CvPlayerAI.cpp 15575-16239 espionage [TGT];
  23930-24396 advanced start [P + SUM route]; CvWorkerService.cpp 22, 59, 174 [ANY / per layer]; CvUnit.cpp
  4989-5060 `isActionRecommended` (the human's highlighted build buttons) [layer test]; CvPlot.cpp 957-987 AI
  upgrade choice via `CvCityAI::AI_getImprovementValue`; CvPlot.cpp 11928 `getYieldWithBuild` (core helper, D.1).
- Graphics (`ENGINE_MAP_GFX.md`): CvPlot.cpp 11789-11818 `getVisibleImprovementState` (DllExport, the exe draws
  ONE improvement from it), 11820-11851 `getVisibleBonusState` (DllExport), 11853-11865 `shouldUsePlotBuilder`,
  11725-11785 layout dirty / state (DllExport), 9646-9650 dirtying in `setRevealedImprovementType` (the layer
  siblings must dirty too), 1255 `updateSymbols`, 12615-12627 `setCurrentEra`, `CvPlotBuilder`.

---------------------------------------------------------------------------------------------------------------

## B. State and save

### B.1 Where the state lives today

- Primary type `short m_eImprovementType` (CvPlot.h 987); per-team memory `short* m_aeRevealedImprovementType`
  (1032), allocated lazily `new short[MAX_TEAMS]` on the first non-NO value (CvPlot.cpp 9635-9642); MAX_TEAMS = 51
  (CvDefines.h 91).
- Upgrade state of the primary: `short m_iUpgradeProgress` (953), `int m_iImprovementUpgradeHash` (959, mutable),
  `int m_iCurrentRoundofUpgradeCache` (960, mutable), `bool m_bImprovementUpgradable` (1168); AI value
  `int m_iImprovementCurrentValue` (961); bombard damage `int m_iDefenseDamage` (967).
- Build progress `int* m_paiBuildProgress` per BUILD (1037; CvPlot.cpp 9701-9724): independent of layers (two
  workers may build a primary and a complementary on one tile at once - fine).
- Counters outside the plot: `CvArea::m_paiNumImprovements` (CvArea.cpp 1109-1121, saved 276 / 361),
  `CvPlayer::m_paiImprovementCount` (13568-13580, saved 18614), `CvGame::m_paiImprovementCount` (11593-11605, saved
  8505 / 8688, never changed), `CvCity::m_paiImprovementFreeSpecialists` (per type, building-driven). All are
  per-TYPE arrays: layers need no new counter and no save change there.
- Plot-group bonus counts (`CvPlotGroup::changeNumBonuses`, via `updatePlotGroupBonus` CvPlot.cpp 1581-1624) and
  zobrist resource hashes (CvPlotGroup.cpp 94 / 137 / 742): derived, not saved per improvement.

### B.2 The tagged save format (what "append" means)

- Every `WRAPPER_READ*` / `WRAPPER_WRITE*` names its element `"CvPlot::<member>"` (CvTaggedSaveFormatWrapper.h
  315-349). The reader `Expect` (CvTaggedSaveFormatWrapper.cpp 3830-3922) matches by name: an element the reader
  asks for but the stream does not have returns false and the member keeps its default (3906-3920, comments
  3825-3827); elements the stream has and the reader does not ask for are skipped.
- Consequence: new members written at the END of `CvPlot::write` (before `WRAPPER_WRITE_OBJECT_END`, 11722) and
  read at the END of `CvPlot::read` (before `WRAPPER_READ_OBJECT_END`, 11356) are invisible to an old reader and
  default-empty for an old save. Decision 9 says old saves need not load; with this layout they would in fact load
  with no complementary improvements and the option absent (= off, `REMAPPED_CLASS_TYPE_GAMEOPTIONS`, CvInitCore.cpp
  1783). That is a free bonus, not a promise (UNVERIFIED in the game).
- Improvement types are written as remapped class enums (`WRAPPER_WRITE_CLASS_ENUM(_ARRAY)`, REMAPPED_CLASS_TYPE_
  IMPROVEMENTS): saves store names, so an XML reorder does not reinterpret them. Use the same macros for layers.
- The modmod's fix of "commander and commodore maps read interleaved" does NOT apply: our `CvPlot` saves only a
  commander map (read 11275-11294, write ~11680-11692; `grep -i commodore CvPlot.*` finds nothing).

### B.3 Proposed new members

`CvDefines.h`: `#define MAX_COMPLEMENTARY_IMPROVEMENTS (2)` and `#define NUM_IMPROVEMENT_LAYERS (1 + MAX_COMPLEMENTARY_IMPROVEMENTS)`.

Appended at the very end of the member list of `class CvPlot` (after `m_pagingHandle`, CvPlot.h 1172; nothing in
between, no new virtual function - the class has a virtual destructor, CvPlot.h 140):

```cpp
	// Horizons round 10 "Strata" (rebuilt8): complementary improvement places. Layer 0 = the primary members above.
	short m_aeCompImprovement[MAX_COMPLEMENTARY_IMPROVEMENTS];         // NO_IMPROVEMENT = empty; packed, [0] = oldest
	short m_aiCompUpgradeProgress[MAX_COMPLEMENTARY_IMPROVEMENTS];
	mutable int m_aiCompUpgradeHash[MAX_COMPLEMENTARY_IMPROVEMENTS];
	mutable int m_aiCompUpgradeCacheRound[MAX_COMPLEMENTARY_IMPROVEMENTS];
	bool m_abCompUpgradable[MAX_COMPLEMENTARY_IMPROVEMENTS];
	short* m_aeRevealedCompImprovement;  // [MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS], NULL until a non-empty value
	unsigned int m_uiLayerMarks;         // cache: OR of the land-use marks of all layers   (rebuilt on every change)
	unsigned int m_uiLayerRefusals;      // cache: OR of the refused marks of all layers
```

- Packed slots with [0] = oldest give guide rule 7 for free: the pillage target is the highest occupied slot;
  removing slot 0 shifts slot 1 down (with its timer and per-team memory).
- An upgrade replaces in place (keeps the slot, i.e. the age) - the modmod's rule.
- The revealed array follows the existing pattern exactly (lazy, so a plot that never showed a complementary
  costs 4 bytes for the NULL pointer). Worst case 51 x 2 x 2 = 204 bytes per plot that ever had one.
- Per-plot cost otherwise: 2+2+8+8+2 (+ padding) + 4 + 8 = about 36 bytes. Accessors (no DllExport):

```cpp
	ImprovementTypes getImprovementInLayer(int iLayer) const;    // 0 = getImprovementType()
	ImprovementTypes getRevealedImprovementInLayer(TeamTypes eTeam, int iLayer, bool bDebug = false) const;
	int  getNumComplementaryImprovements() const;               // occupied slots (0..2)
	bool hasImprovement(ImprovementTypes e) const;               // ANY layer
	bool hasAnyImprovement() const;                              // primary or a slot occupied
	int  getLayerOf(ImprovementTypes e) const;                   // -1 if absent
	int  getLayerUpgradeProgress(int iLayer) const; void changeLayerUpgradeProgress(int iLayer, int iChange);
	unsigned int getLayerMarks() const; unsigned int getLayerRefusals() const;
```

### B.4 Save block (proposal)

At the end of `CvPlot::write` (before 11722), mirrored at the end of `CvPlot::read` (before 11356):

```cpp
	// Horizons round 10 "Strata"
	WRAPPER_WRITE_CLASS_ENUM_ARRAY(wrapper, "CvPlot", REMAPPED_CLASS_TYPE_IMPROVEMENTS, MAX_COMPLEMENTARY_IMPROVEMENTS, m_aeCompImprovement);
	WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeProgress);
	WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeHash);
	WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeCacheRound);
	WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_abCompUpgradable);
	// revealed memory: count 0 or MAX_TEAMS*MAX_COMPLEMENTARY_IMPROVEMENTS, as m_aeRevealedImprovementType (11585-11593)
	WRAPPER_WRITE_DECORATED(wrapper, "CvPlot", (short)(m_aeRevealedCompImprovement ? MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS : 0), "iRevealedCompCount");
	if (m_aeRevealedCompImprovement) WRAPPER_WRITE_CLASS_ENUM_ARRAY(wrapper, "CvPlot", REMAPPED_CLASS_TYPE_IMPROVEMENTS, MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS, m_aeRevealedCompImprovement);
```

- The read side: `reset()` (called first in `read`, 10906) must set the slots to NO_IMPROVEMENT and the pointer to
  NULL; then read; then recompute `m_uiLayerMarks / m_uiLayerRefusals` from the read types (caches are not saved).
- Keep the written count a short and a fixed constant; the reader allocates `new short[count]` and, if count !=
  MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS (a future change of the constant), copies what fits (cheap insurance).
- Counters need no save work: area / player counts are per type and already saved; they stay consistent because
  every layer change goes through the one mutator.
- `WRAPPER_*` macros keep a static id hint per call site (CvTaggedSaveFormatWrapper.h 315): one macro per member,
  never one macro in a loop over different members.

### B.5 Which classes the exe touches directly - and the rule that follows

- **CvInitCore**: has DllExport accessors defined INLINE in the header that read members directly -
  `getPitbossTurnTime` (CvInitCore.h 164), `getSyncRandSeed` (177), `getMapRandSeed` (180), `getType` (186), plus
  `getGameMultiplayer` (48). If the exe inlined those (it was compiled with the vanilla header; UNVERIFIED which ones
  it inlines), the member offsets must not move. `NOTES_REBUILT7.md` line 112 already records the same rule ("no
  member, no virtual function added; read / write are virtual, the exe calls them through the vtable"). The
  modmod appended a migration flag there; **we need no CvInitCore member at all**: the option lives in
  `m_abOptions`, a heap array sized from the XML (CvInitCore.cpp 131, 172-179, saved 2010-2013 with a name remap).
- **CvMap**: no DllExport inline in CvMap.h (grep). The modmod's CvMap member was its per-map migration flag. **We
  need no CvMap member.**
- **CvPlot**: one DllExport inline, `getOwner` (CvPlot.h 686). Our CvPlot layout is already far from vanilla (game
  object, properties, culture vectors, viewports ...), so the exe cannot depend on its layout or size beyond the
  exported functions (inference from the fact that the game runs; UNVERIFIED by disassembly). Rule: append only,
  after `m_pagingHandle`; never insert before `m_eOwner`; no virtual function.
- **CvImprovementInfo**: no DllExport inline (CvImprovementInfo.h 21, 22, 97 are out of line). Append members after
  `m_PropertyManipulators` (CvImprovementInfo.h 203); no virtual function.
- **Exports**: do not add `DllExport` to anything new and do not change an exported signature. `engine\pecompare.py`
  / `verify_dll.py iface` compare the export table with the original (verify_dll.py docstring line 7): a new
  export would fail that step for no gain. Python reaches new functions through boost.python, not exports.

---------------------------------------------------------------------------------------------------------------

## C. Rules

### C.1 Where legality is decided today

`CvUnit::canBuild` (CvUnit.cpp 11141) -> `CvPlayer::canBuild` (CvPlayer.cpp 7630; tech, gold, national/global) ->
`CvPlot::canBuild` (CvPlot.cpp 3231; Python shortcut 3247-3255, bonus placing, prereq bonuses, map category,
`canHaveImprovement` 3311, unique range 3318-3329, "same improvement" 3331-3337, borders 3339-3358, military race
3360-3377, route / feature / terrain change 3382-3453) -> `CvPlot::canHaveImprovement` (2874; the type's own
terrain rules). Upgrades: `doImprovementUpgrade` (863) -> `canHaveImprovement(..., bUpgradeCheck=true)`.

Nothing today asks "what else stands on the tile" except 3331-3337 (not the same type twice) and 2914-2920 (an
upgrade may not lose the bonus). A new build of a different type simply replaces the primary.

### C.2 One new test, called from three places

```cpp
// Layer the type would go to and what it would replace; false if the layer rules forbid it.
// Does NOT call canHaveImprovement (callers already do). Cheap: bit operations on <= 3 layers.
bool CvPlot::canPlaceInLayer(ImprovementTypes eNew, bool bTestVisible, int* piLayer = NULL, ImprovementTypes* peReplaced = NULL) const;
```

1. Option off, or `!info(eNew).isSecondaryLayer()`: layer 0. Legal (as today a build replaces the primary). With
   the option on, the complementaries whose refusals hit the newcomer's marks (or vice versa) would be destroyed
   too - or the build refused: decision G1.
2. Option on and complementary:
   - `hasImprovement(eNew)` -> false (no duplicates; replaces 3331-3337).
   - Same family in a slot (family = `info.getLayerFamily()`, C.3): the newcomer replaces that slot, but only if it
     is reachable from the slot's type by upgrade edges (no downgrade by building; the modmod's rule). Replaced
     type returned in `peReplaced`.
   - Else a free slot is needed (`getNumComplementaryImprovements() < MAX_COMPLEMENTARY_IMPROVEMENTS`).
   - Land use (guide rule 4), with the replaced layer's marks taken out:
     `(info(eNew).getRefusedMarks() & tileMarks) == 0 && (info(eNew).getMarks() & tileRefusals) == 0`, where tile
     marks / refusals are the OR over the remaining layers (cached `m_uiLayerMarks/Refusals`; with a replaced layer,
     recompute the OR over the other two - three array reads).
   - `bTestVisible`: recommendation - check capacity and land use only when `!bTestVisible`, so the solar button
     shows greyed out on a farm and its help can say why (E.2); family / duplicate always.
3. Callers: `CvPlot::canBuild` at the place of 3331-3337; `doImprovementUpgrade` (878, 892, 960, 974: the target
   must pass `canPlaceInLayer` in its own layer - an upgrade may add a mark); the upgrade popup (CvDLLButtonPopup.cpp
   2989 ff.); `canApplyEvent` 12176-12181 (event placing an improvement).
4. `canHaveImprovement` 2914-2920 (upgrade must not lose the bonus): change the condition to "the current layer's
   type trades the bonus, the target does not, and NO other layer trades it" - the modmod's "upgrade validation
   checks the retained layer".
5. `canBuild` unique range 3318-3329 and `canHaveImprovement` 3053 (river side): compare against every layer of the
   neighbours (`hasImprovement`, or `finalImprovementUpgrade` of each layer).
6. The round-3 shortcut (CvPlot.cpp 3143-3189, `engine\apply_perf_patches3.py`) is untouched and stays exact:
   `CvGameUtils.canBuild` (Assets\Python\CvGameUtils.py 30-50) reads only bonus, water and the build's name.

Hot-path note: `CvPlot::canBuild` is called millions of times a turn by automated workers (comment 3147-3149).
`canPlaceInLayer` adds: one option read, one bool read of the info, and for complementaries <= 3 shorts and two ints.
Read the option once per call through a cached bool (C.8). The AI paper owns the worker-side cost.

### C.3 Families (derived, no new XML)

- Data available after loading: `ImprovementUpgrade` (`getImprovementUpgrade`, CvImprovementInfo.h 64),
  `AlternativeImprovementUpgradeTypes` (113-115), `ImprovementPillage` (63); all resolved by delayed resolution
  (CvImprovementInfo.cpp 916-919; `GC.resolveDelayedResolution()` CvXMLLoadUtilitySet.cpp 887, before
  `GC.doPostLoadCaching()` 960).
- Compute in `cvInternalGlobals::doPostLoadCaching` (CvGlobals.cpp 3079-3103, the "derived xml caching" block, next
  to `setProvidedByImprovementTypes`): union-find over those three edge kinds, **restricted to edges whose both ends
  are `bSecondaryLayer`**; family id = smallest member index; store in a new `CvImprovementInfo::m_iLayerFamily`
  (setter used only there). Primary improvements get family -1 (never compared).
- Why restricted: over ALL improvements the edges form a 26-member component (Farm, Orchard, Winery, Vertical Farm,
  Pasture, hunting camps, lumber ...: `families.txt`); among complementaries the families are small chains
  (windmill line, watchtower line, solar ladder).
- Load-time checks (log, `FErrorMsg` in debug): a complementary whose upgrade / pillage points to a primary (cross-
  layer edge: with the option on that upgrade is ignored, the pillage removes the slot); a complementary that is
  `bActsAsCity`, `bIsZOCSource` or `bGoody` (G3); a complementary that is a pseudo-improvement (`bPlacesFeature /
  bPlacesTerrain / bPlacesBonus`, C.4).
- "No downgrade by building" needs order: walk `getImprovementUpgrade` / alternatives from the slot's type (chains
  are <= 5 long in the census); reachable = upgrade, else refuse.

### C.4 Pseudo-improvements stay out of the layers

Builds with `FeatureChange` or `TerrainChange` never set an improvement (CvPlot.cpp 9848-9854); their
improvements are `bPlacesFeature / bPlacesTerrain / bGraphicalOnly` placeholders. **The reef beacons and
lighthouses are exactly that**: `BUILD_BEACON_CORAL` has `<ImprovementType>IMPROVEMENT_BEACON_CORAL</ImprovementType>`
+ `<FeatureChange>FEATURE_CORAL_REEF_BEACON</FeatureChange>` (Assets\XML\Units\CIV4BuildInfos.xml 10430-10438);
`IMPROVEMENT_BEACON_CORAL` and `IMPROVEMENT_LIGHTHOUSE_CORAL` are `bPlacesFeature` + `bGraphicalOnly`
(CIV4ImprovementInfos.xml 11266-11281, 11200-11218). On the map they are FEATURES, and they already coexist with
Fishing Boats today. The modmod needed a "feature-backed identity in the secondary slot" plus a render-only
`IMPROVEMENT_FISHING_BOATS_ABOVE_REEF` for its one-slot design; we need neither (G4). The same holds for terraform /
"plant forest" builds and the bonus-placing `IMPROVEMENT_BONUS_*` (Python removes them at once,
CvEventManager.py 1166-1175). Rule: `bSecondaryLayer` on a pseudo-improvement is a load error.

### C.5 Upgrades per layer

- `CvPlot::doTurn` (644-656) handles the primary; add a loop over occupied slots doing the same with the slot's
  timer: `doImprovementUpgrade(int iLayer)` instead of `(ImprovementTypes)`; inside, every use of
  `getImprovementType()` (888-890, 941, 969-971) and of the four primary members becomes the layer's.
- Condition `isBeingWorked() || isUpgradeRequiresFortify()` (652) per layer (watchtowers require fortify, census
  654-675).
- `setImprovementType` resets the timer when the new type has an upgrade (7358-7366); the layer mutator does it
  for its layer.
- `getUpgradeTimeLeft(eImprovement, ePlayer)` (5864-5885) already takes the type: use `getLayerOf(e)` to pick the
  progress (5870).
- The human popup (`upgradePlotPopup`, CvPlayer.cpp 30470) passes the current type; the answer comes back as the
  target type (CvDLLButtonPopup.cpp 803-809 -> CvMessageData.cpp 2004 -> `upgradePlot` 30479): `placeImprovement`
  finds the layer by family. No net-message change needed.

### C.6 The mutator

- Move the body of `setImprovementType` (7296-7485) into `void changeImprovementInLayer(int iLayer, ImprovementTypes
  eNew)`; layer 0 writes `m_eImprovementType`, layers 1-2 write the slot. Everything in that body stays, with these
  per-layer adjustments: revealed copy (7386-7392) to the layer's memory; upgrade members of the layer; zobrist
  toggle (7411-7418) only when `hasAnyImprovement()` flips (not per layer); plot-group update (7420-7427) when "ANY
  layer trades the bonus" flips; recompute `m_uiLayerMarks/Refusals`; clamp `m_iDefenseDamage` to the new summed cap.
- `updatePlotGroupBonus(false)` must run BEFORE the member write and `(true)` after (7374-7384), and
  `updateSight(false)` / `(true)` around it (7368, 7409), exactly as today - for every layer.
- Public API on top:
  - `setImprovementType(e)` (kept; 55 Python lines and ~40 C++ sites call it): `e == NO_IMPROVEMENT` -> primary
    only (today's meaning; goody removal, Python bonus placers). `e` complementary and option on ->
    `placeImprovement(e)`. Else primary.
  - `placeImprovement(e)`: layer by type (C.2); family replace in place; else first free slot (assert if none -
    callers checked legality); conflicting complementaries per G1.
  - `removeImprovement(e)`: empty the layer holding `e`; slots repacked.
  - `clearImprovements()`: all layers, newest first.
  - `getPillageTarget(int* piLayer)` / `pillageImprovement()` (C.7).
- Order inside `clearImprovements` and repacking: change one layer at a time through the mutator so every bracket
  and counter sees one change.

### C.7 Pillage

`getPillageTarget`: highest occupied complementary slot, else primary, else NO (then the route, as today
CvUnit.cpp 8971-8974). `pillageImprovement()`: `changeImprovementInLayer(iLayer, info(target).getImprovementPillage())`
- a downgrade stays in the same slot; NO empties it (repack). Callers listed in A.2 / A.7. `canPillage`
(8770-8782): "has an improvement" = `hasAnyImprovement()`. Python `doPillageGold` (CvGameUtils.py 166-180) reads
`CyPlot.getImprovementType()`: must read the pillage target (the modmod's hunk, E.4), and the DLL calls it before
the downgrade (8840) - order stays.

### C.8 Land-use marks: tags and list mechanism

**Recommended: two new improvement tags with names from a fixed DLL list, registered as global type strings.**

- `CvEnums.h`: `enum LandUseMarkTypes { NO_LANDUSE = -1, LANDUSE_CROPLAND, LANDUSE_PASTURE, LANDUSE_WOODLAND,
  LANDUSE_SOLAR, NUM_LANDUSE_MARKS };` (max 32: bits of an unsigned int).
- `CvXMLLoadUtility::SetGlobalTypes` (CvXMLLoadUtilitySet.cpp 517 ff.): register each name with
  `GC.setInfoTypeFromString("LANDUSE_CROPLAND", LANDUSE_CROPLAND)` - the exact pattern of our round-6 patch for
  `AUTOMATE_PERFORM` (549-555). Then `SetOptionalVector` (CvXMLLoadUtility.h 694-727, resolves through `GetInfoClass`)
  reads the lists with no new parser.
- `CvImprovementInfo`: `bool m_bSecondaryLayer; std::vector<int> m_aiLandUseMarks, m_aiRefusedLandUseMarks; unsigned
  int m_uiLandUseMarks, m_uiRefusedLandUseMarks; int m_iLayerFamily;` appended. In `getDataMembers` (536-542, today
  empty): `util.add(m_bSecondaryLayer, L"bSecondaryLayer").add(m_aiLandUseMarks, L"LandUseMarks")
  .add(m_aiRefusedLandUseMarks, L"RefusedLandUseMarks");` - `CvInfoUtil` then reads them (`read` 660), merges them
  (`copyNonDefaults` 938: a bool is copied if the module entry left the default, a vector is UNITED, CvInfoUtil.h
  131-135 and 290-296) and adds them to the checksum (547). Masks built in `doPostLoadCaching` (1160).
- XML:
  ```xml
  <bSecondaryLayer>1</bSecondaryLayer>
  <LandUseMarks><LandUseMark>LANDUSE_SOLAR</LandUseMark></LandUseMarks>
  <RefusedLandUseMarks><LandUseMark>LANDUSE_CROPLAND</LandUseMark><LandUseMark>LANDUSE_PASTURE</LandUseMark><LandUseMark>LANDUSE_WOODLAND</LandUseMark></RefusedLandUseMarks>
  ```
- Schema `Assets\XML\Schema\C2C_CIV4TerrainSchema.xml`: element types
  ```xml
  <ElementType name="bSecondaryLayer" content="textOnly" dt:type="boolean"/>
  <ElementType name="LandUseMark" content="textOnly"/>
  <ElementType name="LandUseMarks" content="eltOnly"><element type="LandUseMark" minOccurs="0" maxOccurs="*"/></ElementType>
  <ElementType name="RefusedLandUseMarks" content="eltOnly"><element type="LandUseMark" minOccurs="0" maxOccurs="*"/></ElementType>
  ```
  and in `ImprovementInfo` (702-769) the three elements **at the end, after `bGlobal` (768)**. The loader validates
  (`setLoadSchema(true)`, CvXMLLoadUtility.cpp 76) and the content model is a sequence, so position matters; the end
  is the one place where a module merge entry can append them without restating order. (The modmod put
  `bSecondaryLayer` after `ArtDefineTag`, schema hunk 2; its hunks apply to our schema at offset -1, `hunkcheck.txt`,
  but we should not copy that position.) All module improvement files point at this one schema
  (`xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml"`, e.g. Horizons_WI line 8, P2K line 2).
- Module merge entries (batch GX re-tags live improvements of the core file, Pepper2000, Horizons ...): a sparse
  entry `Type` + the new tags works for these three tags (CvInfoUtil copy / union), BUT the improvement merge DROPS
  the live `PropertyManipulators`: `m_PropertyManipulators` has no line in `copyNonDefaults` (CvImprovementInfo.cpp
  926-1158; only 74 / 636 / 909 touch it) - restate the block verbatim (memory c2c-merge-entry-losses; `hz_validate.py`
  knows). A merge cannot REMOVE a mark (union) nor clear `bSecondaryLayer` (a 0 is "default" and is overwritten by
  the old 1) - irrelevant for adding layers, relevant if Stage 2 ever wants to un-tag.

**Alternative considered: the existing `<Categories>` element.** `CvImprovementInfo` reads `Categories` into
`m_aiCategories` (CvImprovementInfo.cpp 921, merge-united 1156) as `CategoryInfo` types (global class, 59 entries
in `Assets\XML\GameInfo\CIV4CategoryInfos.xml`, all `CATEGORY_SPECIALIST_*` / `CATEGORY_UNITCOMBAT_*`). No live
improvement uses it (grep of every `*ImprovementInfos*.xml`: none) and nothing in the DLL or Python reads an
improvement's categories (`getCategory/isCategory` of CvImprovementInfo have no caller). It would fit the "carried"
list (add `CATEGORY_LANDUSE_*` entries to the category infos, mask by name prefix), but the refusal list needs a new
tag anyway, the schema must change anyway (`bSecondaryLayer`), categories are a general grouping that other code may
start reading, and a fixed DLL list is what guide section 6 asks for. Not recommended.

### C.9 Option gate

- The option gates PLACEMENT only (C.2, `setImprovementType` redirect). All effect code iterates layers
  unconditionally; with the option off the slots are empty and every loop ends at once. If someone switches the
  option off mid-game (WorldBuilder / Python), existing complementaries keep working and simply cannot be rebuilt.
- `CvGame::isOption` (CvGame.cpp 4923) has a mode check before the array read; for the worker hot path cache the
  flag (`static bool` refreshed in `CvGame::init` / after `CvGame::read`, or a `CvPlot` static) - a member of CvGame
  would work too (no inline DllExport reads CvGame members: UNVERIFIED, so prefer the static).

---------------------------------------------------------------------------------------------------------------

## D. Effects - what "sum over layers" means, and where it bites

### D.1 Yields

- `calculateYield` (8145-8264): replace the single `eImprovement` (8239-8256) with a loop over the layers (revealed
  layers when `bDisplay`), each adding `calculateImprovementYieldChange(eLayer, eYield, ePlayer)`. That function
  carries every per-type term - base `YieldChanges`, river side, irrigated (via `isIrrigationAvailable`), the
  improvement's `RouteYieldChanges` for the plot's route, the player's improvement yield changes (civics,
  CvPlayer.cpp 18262; traits, 28360) and the team's (techs, CvTeam.cpp 6095) - the building-driven city version at
  CvCity.cpp 5137 is commented out - and the improvement's bonus yield - so each layer gets
  its own route / tech / civic / bonus bonuses, as the guide wants. The route's own yield (8258-8261) is added once.
- Clamp: each layer's term is clamped to `-nature` (8139-8141); two negative layers could reach `-2 x nature`
  before the final `max(0, ...)` (8263). Harmless (yields never go below 0) but note it.
- Thresholds (`ExtraYieldThreshold`, golden age, 8218-8231) are applied before improvements: unchanged.
- Double counting to watch: an improvement bonus yield (`getImprovementBonusYield`, 8134) on BOTH layers for the
  same resource. Census check in Stage 2: no complementary should carry `BonusTypeStructs` yields for a resource a
  typical primary already yields on.
- City cache: the plot's `m_aiYield` is the cache; the city gets the difference in `updateYield` (8000-8003) and
  the whole yield when a citizen starts / stops working the plot. Safe as long as every layer change ends in
  `updateYield()` (the mutator, 7430) - and every effect that changes a layer's yield already calls it (player /
  team improvement yield changes re-run `updateYield` per plot: unchanged code, UNVERIFIED in detail).
- `getYieldWithBuild` (11928-11994): today "nature + new improvement" (the existing primary is not added because the
  build replaces it), plus the route delta of the existing primary (11975-11990). With layers it must be "nature +
  every layer that stays + the new one": for a complementary build add the primary and the other slot (minus a
  replaced family member); for a primary build add the slots (minus the ones destroyed under G1). Route branch: SUM
  over layers. This helper is CORE (it is in CvPlot) but its consumers are the AI (CvCityAI 7348, 7438, 7557;
  CvUnitAI 21368, 21401) - the AI paper should confirm the signature.
- Hover and city screen read the same numbers (`setPlotHelp` uses `calculateYield(bDisplay)`; the city screen the
  cache) - no separate path.

### D.2 Resource connection and plot groups

- `isBonusExtracted` (1626-1652) ANY layer => the bracket `updatePlotGroupBonus(false) / (true)` (7376-7384) counts
  the resource once whatever the number of providers, and removing one provider keeps access through the other
  (the bracket subtracts 1, the "after" call adds 1 back). This is exactly the modmod's tested behaviour.
- The zobrist resource hash (`resourceNodesHash`) is XOR-toggled by difference in seven places with the predicate
  `isCity() || (getImprovementType() != NO_IMPROVEMENT && getBonusType() != NO_BONUS)`: CvPlotGroup.cpp 94 (add),
  137 (remove), 742 (recompute), CvGameCoreUtils.cpp 3686 (count), CvPlot.cpp 7180 / 7186 (`setBonusType`) and
  7413-7417 (`setImprovementType`). **All seven must use the same `hasAnyImprovement()`**, and the mutator may toggle
  only when "any layer present" changes. A layer-by-layer toggle (or one site left on the primary) leaves the hash
  wrong: plot groups would then be recalculated needlessly or not at all (UNVERIFIED which; either is a bug).
- `updatePlotGroup()` trigger (7420-7427): compare "ANY layer trades the bonus" before and after.
- Universal providers: `bIsUniversalTradeBonusProvider` makes `isImprovementBonusTrade` true for every bonus
  (CvImprovementInfo.cpp 377-384) - e.g. `IMPROVEMENT_AQUATIC_FORCEFIELD` (census 995). Works with ANY.

### D.3 Irrigation

`isPotentialIrrigation` (1822-1832) ANY layer carries irrigation (a complementary Groundwater Well carries it -
modmod list). `updateIrrigated` (6138-6178) is state-based and runs after every change (7429): safe.
`IrrigatedYieldChange` per layer reads `isIrrigationAvailable` (8079) - each layer gets it.

### D.4 Culture

Per-turn culture `doImprovementCulture` per layer (10682-10685, EACH => sums); the build-time push
`pushCultureFromImprovement` per layer that has culture (7403-7406, 6435-6437). Super Forts culture claims a plot
when a culture improvement is finished on an unowned plot (CvUnit.cpp 11211-11218) - per build, unchanged.

### D.5 Sight

`updateSight(false)` before and `(true)` after a change (7368, 7409) re-apply the visibility of everything that
sees from the plot; `visibilityRange` (CvUnit.cpp 11986-12000) and `seeFromLevel` (2377-2393) read the layers at
that moment. With MAX or SUM the bracket keeps the counts consistent - but only if every layer change is inside
it (risk 1). Visibility INTENSITY (CvUnit.cpp 35940-36100) is not bracketed by `setImprovementType` today either
(pre-existing: a primary change under a standing unit does not refresh intensity; UNVERIFIED in the game).

### D.6 Defence and bombard damage

`defenseModifier` SUM (4310-4320, help uses revealed layers); one `m_iDefenseDamage` per plot capped by the SUM
(3906-3917); `isBombardable` if any layer is bombardable and damage < SUM (3870-3888). Dangerous spot: removing a
defensive layer can leave damage > new cap - the mutator must clamp (`changeDefenseDamage(0)` is a no-op, 3908).
Healing 660-664 unchanged.

### D.7 Health / happiness percent

`CvCity::updateImprovementHealth` (19708-19745) and `updateFeatureHappiness` (9340-9372) recompute from all city
plots every time (called by the mutator for cities in range, 7432-7449): SUM per layer, safe. The help texts
(`setBadHealthHelp / setGoodHealthHelp`, CvGameTextMgr.cpp 24575-24600 / 24788) per type with `hasImprovement`.

### D.8 Property manipulators, game-object conditions

EACH layer's manipulators (CvGameObject.cpp 731-734); the solver re-instantiates per solve (CvPropertySolver.cpp
309): safe. `GOM_IMPROVEMENT` conditions ANY (unit 1405-1409, plot 1508-1511; `CvGameObjectCity::hasGOM` (1219 ff., case at
1303) defers to the worked plots, so it inherits).
Remember the merge-entry loss of PropertyManipulators (C.8).

### D.9 Events and Python callbacks

- DLL: `improvementBuilt(e, x, y)` when a layer gets a type, `improvementDestroyed(eOld, owner, x, y)` when a layer
  empties (7463-7471) - EACH. Note the existing semantic: a downgrade (pillage) fires `improvementBuilt` for the
  lower type and no `improvementDestroyed`.
- Python handlers: `CvEventManager.onImprovementBuilt` (CvEventManager.py 1160-1220) - `IMPROVEMENT_BONUS_*` and
  `IMPROVEMENT_GROW_FOREST` call `CyPlot.setImprovementType(-1)` (1174, 1182) to remove themselves: they are primary
  pseudo-improvements, so "-1 = clear primary" (C.6) keeps this correct. The Farm branch (militia under
  Conscription) is per built farm - fine. `autologEventManager` 974 / 992 logs; `BarbarianDiplomacy.onImprovementDestroyed`
  (DancingHoskuld/BarbarianDiplomacy.py 50) - per layer is fine.
- Event triggers `ImprovementsRequired` ANY (12053-12063): our earlier rounds' pure-XML events that require e.g. a
  windmill will now also fire where the windmill is complementary - intended.

### D.10 Features changed by improvements, goodies, ruins

- `FeatureChangeTypes` (applied when a type is set, 7341-7349) and `bChangeRemove` (7370-7373) work per layer.
- `BonusChange` (7350-7357) per layer.
- Goody huts: primary only; `canPlaceGoodyAt` (CvMapGenerator.cpp 155-175) should test `hasAnyImprovement()`;
  `isGoody` (5036-5043) P; popping uses `removeGoody` = primary (5062-5065).
- City ruins `GC.getIMPROVEMENT_CITY_RUINS()` (CvCity.cpp 1178) primary; worker AI treats ruins as "no improvement"
  (CvUnitAI 1393, 20713; CvSelectionGroup 3885) - a complementary on a ruin tile is possible (rule 5), harmless.

---------------------------------------------------------------------------------------------------------------

## E. Game option, texts, Python, WorldBuilder

### E.1 The game option

- Enum order must match XML order (comment CvEnums.h 780); only index 0 and index 7 are hard-wired in the exe
  (comments 786, 793). The option array is a heap array sized from the XML (CvInitCore.cpp 131) and saved with a
  name remap (2010-2013 / 1772-1783), so an added option needs no save work.
- **Recommended position: the END** - `GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` after `GAMEOPTION_UNSUPPORTED_REVOLUTION`
  (CvEnums.h 880) and the XML entry after the last `GameOptionInfo` (Assets\XML\GameInfo\CIV4GameOptionInfos.xml
  713-718). No other index shifts (the modmod inserted it after `MAP_PERSONALIZED` = index 56, which shifts the 38
  options after it; any
  index-based memory of the last custom-game choices would then be off by one - UNVERIFIED whether the exe keeps
  such memory; the end avoids the question). Its hunk 1 does apply to our file at offset 0 (whitespace only,
  `hunkcheck.txt`) if the coordinator prefers that place.
- XML: `<bDefault>1</bDefault>` (decision 8), `<bVisible>1</bVisible>`. Defaults are applied by
  `CvInitCore::setDefaults` (165-180); hidden options are forced to default (CvGame.cpp 191-199) - not our case.
  Check in the game that the custom-game screen shows it ticked (UNVERIFIED how the exe's screen initialises a new
  option).
- Python enum: `.value("GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS", GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS)` after
  CvPythonEnumLoader.cpp 579 (the one called, CvDLLPython.cpp 113) and, as our round-6 patch did for
  `AUTOMATE_PERFORM`, also after CyEnumsInterface.cpp 578.
- Texts: `TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS(_HELP)` (the modmod's English needs rewording: two places,
  marks, no migration sentence). The modmod's text hunk applies to `Gameoptions_CIV4GameText.xml` at offset -28;
  better put our keys in a Horizons text file.
- The modmod's `CIV4GameOptionInfos.xml` hunk 2 ("NO MATCH") is only a trailing newline.

### E.2 Texts (CvGameTextMgr / CvDLLWidgetData) - size about 200 lines

- `setPlotHelp` (CvGameTextMgr.cpp 9218-9330): loop over revealed layers; per layer name, irrigation note
  (9226-9240), upgrade list / progress with the LAYER's timer (9241-9330). Guide section 7 "hover names every
  improvement" is this loop. Bonus line 9121 ANY; best build 9386 `hasImprovement`. Debug block 8266-8285: add layers.
- `setImprovementHelp` (29185, pedia + hover of an improvement type, Python `CyGameTextMgr.getImprovementHelp`
  CyGameTextMgr.cpp 156): new lines "Complementary: shares a tile with a primary improvement and one other
  complementary of another family" (option-qualified), "Land use: Cropland", "Cannot share a tile with: Cropland,
  Pasture, Woodland". For a PRIMARY with marks: "Land use: Cropland" (the reader learns why solar refuses it).
- `CvDLLWidgetData::parseActionHelp`: build preview 2706-2716 subtracts only the replaced layer(s); 2952-2960 "will
  destroy X" only for what is really replaced / destroyed, plus new lines "Built beside X; keeps it" and
  "Replaces Y (same family)"; when `canPlaceInLayer` fails with `!bTestVisible` only (C.2), a red line with the
  reason (refused mark and the improvement carrying it, or "no free complementary place"). Pillage help 2157-2167:
  target name. Route branch 3204 ff. SUM.
- `setEventHelp` 33173-33176, `setEspionageCostHelp` 33693-33695: target names.
- New text keys: about 12 (`TXT_KEY_LANDUSE_CROPLAND` ..., layer lines, refusal reasons).

### E.3 Python API (CyPlot / CvImprovementInfo) - about 120 lines

The modmod's Python uses eight plot calls and one info call (read in `reference\modmod_pkg\Assets\Python\
MultipleImprovements\MultipleImprovements.py` and the diffs). Same names, extended to two places, so its Python
ports with `range(1)` -> `range(plot.getNumAdditionalImprovements())`:

| call (modmod name) | ours |
|---|---|
| `getNumAdditionalImprovements()` | occupied slots, 0..2 |
| `getAdditionalImprovementType(iSlot)` | slot type or -1 |
| `setAdditionalImprovementType(iType)` | `placeImprovement` of a complementary type (family replace / free slot) |
| `removeAdditionalImprovementType(iType)` | `removeImprovement` |
| `hasImprovement(iType)` | ANY layer |
| `getRevealedPrimaryImprovementType(iTeam)` | `getRevealedImprovementType(eTeam, true)` (also fills today's gap: the revealed primary is not exposed to Python at all - CyPlot.h has only `getRevealedOwner`) |
| `getRevealedAdditionalImprovementType(iSlot, iTeam)` | revealed slot |
| `getPillageImprovementType()` | pillage target type |
| `CvImprovementInfo.isSecondaryLayer()` | flag |

Ours in addition: `placeImprovement(iType)`, `removeImprovement(iType)`, `clearImprovements()`,
`canPlaceImprovement(iType, iTeam)` (layer rules + `canHaveImprovement`), `getAdditionalImprovementUpgradeProgress(iSlot)`,
`getMaxAdditionalImprovements()`, `getLandUseMarks()` / `getLandUseRefusals()` (tile masks); on the info:
`getLandUseMarks()`, `getRefusedLandUseMarks()` (masks), `getLayerFamily()`. Mark names come from
`GC.getInfoTypeForString("LANDUSE_...")` (registered, C.8) and texts `TXT_KEY_LANDUSE_*`. Bindings:
CvPythonPlotLoader.cpp (`CyPlotPythonInterface1`, 104-117 region) and CyInfoInterface2.cpp 146 ff.

`CyPlot.setImprovementType` semantics (CyPlot.cpp 418-421 -> `CvPlot::setImprovementType`): -1 clears the PRIMARY
only; a complementary type goes to `placeImprovement`. That keeps the 55 Python writers working; the ones that mean
"clear the tile" (event scripts that wipe a plot, `python_sites.txt`: CvRandomEventInterface.py 5093, 6173, 6221,
6669-6701; CvOutcomeInterface.py 480-771 pasture replacements) must be reviewed by batch GU - most mean "replace
the primary", which stays correct. Readers (`getImprovementType() == X`) keep meaning "the primary is X"; the ones
that look for a complementary type (none today) need `hasImprovement`.

### E.4 The modmod's Python / XML diffs against OUR files (`hunkcheck.txt`)

| file | hunks | applies to ours | port? |
|---|---|---|---|
| Assets\Python\Contrib\PythonToolTip.py | 4 | yes, offset 0 | yes (optional geometry args) |
| Assets\Python\CvGameUtils.py (`doPillageGold` reads `getPillageImprovementType`) | 1 | yes, +1 | yes (needed for C.7) |
| Assets\Python\Screens\CvMainInterface.py (plot help with Shift details) | 8 | yes, 0 to +7 | yes, with module rewritten for 2 places |
| Assets\Python\Screens\Pedia\PediaImprovement.py | 1 | yes, +8 | better: the DLL help text (E.2) does it; drop |
| Assets\Python\Screens\Worldbuilder\WBPlotScreen.py | 6 | yes, 0 / +4 | yes (yield maths per slot, `hasImprovement`, place/remove) |
| Assets\Python\Screens\Worldbuilder\WorldBuilder.py | 3 | yes, -1 | yes |
| Assets\Python\pyWB\CvWBDesc.py (`AdditionalImprovementType=` lines) | 4 | yes, +13 | yes (one line per slot) |
| Assets\Config\init.xml (`<load mod="MultipleImprovements"/>`) | 1 | NO MATCH (our file lacks the `ParallelMapsInput` context line; the two `load` lines it needs are at 106-107) | not needed: the UI module can be imported directly (its BUG `init()` is empty) |
| Assets\XML\GameInfo\CIV4GameOptionInfos.xml | 2 | hunk 1 ws-only at 0; hunk 2 = EOF newline | E.1 |
| Assets\XML\GameText\Gameoptions_CIV4GameText.xml | 1 | yes, -28 | rewrite texts |
| Assets\XML\Schema\C2C_CIV4TerrainSchema.xml | 2 | yes, -1 | no - put the elements at the end (C.8) |
| Assets\XML\Terrain\CIV4ImprovementInfos.xml (23 `bSecondaryLayer` + 3 lighthouse `ImprovementPillage` + render-only reef nets) | 24 | 17 at -16..-22; 2 NO MATCH; 5 ambiguous (x3 / x6 at -370..-469) | no - re-tag by Type in batch GX; drop the lighthouse / reef-net parts (C.4) |
| Assets\XML\Art\CIV4ArtDefines_Improvement.xml, Assets\XML\Buildings\CIV4PlotLSystem.xml (raised reef nets) | 1 + 2 | yes, 0 | no (C.4, G4) |

Never load the package's `MultipleImprovements.py` itself: it is third-party data; our module is written fresh from
its description (its logic is ~120 lines, read above).

### E.5 WorldBuilder

C2C uses the Python WorldBuilder (WorldBuilder.py, WBPlotScreen.py) - port E.4. The exe-side lists
(`CvGameTextMgr::getImprovementDataForWB` 35180, `getImprovementDataForAS` 34990, both DllExport) are unchanged.
WB text saves: CvWBDesc.py writes / reads `AdditionalImprovementType=` lines (E.4), applied after the route.

---------------------------------------------------------------------------------------------------------------

## F. Patch plan

Order chosen so that each step builds and the game still behaves as round 9 until step 5 lets anything into a
complementary place. Sizes are added / changed C++ lines, my estimate.

| # | step | files | size | tests later in the game (others run) |
|---|---|---|---|---|
| 1 | Constants, enums, option: `MAX_COMPLEMENTARY_IMPROVEMENTS`, `NUM_IMPROVEMENT_LAYERS`, `LandUseMarkTypes`, `GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` at the end; both Python enum loaders; option XML + texts | CvDefines.h, CvEnums.h, CvPythonEnumLoader.cpp, CyEnumsInterface.cpp, CvXMLLoadUtilitySet.cpp (registration), XML | 40 | game starts; option listed and ticked; Python sees the enum; `pecompare` iface unchanged |
| 2 | Improvement info: flag, mark vectors + masks, family; `getDataMembers`; `doPostLoadCaching`; family pass + load checks in CvGlobals; Python info getters; schema | CvImprovementInfo.h/.cpp, CvGlobals.cpp, CyInfoInterface2.cpp, C2C_CIV4TerrainSchema.xml | 150 | XML loads with no error; a module merge entry adds the flag / marks (Python reads them back); load log lists cross-layer edges |
| 3 | Plot state, accessors, revealed memory, save block, reset / uninit, `setRevealed` per layer, CvTeam reset | CvPlot.h/.cpp, CvTeam.cpp | 250 | new game saves and reloads identical (bench digest); old round-9 save loads with empty slots (bonus) |
| 4 | Mutator refactor (`changeImprovementInLayer`, `placeImprovement`, `removeImprovement`, `clearImprovements`, pillage target), layer-mark caches, clamp of defence damage; `setImprovementType` redirect | CvPlot.cpp | 300 | with the option OFF: verify_dll `det1/det2` digests identical to rebuilt7g (refactor must be behaviour-neutral) |
| 5 | Rules: `canPlaceInLayer` in `canBuild`, upgrades, popup, events; `canHaveImprovement` 2914 retained-layer rule; unique range / river side ANY | CvPlot.cpp, CvDLLButtonPopup.cpp | 150 | build a turbine on a farm; solar refused on a farm, allowed on a mine; third complementary refused; family upgrade in place; option off = round 9 |
| 6 | Effects: yields (incl. `getYieldWithBuild`), bonus extraction + zobrist predicate (7 sites), irrigation, sight / visibility MAX, defence SUM + bombard, culture, health / happiness, properties / GOM, counters in `setOwner` / `processArea`, events / triggers, upgrades per layer in `doTurn`, depletion / discovery, features, animals, promotions, terrain damage | CvPlot.cpp, CvCity.cpp, CvUnit.cpp, CvGameObject.cpp, CvPlotGroup.cpp, CvGameCoreUtils.cpp, CvPlayer.cpp | 350 | worked farm+turbine: city yield = sum, unworked = 0; resource kept when one of two providers goes; plot-group resource count never doubles / negative (the modmod's 600-mutation loop); watchtower on fort: sight +, culture +; counters: player / area counts equal a fresh recount after 50 turns of autoplay |
| 7 | Pillage / bombard / espionage / air bomb callers; marauder double-downgrade fix | CvUnit.cpp, CvPlayer.cpp | 80 | pillage order: newest comp, other comp, primary, road; Python pillage gold uses the target |
| 8 | Texts | CvGameTextMgr.cpp, CvDLLWidgetData.cpp, XML text | 200 | hover lists all known layers (fog: revealed only); build help says keeps / replaces / why refused |
| 9 | Python API | CyPlot.h/.cpp, CvPythonPlotLoader.cpp | 120 | WB places / removes both slots; WB text save round-trip |
| 10 | (AI paper) worker / city AI, safe automation, `isActionRecommended`, colored plots | AI files | - | bench worker scenario not slower than rebuilt7g |
| 11 | (GFX paper) drawing | CvPlot graphics, PlotBuilder | - | pictures |

Core total about 1,650 lines (steps 1-9).

**Risks, ranked**

1. **Difference-maintained state out of step** (plot-group bonus counts, zobrist resource hash, area / player counts,
   sight counts, city plot-yield cache, defence damage cap). Symptoms: resources lost or doubled, negative-count
   asserts, permanent vision. Cause: any layer change that bypasses the one mutator, or a predicate left on the
   primary in one of the seven zobrist sites. Mitigation: a single mutator; a debug-only validator that recounts a
   plot's contributions and compares (cheap to write, run in the bench).
2. **Hot-path cost** (`canBuild` in the worker loop, `calculateYield`, `isBonusExtracted`, `isCity(true)` 86 callers,
   `isCanMoveSeaUnits` in pathing). Mitigation: early exit when no slot is occupied (one short compare), cached
   option flag and mark masks; keep acts-as-city / ZOC primary (G3) so `isCity(true)` does not change at all.
3. **Silent semantic shifts in existing content**: event triggers now match complementary types; Python
   `setImprovementType(-1)` clears only the primary; scripts that "clear a tile" leave layers. Review list:
   `python_sites.txt` (83 lines).
4. **Save round trip** (wrong macro / count / repack). Mitigation: the bench digest compare after save + load.
5. **Exe layout / exports** - low with the B.5 rules; verify with `pecompare` / `verify_dll iface`.
6. **Content interactions**: a complementary with a big defence or culture (watchtower line) stacked with a fort;
   bonus yields on two layers (D.1); the aquatic forcefield if G3 is refused.

---------------------------------------------------------------------------------------------------------------

## G. Open questions for the coordinator (with my recommendation)

1. **A primary build on a tile whose complementaries refuse it** (a Farm onto a tile with Solar): the guide's rule 4
   reads as "refused". But C2C has no "remove improvement" build: a player could never get rid of a complementary
   except by pillaging their own tile (refused by `canPillage` in own territory without war, CvUnit.cpp 8778-8782).
   **Recommend: a primary build is allowed and destroys the conflicting complementaries, with a red "will destroy"
   line in the build help; a complementary build that conflicts is refused.** (Same as today's "a farm replaces a
   mine".) The AI paper must then not let workers do it lightly.
2. **Sum or max for sight / visibility / see-from / defence / culture.** The guide (rule 6) says everything adds up.
   Adding sight lets two towers see farther than any tower; adding defence lets a watchtower raise a fort.
   **Recommend: MAX for visibility range, see-from level and invisible-detection intensity; SUM for defence modifier
   (small numbers: Wooden Watchtower 5, CIV4ImprovementInfos.xml 9879) and culture; SUM for yields, health,
   happiness.**
3. **Acts-as-city, ZOC and goody improvements as complementaries.** The modmod tags the two aquatic defences;
   `IMPROVEMENT_AQUATIC_FORCEFIELD` is `bActsAsCity` + `bIsZOCSource` + universal trade provider (census line 995).
   Allowing it means `isCity(true)` (86 callers, pathing) and fort capture / revolt / ZOC become layer loops.
   **Recommend: these three flags are PRIMARY-only (load check); the forcefield stays primary, the anti-air defence
   (no acts-as-city) may be complementary.**
4. **Reef beacons / lighthouses** (guide section 4 lists them): in our tree they are feature-changing pseudo-builds
   (C.4) and already share the tile with Fishing Boats. **Recommend: leave them out of the layer system; drop the
   modmod's reef-net art and render-only improvement.**
5. **How does a player remove a complementary voluntarily?** Options: G1's destroy-by-primary; a new generic build
   "Dismantle" (one build, Python-free, removes the newest complementary; needs a button); pillage of own tiles.
   **Recommend G1 now, a Dismantle build later if testers ask.**
6. **Which comp is "newest"** (rule 7): slot order = build order; an upgrade keeps the age (in place). Confirm.
7. **Events with `ImprovementChange < 0`** (CvPlot.cpp 12239-12242): which layer goes? **Recommend: the event's
   own improvement type if set and present, else the pillage target (newest first).**
8. **Option switched mid-game**: **Recommend: the option gates placement only; existing layers keep working.**
9. **Option position**: **Recommend the end of the list** (E.1), not after `MAP_PERSONALIZED` as in the modmod.
10. **Advanced start**: **Recommend primary only** (complementary types cost -1 there / are refused).
11. **Global warming / terrain change** (CvGame.cpp 6523, 6585): today the primary is always removed. **Recommend:
    clear all layers** (same spirit; re-validation per layer is possible but untested ground).
12. **Pre-existing bugs met on the way** (fix in passing, two lines each): `CvGame::changeImprovementCount` is never
    called, so `bGlobal` improvements are not enforced (CvPlayer.cpp 7710); the marauder pillage branch downgrades
    twice (CvUnit.cpp 8877 + 8969). **Recommend: fix both in step 4 / 7 and say so in the notes.**
13. **The brief's "new members had to be appended in CvInitCore, CvMap, CvPlot, CvImprovementInfo"**: true for the
    modmod (its migration flags), not for us - we add members to CvPlot and CvImprovementInfo only (B.5).
14. **Mark list**: four marks now (CROPLAND, PASTURE, WOODLAND, SOLAR); adding one later = DLL rebuild (enum +
    registration). If Stage 2 expects more (e.g. a water-surface mark for floating solar vs. fishing nets, an
    airspace mark for kites), **recommend naming them before the Stage 3 build**; the table can hold 32.
15. **`getVisibleImprovementState` (exe draws one improvement)**: a tile with only complementaries and no primary
    draws nothing today's way - GFX paper decides; the core keeps `getImprovementType()` = primary.

---------------------------------------------------------------------------------------------------------------

## Appendix: helper files

- `R10\research\eng_core\rawsites.py` / `rawsites.txt` - every improvement-related engine line (broad grep, 1,794).
- `R10\research\eng_core\grouped.py` / `grouped.txt` - the 337 core sites grouped by function (input of section A).
- `R10\research\eng_core\hunkcheck.py` / `hunkcheck.txt` - modmod hunks vs. our live files (run with `python -I`;
  reads the third-party diffs as data only).
- `R10\research\eng_core\families.py` / `families.txt` - family components from the census.
- `R10\research\eng_core\python_sites.txt` - the 83 Python lines that touch a plot's improvement.
