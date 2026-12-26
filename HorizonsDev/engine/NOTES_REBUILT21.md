# Engine rebuilt21: the performance round (2026-12-14)

User request, 2026-12-14: "Can you look into performance? It's been slowing down as the game progresses." The survey
(`bench\perf14`, memory note `turn-growth-survey-2026-12-14`) named the engine fixes; the user approved the engine
round ("Let's do the engine round!"). The autosave interval was offered with it; the user
approved it after this round's report ("Sure!"), and `autosaveinterval` in CivilizationIV.ini went from 1 to 4 on
2026-12-14 (`maxautosaves = 5` unchanged).

## What it is

- `rebuilt21` = `rebuilt20` (in use since 2026-12-13) + the 13 items of `engine\apply_patches21.py`
  (`engine\perf21\items_A.py` ... `items_E.py`, each with its author's `notes_<X>.md`). DLL 10,489,856 bytes, sha1
  78540b57f794. In use since 2026-12-14 20:40 (`dllswap.py status`).
- Tree `C:\Users\jeffr\HorizonsStore\engine\c2cbuild21` (robocopy of `c2cbuild20d`, see `dll\rebuilt21\RECIPE.txt`);
  build 31 minutes on a quiet PC. `pecompare.py` against rebuilt20: compatible at the interface level.
- 13 source files change (marker "Horizons r21"). No data member, no virtual function, no save-format change: saves
  move both ways between rebuilt20 and rebuilt21.
- Every item but A0 / B0 has a switch bit in the cached global define **HZ_PERF21_OFF** (no XML entry = 0 = all on).
  From Python: `GC.setDefineINT("HZ_PERF21_OFF", n)` (takes effect before the next player's turn; not saved with the
  game). 4095 = everything off = rebuilt20's code paths.
- Shared machinery: `engine\r21patch.py` (= r20patch.py, marker "Horizons r21"), `engine\build21.sh`,
  `engine\perf21\syntaxcheck.sh` (compiles single files of a COMPLETE Sources copy with the tree's VC++ 2003, `-Zs`).
- Tools: `rebuilt21` added to `tools\hz_p161.py` GROW_PREFIX (and ENGINE), `tools\hz_r12.py` ENGINE_PREFIX,
  `tools\strata_unit.py` DLL_PREFIX.

## The items

| item | bit | file(s) | what changes | same game state |
|---|---|---|---|---|
| A0 | - | GlobalDefines.h | the cached define HZ_PERF21_OFF | - |
| A1 | 1 | CvPlayerAI.cpp, CvGlobals.cpp | `AI_baseBonusVal` walks a per-resource list of the unit / building types that mention the resource instead of all 2,418 + 8,449 types; the list is built lazily and dropped in `updateReplacements` | identical |
| B0 | - | CvPlot.cpp | a counter bumped on every change of plot owner / plot type / city radius count (needed by B3, B5) | - |
| B1 | 2 | CvPlayerAI.cpp | `canFound` memoised per plot for the length of one found-value pass | identical |
| B2 | 32 | CvPlayer.cpp | the unit upgrade cache is built with one visited-set walk per unit type instead of one walk per upgrade path (first AI turn after every load) | identical |
| B3 | 64 | CvPlayerAI.cpp | `AI_calculateStolenCityRadiusPlots`: one map walk counts every owner, reused while no plot changed | identical |
| B4 | 256 | CvPlayer.cpp | event plot pick: the own-plot / plot-type tests of `canTrigger` inline before the full test | identical |
| B5 | 512 | CvTeamAI.cpp | `AI_calculateAdjacentLandPlots`: one map walk counts every team | identical |
| C1 | 4 | CvUnitAI.cpp | `AI_safety` of wild animals: a floor-cost flood proves plots out of reach; those skip the path search | same plots scored, same random draws; equal-cost routes can differ |
| D1 | 8 | CvUnitAI.cpp | `AI_nextCityToImprove`: cities best value first, stop when none can still win | same city / plot / build; equal-cost routes can differ |
| D2 | 2048 | CvUnitAI.cpp | `AI_bestCityBuild`: no path search for plots that already hold enough workers | same answer; equal-cost routes can differ |
| E1 | 16 | CvGameObject.*, CvPropertyPropagator.*, CvPropertySolver.cpp | propagator target lists built without a heap-allocated `bst::function` per level per plot | identical |
| E2 | 128 | CvPropertySolver.* | the solver's vectors keep their storage (VC7.1 `clear()` frees it); contexts filled in place | identical |

C1, D1 and D2 remove path searches. The path generator reuses its search tree between searches, so removing one can
change which of several equal-cost routes a later search returns (known since r15; the user accepted "the spirit, not
exact parity" for that).

## Verification (bench\perf21, both saves under player-0 autoplay, state signature after every turn)

Saves: "jeffr October 19, BC-2932" (turn 2046) and "jeffr June 7, BC-9473 complex traits" (turn 1415), fresh sha1-checked
copies. `perf21_sig.py` logs per turn and per player a hash of every unit (id, type, position, damage, level,
experience) and city (position, population, food, production, buildings, culture), gold and the random seed;
`sigcmp.py` compares runs.

| run | switch | result against rebuilt20 |
|---|---|---|
| v21off_2932 / v21off_9473 | 4095 (all off) | IDENTICAL, 8 turns, both saves |
| b21n_2932 / b21n_9473 | 2060 (A1, B1-B5, E1, E2 on) | IDENTICAL, 4 turns, both saves |
| b21d1_2932, b21d2_2932 | only D1 on / only D2 on | IDENTICAL, 4 turns |
| p21d1_9473 (x2), p21d2_9473 | only D1 on / only D2 on, with a signature before every player's turn | IDENTICAL to all-off with the same logging (p21off_9473 x2), every phase of 2 turns |
| b21c_*, p21c_9473 | only C1 on | 9473: first difference inside animal player 41's phase of turn 1416 (the phase log), turn 1415 identical; 2932: first differing player in turn 2046 is animal player 41 |
| v21on_2932 / v21on_9473 | 0 (all on) | differs from the first / second turn on (C1); after 8 turns (new vs old; 2932 and 9473): units 2,326 vs 2,326 and 1,883 vs 1,874, cities equal, improvements 799 vs 798 and 242 vs 243, routes 983 vs 984 and 199 vs 199 |

**The 9473 replay is sensitive to observation.** Without phase logging the all-off replay ends turn 1416 with seed
1886141021; with phase logging (pure Python reads, no round-21 code active) it ends with 416189254, reproducibly
(2 of 2). Only-D1 without phase logging lands on that same 416189254 game, only-D2 on a third one. So a difference in
that save's second turn is not evidence of a logic change by itself; the per-phase runs are (D1 = D2 = off there).
What flips is not known (not looked for: it is in rebuilt20 too by construction - every round-21 path was off).

## Timing (bench\perf21, kind S, 10 turns, fixes off and on alternating, PC quiet)

Seconds per turn under autoplay; the first turn after the load is left out (`perf14\table.py`).

| run | own (autoplay) | AI civs | animals | other NPC | barbarians + new turn | total |
|---|---|---|---|---|---|---|
| 2932 off a | 6.18 | 3.36 | 1.36 | 0.12 | 1.20 | 12.22 |
| 2932 on a | 5.93 | 2.40 | 1.31 | 0.14 | 0.87 | 10.64 |
| 2932 off b | 6.24 | 3.34 | 1.31 | 0.12 | 1.14 | 12.15 |
| 2932 on b | 6.38 | 2.64 | 1.44 | 0.16 | 0.90 | 11.52 |
| 9473 off | 0.77 | 1.79 | 1.23 | 0.65 | 1.04 | 5.49 |
| 9473 on | 0.60 | 1.55 | 0.67 | 0.65 | 0.83 | 4.30 |

- The part the player waits for after End Turn (AI civs + animals + NPC + new turn): 2932 **6.0 s -> 4.9 s** (mean of
  two pairs, -1.0 s, 17 %); 9473 **4.7 s -> 3.7 s** (-1.0 s, 21 %).
- AI civs -0.8 s on 2932 (A1, B1, B3-B5, D), new turn -0.3 s (E1, E2), animals nothing on 2932 and -0.56 s on 9473 (C1).
- Human seat, the first End Turn after a load (kind H, one run each): first AI civ -> the human's next turn
  **6.7 s -> 4.0 s** (AI civs 4.4 -> 2.4 with B2's upgrade cache, animals 1.1 -> 0.8, new turn 1.05 -> 0.62). End Turn
  -> first AI civ was 11.2 s in both (the harness's End Turn route; not touched by this round).
- The survey had estimated 3-4 s of a 15-16 s wait on a busy PC. Measured on a quiet PC it is about 1 s of 6 s in
  the steady state and 2.7 s on the first turn after a load.

The human-seat route stalls at the second End Turn (as on 2026-12-14 in p14_h2932); both runs were stopped there and
closed with `bench.py finish`.

## Left for later (not built)

- The "safe range" danger cache never fills (CvPlayerAI.cpp ~3520 / 3591, `<` where `>` is meant). Fixing it changes
  what the AI believes is safe within a turn - a behaviour change, not a neutral speed-up.
- `AI_bestCityBuild` pass 2 paths to pBestPlot instead of pLoopPlot (CvUnitAI.cpp, upstream). An AI fix, not a
  performance item.
- Property solver: skipping all-zero contexts (0.1-0.2 s per turn, changes crime / disease / pollution spread
  slightly); replacing the `std::map` (about 6 % of the solver, can be made identical).
- `calculateCitySites` runs twice per AI turn (city phase and unit phase see different states; no neutral fix).
- The autoplay "own" phase (6 s on 2932) is the contract broker under autoplay, not what the player sees.
