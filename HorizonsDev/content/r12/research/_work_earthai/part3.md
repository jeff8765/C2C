---------------------------------------------------------------------------------------------------------------------------

## What I would build

Everything below rides on engine `rebuilt15` (Act I). Line counts are estimates from the code read; "AI patch" items
change AI results by design (no replay parity needed, DECISIONS_R12 section 3).

**B1. Map-work valuation hook (C++, ~200 lines, files `CvCityAI.cpp`, `CvPlot.cpp/.h`, `CvGlobals` or a static table).**
- Precompute after XML load (house pattern `isBonusPlacingBuild`, `CvPlot.cpp:3237`): `isMapWorkBuild(eBuild)` = has
  `TerrainChange`, `FeatureChange`, or Act I's channel / plot-type tag; `isMapWorkPlaceholder(eImprovement)` = the
  improvement of such a build. ~30 lines.
- `CvPlot::getMapWorkYieldDelta(BuildTypes, PlayerTypes, int aiDelta[NUM_YIELD_TYPES], CvPlot* pQ)` - the forecast of
  2.3.1 for one affected plot: terrain / feature swap (~25 lines, reuse the terms of `recalculateBaseYield`
  `:9375-9413`), first river crossing + irrigation (~35 lines, uses `ENGINE_MAP_EARTH`'s `findChannelEdge` read-only),
  plot-type change (~30 lines: water yields out, target land nature + the forecast improvement in).
- In `AI_findBestImprovementForPlot` (`CvCityAI.cpp:10169`): `continue` for placeholders in the improvement loop (1 line);
  a second loop over the map-work builds legal on the plot: sum the deltas over the affected plots of this city, value with
  the city's `OutputRatios`, apply H, the build-time divisor and the vetoes, compete with the improvement winner under the
  same `>=` rule (~60 lines). Loop guard Phi: **no XML needed** - Phi(terrain) = the sum of the terrain's base yields
  (static info data): Grass 2, Plains 2, Lush 3, Rocky 2, Scrub 1, Taiga 1, Tundra / Permafrost / Ice / Desert / Dunes /
  Salt Flats / Barren 0, Badland / Jagged 1, Muddy / Marsh 2 (food + production + commerce of `terrains.tsv`), Martian
  terrains 2, Green Mars 3. The AI takes a terrain work only if Phi rises: every live cycle is cut (Grass <-> Plains,
  Plains <-> Rocky, Lush -> Plains), the useful steps stay (Grass / Muddy -> Lush, Scrub / Taiga -> Plains, Tundra ->
  Taiga, Desert -> Scrub, Barren / Jagged -> Rocky, Mars -> Green Mars). Features the same with the feature's yield sum.
  Zero-gain chain steps (Ice -> Permafrost -> Tundra, Dunes -> Desert) are left to the human. ~15 lines.
- Vetoes of 2.3.1 (c): ~40 lines. `BuildsAnyImprovement` + map works (2 lines). `AI_betterPlotBuild` exclusion (2 lines).
- Risks: (1) more work found -> more worker path searches (round 10 risk 1); (2) a forecast that differs from what the
  completion does (keep one function for both where possible: the channel edge choice, the target terrain); (3) the
  AI digging where the human would not (only the AI's own land; automation default off for the human).
- Cheapest probe (P1): a bench scenario on a NEW small map (no save needed): one AI civ given Weather Control / Ecology /
  the channel tech, plains-grass-desert bands, 40 turns of autoplay; a Python `BeginGameTurn` logger diffs the terrain /
  feature / river arrays per turn. Pass: terraforms happen only where Phi rises, no plot changes twice in the same
  direction pair, no downgrade, channels appear next to farms that then become irrigated; zero `PythonErr.log` lines.

**B2. Water works by sea workers (C++, ~50 lines + `ENGINE_MAP_EARTH`'s plot-type change).**
- Deferred land / water flip: `changeBuildProgress` records "flip pending" instead of calling the plot-type change;
  `CvUnit::build` applies it as its last statement (after the Python event) and calls `verifyUnitValidPlot()`; the
  plot-type change gets a "keep units" path (no unit kill in `erase()`; bonus / improvement / feature handling as the
  EARTH paper designs it). ~30 lines here, the rest is EARTH's.
- `AI_improveLocalPlot` sea fix (`CvUnitAI.cpp:20842`: working city, owner check; only for the sea call `:6793` via a
  parameter) ~10 lines; it lets AI work boats read the city cache, i.e. B1's values for water plots.
- Risk: a crash if any path still erases units under a running build (Python `setTerrainType` from a turn hook is safe:
  no build on the stack). Cheapest probe (P3): on `rebuilt14`, in a COPY of a test game, Python
  `plot.setTerrainType(<land terrain>, True, True)` on a coast plot holding a work boat -> expect the boat to be killed
  silently (proves the erase path without needing a crash); on `rebuilt15` the real polder build by a work boat ->
  the boat must end on the nearest water plot, the plot becomes land, `bench.log` clean.

**B3. Human automation guard (Python, ~30 lines in the Act I Python module).**
- On `GameStart` / first `OnLoad` (flag via `SdToolKit.sdSetGlobal("Horizons", ...)`): for each human player and each
  Act-I map-work build, `setAutomatedCanBuild(iBuild, False)`; text line in the build's pedia: "Automated workers skip
  this work unless enabled in Options > Automations". No engine change. Also (C++, 3 lines) treat map works that erase
  or replace an improvement as unsafe in `groupBuild` under "leave old improvements" whatever their pillage link.
- Probe (P2): same bench map, human civ with automated workers: zero map works with the default; after switching one
  build on, only positive-value works.

**B4. Sol greening as a paced Python process, not a worker job (Python ~150 lines + XML).**
- Stage features on Mars / Moon (and features only on Venus and the ice moons): 2-3 module features per body
  (`TerrainBooleans` = that body's terrains + the green terrain, yields per stage, `iAppearance -1`, no `_PLATY_`, no
  `bNoImprovement`, `iGrowth 0` - Python spreads them), advanced plot by plot from a `BeginGameTurn` hook started by
  world projects / wonders; the last stage switches the terrain to GREEN_MARS / GREEN_MOON (so round 8's 9
  improvements, 11 buildings and the Garden victory see it). Skip city plots, natural-wonder plots, plots whose bonus
  needs the old terrain; keep one Rille and one Mare plot per lunar city that needs them (1.4).
- Budget: ~20 terrain + ~50 feature changes per turn map-wide until measured (1.6).
- AI: the stage projects carry a small real effect so `AI_projectValue` is not 0 (2.3.3).
- Risks: (1) a new TERRAIN type is the round-8 save trap - this design adds none; (2) `HzCrescendo._greenCounts` - none,
  as long as no new Martian terrain is added; (3) turn time of the process; (4) look of the green terrain (Earth
  grassland texture on Mars) - picture session.
- Cheapest probe (P5): on a COPY of the player's Giant save in the bench, a 20-turn run of the process on Mars with
  logging of turn time (mirrored on / off, back to back, memory `c2c-performance-findings`) and one picture of a
  greened Martian city.

**B5. Housekeeping before any engine work (no code):** recreate a durable `rebuilt14` source tree from the recipes in
`HZ\engine\dll\rebuilt*\RECIPE.txt` and diff it against S14 (the only copy today lives in another session's scratchpad),
and correct `AGENT_RULES_R12.md`'s statement that `HZ\engine\c2c\Sources` is the running engine's source.

Total for the AI side of Act I: ~280 C++ lines (B1 200, B2 50 + EARTH's flip, B3 3), ~180 Python lines (B3, B4), XML only
for the new content. Probe order: P3 (rebuilt14, Python only, cheapest), then P1 / P2 on the first rebuilt15 build,
P5 with the Sol content.

---------------------------------------------------------------------------------------------------------------------------

## UNVERIFIED

- That S14 is byte-for-byte the source of the installed `rebuilt14` DLL: inferred from build logs, recipes and two marker
  strings (round-10 layer code and the rebuilt14 trait calls present, rebuilt12's stranded memory absent); not rebuilt
  and compared.
- That the AI never picks a live terraform / planting build in a real game: read from the valuation and the candidate
  counts of `compet.py` (a static approximation of `canHaveImprovement`: terrain lists only, no hills / fresh water /
  bonus / feature rules); no game log was searched for such builds.
- The use-after-free in 2.4: code reading; the exact symptom (crash, silent corruption, or survival) was not observed.
  Probe P3 / B2.
- Whether module FEATURE types are tolerated in a save when the module is later removed (terrains are not, round 8):
  not re-read in `CvPlot::read`.
- Cost of `updatePlotGroup` per terrain change with the running game's player count, of `RebuildPlot` for on-screen
  plots, and of path-cache invalidation through the movement hash: not measured.
- The Eden Project's behaviour in a running game (thousands of `setTerrainType` calls in one turn): read, not run.
- Snail = 600 percent game speed (taken from round 8); the native feature spread figures depend on it.
- `jumpToNearestValidPlot` for a sea worker on a one-plot lake that becomes land: it kills the unit when no valid plot is
  found anywhere (`CvUnit.cpp:6359-6363`); whether a reachable plot "in another area" counts was not traced.
- Whether a sparse merge entry on `BuildInfo` keeps all tags (needed only if Act I overrides live builds by merge; B1
  avoids it by deriving Phi from terrain yields).
- How the exe draws a terraformed Martian plot (Earth grassland texture) and feature models on space terrain: exe
  behaviour, needs a picture session.
- The automation-off default: `CyPlayer.setAutomatedCanBuild` is used by `PY\Afforess\AutomatedSettings.py:45`; its
  effect on a running game's saved array (`CvPlayer.cpp:18703`) after the call was not traced further.
