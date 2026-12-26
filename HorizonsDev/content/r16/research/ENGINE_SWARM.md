# Round 16 "Sunward" - engine mechanisms for a map-built Dyson swarm (`r16-eng`)

Status: DONE (2026-12-07), items E1-E11 answered. Read only. Engine source = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`
(`T18`, = installed `rebuilt18`). Live Python = `<mod>\Assets\Python\Contrib\Hz*.py`.
Tag per claim: **[GAME]** = proven in the real game by an earlier round (paper named); **[SRC]** = read in source now,
not yet seen in game; **UNVERIFIED** = not settled.

Line numbers: `CvPlot.cpp` etc. = T18. XML facts read with comments blanked (`_work_r16-eng\xq.py`, `spaceworkers.py`).

## 0. Five facts that shape everything (read first)

1. **The swarm's map pieces already half exist.** Live space work units lay improvements on
   `TERRAIN_INNER_SOLAR_SYSTEM` today: `IMPROVEMENT_SOLAR_CONCENTRATOR` (P2K) and `IMPROVEMENT_HZ_MIRROR_SWARM`
   (round 4/OT), both `bOutsideBorders 1`, both made complementary (`bSecondaryLayer`, land-use mark
   `LANDUSE_SPACE_COLLECTOR`, refused twice) by `zDepend_Horizons_GX_CIV4ImprovementInfos.xml`; and
   `IMPROVEMENT_SUN_SCOOP` is valid ON `TERRAIN_SUN` (`TerrainMakesValid TERRAIN_SUN`, `iUniqueRange 2`, NOT
   `bOutsideBorders`). Round 8's `UNIT_HZ_SWARM_RIGGER` (`Horizons_DS_CIV4UnitInfos.xml`) carries exactly these builds
   (+ `BUILD_SPACE_SOLAR_ARRAY`, `BUILD_MERCURY_SOLAR_ARRAY`). [SRC/XML; whether they DRAW near the Sun is r16-look's]
2. **Every live space work unit has `bCanMoveImpassable 1`** (Rigger, Belt Prospector, Orbital Assembly Swarm,
   Magsail / Solarsail / Nano / Construction / Solar workers ...), so it can stand ON the Sun's plots
   (`CvUnit::canEnterPlot` 6064-6100: impassable is refused only `if (!bValid && !canMoveImpassable())`). [SRC]
3. **A feature decides impassability, not the terrain**: `CvPlot::isImpassable` (6466-6481) returns the FEATURE's
   `bImpassable` when the plot has a feature, the terrain's only when it has none. A feature put on a Sun plot must
   carry `bImpassable 1` or the Sun becomes walkable for every unit. [SRC]
4. **No engine path lets a build refuse itself per player count**, except the Python `canBuild` callback, which our
   round-3 perf patch only consults for builds whose Type starts with `BUILD_BONUS_` (CvPlot.cpp 3943-4016), and the
   live callback (`Assets\Python\CvGameUtils.py` 30-50) answers 0 for such a build unless a bonus of that name exists.
   `bGlobal` improvements are broken: `CvGame::changeImprovementCount` (CvGame.cpp 11701) has NO caller, so
   `CvPlayer::canBuild`'s global test (CvPlayer.cpp 7713) never refuses. [SRC]
5. **The AI never improves a plot its owner does not own**: `CvCityAI::AI_updateBestBuild` (8112) skips plots not
   owned by the city's owner or not worked by the city, `AI_findBestImprovementForPlot` returns at once for a foreign /
   unowned plot (10316). The only routines that improve outside city radii are bonus / irrigation / fort routines
   (round 12 `ENGINE_BUILD_R15.md` 6f table) - none values a plain yield improvement. Rivals need the scripted route. [SRC + GAME r12]

---------------------------------------------------------------------------------------------------------------

## E1. A visible thing on a plot next to the Sun

Terrain facts (`Modules\Pepper2000\P2K_CIV4TerrainInfos.xml`): `TERRAIN_INNER_SOLAR_SYSTEM` = land terrain (no
`iDistanceToLand`), `bFound 1` (cities CAN be founded on the ring), yields 0/0/1, map category SOLAR_SYSTEM.
`TERRAIN_SUN` = land, `bImpassable 1`, no `bFound`, categories SOLAR_SYSTEM + PLASMA, yields 0/0/2. Both are
`iCultureDistance 2`, so a space city's culture can own ring plots (and Sun plots).

| way | YES / NO / ONLY IF | rests on | cost | removal of round 16 does to a save |
|---|---|---|---|---|
| (a) improvement laid by a work unit's build | **YES** on unowned ring plots ONLY IF the improvement has `bOutsideBorders 1` (else own territory AND in culture range of an own city: `CvPlot::canBuild` 4149-4168); `TerrainMakesValid TERRAIN_INNER_SOLAR_SYSTEM` (`canHaveImprovement` 3805); map category SOLAR_SYSTEM (3722). Proven pattern: the live Solar Concentrator / Mirror Swarm. Completion: `CvPlot::changeBuildProgress` 12087-12094 -> `setImprovementType` -> event `improvementBuilt(iImp, iX, iY)` (8427, no player). `mapWorkCompleted` does NOT fire (only for `PlotTypeChange` / `iRiverChannel` builds, 1936 / 12141). Caps of round 12 (`HZ_CHANNEL_EDGES_PER_CITY`, `HZ_RESERVOIR_MAX_LAKE`) are C++ tests inside those two branches only - no generic cap. The "works slot" (rc4 A5) only sends AI workers to map works in an AI city's own radius | per field: one `setImprovementType` (sight, plot group bonus, yield, 21-plot city loop, globe dirty). Nothing per turn except improvement upgrade timers if an `ImprovementUpgrade` is set | `READ_CLASS_ENUM_ALLOW_MISSING` (CvPlot.cpp 13229, 13626): a removed improvement type loads as none - the fields vanish, no crash [SRC] |
| (b) feature set by Python | **YES**, no legality at all: `CvPlot::setFeatureType` (7821-7970) checks nothing (`canHaveFeature` is asked only by growth / improvement feature change / map generator). Proven in game: round 12 Sol stages (`HzWorldwright._solConvert` 1374-1384, 40 features per turn budget; round 6 natural wonders `HzAtlas` 543/829). For the feature to be legal for the ENGINE's own spread / growth it needs `TerrainBooleans` for the terrain; with `iGrowth 0`, `iDisappearance 0` it never spreads or vanishes (`doFeature` 12848-12870). XML needs: map category SOLAR_SYSTEM (only a build's FeatureChange tests it, 4262), an art define with `iNumVarieties`; on the Sun `bImpassable 1` (fact 3) | per plot: yield delta, feature symbol rebuild, sight update only when see-through changes, health / happiness refresh of cities within the 21-plot radius (7930-7942). Round 12 ran 40 / turn within its budget | `READ_CLASS_ENUM_ALLOW_MISSING` (13226): removed feature loads as none [SRC] |
| (c) round 10 complementary layer | **YES**, max 2 complementary + 1 primary per plot (`NUM_IMPROVEMENT_LAYERS` 3; `changeImprovementInLayer` 8195-8210). A field as `bSecondaryLayer` coexists with a primary (e.g. a space base) and with ONE other complementary; land-use marks decide exclusions (Solar Concentrator and Mirror Swarm both carry and refuse `LANDUSE_SPACE_COLLECTOR` = one collector per plot). Pseudo improvements (TerrainChange / FeatureChange placeholders) may NOT be complementary (round 10 C.4, load error) | as (a) | as (a): array read ALLOW_MISSING (13626) |
| (d) bonus | **ONLY IF** by Python `CyPlot.setBonusType` (proven `HzGrandeur` 1068, `HzTapestry` 1026) or a build's `PlaceBonusTypes` (random pick 12040-12060, needs `canHaveBonus` and owner checks `GET_PLAYER(getOwner())` at 4069 - crashes-prone on an unowned plot if `bRequiresAccess`). A bonus draws a resource model and enters trade networks; not a good "field" carrier | small | bonus read: UNVERIFIED whether ALLOW_MISSING (not checked) |
| (e1) terrain swap of a ring plot (Python `setTerrainType`) | YES (land -> land: no `setPlotType`, 7797-7800); see E2 for cost and save trap | | a NEW terrain type is a hard save tie (E2) |
| (e2) plot ownership as the visible thing | YES: an improvement with `iCulture > 0` makes `CvUnit::build` give an unowned plot to the builder (11219-11225, Super Forts) and pushes culture every turn (`doImprovementCulture` 4811-4827) -> the field plot shows in the builder's border colour and counts in `CyPlayer.getImprovementCount` (owner-based, CvPlot.cpp 8249/8329, 7250-7313). Behaviour against space cities' culture and Realistic Culture Spread: UNVERIFIED | culture per field per turn | ownership stays in the save |

**Which survive with an ordinary improvement / in a city radius:**
- A feature (b) coexists with any improvement UNLESS the feature has `bNoImprovement` (then `canHaveImprovement` 3693
  refuses NEW improvements; existing ones stay - `setFeatureType` removes only `bRequiresFeature` improvements when a
  feature is REMOVED, 7945-7955). Python-set feature over an improvement: allowed, nothing removed. A field-feature
  on a plot a space city works changes that city's yields at once (health/happiness refresh 7930-7942; yields via
  `changeBaseYield`).
- A complementary field (c) coexists with a primary improvement and up to one more complementary; a PRIMARY field
  (a) replaces whatever primary is there (`setImprovementType` layer 0).
- In a city's work radius an improvement field is a normal worked-plot improvement: its yields go to the city
  working it (this can be a design feature: a space city on the ring works fields).
- City plot: no improvement ever (`canHaveImprovement` 3685); features yes (Python).

**so for round 16:** the cheapest and proven carrier of a field is an improvement laid by a work unit (a), made
complementary with its own land-use mark (c) so it stacks with existing bases/collectors, `bOutsideBorders 1`,
`TerrainMakesValid TERRAIN_INNER_SOLAR_SYSTEM` (+ whatever ring terrains the census finds). Python only reads it.
Features set by Python (b) are the right carrier for the SUN's stage looks (E2) and need nothing from the engine.

## E2. A visible change ON the Sun's own plots

| question | answer | rests on |
|---|---|---|
| Python sets a feature on a `TERRAIN_SUN` plot | **YES**, no check (E1 b). Must carry `bImpassable 1` (fact 3), else units walk on the Sun. Drawing over the Sun's terrain art: r16-look's probe (round 12 found TERRAIN_VENUS drawn over alpha-BLENDED model parts - use alpha test, `worldwright-round` note) | `setFeatureType` 7821; `isImpassable` 6480 |
| A unit builds on the Sun | **YES** for every space work unit (fact 2); the live Sun Scoop proves an improvement on TERRAIN_SUN is legal, but it is NOT `bOutsideBorders`: only in own territory within an own city's culture range | `canEnterPlot` 6096; `canBuild` 4164 |
| Terrain swap at run time | **YES**, land -> land: `CvPlot::setTerrainType` (7757-7803): zobrist XOR, base yield delta, `updatePlotGroup`, `RebuildPlot(.., false, true)`; `setPlotType` only if the water flag differs (never for Sun -> another land terrain). No `recalculateAreas`, no unit erase. Proven in game: round 12 Green Mars/Moon (`HzWorldwright._solConvert`, 15 terrains / turn budget), round 13 thaw (`HzDeepTime` 853, 1656, 1696). Units: a unit on the plot is untouched; if the new terrain is passable the plot just becomes enterable | [GAME r12, r13] |
| A second "veiled Sun" terrain | needs a `TerrainInfo` (keep `bImpassable 1`, no `bFound`, SOLAR_SYSTEM category) + `ART_DEF_TERRAIN_...` in the terrain art infos + texture; cost per swap as above. **Save trap: terrain is read with `WRAPPER_READ_CLASS_ENUM` WITHOUT allow-missing (CvPlot.cpp 13225); `CvTaggedSaveFormatWrapper::getNewClassEnumValue` 1366-1395 calls `HandleIncompatibleSave("missing class")` - a save holding a round-16 terrain will NOT load after removal (the exe's box waits forever in an unattended run, `long-voyages-round` note).** Features and improvements are allow-missing and simply vanish | [SRC] |
| Exe / art defines forbidding it | none found in the DLL; terrain blending of a new terrain next to TERRAIN_SUN / INNER_SOLAR_SYSTEM is exe drawing = UNVERIFIED (r16-look) | |
| The Sun's darkening as a terrain-independent look | a feature stage ladder (glitter -> arcs -> ring -> shell) on Sun plots is just `setFeatureType` with another feature: same cost, removal-safe | |

**so for round 16:** do the Sun's stage looks as FEATURES set by Python on `TERRAIN_SUN` plots (and, if wanted, on
the ring), all with `bImpassable 1` on Sun plots, `iGrowth 0`, `iDisappearance 0`, no `bNoImprovement` (keeps the Sun
Scoop legal). Avoid a new terrain: it is the one carrier that makes round-16 saves unloadable without the round.

## E3. Who lays a field

Live units that carry builds and may enter the SOLAR_SYSTEM category (`_work_r16-eng\spaceworkers.py`, P2K test
module `P2K_Multimaps_Test` left out):

| unit | file | tech | cost | work rate | builds near the Sun today | trained where (PrereqOr buildings) |
|---|---|---|---|---|---|---|
| `UNIT_HZ_SWARM_RIGGER` | Horizons_DS (round 8) | `TECH_HZ_SWARM_ORCHESTRATION` | 7500 | 1000 | SPACE_SOLAR_ARRAY, SOLAR_CONCENTRATOR, MERCURY_SOLAR_ARRAY, SUN_SCOOP, HZ_MIRROR_SWARM | Deep Space / Cislunar Docking Bay |
| `UNIT_HZ_ORBITAL_ASSEMBLY_SWARM` | Horizons_RR | `TECH_HZ_SELF_REPAIRING_MACHINES` | 6500 | 800 | 38 builds incl. solar arrays, concentrator, asteroid mine, Mercury colony | Launch Site effect, Docking Bays |
| `UNIT_HZ_BELT_PROSPECTOR` | Horizons_MS | `TECH_ASTEROID_EXTRACTION` | 4200 | 600 | asteroid / Martian mine, paraterraformed asteroid | Cislunar Docking Bay, Lunar Launch Site, ... |
| `UNIT_MAGSAIL_WORKER` | P2K | `TECH_MAGNETIC_SAILS` | adapt | 500 | 17 incl. concentrator, Mercury array / colony, asteroid mine | Launch Site effect, Docking Bays |
| `UNIT_SOLARSAIL_WORKER` | P2K | `TECH_SOLAR_PROPULSION` | adapt | 500 | space solar array, concentrator, asteroid mine, bases | Launch Site effect |
| `UNIT_NANOWORKER` | P2K | `TECH_NANOTROIDS` | adapt | 700 | 18 (as Magsail) | Deep Space Docking Bay |
| `UNIT_CONSTRUCTION_SHIP` | P2K | `TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS` | 2435 | 500 | lunar base, colony solar array, Martian mine | Space Colony Cislunar |
| `UNIT_COSMIC_WORKER` / `UNIT_INTERSTELLAR_WORKER` | P2K | `TECH_PHASING` / ... | 5000 | 700 | the only units listing `BUILD_DYSON_SPHERE` | Interstellar / Intergalactic Starport, Distant Horizon Port (removed interstellar content - DEAD per census, to be confirmed there) |

All have `bCanMoveImpassable 1` and Domain LAND. Every one of them can be given a new build by a sparse merge entry
(the unit's `<Builds>` list) - but see E10 for the tags a sparse UNIT merge loses (5 unit tags, memory note
`c2c-merge-entry-losses`). Cleaner: round 16's OWN work unit (or Python-free reuse of the Rigger by a merge entry
that restates the lost tags).

| question | answer | rests on |
|---|---|---|
| Build on a plot nobody owns | **YES** iff the improvement is `bOutsideBorders` (or the build has no improvement: route / feature change / terrain change branches have no border test at all, 4192-4267) | CvPlot.cpp 4149-4168 |
| Build on a plot a RIVAL owns | **NO** for `bOutsideBorders` improvements in another team's territory (4152-4158); NO for ordinary improvements (4164). A FeatureChange / TerrainChange build has NO border rule in `CvPlot::canBuild` and `CvPlayer::canBuild` (7633-7718) - legality then comes only from a placeholder improvement (round 12 B.1) | |
| Build outside every city radius | **YES** with `bOutsideBorders` (no city test); ordinary improvements need `isInCultureRangeOfCityByPlayer` (4165) | |
| Gold cost | `iCost` x speed hammer percent, charged once at the start (`CvUnit::build` 11206; `getBuildCost` 7722-7750 returns 0 once progress > 0) | |
| Build progress | ONE progress counter per plot per build, shared by all players (`m_paiBuildProgress[eBuild]`, 11950-11955): two rivals working the same plot pool their work (UNVERIFIED in game; minor) | |
| Who owns the improvement | nobody: an improvement has no owner field; `CyPlayer.getImprovementCount` counts by PLOT OWNER (8249, 8329; `setOwner` 7250-7313). On an unowned plot it counts for no one. Exception: an improvement with `iCulture > 0` claims the unowned plot for the builder at completion (11219-11225) | |
| How Python knows who LAID it | `improvementBuilt` carries only `(iImprovement, iX, iY)` (CvDllPythonEvents.cpp 359-366) -> NO. **`unitBuildImprovement(pUnit, iBuild, bFinished)`** fires at the end of every `CvUnit::build` call (11258; posted to Python always, CvDllPythonEvents.cpp 724-734): with `bFinished` True, `pUnit.getOwner()` and `pUnit.plot()` give the layer and the plot. A `bKill` unit is killed with delay (`kill(true, ...)` 11245) BEFORE the event, so `pUnit` is still a valid object in the handler (delayed death) - UNVERIFIED in game; read owner/plot first. Register through BUG (`addEventHandler("unitBuildImprovement", fn)`; handler gets ONE list argument, as round 12's `mapWorkCompleted`). Cost: it fires every worker-turn of every worker; the handler must return after one int compare (`iBuild in SET`) | CvUnit.cpp 11179-11261 |
| Builds started by Python (rivals) | `CyPlot.setImprovementType` places directly (no unit); Python then writes the ledger itself | |

**so for round 16:** a field = build by round 16's own work unit (or the Rigger), improvement `bOutsideBorders`;
the ledger "plot -> player who laid it" lives in round 16's Python record, written from `unitBuildImprovement`
(bFinished) for humans and directly by the rivals' script. A rival-owned plot is closed to others by the engine
itself; an unowned ring plot is open to all - first come, first served.

## E4. The worker AI

| question | answer | rests on |
|---|---|---|
| AI lays an improvement near the Sun on a plot it does NOT own | **NO, never.** City AI: only plots owned by the city's owner AND worked by that city (`CvCityAI::AI_updateBestBuild` 8112; `AI_findBestImprovementForPlot` 10316 returns for a foreign / unowned plot). Generic worker routines that act outside city radii take only irrigation / bonus / fort builds (`AI_irrigateTerritory`, `AI_improveBonus`, `AI_fortTerritory` has no caller) - round 12 `ENGINE_BUILD_R15.md` 6f table; a plain yield improvement is in none of them | [SRC + GAME r12 Stage F/G2] |
| ... inside an own space city's radius on owned ring plots | **ONLY IF** it beats every other improvement for that plot in the city AI's valuation (normal improvement path, like any mine) - and only for an AI that HAS a space city near the Sun with a space work unit | [SRC] |
| AI trains / uses space work units at all | an AI with space cities would train `UNITAI_WORKER` units like any worker (UNVERIFIED for space); but round 12 found the AI never trains action units incl. space settlers (`worldwright-round` note, Facts), and in the player's game the AIs have about one city each, on Earth. So in practice: no AI unit ever reaches the Sun | [GAME r12] |
| Would the round-12 works slot help | NO: the slot (rc4 A5) and the hook (A1/A4) only handle `hzIsMapWork` builds (PlotTypeChange / iRiverChannel / terrain / feature works) inside a city's own plots | `ENGINE_BUILD_R15.md` 6e |

**Round 15's scripted route (the model):** `HzVoyages` rivals' step (`HzVoyages.py` `_rivals` 1020, `_launch` 1071;
`PYTHON_SPEC_R15.md` section 6): an XML pulse trigger of weight -1 (`EVENTTRIGGER_HZ_LV_PULSE`, PythonCanDo
`hzVoyagesPulse` always False) is tested once per turn per player at the start of that player's turn; the tech gate is
tested in C++ before Python is called (cost 0 before the tech). For an AI, every 4th turn (staggered by player id), the
cheapest launch passing tests (tech known >= AI_LAG turns, a free star, reserve for humans, own count < cap, gap since
last, largest city population >= citizens + AI_POP_MARGIN 3, gold >= AI_GOLD_PERCENT 10 % of the unit cost) is done in
Python: `initUnit` (world count +1), `changePopulation(-citizens)`, `changeGold(-price)`, `changeHasBuilding(hall)`,
news, `kill`. Decision 20 of round 15: with the first, stricter constants no rival ever launched - the constants are
the design risk, not the mechanism. Limit: nothing runs under GAMEOPTION_NO_EVENTS.

**so for round 16:** rivals NEED the scripted route. A pulse every N turns per AI places fields directly with
`CyPlot.setAdditionalImprovementType(iField)` (complementary) or `setImprovementType`, after
`CyPlot.canPlaceImprovement(iField, iTeam)` (CvPythonPlotLoader.cpp 132: terrain + layer rules, no tech/gold/worker
test) and round 16's own place rules (unowned or own plot, not foreign); it charges the AI something it really has
(gold, production via `CyCity.changeProduction`, citizens - round 15's pattern) and writes the ledger itself. Budget the
constants on the bench from the start (round 15's lesson).

## E5. Limited places

| way | YES / NO / ONLY IF | rests on | refuses BEFORE work starts? |
|---|---|---|---|
| Geometry: each ring plot holds ONE field | **YES**: a complementary field with its own land-use mark that it also refuses (the GX pattern of the Solar Concentrator / Mirror Swarm) or a primary field (one primary per plot) | `canPlaceInLayer` (`CvPlot::canBuild` 4144), round 10 | YES (button greyed / absent) |
| Spacing `iUniqueRange` | YES, world-wide, any owner: no field within N plots of another of the same final upgrade (4117-4140) | engine | YES - but it thins the ring, it does not count per player |
| `bNational` | engine refuses when the PLAYER's count (by plot owner!) > 0 (CvPlayer.cpp 7711) - a cap of ONE, and useless on unowned plots | | |
| `bGlobal` | **NO - broken**: `CvGame::changeImprovementCount` (CvGame.cpp 11701) is never called, the game count stays 0 | | |
| Python `canBuild` callback | **ONLY IF** the build's Type starts with `BUILD_BONUS_` (perf shortcut CvPlot.cpp 3986-3989; also requires no bonus on the plot and not water - space plots are land) AND round 16 puts a fenced block into `Assets\Python\CvGameUtils.py` `canBuild` (30-50) that answers for its builds BEFORE the live bonus rule (which answers 0 for an unknown `BONUS_...` name). Answers are cached per plot/build/player until `ClearCanBuildCache` (CvGame.cpp 796, CvPlayer.cpp 3740 / 3898 - turn-level), so a cap reached mid-turn may let one more start that turn | CvPlot.cpp 3943-4055 | YES (cached) - but a hack on a core file and a misleading name |
| Consumed field unit with `iMaxGlobalInstances` | YES: `CvGame::isUnitMaxedOut` (CvGame.cpp 4981-4992) counts units EVER CREATED (`getUnitCreatedCount`, not decremented on death) -> a world cap on field units trained = on fields laid, if the build is `bKill` (one unit, one field). Per player alive: `iMaxPlayerInstances` (CvPlayer.cpp 13811-13832, alive count; off under GAMEOPTION_NO_NATIONAL_UNIT_LIMIT) | engine, proven by round 15's star ships (`isUnitMaxedOut` in canTrain) | YES, at TRAINING |
| Marker-gated training | YES: the field unit lists a marker in `PrereqOrBuildings` / `PrereqAndBuildings`; Python grants the marker (round 15's `changeHasBuilding`, no location check, CvCity.cpp `setHasBuilding`) to the player's space cities while the player is under its cap / has mass, withdraws it at the cap | XML + Python | YES, at TRAINING; a unit already trained can still lay its field (check at completion in Python) |
| Engine cap like round 12 (define read in `canBuild`) | needs C++ (an `hzFieldCapReached` beside `hzChannelCapReached`, 4283) | not in rebuilt18 | YES - but an engine build (DECISIONS 2.2: only if nothing else works) |

Counting cheaply:
- **World / per player:** an incremental ledger in round 16's record (plot index -> player), written on
  `unitBuildImprovement(bFinished)` (human) and by the rivals' script; audited every K turns by walking the cached
  ring-plot list (a few hundred `getImprovementInLayer` / `hasImprovement` calls; the Sol plot scan of round 12 shows
  the pattern: `HzWorldwright._solScan`, 5000 plots per turn, done once and stored).
- `CyPlayer.getImprovementCount(iField)` (CyPlayer.cpp 1266) is O(1) but counts by PLOT OWNER - right only if fields
  claim their plots (E1 e2).
- `CvArea` keeps per-area improvement counts (`changeNumImprovements` 8245) - not exposed to Python.

**so for round 16:** "places are limited" is best had from the map itself (one field per ring plot, a land-use mark;
the census gives the number of places); a per-player cap, if wanted, at TRAINING time with a consumed (`bKill`)
field unit gated by a Python-granted marker. No refusal at the build button is possible per player count without a
core-file hack (`BUILD_BONUS_` + CvGameUtils block) or C++.

## E6. Mass

| way | YES / NO / ONLY IF | rests on |
|---|---|---|
| (1) consumed unit = the shipment | **YES, pure XML**: build `bKill 1` consumes the worker at completion (`CvUnit::build` 11239-11246, delayed kill); the unit's hammer cost IS the mass. The unit may require a resource in its city (`PrereqBonuses` / `PrereqOrBonuses` on units, normal `canTrain`) or a building that only Mercury / asteroid mining cities have. Live precedent: 27 `bKill 1` builds in core `XML\Units\CIV4BuildInfos.xml`, 65 in `NotSoGood\AnimalPlacing`; unit resource prereq tag `PrereqBonuses` (an OR list, `CvUnitInfo.cpp` 4223) | [SRC + live content] |
| (2) build `PrereqBonuses` (bonus as gate on the BUILD) | **ONLY IF** the field plot is adjacent to an own plot group connected to the bonus (`isAdjacentPlotGroupConnectedBonus` 2357-2360; plot groups exist on owned plots only) - fails on unowned ring plots | [SRC] |
| (3) build gold `iCost` | YES (charged once at start, x speed, CvPlayer.cpp 7722-7750); refuses before start when gold is short (7654). Gold, not mass | [SRC] |
| (4) Python ledger charge per field | YES as bookkeeping (a "kt of mass" counter per player fed by the player's Mercury / asteroid works, charged in the `unitBuildImprovement(bFinished)` handler); refusal BEFORE start only through a marker gate on the field unit's training (E5) | Python |
| (5) a bonus count | `CyPlayer.getNumAvailableBonuses(iBonus)` readable; a bonus produced by Mercury improvements (`ImprovementBonusTrade`) needs plot groups / trade network in space (UNVERIFIED that space plots carry trade) | |

"Working Mercury down" on the map (rule 11: the player picks plots; city plot + 8 neighbours never changed):
- **Improvement ladder by `ImprovementUpgrade`**: NO for unowned / unworked plots - primary upgrades run only on
  OWNED plots that a city WORKS (`CvPlot::doTurn` 692-712: `isOwned()` and `isBeingWorked() || isUpgradeRequiresFortify`).
  On Mercury plots a city works it would work (and would be a normal city improvement).
- **Ladder swapped by Python** (YES, proven: round 12 swaps canal looks in Python, `HzWorldwright` 656-725): the player
  builds "Mass Driver Quarry" (improvement, chosen plot); round 16's pulse advances it to "Deep Quarry" -> "Hollowed
  Crust" by `setImprovementType` / `setAdditionalImprovementType` after N turns of extraction, each step adding mass.
  Removal-safe (allow-missing improvements).
- **Feature stages by Python** on the worked plot (scarred / excavated / hollowed): YES, same as E2; removal-safe.
- **Terrain swap** (Mercury -> a "worked crust" terrain): possible (E2) but a NEW terrain is a save tie - avoid.
- Rule 11 enforcement: the engine has no "not next to a city" test for builds (no such improvement tag: CvImprovementInfo.h
  getters list); `canHaveImprovement` refuses only the city plot itself (3685). So the build may be placed beside a
  city; round 16's Python must simply never ADVANCE / change a plot within distance 1 of any city (cities can be
  founded later beside a quarry: the next stage then just never comes - the plot stays an ordinary improvement).
  If the build itself must be refused beside cities, only C++ or the `BUILD_BONUS_` hack can do it.

**so for round 16:** mass = a consumed field unit (XML) whose training is gated by a marker that Python grants from a
per-player mass ledger fed by player-chosen Mercury / asteroid quarries; Mercury's look worn down by Python-swapped
improvement or feature stages that skip every plot within 1 of a city.

## E7. The beam

### E7.1 A per-player dial that survives a recalculation

| item | fact | rests on |
|---|---|---|
| carrier | marker buildings with XML effects, given / taken by Python `CyCity.changeHasBuilding(iB, bool)` (CvPythonCityLoader.cpp 340 -> `CvCity::setHasBuilding`, no location / map-category / tech check). Round 15: 48 stage markers in the capital (`HzVoyages._setMarker` 673-690, `_keep` 846-871: every 4th turn the capital holds exactly the right marker; copies elsewhere removed, because a copy would double the effects). Round 8 the same (`HzCrescendo._keep` 556-584) | [GAME r15, r8] |
| recalculation | effects come from the XML of the buildings the city holds, so a "recalculate modifiers" re-derives them; Python never writes a city value (DECISIONS 2.5). The doubling of "+N from every X" tags (`GlobalBuildingExtraCommerces`) on recalculation is FIXED in `rebuilt17/18` (`ROUND14_GUIDE.md` 75-78) | [GAME r14] |
| cost of a swap | one `setHasBuilding` = `processBuilding` for that city (global tags loop the player's cities); only on the turn the dial changes or on keep turns | [SRC] |
| how many levels | every building info adds a slot to per-city / per-player arrays (the game already has ~7,800 buildings; round 15 added 48 markers without a measurable cost). Effects of C2C building tags ADD (flat changes and percent modifiers alike), so a dial of 0..15 steps needs only FOUR markers per use (levels 1, 2, 4, 8 = binary), 0..7 needs three: 4 uses x 4 bits = 16 markers. Same-type copies in one city are not possible (one `hasBuilding` per type), hence bits, not counts | [SRC: setHasBuilding is boolean] |
| where | research / general: the capital (global modifiers: `GlobalCommerceModifiers`, `CommerceChanges` with the x100 convention of the space content). "Industry in space cities": either a capital marker with a global tag, or the marker in EACH space city (Python loops `pPlayer.cities()` and tests the city plot's terrain / map category; the keep step must then also run on city founding / capture). The first is cheaper and keep-safe | |
| who changes the dial | a human: a click in the Swarm tab (E9) writes the split into the record; the pulse (next turn start, or at once from the click handler in single player) swaps the markers. An AI: the rivals' script sets a fixed split | |

### E7.2 Speeding round 15's flights from another module (no edit of round 15's files)

`HzVoyages` computes everything from the ledger entry on every use: arrival `L + T` (`arrivalTurn` 283), news of stage
s `L + T + S[s-1] + D` (`newsTurn` 276-280), progress (`progressPermille` 287-295). The ledger is
`SdToolKit.sdGetGlobal("Horizons", "voyages")` (`HzVoyagesData.RECORD_MOD / RECORD_KEY` 9-10; `_load` 370-379) - the
SAME dict object for every reader (`BugData` table), so an in-place change is seen at once.

| hook | YES / NO | notes |
|---|---|---|
| (a) shorten `e["T"]` of the player's ships in flight from round 16's own pulse | **YES - recommended.** `_validEntry` (386-395) only demands int `L, T, D, st` with `T >= 1`; unknown keys are allowed (`_validPart` 397-416), so round 16 can mark an entry (`"sw": turns already taken off`) and never take more than the rule allows. Arrival, stage news, the Landfall rule (`_ruleLandfall` 1259, reads the same entries) and the Voyages tab all follow. If the new news turn is already past, the stage step catches up in one pulse (`_stages` 745: `while newsTurn <= turn`). Keep `T >= TRAVEL_MIN (2)` and never move `L` | removal: entries keep the shorter T (history stays as it happened) |
| (b) monkey-patch `HzVoyages.travelTurns` | works (looked up as a module global by `_newEntry` 628-629 at call time) but has no player argument and only touches NEW launches | not per player |
| (c) wrap `HzVoyages._findHalls` (has `iPlayer`) | works, private name, fragile | avoid |
| smallest clean hook if a later round may edit round 15 | `HzVoyages.TRAVEL_HOOKS = []` called in `_newEntry` with `(iPlayer, starKey, T)` | not needed: (a) suffices |

### E7.3 Speeding round 12's Sol stages from another module

`HzWorldwright` (import `HzWorldwrightData as D`, line 72) builds its stage config ONCE per session from `D.STAGES`
and keeps the SAME `"bonus"` list object (`_solConfig` 1083: `"bonus": s["bonus"]`). The multiplier = 100 + the percent
of every bonus row whose condition holds, capped at `D.SOL["cap"]` 250 (`_mult` 1160-1170), refreshed every 10 turns
(`SOL_BONUS_REFRESH`, 1459) and stored in the record (same after a reload). Atoms: `("building", T)` = ANY alive team
has the building (`_condLive` 1131-1140), `("ww", T)`, `("project", T)`, `("tech", T)`.

| hook | YES / NO | notes |
|---|---|---|
| append `(pct, [("building", "BUILDING_HZ_SW_MIRROR_L<n>")])` to `D.STAGES[i]["bonus"]` at session start (round 16's `__init__` / `onLoad`) | **YES** - the stage reads the same list; a mirror-beam marker in any capital speeds the (world-wide) stage. Removal: module state resets, round 12 is as before | must be done in every Python session (BUG reload, load, new game) |
| headroom | M1's live bonuses already sum to 200 (50+50+50+25+25) against cap 250: a mirror beam adds at most +50 % there unless round 16 also raises `D.SOL["cap"]` (a dict: mutable, same session rule) | design: the cap is round 12's balance knob |
| per player | the Sol process is global; a mirror beam of ANY team speeds it for all - matches the physics (one Mars) | |
| the stage-3 rate | `HzWorldwright.STAGE3_RATE_PERCENT` (94) is a module constant read at use time (1477) - also patchable at run time, but it is round 12's own knob; prefer the bonus row | |

**so for round 16:** the beam = binary marker buildings (3-4 per use) in the capital, swapped by round 16's pulse
from a split stored in its record; laser sails = round 16 shortens `T` of its owner's in-flight ledger entries in
round 15's record (marked, bounded); mirrors = a bonus row appended at session start to round 12's stage table
(plus, if wanted, a higher cap). No file of round 12 or 15 is edited; removal is clean.

## E8. The player's choice in the save

| earlier round | mechanism | where it lives in the save | recalculation | removal |
|---|---|---|---|---|
| round 13 climate question | an XML event (`EVENTTRIGGER_HZ_DT_QUESTION`, PythonCanDo `canAsk`) with three choices, each with a PythonCallback (`HzDeepTime.answer` 2737-2770) writing `rec["ans"]`; Python cannot pick an event choice (round 15 finding) | `SdToolKit` / `BugData` table "Horizons" (pickled into `CyGame` script data, `BUG\BugData.py` 219-223) | untouched (script data) | record stays unread |
| round 12 work switches | the ENGINE's automation switches (`CvPlayer::isAutomatedCanBuild`, `CvCity::isAutomatedCanBuild`, read in `CvUnit::canBuild` 11153-11163 only for automated groups) | player / city save data | untouched | switches for removed builds: build ids are remapped / missing |
| governor (Nov 2026) | clickable rows in the city screen push ordinary orders (engine queue) | engine | n/a | n/a |
| round 15 / 11 / 8 records | `SdToolKit.sdGetGlobal / sdSetGlobal("Horizons", key)` (`SdToolKit.py` 72-81) | as round 13 | untouched | "the record stays in the save unread" (`PYTHON_SPEC_R15` 10) |

Clicks: a History tab gets every NOTIFY_CLICKED on its widgets (E9) and may write the record directly. **That is
single-player-safe only**: UI code runs on the clicking machine alone; a multiplayer game needs the networked path
(`CyMessageControl().sendModNetMessage` + an `onModNetMessage` handler - live users: `Contrib\CvStrategyOverlay.py` 84,
`Afforess\AutomatedSettings.py` 33). The player plays single-player (all earlier rounds assume it).

**so for round 16:** the beam split lives in round 16's own `SdToolKit` record (key e.g. `"sunward"`); the Swarm tab's
clicks write it (send a mod net message if multiplayer ever matters); the markers follow at the next pulse. A
recalculation does not touch it; removal leaves it unread.

## E9. The History screen

| question | answer | rests on |
|---|---|---|
| registry | `HzHistory.registerTab(code, widgetName, label, draw(scr), input(scr, name) -> bool)` and `registerFacts(fn(iPlayer) -> [(turn, clause)])` (`HzHistory.py` 2424-2434, round 13's block). Codes taken: 0 Book, 1 Ledger, 2 World (round 13), 3 Voyages (round 15) -> Swarm = 4. Call from round 16's `__init__` behind `hasattr(HzHistory, "registerTab")` (as `HzDeepTime.__init__` and `HzVoyages`) | [GAME r13, r15] |
| clickable controls | **YES**: `HistoryScreen.handleInput` (2718-2756) passes every NOTIFY_CLICKED to `_hzExtraInput` (2452-2465): first the tab buttons, then the current tab's `input(scr, name)` with the clicked widget's function name. Proven: World tab overlay toggle (`HzDeepTime.worldInput` 3188-3196), Voyages colony card on a row click (`HzVoyagesScreen.voyagesInput` 1082). Dials = labels / text buttons added with `screen.setText(scr.add(name), ...)` and redrawn by `scr.drawPage()` after the click | [GAME r13, r15] |
| drawing kit | `scr.add(name)` for every widget (cleared on redraw), `screen.setLabel / setText / addMultilineText / addTable...`, `addDrawControl` + line drawing for charts (`HzDeepTime.worldPage` 2910-3010; `HzVoyagesScreen` sky chart: Sun in the middle, rings, dots in owner colours - the same picture a Sun chart needs) | [GAME r15] |
| cost while closed | **zero**: the registry is a list; `draw` runs only when the tab is drawn (`_hzDrawExtra` 2443-2450) | [SRC Python] |
| known trap | five tab captions at 1024 wide: round 15 needed patch 15.1 for FOUR tabs overlapping (`long-voyages-round` note) - a fifth tab must be pictured at 1024 x 768 and 1920 | [GAME r15] |

**so for round 16:** the Swarm tab (code 4) can hold the Sun chart, shares and the beam dials with clicks; nothing is
computed while it is closed.

## E10. The victory gate

Live (read 2026-12-07): `BUILDING_DYSON_SWARM_COORDINATOR` (`Modules\Pepper2000\P2K_CIV4BuildingInfos.xml` 31196,
`<!-- endgame-redesign -->`): `iMaxGlobalInstances 1`, `VictoryPrereq VICTORY_DYSON_SWARM`, `PrereqTech
TECH_KARDASHEV_ASCENSION`, `iCost 160000`, `iPrereqPopulation 100`, map category SOLAR_SYSTEM, `VictoryThresholds
VICTORY_DYSON_SWARM 1`, `PrereqInCityBuildings BUILDING_SOLAR_DYSON_SPHERE`, `bForceNoPrereqScaling 1`,
`PrereqAmountBuildings` Matrioshka Brain 1 + McKendree Cylinder 5. `VICTORY_DYSON_SWARM`
(`XML\GameInfo\CIV4VictoryInfo.xml`) has only Type + Description: the win is the building threshold.

| way | YES / NO / ONLY IF | rests on | removal |
|---|---|---|---|
| **(A) a NEW round-16 building with `VictoryThresholds VICTORY_DYSON_SWARM 1`** (e.g. "Swarm Complete", a marker Python gives when the swarm is finished) | **YES, no merge at all.** `CvGame::testVictory` (7499-7510) requires EVERY building's threshold for the victory (`getVictoryThreshold(eVictory) > team building count` -> not valid). So the win needs the Coordinator AND the marker. The Coordinator itself stays buildable; the win waits for the swarm | [SRC] | the building leaves with round 16 -> victory = Coordinator alone again |
| (B) sparse merge entry on the Coordinator adding the marker to `PrereqInCityBuildings` | **YES**: that list is UNITED on merge (`GC.copyNonDefaultDelayedResolutionVector`, CvBuildingInfo.cpp 4227, CvGlobals.h 272-292: new + old). The Coordinator has none of the four tags a sparse building merge loses (`GreatPeopleUnitType`, `PropertySpawnUnit`, `bFreshWater`, `iDCMAirbombMission`; memory note `c2c-merge-entry-losses`). The marker must then be IN the city that builds it (Python gives it to every city of the player holding `BUILDING_SOLAR_DYSON_SPHERE`). Do NOT restate `PrereqAmountBuildings` partially: that list is copied only when the merge's own list is EMPTY (`IDValueMap::copyNonDefaultDelayedResolution`, IDValueMap.h 171-185) - a merge that names it replaces the Matrioshka + 5 McKendree rule | [SRC] | merge entry leaves with round 16 |
| (C) Python `canConstruct` | **NO**: C2C calls no Python construct callback (`CvGameUtils.py` defines only canBuild, cannotMaintain, calculateScore, doPillageGold, doCityCaptureGold, getWidgetHelp; `CvCity.cpp` calls only `cannotMaintain`, 3077) | [SRC] | |
| (D) replace the Coordinator by the pack's own | possible (merge `PrereqTech` to a dead tech replaces it - "a given PrereqTech replaces the live one") but heavy-handed: round 8's batch DS, the epilogue (`HzCrescendoData.SWARM_COORDINATOR`), civics (`Horizons_VP_CIV4CivicInfos.xml` 325) and texts name the live building | | |
| a granted pseudo-technology in `PrereqAndTechs` | possible (Python `CyTeam.setHasTech`; AND list united on merge) but a tech is part of the weave and of saves (not allow-missing) | | save tie |

Destinies: `HzCrescendoData.EXTRA_DESTINIES` (24) = `(("SWARM", "VICTORY_DYSON_SWARM", ((1, Coordinator, "finale"),)),)`,
read at call time by `HzCrescendo.destinyReportTeam` (660-688) for the victory screen's Mastery table (`destinyRows`
715-). It is a tuple: round 16 can REBIND `HzCrescendoData.EXTRA_DESTINIES` at session start to a tuple that lists its
own stations (e.g. share milestones as "marker" stations, the Swarm Complete marker) before the finale - removal-safe.
Mastery limitation (`HzCrescendo` 662-667 docstring, CvGame.cpp 7586-7610): in a Mastery game no ordinary victory
ends the game; the engine still sets the team's victory countdown to 0 and keeps it, which HzCrescendo reads as
"Fulfilled". So in Mastery the swarm is a station, never the end.

**so for round 16:** (A) is the clean gate (own building, no merge, removal restores the old rule) - optionally with
(B) so the Coordinator cannot even be started before the swarm stands. The coordinator must decide: does "finished"
mean the player's OWN share (e.g. N fields / X % of places) or the whole ring filled by anyone?

## E11. Risks (crash, desync, save loss) and what the bench must prove

| risk | where | mitigation / bench proof |
|---|---|---|
| a Sun-plot feature without `bImpassable 1` makes the Sun walkable for everybody (AI path finding then routes through the Sun) | `CvPlot::isImpassable` 6480 | XML rule; bench: a non-space unit cannot enter a Sun plot with a stage feature |
| a NEW terrain type makes round-16 saves unloadable after removal ("missing class" box waits forever) | CvPlot.cpp 13225, wrapper 1386-1390 | no new terrain (features + improvements are allow-missing) |
| any new TECH / building / unit is also a save tie (the pack's usual "saves made with the round do not load without it") | wrapper (non-allow-missing classes) | say it in the guide, as every round |
| fields on UNOWNED plots can be pillaged by ANY unit with `bPillage` without war (`CvUnit::canPillage`: the war test applies only to owned plots) | CvUnit.cpp canPillage (+37) | decision "no pillage": fields that claim their plot (`iCulture`, E1 e2) become owned; or Python re-lays a field on `improvementDestroyed`; bench: an AI warship next to a field |
| `unitBuildImprovement` fires every worker-turn for every worker of every player; a slow or throwing handler costs every turn | CvUnit.cpp 11258 | first statement `if iBuild not in FIELD_BUILDS: return`; try/except, log once |
| the handler reads a `bKill` unit after `kill(true)` (delayed death) | 11245 / 11258 | read owner + plot first; bench: lay a field with a consumed unit, ledger entry correct |
| scripted fields placed while a unit stands on the plot / a rival works the same plot: build progress is ONE counter per plot and build for all players | CvPlot.cpp 11950 | ledger by completion event; bench: two players on one plot (rare) |
| culture-claiming fields (if chosen) flip plot ownership in space; Realistic Culture Spread interplay; borders may cover rivals' units (they are not expelled unless at war) | 11219-11225, 4811 | bench: 20 turns with a rival space city nearby |
| marker copies in two cities double effects | round 15 review | keep step as `HzVoyages._keep` |
| editing round 15's ledger: never lower `T` below 2, never touch `L`, mark what was taken | HzVoyages 386-395 | python24 tests + bench: tab shows the new arrival, Landfall rule follows |
| appending to round 12's stage bonus list twice in one session (BUG reloads) would double the bonus | `_solConfig` shares the list | idempotent append (check presence) |
| multiplayer desync if a tab click writes the record directly | E8 | single-player only, or mod net message |
| GAMEOPTION_NO_EVENTS: pulse triggers never run (rivals, markers, stages) | `PYTHON_SPEC_R15` 3 | the same limit as rounds 8, 11, 13, 15 - state it |
| Python stage looks: `setFeatureType` rebuilds the plot's feature symbol; a full Sun of ~N plots changed in one turn = N symbol rebuilds on that turn only | 7922 | budget per turn as round 12 (40 features / turn); r16-look's picture probe for the drawing |

Bench must prove (cheapest first): (1) a field laid by the round's unit on an unowned ring plot and a rival's plot
refused; ledger entry from `unitBuildImprovement`; (2) a stage feature on Sun plots draws and keeps the Sun impassable;
(3) marker swap of the beam + a recalculation = same yields; (4) a flight shortened in round 15's ledger: tab + news
turn + Landfall; (5) Sol stage multiplier with the mirror row after 10 turns; (6) victory with Coordinator but without
the Swarm Complete marker does NOT fire, with both fires; (7) removal of round 16 alone on a save copy: Sol, Voyages,
Crescendo unchanged, fields vanish without error; (8) turn time with all players' pulses <= 20 ms.

---------------------------------------------------------------------------------------------------------------

## UNVERIFIED (what would settle it)

- That fields / stage features DRAW near and on the Sun (exe drawing; r16-look's probe).
- That `pUnit` in `unitBuildImprovement` is readable after a `bKill` build (delayed death) - one bench lay.
- Pillage of unowned-plot fields by AI units in practice (source says legal; AI target choice not read).
- Culture-claiming fields against space cities' culture and Realistic Culture Spread.
- Whether a bonus produced in space reaches a city's trade network (E6 option 5).
- Whether `P2K_Multimaps_Test` is a loaded module (left out of the unit census; it duplicates the two P2K workers).
- Five History tabs at 1024 wide (picture).
- The dead status of `UNIT_COSMIC_WORKER` / `UNIT_INTERSTELLAR_WORKER` (TECH_PHASING is not `bDisable`d; their
  starport prerequisites belong to the removed interstellar content) - census C1.
