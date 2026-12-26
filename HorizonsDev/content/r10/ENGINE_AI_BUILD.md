# Round 10 "Strata" - step 10: the AI part, build rebuilt8-e2ai (agent r10-eng-core1, 2026-11-16)

Nothing under `<mod>\Assets`, `HZ\engine`, `HZ\bench`, `HZ\tools`, `HZ\final`, `HZ\catalog` was written; no game, no bench.
Line numbers are of the build copy (`scratchpad\c2cbuild8core\Sources`, 7g + core1 + core2) unless marked canonical.
Design: `R10\ENGINE_MAP_AI.md` (written before the core; its function names are replaced by the core's: its
`isBuildAdditive` is now a real CvPlot function, its "Layers L" are `getImprovementInLayer`, its `getYieldsAfterBuild` is
`getKeptLayerYieldChange` + core2's `getYieldWithBuild`).

## 0. Result

| item | state |
|---|---|
| patch | `R10\engine\apply_patches8ai.py`: 32 patches in 12 files (29 anchored pairs + 3 region patches), `--check`, `--src=`; on top of rebuilt7g + core1 + core2 |
| core1 / core2 | NOT changed: `rebuilt8-e1` and `rebuilt8-e2` and their game tests are unaffected |
| composition | applied in both orders with `apply_patches8gfx.py` and, separately, with `apply_patches8probe.py`, on fresh copies of 7g + core1 + core2: no refused anchor, the two trees of each pair byte-identical |
| build | BUILT: incremental in `scratchpad\c2cbuild8core`, start 19:58, end 20:47:51, `exit=0` (63 objects 12 m 10 s CPU, link 44 m 44 s) |
| DLL | `R10\engine\dll\rebuilt8-e2ai\CvGameCoreDLL.dll` 10,379,264 bytes, sha1 e2f9d68fbc583a83d36e3b87b2a70f029de9046b; PDB 82,971,648 bytes, sha1 5448145be38d; `sha1.txt`, `build8.sh`, log beside them |
| binary check | `pecompare.py` against rebuilt7g and rebuilt8-e2: "compatible at the interface level" |
| scenarios | `R10\engine\ai\strata_ai_tests.py` (modes `cityai`, `usage`); commands in section 7; NOT run |

## 1. What the patch does (ENGINE_MAP_AI section B, rulings of decision 11)

- **B.0 / B.1.1 / Q1** `CvCityAI::AI_findBestImprovementForPlot` (one best build per plot, kept): every candidate is
  valued as nature + candidate + EVERY LAYER IT DOES NOT REPLACE (the layer comes from core2's `canPlaceInLayer`: the
  primary for a primary candidate, its family member or a free place for a complementary one), with the bonus counted
  as connected when the candidate or a kept layer trades it; minus the current value (which now exists for a tile with
  only complementary layers too). So a turbine on a worked farm is worth exactly what the turbine adds, and a better
  primary keeps counting the complementary ones it keeps. The "already there" stabiliser covers every layer, and so
  does `CvWorkerService::GetFastestBuildForImprovementType`'s "current improvement".
- **Q2** a primary candidate whose build would destroy a complementary (core2 rule G1) is never chosen
  (`CvPlot::isBuildDestroyingComplementary`), and `CvSelectionGroup::groupBuild` refuses such a build for any
  AI-controlled group (AI players and automated human units; a human's own build still may - G1). Also in the sea
  bonus routine.
- **B.1.3 / B.1.5** `ShouldImproveCity`, `AI_updateWorkersNeededHere` (counts the plot as unimproved-worked),
  `AI_totalBestBuildValue`: a worked plot whose best build is ADDITIVE (`CvPlot::isBuildAdditive`: an untagged type is
  never additive; a tagged type with the option on is additive if it fills an empty complementary place, has no family
  member on the tile, the tile has room and decision 11 Q4 does not forbid it) counts like an unimproved one, so cities
  ask for workers and the early `AI_improveCity` call finds layer work.
- **B.1.6** `CvWorkerService::ImproveBonus` (land, outside city work): an improved plot whose resource no layer provides
  may get an additive provider; on such a plot only additive providers are considered.
- **B.4 / Q3** "Workers leave old improvements": a build is safe if it is additive - `AI_bestCityBuild`,
  `AI_irrigateTerritory` (a complementary irrigation carrier beside a primary that carries none), `AI_totalBestBuildValue`,
  `groupBuild`. A build over a family member is not additive, so it counts as replacing and stays forbidden.
- **B.5** the three inline "yields after the build" forecasts (`AI_getGoodTileCount`, `AI_countWorkedPoorTiles`,
  `AI_getYieldMultipliers`) add `CvPlot::getKeptLayerYieldChange(eBuild, ...)`, the same kept-layer rule as core2's
  `getYieldWithBuild` (which feeds `AI_getPlotMagicValue` and `AI_updateWorkersNeededHere`). `AI_plotValue`: the
  complementary layers' final-upgrade gain is blended on top of the primary's with the same 40/60 rule, and their
  discovery (+35) and upgrade (+200 - turns left) terms are added.
- **B.6** `AI_getImprovementValue` (the primary's upgrade choice): neither the x50 nor the "return 0" bonus rule fires
  while a complementary layer keeps the bonus. Watchtowers: nothing (Q8; they stay military structures, skipped).
- **B.7** `AI_pillageValue`: with remembered complementary layers the value is that of the layer a pillage hits first
  (`CvPlot::getRevealedPillageTargetLayer`: newest remembered complementary): its yields, pillage gold and - only if no
  other remembered layer connects it - the bonus term; plus a third of the yield value of the layers behind it.
- **C.4 savings** 1: the plot's best route is asked once per plot in the candidate loop, lazily at the point where
  the old code first asked it, and passed to `CvPlot::calculateImprovementYieldChangeForRoute` (the same statements as
  the `bOptimal == false` branch of `calculateImprovementYieldChange`) - instead of 3 `getBestRoute` calls per legal
  candidate. 2: `AI_irrigateTerritory` and `AI_improveBonus` loop over precomputed build lists (builds with an
  improvement / with an irrigation-carrying improvement, ascending, built once). 3: the standing layers' yields are
  computed once per plot.
- Python for the tests: `CyPlot.isBuildAdditive`, `isBuildDestroyingComplementary`; `CyCity.AI_getBestBuild(i)`,
  `AI_getBestBuildValue(i)`, `AI_getWorkersNeeded()`.

## 2. The invariant (option off, or option on with nothing tagged)

No new code draws a random number, starts a path search, or changes the order of candidates, path searches or ties.
Every layer branch is behind `CvPlot::hasComplementaryImprovement()` (a short compare), behind
`CvPlot::isComplementaryPlacement(e)` (the improvement's flag; the option is read only for a tagged type), behind
`isBuildAdditive` / `isBuildDestroyingComplementary` (false without tags or layers), or behind the revealed-memory array.

## 3. Sites where the old path is not literally the old code (same decision by construction, READ)

| site | old | new | why identical without layers / tags |
|---|---|---|---|
| `AI_findBestImprovementForPlot` candidate yields | `calculateImprovementYieldChange(e, y, owner, false, true)` (each call asks `CvPlayer::getBestRoute(plot)`) | `calculateImprovementYieldChangeForRoute(e, y, owner, eHzRoute)`, `eHzRoute = getBestRouteForYields(owner)` asked once, just before the first candidate's yields | same statements; `getBestRoute`'s answer for one plot is constant within the loop: its only state, the player's `m_eBestRoute` cache (CvPlayer.cpp 7778-7781), is set at the first call, which happens at the same moment as before, and nothing in the candidate filters (`canBuildImprovement`, `GetFastestBuildForImprovementType` -> `CvPlayer::canBuild` -> `CvPlot::canBuild`) calls `getBestRoute` (grep of every caller: CvGameCoreUtils 2442 / 3574 pathing, CvPlayerAI 4917 / 9361, CvPlot `updateCityRoute`, CvUnitAI `AI_routeTerritory`, CyPlayer) |
| same, current value | `currentImprovement != NO` | `... \|\| hasComplementaryImprovement()` | second term false |
| same, bonus flag, stabiliser | `trades(candidate)`; `new == current` | `\|\| bHzKeptConnects`; `\|\| hasComp && hasImprovement(new)` | added terms false |
| `GetFastestBuildForImprovementType` | `improvementType == current` | `\|\| hasComp && hasImprovement(type)` | false |
| `AI_irrigateTerritory`, `AI_improveBonus` (sea) | loop over all build infos with an improvement filter | loop over the precomputed ascending list of exactly those builds (saving 2) | same builds, same order, `canBuild` called for the same builds; `bHzAdditiveWells` false; Q2 guard true |
| `ShouldImproveCity`, `AI_bestCityBuild`, `AI_totalBestBuildValue`, `AI_updateWorkersNeededHere`, `groupBuild` | "unimproved (or ruins)" | `\|\| isBuildAdditive(best build)`; groupBuild also the Q2 refusal | the added term is evaluated only where the old test was false and is itself false; `AI_getBestBuild` / `AI_getBestBuildValue` are pure getters (CvCityAI.cpp 7180-7184, 7901-7906) |
| `ImproveBonus` | `improved -> continue` | `improved && !hzAdditiveProviderPossible -> continue`; providers: `&& (unimproved \|\| additive)` | the helper reads flags only and is false; the provider condition is true on the unimproved plots that remain |
| the three forecasts | nature + candidate | `+ getKeptLayerYieldChange(...)` | returns 0 without layers and tags |
| `AI_getImprovementValue` | bonus rules | `&& !bHzOtherLayerTrades` | false |
| `AI_plotValue` | - | two blocks behind `hasComplementaryImprovement()` | skipped |
| `AI_pillageValue` | revealed primary | `getRevealedPillageTargetLayer > 0` branch first | returns 0 / -1 without remembered layers, so the old code runs |

## 4. Deviations and own decisions

- Not in this patch (rulings): the sea-worker local-plot fix (Q5, a separate labelled patch after parity); the AI's
  bonus view `getVisibleBonusState` (Q6); AI watchtowers (Q8). The dead land `AI_improveLocalPlot` keeps its
  safe-automation test (it never pushes a mission; changing it would change nothing).
- B.1.6 for the SEA bonus routine `AI_improveBonus`: only the Q2 guard and saving 2; no additive providers at sea (no
  tagged water type provides a resource in `LAYERS_R10.tsv`).
- Complementary upgrades keep core2's AI choice (main upgrade, else the first valid alternative): `AI_getImprovementValue`
  values whole tiles for the primary and was not extended to a per-layer choice.
- `AI_plotValue`: the complementary layers' upgrade gain is a second blend on top of the primary's (the paper's
  "sum of deltas, one blend" would have changed the primary path's arithmetic for every layered tile in a less
  readable way; with no layer the old single blend runs).
- Human side (paper D, screens): `CvUnit::isActionRecommended` (the highlighted build buttons) and
  `CvGame::updateColoredPlots` (plot circles) are not layer-aware yet. For the text batch (coordinator, E2 D2): a
  primary UPGRADE that would destroy a conflicting complementary waits - the hover should say why
  (`canUpgradeImprovementInLayer` refusal).
- Lower-priority AI readers left on the primary (paper B.7 end): `CvTeamAI::AI_mapTradeVal`, `AI_InfiltratorMove`,
  `AI_RbombardPlot`, nuke values, `CvPlayerAI` espionage destroy-improvement value.
- Python port still owed by content (paper summary 6): `CvGameUtils.doPillageGold` reads `getImprovementType()`; on a
  tile with only complementary layers that is `getImprovementInfo(-1)` - a Python error on every such pillage until it
  reads `getPillageImprovementType()`. This is now reachable (core2's `canPillage` accepts such tiles).

## 5. Build

`dll\rebuilt8-e2ai\build8.sh` (copy of the e2 script, tag `8e2ai`, FBuild -j6, deploy step not run) in the E1 copy, which holds 7g + core1 + core2 + this patch. First attempt compiled clean: only the pre-existing `CvPlayer.cpp(7228) C4244` (canonical 7226) and `LNK4089`, the warning set of every full build.

## 6. Binary check (no game)

| comparison | .text (virtual) | exports | imports | result |
|---|---|---|---|---|
| rebuilt7g vs rebuilt8-e2ai | 7,765,050 -> 7,808,746 | 1302 = 1302, none missing or new, ordinals equal | the same 10 DLLs, the same function counts (boost_python 59, python24 34, msvcp71 152, msvcr71 76, kernel32 52 ...) | compatible at the interface level |
| rebuilt8-e2 vs rebuilt8-e2ai | 7,803,066 -> 7,808,746 | identical | identical | compatible at the interface level |

No export, import, virtual function or data member added by this patch (CvPlot, CyPlot, CyCity gain functions only).

## 7. Game tests - PREPARED, NOT RUN

Staging (coordinator, game closed): `R10\engine\dll\rebuilt8-e2ai\CvGameCoreDLL.dll` + `.pdb` to
`HZ\engine\dll\rebuilt8-e2ai\` and the name into `KNOWS_AUTOMATE_PERFORM` (dllswap.py line 83). For the layer tests
install core1's three XML files and core2's two (ENGINE_CORE2_BUILD.md section 5). `bench.py status` first; one game.
`<SAVE>` = a COPY of a big late save (bench fact, decision 21: saves are loaded through `ctl:loadfile=`, which `ab.py`
and `parity8.py` do).

| test (paper E) | command | pass |
|---|---|---|
| E11 option-off parity, untagged XML | `python <R10>\engine\core1\parity8.py rebuilt8-e2ai <SAVE> ref=rebuilt7g tag=eai_a` | ALL PASS |
| E11b option on, untagged (core1 XML only) | `... parity8.py rebuilt8-e2ai <SAVE> ref=rebuilt7g steps=det1,det2 tag=eai_b` | det1 / det2 PASS |
| E1 / E3 / E4 / E5 / E7 / E10 city AI, safe automation OFF | `python HZ\engine\dllswap.py use rebuilt8-e2ai`, then `python HZ\bench\bench.py run eai_city timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL Era=C2C_ERA_INDUSTRIAL turns=35 ctl:scenario=<R10>\engine\ai\strata_ai_tests.py ctl:scn_mode=cityai ctl:scn_safe=0 ctl:scn_turns=30` | `EAI SUMMARY ... fail 0`: `EAI OK E1 complementaries-added`, `EAI OK E1-Q2 never-removed-for-a-primary`, no `E1-Q2 best-build-destroys` line, `EAI OK E4 no-conflicting-tile`, `EAI OK E10 no-oscillation`, `EAI OK VALID map-validator`; the `EAI additive best build` lines show additive best builds on worked farms / mines from turn 1; E3: the "primaries replaced" count is information; E7: "wells beside a primary" information |
| E2 the same with "leave old improvements" ON | same with `ctl:scn_safe=1 ...` and run name `eai_city_safe` | as above plus `EAI OK E2 safe-automation-replaces-no-primary` |
| E12a worker speed, option off (old save) | `python HZ\bench\series.py eai_speed <SAVE> minidle=600 rebuilt7g rebuilt8-e2ai rebuilt8-e2ai rebuilt7g` | the two rebuilt8-e2ai timings within the noise of the two rebuilt7g ones (perf notes metric: AI players + the human's empire turn) |
| E12b fixed-seed new game, option on: speed and "does the AI use it" | `dllswap.py use rebuilt7g`, `bench.py run eai_new_7g timeout=5400 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL maprandseed=777 syncrandseed=31337 turns=100 ctl:fingerprint=1`; then `dllswap.py use rebuilt8-e2ai`, the same as `eai_new_8` plus `ctl:scenario=<R10>\engine\ai\strata_ai_tests.py ctl:scn_mode=usage ctl:scn_turns=100 ctl:scn_every=10` | speed: the T lines (seconds per turn) of `eai_new_8` against `eai_new_7g` reported (by design not equal); use: `EAI USE T ...: N complementary improvements on AI land` rising above 0, per-player tile census lines |
| E8 pillage by AI units, E9 sea | not scripted: E8 needs a war (use a picture / autoplay run of a war save and grep `PythonErr.log` for `doPillageGold` after the Python port); E9 is the Q5 patch | - |

## 8. Open risks

- Nothing is game-tested. Main time risk (paper C.2 risk 1): more work found - every layered plot with a free place
  makes cities "need workers" again and adds path searches; E12b measures it.
- `getBestRoute` hoist: if some future change makes a candidate filter call `getBestRoute` for another plot while the
  player's cache is still empty, the hoist would stop being result-identical; E11 / det runs would show it.
- The AI's upgrade choice for complementary layers is simple (main upgrade first).
