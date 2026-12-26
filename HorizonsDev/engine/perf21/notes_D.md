# perf21 D: automated workers looking for a city to improve

Items: `items_D.py`. D1 is bit 8 of `HZ_PERF21_OFF` and D2 is bit 2048. Both change `CvUnitAI.cpp` only. There is no header change, no data member, no save change, no virtual function and no random number. The self-test applied both items to a scratch copy (`C:\Users\jeffr\HorizonsStore\engine\perf21_scratch_D\Sources\CvUnitAI.cpp`): `--check` passed, the real run passed, and a second `--check` reported "applied already".

**Compiler check passed.** The scratch was rebuilt as a complete copy of the `c2cbuild21` sources, with `items_A.py` (A0, A1) applied first and then D1 and D2. `perf21/syntaxcheck.sh` on `CvUnitAI.cpp` (VC++ 2003, `/Zs`) printed "OK CvUnitAI.cpp (120 s) warnings: 0". No extra force-includes were needed. Both D anchors sit in `AI_nextCityToImprove` and `AI_bestCityBuild` (D1's helper struct goes directly above `AI_nextCityToImprove`), away from the animal-AI functions that perf21-C patches. Line numbers below refer to the unpatched `c2cbuild21` `CvUnitAI.cpp`.

## What one worker does (AI and automated human worker alike)

`AI_workerMove` (2425) calls `AI_nextCityToImprove` at most once per update (2626 or 2642). That happens only after `AI_improveCity`, `AI_improveLocalPlot` and `ImproveBonus` have found nothing.

`AI_nextCityToImprove` (21350) walks all of the owner's cities except the worker's own city. For each city:

1. **City value.** It computes `v = (100*max(0,need-have) + 10*need) * (need+1) / (have+1)`. A city with `v <= 0`, which means `need == 0`, is skipped.
2. **`AI_bestCityBuild` (1484) runs for every city with `need > 0`.** It runs up to three kinds of path search, all with `flags 0` and no turn limit:
   - **Works-slot search** (1529): only when the city has a cached map work. The search checks reachability only.
   - **Pass 1** (1550-1645): takes the plot with the highest cached build value, then runs one search (1622). The turn count is not a divisor here. It only decides `iMaxWorkers`: `t <= 1` gives `AI_calculatePlotWorkersNeeded`, no movement left gives 1, and a worker standing in a city gets +10. If the plot is already held by `>= iMaxWorkers` units, or the path fails, pass 2 runs.
   - **Pass 2**: one search per candidate plot whose value still beats the running best. Each search goes to `pBestPlot`, not to `pLoopPlot` (1587). This looks like an upstream bug (see "Rejected"). The resulting `t` is used as the divisor `value/(1+t)` and for `iMaxWorkers`.
3. **Second path search.** Only if `v*1000 (*2 for the capital) > iBestValue`, a second search runs to the returned plot with `iBasePathFlags`. The effective flags are SAFE_TERRITORY|IGNORE_DANGER for the AI and SAFE_TERRITORY|OUR_TERRITORY for a human. Its `t` divides the value: `v' = v/(t+1)`. The city wins if `v' > iBestValue`.

**Why this is slow.**
- The city value never depends on `AI_bestCityBuild`, yet `AI_bestCityBuild` (at least one full search) runs for every needy city before the bound is checked.
- The second search already has the bound. It costs 0.5 % in `prof_p14_c2932_p0` against 5.4 % for the searches inside `AI_bestCityBuild`. So most `AI_bestCityBuild` calls belong to cities that could not have won anyway.
- Each city also switches the path flags (0, then the base flags, then 0 ...). `CvPathGenerator::generatePath` (845-904) then sees a "different group". It throws away its search tree and bumps `CvPlot::NextCachePathEpoch()`, which kills the per-plot path-validity cache. So every city's first `flags 0` search starts from nothing.

**`AI_getAnyPlotDanger` in the path search.**
- It is reached through `ContextFreeNewPathValidFunc` (GameCoreUtils 3262-3296) and `pathValidInternal` (1695). That happens only for turn-ending nodes and only without MOVE_IGNORE_DANGER. In practice that means:
  - every `flags 0` search inside `AI_bestCityBuild` (AI and human), and
  - the human's second search.
- The `plotDangerCache` LRU belongs to `AI_getPlotDanger` and is not used here. The per-plot caches on `CvPlot` are used.
- **Finding (not patched):** the "safe" half of that per-plot cache can never be filled.
  - `CvPlayerAI.cpp:3520` and `:3591` store the range only `if (iRange < getActivePlayerSafeRangeCache())`.
  - The cache is reset to -1 (CvPlot 5551, 13347, every turn via `invalidateActivePlayerPlotCache`), and `4 < -1` is never true.
  - So the `NoDangerHit` branch (3404) is dead. Every safe plot does the full 9x9 scan every time. Only the "has danger" half of the cache works.
  - This is about 1.6 % of 2.1 % inside the worker searches in `prof_p14_h2932_own`. See "Rejected / for the owner".

## D1: `AI_nextCityToImprove` takes the best city value first

**What it does.**
- Computes every city's undivided value `V` (the same expression, the same int arithmetic, the same `*1000` and `*2`).
- Sorts the cities by `V` descending, then by their position in the original walk.
- Runs `AI_bestCityBuild` and the second search city by city. It stops at the first city with `V < best`, or with `V == best` and a later walk index than the current best.

**Why the winner is the same.**
- `V/(t+1) <= V` because `t >= 0`.
- The original keeps the first city, in walk order, with the strictly highest `V/(t+1) > 0`. D1 keeps the maximum `V/(t+1)` with the lowest walk index (`v > best`, or `v == best > 0` with a lower index).
- A city that D1 never evaluates has `V < best` (cannot reach it), or `V == best` with a higher index (cannot tie-win).
- The per-city results (plot, build, works-slot flag, path result) come from the same calls with the same arguments. Nothing between them changes game state: no mission is pushed, `getNumWorkers` and `AI_getWorkersNeeded` are plain getters, and `AI_plotTargetMissionAIs` is a cache.
- A value that overflows to `<= 0` is left out. The original could never pick it either.

## D2: `AI_bestCityBuild` skips path searches no result could use

**What it does.** Both passes accept a plot only if `held < iMaxWorkers`, where `held = AI_plotTargetMissionAIs(plot, MISSIONAI_BUILD, own group)`. Whatever the path says, `iMaxWorkers` is 1 or `AI_calculatePlotWorkersNeeded(plot, build)` (which is `>= 1`), plus 10 only when `pUnit` stands in a city. The bound is therefore `UB = calc + (in city ? 10 : 0)`.
- **(a) Before the passes.** If every plot that could be a candidate has `held >= UB`, the passes and all their searches are skipped. "Could be a candidate" means: best build is not NO_BUILD, value > 0, worked by this city, not `pIgnorePlot`. This is a superset of the passes' own filters, so the test is safe. The works-slot fallback after the passes still applies.
- **(b) In pass 2.** A candidate with `held >= UB` is skipped before its path search. The original would have searched and then rejected it on the count.

**Cost and cases.** The extra checks are map look-ups. The loop in (a) stops at the first open plot. D2 also applies to `AI_improveCity` and to the interface's recommendation circles (`pUnit == NULL`: no +10). Both cases keep the same answer.

## Identical or spirit-only?

**Decision rule:** identical. Each item only skips path searches whose results could not change the chosen plot or build.

**Outcome:** strictly speaking spirit-only, by the owner's rule ("cutting path searches is never result-neutral"). There are two reasons:
1. **Search tree reuse.** `CvPathGenerator` reuses its search tree between searches with the same flags, group, start plot and turn. For targets more than 8 steps away it stops optimising early (`iOptimizationLimit`, 1185-1194). A different chain of earlier searches can therefore return an equal-cost path with a different turn count. That changes `t`, and so `iMaxWorkers` or the divisor, in rare cases.
2. **Danger cache timing.** Path searches fill the per-turn danger caches as a side effect, in particular "has danger" and border danger. Units that path later in the same turn can see an answer computed at a different moment.

No random-number call is involved: the path code, `AI_bestCityBuild` and `AI_calculatePlotWorkersNeeded` have none.

## What to compare in a test game

Use one save, one turn each way: `HZ_PERF21_OFF = 8|2048` (old) against `0` (new). Then:
- **Each automated worker's mission plot and build.** Expect the same for nearly all workers. A few differences from the search history are allowed.
- **The `HzMapWorkAI.log` SLOT lines.** Set `HZ_MAPWORK_AI_LOG=1`; they should be unchanged.

Over 10-20 turns, compare:
- improvements and routes finished per turn;
- workers ending the turn with no mission, or sitting idle in cities;
- the number of `MISSIONAI_BUILD` groups;
- several workers piling onto one plot, which would mean D2's bound is wrong;
- the profile: `AI_bestCityBuild` call count and inclusive time, and `CvPathGenerator::generatePath` under `AI_workerMove`.

A regression would show as fewer builds per turn or more idle workers, with old and new paths diverging on the first turn for many workers rather than a few.

## Expected saving

- **Measured cost today.** The searches inside `AI_bestCityBuild` take 5.4 % of `prof_p14_c2932_p0`. The second search, which already uses the bound, takes 0.5 %. `AI_bestCityBuild` takes 2.5 % of `prof_p14_h2932_own`. In real time that is roughly 1-2 s of a 15 s turn.
- **D1 estimate.** D1 should remove most `AI_bestCityBuild` calls, about 60-85 %. That is about 0.7-1.5 s per turn, plus the same proportional share in the AI players' turns. The danger scans inside those searches go away with them.
- **When D1 saves nothing.** If no city has a winnable plot at all, every city still has to be asked.
- **D2 estimate.** D2 covers part of that case: cities whose open plots are all held by other workers. It also trims pass 2. Its gain is small and depends on the game, probably 0-0.2 s. It is cheap and exact, so it is included.
- These are estimates from the profile shape; no build or measurement was possible here.

## Risks

- **C++03.** Every inserted line is C++03 and was checked against the headers: `AI_calculatePlotWorkersNeeded` (`CvUnitAI.h` 365, const), `AI_plotTargetMissionAIs` (`CvPlayerAI.h` 288, const), `CvPlot::getWorkingCity` const, `CvPlayer::getNumCities`, and `MAX_INT`.
- **Sorting.** The comparator struct and function live in a file-level anonymous namespace, the same pattern as `HzTourCandidate`/`hzTourBefore` at 15079, which already compiles. `std::sort` comes from `<algorithm>` (`CvGameCoreDLL.h` 133). The keys are unique, so the order is a strict total order and sort stability does not matter.
- **Switch-off behaviour.** With D1 switched off, the original walk runs unchanged inside an `else { }`. With D2 switched off, `bHzAnyOpen` stays true and pass 2's extra block is skipped.
- **Statics.** No file-static state survives a call, so nothing can be read stale after a load.
- **Debug-only.** D2 calls `AI_calculatePlotWorkersNeeded` more often than before. That function raises `FErrorMsg` for a unit with `workRate <= 0`; this is debug-only and no such unit reaches a build mission.

## Rejected, and things for the owner

- **Capping the second search with `iMaxTurns` derived from the bound.** Spirit-only: a capped search can return a different path than the cheapest-cost one. That search is only 0.5 %.
- **Step-distance lower bound on turns.** Railroads make `t = 0` possible anywhere, and there is no safe bound on movement per turn.
- **Sharing results across workers.** The search tree is tied to group, start plot and flags. Plots get claimed between workers, and units move between their updates.
- **One flag set for both searches, to keep the tree.** Changes behaviour: flag 0 ignores territory and checks danger.
- **A danger memo for one `AI_nextCityToImprove` call.** Exact, because nothing moves during the call. But it needs a hook in `pathValidInternal`, which every path search uses, and after D1 it would save perhaps 0.2 %.
- **Pass 2 searching `pBestPlot` instead of `pLoopPlot` (1587).** Looks like an upstream bug: each candidate is valued with the turn count of the previous best plot. It is not fixed, because fixing it is a behaviour change, not a performance item. The owner may want it as a separate AI fix.
- **The dead "safe" danger cache (`CvPlayerAI.cpp` 3520, 3591: `<` should be `>`).** Probably the biggest single waste in this area, but not patched. It is global: every unit, every AI decision, and `AI_getPlotDanger` (3614) reads the same field. Turning it on would freeze a "safe" answer for the rest of a player's turn even after scouts reveal enemies. The "has danger" answer is already frozen the same way. If wanted, it should be its own item with its own bench, because it changes AI danger answers within a turn.
