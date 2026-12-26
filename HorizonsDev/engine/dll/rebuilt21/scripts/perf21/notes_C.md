# perf21 C - wild animals' AI_safety (item C1)

Source read: `C:\Users\jeffr\HorizonsStore\engine\c2cbuild21\Sources` (line numbers below are that tree's).
Patch: `perf21\items_C.py`, one item **C1**, switch bit **4** of `HZ_PERF21_OFF`. One file (CvUnitAI.cpp), no header,
no data member, no save change, no virtual, no exported signature. No C2 delivered (see "Rejected").

## What is slow and why

* `CvUnitAI::AI_animalMove` (CvUnitAI.cpp:1823) calls `AI_safety()` (iRange = 1) at 1862, **after** the danger test
  `exposedToDanger(plot(), 60, true)`, so only animals in danger get there. The danger test is not the problem.
* `AI_safety` (16310): `iSearchRange = AI_searchRange(1)` = `2 * (baseMoves + 1)` (25773-25789): 4 for a 1-move animal,
  6 for 2 moves, 8 for 3, 10 for 4. It builds a `CvReachablePlotSet` of that step radius (16324) and calls
  `AI_safetyEval` for every plot in it: up to 81 / 169 / 289 / 441 plots. If pass 0 finds nothing, pass 1 repeats with
  `MOVE_IGNORE_DANGER` (rare: the unit's own plot nearly always qualifies).
* `AI_safetyEval` (16224) runs `generatePath(plotX, flags, true, &iPathTurns, iRange)` (16231) for each plot that
  holds no visible enemy, before anything else; on failure it returns with no other effect.
* `iMaxTurns = 1` in the path generator means "the end node's turn <= 1", turn 0 being the current turn: a path may
  cross ONE turn end (CvPathGenerator.cpp:1263 expands only nodes of turn <= iMaxTurns, 1707 accepts only an end node of
  turn <= iMaxTurns; turns: root turn 0 with `movesLeft()`, a step from a node with 0 moves left is in the next turn,
  CvGameCoreUtils.cpp:2756-2813 for the moves left after a step). On plain terrain (step cost = MOVE_DENOMINATOR = 100)
  an animal therefore reaches radius `2 x moves`: 25 of 81 plots (1 move), 81 of 169 (2), 169 of 289 (3).
  **About 2/3 (1 move) to 2/5 (3 moves) of all searches are bound to fail.**
* A failing search is the expensive kind: with no end node found there is no cost bound to prune with, so it walks the
  whole two-turn region and its frontier (with the reused tree, every existing node is re-queued and its 8 edges
  re-checked: the `generatePath` self time, `NewPathCostFunc`, the edge-cost hash map, `plotDirection`, the heap
  operations at the top of the profile). A successful search near the unit finds its end quickly and prunes the rest.
  Profile: AI_animalMove 60 % of the phase, AI_safety 54 %, AI_safetyEval 50 %, generatePath 49 %.

## What C1 does

In `AI_safety`, for `isAnimal()` units (owner is an animal player), once per call, before pass 0:

1. **Flood** (`hzR21C1Flood`, file-static, in an anonymous namespace before `AI_safetyEval`): over the window
   `(2*iSearchRange+1)^2` around the unit, a label-correcting flood of the best `(turn, moves left)` state any path can
   have on each plot, with exactly the generator's turn rules (above), every step into a plot at its **floor cost**
   and **no validity test**:
   * floor (`hzR21C1MoveFloor`, mirrors CvPlot::movementCost, CvPlot.cpp:5205-5378): 1 if the plot has a route
     (the route branch 5274 needs a route on the target plot; anything >= 1 is possible there); otherwise 90 if the unit
     has a double move for the plot's feature, hills or terrain (5353-5365: `max(90, cost/2 or /4)`); otherwise
     MOVE_DENOMINATOR (terrain cost >= 1 after `getExtraMoveDiscount`, flat movement 100, domain branches 100 or
     maxMoves). Minimum over the group's units.
   * start: turn 0 with `max(group movesLeft, largest maxMoves)`; a new turn starts with the largest maxMoves of the
     group's units. Requires every unit's maxMoves >= MOVE_DENOMINATOR, else no proof.
   * Since every real step costs at least the floor and the real moves left are never above the flood's (the generator
     takes the minimum over the group's units, CvGameCoreUtils.cpp:2690-2813, also in its cached-cost branch), the
     flood's state on every plot of every real path is equal or better (lower turn, or same turn and more moves).
     A plot the flood does not reach within iRange turns cannot be the end of a successful path.
   * **Proof guard**: if any cell on the window's edge holds a state from which a path could still step on (turn <
     iRange, or moves left > 0), a path might leave the window and come back - no proof, `bHzC1 = false`, every plot is
     searched as today. Also no proof on a wrapping map narrower than the window + 2 (cells could alias).
2. **Skip**: in both candidate loops (reachable set, and the simultaneous-turns `rect` loop) a plot for which the flood
   proved "out of reach" is skipped instead of calling `AI_safetyEval` (which would have returned at its failing
   `generatePath`). Plots outside the window (should not occur) are searched.

The arrays are file-static `std::vector<int>`s refilled on every call and read only within the same `AI_safety` call
(nothing in AI_safetyEval / generatePath calls AI_safety), so nothing can be read stale; no game state, nothing to
clear on load. Switch: `if (!(GC.getHZ_PERF21_OFF() & 4))` - with the bit set `bHzC1` is false and the loops run
exactly the old code.

Offline check of the flood (Python replica of the C++ logic): plain terrain keeps radius 2 / 4 / 6 / 8 for 1-4 moves
and the proof holds; double-move terrain everywhere keeps the full window (correct: 90-cost steps give 2 steps per
move, the real reach is the whole window) and the proof holds; an isolated road beyond reach leaves the result
unchanged; a road within reach widens the kept area, or voids the proof when a path could exit along it.

## Identical or spirit-only

**Logically result-identical**: the same plots get `AI_safetyEval`, with the same values, in the same order, and the
same number of `getSorenRandNum` draws ("AI Safety" is drawn only after a successful search, 16275, and only failing
searches are removed). Exact residual differences:

* **Path-generator cache** (owner's point b): the generator keeps one tree per (group, origin, flags, turn)
  (CvPathGenerator.cpp:845-904) and reuses it across searches; tie-breaks (`isBetterPath`, 711-736, uses the search
  sequence number) and the best-terminal bookkeeping depend on which searches ran before. With fewer failing searches
  feeding the tree, a later search of the same unit in the same turn (the `MISSION_MOVE_TO` that carries out the safety
  move, or AI_heal / AI_patrol searches when AI_safety pushes nothing) can pick a different equal-cost route - for a
  two-turn move, a different plot where the first turn ends. In theory also a later success/fail when the generator's
  cheapest route is longer in turns than another one. Same spirit, rare, and from then on the RNG stream may differ.
* **Pathological stale cases** where the flood's bound may not hold: CvPlot::movementCost's own result cache is keyed
  by an XOR hash (a collision could return a lower cost than the floor); a feature removed / promotion lost within the
  same turn while the generator still holds a tree built before it. Both would at worst skip a plot the old code could
  have chosen. Not expected to be observable.

## Who gets it

Animals only (`isAnimal()`, the test the code base uses, CvUnit.cpp:12225: owner is an animal player), on purpose:
the logic would be identical for every caller of AI_safety, but (1) the profile shows the cost in the animal phase;
(2) the proof rests on a replica of movementCost's floor - keeping it to animals keeps the blast radius small if that
code ever changes; (3) other players' units stand among roads, where the proof mostly fails and the flood would only
add work. Subdued / tamed animals owned by normal players are not covered (owner not an animal player).

## Expected saving

Searches removed for an animal on plain terrain: ~70 % (1 move), ~52 % (2), ~42 % (3), ~34 % (4) by count - and they
are the costly failing ones. Animals with a double-move promotion on their surroundings, or with a reachable road,
get no reduction (flood overhead only: one pass over <= 441 cells with 3 small map lookups each).
Estimate: AI_safety's search time falls by roughly 60-75 %, i.e. about **0.8-1.0 s of the ~2.5 s animal phase per
turn** (5-7 % of the 15 s turn) on the Giant 188x164 test save. Uncertain: the profile cannot split success from
failure searches; re-profile with `prof_p14`-style windows on the animal players to confirm (AI_safety inclusive share
should drop from ~54 % to ~15-25 % of the phase; generatePath under AI_safetyEval correspondingly).

## How to see a regression

1. Bit test, same save, same turn: run the animal phase once with `HZ_PERF21_OFF` bit 4 set and once clear. The first
   turn should be identical (same sync-random state after the animal players' turns, same animal positions); any
   divergence there means the proof is wrong somewhere (expected: none; a later divergence via the cache tie-breaks is
   possible and acceptable).
2. Over a 5-10 turn autoplay, compare per turn: number of animal units, animals killed / killing, animals standing
   inside foreign borders (must stay 0 where the border option forbids it - C1 cannot add a plot, only skip searches),
   share of animals that moved vs. skipped, and the "seeking safety" outcomes (stay / move). Expect the same
   distributions; a bias toward "stays put" or "no safe plot" (AI_safety returning false more often -> more AI_patrol)
   would point at plots wrongly proven out of reach.
3. Timing: the animal players' phase time (bench `P` lines) and the profiler's AI_safety / generatePath shares.

## Risks

* Floor replica drift: if CvPlot::movementCost ever gets a cheaper non-route branch (a cost below 90, or a discount
  without a route), the proof breaks silently. The comment at `hzR21C1MoveFloor` says to keep the two in step.
* Not thread-safe (file-static arrays) - the unit AI runs single-threaded, like the other static caches in this file.
* **Compiler check passed**: full copy of the c2cbuild21 Sources in `HorizonsStore\engine\perf21_scratch_C\Sources`,
  items_A.py applied first, then items_C.py (`--check`, then for real); `perf21\syntaxcheck.sh ... CvUnitAI.cpp` (VC++
  2003, /Zs) -> `OK CvUnitAI.cpp (120 s) warnings: 0`. Control run: a deliberately broken call planted inside the C1
  block (`movesLeftX`) was reported as error C2039 at that line, so the check does compile the inserted code; the
  scratch file was restored afterwards. C1's anchors are AI_safetyEval's head line and lines inside AI_safety only,
  so they do not collide with perf21-D's worker-AI edits to the same file.
* C++03 / VC7.1 also checked by reading: no auto / lambdas / nullptr; loop variables are not reused at function scope
  (VC7.1's non-conforming for-scope); every call exists with the used signature (`CvUnit::isFeatureDoubleMove`,
  `isHillsDoubleMove`, `isTerrainDoubleMove`, `maxMoves`, `CvSelectionGroup::units() const`, `movesLeft() const`,
  `CvPlot::isRoute / isHills / getTerrainType / getFeatureType`, `plotXY`, `dxWrap` / `dyWrap`, `MAX_INT`,
  `GC.getMOVE_DENOMINATOR()`, `GC.getHZ_PERF21_OFF()` from A0). Depends on A0 for the define getter.

## Rejected

* **Skip AI_safety without danger in range**: already done - the `exposedToDanger` test (1862) runs before AI_safety.
* **Adjacent plots: a direct "can move into" test instead of generatePath**: not identical (terminus validity,
  turn-end validity, MOVE_IGNORE_DANGER, a two-step route around an invalid direct step, iPathTurns and the end-turn
  plot feed the value), and adjacent plots are the cheap successful searches - the cost is in the far failing ones.
* **Order candidates by value and search only the best few (branch and bound)**: the value (minus the path factor
  5/(turns+4) <= 5/4, the danger halving and the end-turn check) is known before the search, so it works - but the
  "AI Safety" random number is drawn only for plots whose search succeeded, so a bound-first order must draw for plots
  it never searches (or not draw for plots the old code drew for): a different RNG draw count, plus different
  tie-winners. Spirit-only, and after C1 the remaining searches are the short successful ones, so the extra gain is
  modest (estimate 0.2-0.3 s/turn). Left as a possible later item (would be C2, bit 1024), not drafted.
* **Use the generator's tree (`CvPathGenerator::haveRouteLength`) or a CvReachablePlotSet as the success test**: not
  exact - tree nodes are non-terminal (terminus validity, MOVE_TERMINUS_DECLARES_WAR, end-of-turn validity differ) and
  the generator returns its cheapest route, which need not be the one with fewest turns; would change which plots
  qualify.
* **Plain distance bound (skip step distance > 2 x moves)**: unsound - double-move promotions make a step cost 90 (two
  steps per move) and roads cost as little as 1; it would skip plots the old code reaches.
* **All callers of AI_safety**: see "Who gets it".
