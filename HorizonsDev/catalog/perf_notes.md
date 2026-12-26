# Performance work, November 2026 — facts behind the catalogue page

All numbers were measured on this PC (i7-11800H, 64 GB, RTX 3050 Ti) on 2026-11-11 with the game running unattended in
a 1024x768 window, on a copy of the player's own late game. Nothing here is an estimate unless it says so.
The catalogue page takes its numbers from `perf_view.js` (spliced into `template.html` by `splice_perf.py`).

## The game that was measured

- Save "jeffr March 21, AD-0895" (played September to November 2024): space map "Snofru Large02", 108 x 200 = 21,600
  plots, Snail speed, turn 3,310, Ancient era, 12 players alive.
- 189 cities and 1,630 units in the world. **The player owns 161 of the 189 cities and 684 of the units.** The five AI
  civilizations together hold 28 cities and 614 units; wild animals 314; barbarians 18.
- What is timed: `CvPlayer::doTurn` of each player (the hook's "P n end" lines), i.e. the turn processing of cities
  and finances. The human player's units are removed in memory first (`ctl:killhuman=1`), because an AI that takes
  over 684 units needs minutes. Not timed: the AI's unit moves between the players' turns, and saving.

## Results (same turn, quiet PC, 15:50 to 16:01, two runs each, alternating order)

| engine file | player's empire | AI civilizations and NPCs |
|---|---|---|
| original (the mod's own DLL) | 18.05 / 18.29 s | 3.48 / 3.33 s |
| original with the one-byte patch | 12.94 / 12.94 s | 3.34 / 3.17 s |
| rebuilt, round-1 fixes | 3.52 / 3.61 s | 2.42 / 2.33 s |

- Writing one save of this game: 4.18 / 4.28 s (rebuilt / original; the save code is unchanged). The player's settings
  write two per turn (engine autosave every turn + BUG "Create Late Save").
- Whole AI-played games with fixed seeds, original vs rebuilt: 60 turns from turn 380 (14 civs, 8 cities at the end)
  79.7 s vs 60.1 s; 50 turns from turn 740 (14 civs, 26 cities, 512 units at the end) 211.3 s vs 174.5 s.
- Timings depend heavily on what else the PC does: in the morning (art rendering in the background) the original took
  21.1 to 21.9 s for the same turn, and 27 to 32 s while a linker or another game was running. Only runs taken one
  after the other on a quiet machine are comparable; `bench\series.py` does that.

## Where the time went (original engine, sampling profiler, call stacks rebuilt for 97 % of samples)

| share | what | why it was slow |
|---|---|---|
| about 21 % | "is this resource in the city's vicinity" checks | for each of 895 resources, every city scanned all building types, every turn |
| 19 % | recalculating "resource consumption" | every resource x every city x every building, every turn; only the Resource Depletion option reads the result, and it is off |
| 21 % | automatic citizen assignment | includes 6 % of looking two global settings up by name inside a loop, and 7 % of re-adding specialist bonuses over 39 specialist types x 944 technologies on every change |
| 4 % | choosing what to build | |
| the rest | worker automation, routes, culture, properties, everything else | |

Python takes about 2.5 %; graphics are not the limit (NVIDIA GPU; the work is single-threaded game logic).

## What was changed

`Assets\CvGameCoreDLL.dll` (+ `.pdb`) was rebuilt from the mod's own source for this exact build (git tag
v44.BETA.8419, `engine\c2c`) with the mod's own build tools (`Tools\_MakeDLL.bat FinalRelease build`: FASTBuild + the
Visual C++ 2003 toolkit from the mod's `deps.exe`; a build takes about 33 minutes, nearly all of it in the linker).
The player approved the rebuild on 2026-11-11. Fixes (`engine\apply_perf_patches.py`, `git -C engine\c2c diff`):

1. Vicinity bonuses: a per-resource list of provider buildings instead of a scan of all building infos, and one pass
   over a city's plots for all resources (`CvCity::cacheAllRawVicinityBonuses`).
2. `recalculateAllResourceConsumption` only when the Resource Depletion option is on (replaces the one-byte patch,
   which disabled it unconditionally).
3. `UPKEEP_POPULATION_OFFSET`, `UPKEEP_CITY_OFFSET`, `ROUTES_UPGRADE` as cached global defines.
4. Specialist tech happiness / health: specialist types the city does not employ are skipped.

Round 2 (`engine\apply_perf_patches2.py`, from a profile of the round-1 DLL, `bench\out\prof_rebuilt\profile.txt`):
building commerce summed over the city's own buildings; specialist tech values read from the specialist's own list;
`std::set::find` instead of a linear scan in `CalculateAllBuildingValues`; minted commerce and civic anger skip
entries that are always zero; nine more by-name define lookups cached and five existing cached getters used.
See the end of this file for its status.

## How equivalence was checked (`engine\verify_dll.py` repeats all of it)

- Interface: same machine type, sections, 1,302 exports with identical ordinals, same imports (`engine\pecompare.py`).
- The save, one full turn for all players, original vs rebuilt: digest at load and after every player's turn of all
  189 cities (population, food, production, culture, yields, commerce, happiness, health, building count,
  maintenance, great-people progress, current build, connected resources, and for all 5,710 building types
  has / active / can construct) and of each player's gold, research, gold rate, maintenance, culture - identical
  (18 digest lines, 378 city rows). Two runs on the original are identical too, so the game is deterministic here.
- The one-byte patch passes the same test.
- Round trip: a save written by the rebuilt DLL, loaded by the original: identical digests. (Save FILES are not
  byte-stable even between two runs of the same DLL, so files cannot be compared directly.)
- Two fixed-seed games, 60 and 50 turns, original vs rebuilt: the per-turn digest of all cities and players is
  identical on all 110 turns.

## Undo

`python HorizonsDev\engine\dllswap.py use original` (the mod's own DLL and PDB are kept in `Assets` as
`CvGameCoreDLL.dll.pre-horizons-perf.bak` and `CvGameCoreDLL.pdb.pre-horizons-perf.bak`); `... status` shows what is
in use; `... use onebyte | rebuilt | rebuilt2` switches to the other variants.

## Recommendations that are the player's call (not applied)

- **Autosaves.** One save costs 4.2 s and two are written every turn (8.4 s) - now more than the turn processing of
  the player's empire and the AI civilizations together (5.9 s). Switching the mod's own autosave off (BUG options,
  "AutoSave": Create Late Save) keeps a save every turn through the engine autosave and saves about 4 s per turn; it
  also stops the "[Late]" saves from piling up (3,651 files, 16 GB, inside OneDrive).
- **New big games.** Cost is driven by city and building count much more than by map size: a new Large-map game runs
  at about 2 s per turn in the first turns (16 players).

## Tools left in place

- `HorizonsDev\bench\bench.py`, `ab.py`, `series.py` - unattended runs (new game / from a save / timing series);
  `sampler.ps1` - the profiler. `HorizonsDev\engine\dllswap.py`, `verify_dll.py`, `pecompare.py`, `binpatch.py`.
- `Assets\Python\Contrib\HorizonsBench.py` - the in-game half; it does nothing unless a test run asks for it.

## Status of round 2

- Built 2026-11-11 17:17 (`engine\dll\rebuilt2`, 40 minutes at below-normal priority).
- `verify_dll.py rebuilt2 <save>`: ALL CHECKS PASSED (interface; the save, 18 digest lines and 378 city rows
  identical; save round trip; 60 + 50 fixed-seed turns identical). Reference runs: `bench\out\ref_*`, the runs
  themselves `bench\out\ver_rebuilt2_*`.
- **Installed 2026-11-11 17:33** (`dllswap.py use rebuilt2`). `rebuilt` (round 1 only) stays available.
- Timing series 2026-11-11 17:47 to 17:59 (`bench\out\tm2_series.txt`; mirrored order original, rebuilt, rebuilt2,
  rebuilt2, rebuilt, original). Other programs were busy on the PC (compute jobs of another project at one core each,
  an audio service spinning), so everything is about 52 % slower than in the afternoon series - compare within the
  series only:

  | engine file | player's empire | AI civilizations and NPCs |
  |---|---|---|
  | original | 25.94 / 29.40 s | 4.62 / 5.06 s |
  | rebuilt (round 1, four fixes) | 5.18 / 5.83 s | 3.12 / 3.37 s |
  | rebuilt2 (rounds 1 + 2, nine fixes, installed) | 2.91 / 3.45 s | 1.79 / 1.90 s |

  Ratios: rebuilt2 is 8.7 times as fast as the original for the player's empire; round 1 alone 5.0 times here and
  5.1 times in the quiet series, so the ratios are stable although the absolute times are not.
- A quiet-PC series for rebuilt2 does not exist yet. To make one: `python bench\series.py tm3 <save> minidle=900
  final=rebuilt2 original rebuilt rebuilt2 rebuilt2 rebuilt original`, then edit `catalog\perf_view.js`, run
  `splice_perf.py`, `assemble_page.py`, and publish.

## The whole wait after End Turn (2026-11-11 18:25 to 18:37, busy PC, `bench\cycle.py`, `bench\out\cy2_cycle.txt`)

From the first AI player's turn start until the game's main loop runs again; mirrored order original, rebuilt2,
rebuilt2, original; the hook's `ctl:gaps=1` logs every stall of the main loop longer than 0.3 s.

| part, seconds (run 1 / run 2) | original | rebuilt2 (installed) |
|---|---|---|
| AI players, animals, barbarians: turn processing and unit moves | 10.76 / 13.04 | 9.11 / 8.32 |
| ... of which turn processing (`doTurn`) | 4.77 / 5.91 | 2.25 / 1.96 |
| the game's own new-turn work before the human player's turn | 2.06 / 2.10 | 1.54 / 1.38 |
| the human player's turn processing | 26.16 / 29.98 | 3.83 / 3.55 |
| more work in the same stall after it | 11.49 / 10.60 | 3.28 / 3.08 |
| **whole wait** | **50.47 / 55.72** | **17.76 / 16.33** |
| stalls of 0.3 to 1 s in the next 15 seconds (game responds, but jerkily) | 7.54 / 7.02 | 8.50 / 8.66 |

Averages: 53.1 s -> 17.0 s (3.1 times shorter). What is left: the AI's unit moves (about 6.6 s of the 8.7 s AI part),
the work after the human player's turn processing (3.2 s; the round-1 profile shows `CvGame::update ->
AI_updateAssignWork`, a second citizen assignment for all cities, at that point - not profiled on its own), the jerky
seconds after the turn (not investigated; logging was on in these runs, and the profile shows
`buildCityBillboardIconString -> logging::logMsg`), and the autosaves. The human player's own units are removed in
memory in all these runs, so their automation is in no number.

## Round 3: automated workers (2026-11-11 evening; `engine\apply_perf_patches3.py`, variant `rebuilt3`, INSTALLED 20:05)

The player asked about automated workers and police units. Their save has 102 automated workers (101 Clones, one
Cislunar Worker), one automated explorer ship and two automated executives; no police unit is on automation.
With `ctl:killhuman=auto` (only non-automated units removed) the block after the human player's turn processing
grows from about 3 s to 16-18 s. Profile (`bench\out\auto1\profile.txt`): `AI_workerMove -> AI_routeTerritory ->
CvPlayer::getBestRoute -> isRouteValid -> CvPlot::canBuild -> canBuildFromPython` = 85 % of the worker time: every
worker walks every plot its owner has and asks the Python callback `canBuild` for every route build; the 64-entry
cache in front of it cannot help. The callback (`Assets\Python\CvGameUtils.py`, the only handler registered) answers
-1 for everything except bonus-placing builds on land plots without a bonus. Fix: the DLL gives that answer itself.
**It ties the DLL to that script** - if `canBuild` there is ever changed, remove the patch.

| run (mirrored order) | block after the empire's turn processing | whole wait |
|---|---|---|
| rebuilt2 (nine fixes) | 18.08 / 15.64 s | 28.95 / 24.65 s |
| rebuilt3 (ten fixes) | 7.32 / 6.80 s | 15.76 / 15.36 s |

Checks: `verify_dll.py rebuilt3` ALL CHECKS PASSED; and directly (`ctl:unitfp=45`): on both DLLs all 105 automated
units end on the same plots and routes / improvements on all 5,313 owned plots are identical (`bench\out\ufp_r2`,
`ufp_r3`). Profile after the fix (`bench\out\ufp_r3\profile.txt`): worker time about 2 s, mostly path finding;
`AI_updateAssignWork` (second citizen assignment after the turn) about 1.6 s.
Police units: switching the 63 police dogs / SWAT teams to automation types 6, 7, 8 in memory (`ctl:autoset=`) made
the unit update stop altogether under autoplay, so nothing was measured; ask the player which automation they use.

## Border patrol (2026-11-11 late evening) - measured, NOT fixed

The player: "Usually the police are on border patrol." (AUTOMATE_BORDER_PATROL = 8, `CvUnitAI::AI_borderPatrol`.)
Test (`bench\patrol.py`, hook options `autoset=` / `killhuman=autoset` / `unitfp=`): units switched to border patrol in
memory, everything else removed; they act right after the load, so the first stall after loading is their turn.

- 63 police dogs / SWAT teams (all inside the borders): no measurable cost (first stall 0.9 s).
- 318 units: first patrol turn 30.3 / 33.2 / 37.2 / 38.8 s on rebuilt3. Profile (`bench\out\bp250\profile.txt`):
  `AI_borderPatrol` 39.4 % of the window, of which `AI_returnToBorders` 37.5 % - a unit more than two plots outside
  the borders calls `generatePath` to every owned plot of its area in the reachable set (5,313 plots). After that
  turn 20 of the 318 units were still outside.
- Tried: stop the loop once a candidate with value 1000 (reachable this turn) is accepted
  (`engine\REJECTED_perf_patch4_return_to_borders.py`). 30.3 s -> 24.4 / 23.5 s only, and the unit digest changed
  (3fc4ad1f -> 12b75a8e): the path generator's results depend on the searches made before. Variant deleted, source
  reverted, rebuilt3 stays installed. Lesson: reducing the NUMBER of path searches is never result-neutral.
- The harness cannot see the following turn: under autoplay the units do not act again in turn 3311 (nothing moves),
  so steady-state patrol cost is not measured.
- Player's setting `UserSettings\AutomatedSettings.ini CanLeaveBorders = True` (BUG options, Automations tab,
  "Automate Patrol Options: Can Leave Borders"). With it on, patrol units chase targets and `AI_patrol` outside the
  borders, and each one more than two plots out pays the search. Recommended to the player; not changed, not measured.
- A real fix changes behaviour (e.g. path only to border plots near the unit, nearest first). Needs the player's OK.

## Round 4: border patrol FIXED (2026-11-11 night; `engine\apply_perf_patches4.py`, variant `rebuilt4`, INSTALLED 22:40)

The player on a behaviour-changing fix: "It's fine if the behavior isn't identical as long as the general spirit is
the same". `AI_returnToBorders` now sorts the owner's reachable plots by step distance (ties by plot number) and
paths to them in that order until six paths were found and one accepted, at most sixty tries; same selection rule.
Called only from `AI_borderPatrol` and `AI_cityDefense` (human automations).

| run (`bench\patrol.py`, 318 units on border patrol, 30 outside the borders, mirrored order) | patrol turn |
|---|---|
| rebuilt3 | 32.09 / 34.00 s |
| rebuilt4 | 1.95 / 2.00 s |

Spirit check (hook "OUTSIDE" / "ROSTER" lines): units outside 30 -> 20 (old) / 21 (new); more than two plots out
28 -> 16 / 14; summed distance to own territory 141 -> 85 / 82; no unit lost on either engine; subdued animals
gained 4 vs 1 in this test and 3 vs 3 in a second one with 211 units (`bs_*`, 32.65 s -> 1.34 s) - RNG divergence.
`verify_dll.py rebuilt4`: ALL CHECKS PASSED (the suite contains no such automated units, so it shows that nothing
else changed). The DLL is one page larger than the others (10,313,728 bytes). Still unmeasured: later patrol turns.
