# Round 10 "Strata", step E1 - game tests of `rebuilt8-e1` (agent r10-bench, 2026-11-16, written as the runs go)

`R10\` = `HZ\content\r10\`; `C1\` = `R10\engine\core1\` (scripts), `C1\run\` (outputs, fingerprints, checks). Bench
runs are in `HZ\bench\out\e1*`. Recipe: `R10\ENGINE_CORE1_BUILD.md` section 7.

## Verdict

**rebuilt8-e1 is NOT state-identical to rebuilt7g with the option off and no layers present.** The game data match
(map, plots, players, units at creation; all 17 big-save digests up to the human seat's turn; saves written by e1
load in 7g with the same digests). But **AI unit movement and the random plot changes of a turn diverge** from the
first processed turn in all three games tried: det1, det2, and the big save's turn. rebuilt7g reproduces itself
exactly, so this is the DLL. The layer machinery itself works: save round-trip with layers PASS, an old save loads
with empty places and option 95 OFF (D1) PASS. A save WITH layers cannot be read by rebuilt7g (fatal message box).

## Status (updated after every step)

| step | result |
|---|---|
| (a) run A save (big save, option entry NOT installed) | **FAIL**: the 17 digests at load and after every AI player are identical; after player 0's turn ONE city (Karakorum) can build one more building (Honey Hunters' Camp, which needs a forest / jungle nearby): a feature on the map changed differently during the turn |
| (a) run A roundtrip | **PASS**: rebuilt8-e1 wrote the save, rebuilt7g loaded it and reached the reference digests |
| (a) run A det1 (60 turns) | **FAIL**: the first turn already differs. rebuilt7g reproduces itself exactly (control rerun), so the cause is the DLL. First difference: an AI explorer's move (below) |
| (a) run A det2 (50 turns) | **FAIL**: the first turn differs (units 186 vs 203, gold 80099 vs 80684); not narrowed further (same pattern as det1) |
| (a) run B det1 / det2 (option entry installed; shortened to 15 turns each, because run A already fails in turn 1) | **FAIL**, both in the first turn: det1 `T 380 gold=909 fp=06fef205` vs `gold=959 fp=08d0e5d6` (+50 gold again); det2 exactly run A's pair (`fp=1a3422dd` vs `04566143`): with the option ON nothing differs beyond run A's split. Under rebuilt7g the entry changed det1's game (gold 981 -> 909) but not det2's |
| (b) save round-trip with layers | **PASS** under rebuilt8-e1: 12 plots with layers (6 with one, 6 with two places, one repacked), every team's memory, `layers.tsv` and `plots_old.tsv` byte-identical after save + load. **Optional half FAILS:** rebuilt7g cannot load that save - message box "Unreadable Save Game! Save format is not compatible (SkipElement)" (D4 expected it to skip the block) |
| (c) rebuilt7g save under rebuilt8-e1 | **PASS**: every plot's improvement / route / owner / bonus / feature identical to rebuilt7g's load (21,600 plots, md5 c51e14c0...), `LAYERS rows=0`, packing OK, **`OPTION index 95 = 0`** with the option entry installed (D1 holds) |

## Setup

* Before staging (19:39): no game, bench clean, Saves folder 16 files, `integrate.py check` exit 0,
  `C1\run\fp_before_e1.json` (--art, 7,182 files), DLL rebuilt7g (sha1 e8f88e9b500d).
* Staged: `R10\engine\dll\rebuilt8-e1\` DLL + PDB copied to `HZ\engine\dll\rebuilt8-e1\` (sha1 00059adfb841);
  `'rebuilt8-e1'` added to `KNOWS_AUTOMATE_PERFORM` (`engine\dllswap.py` line 83). Both stay.
* `<SAVE>` = a copy of the player's "jeffr March 21, AD-0895" (turn 3310, 189 cities, 108x200 map) in
  `HZ\bench\r10saves\big_3310.CivBeyondSwordSave`. It was checked by sha256 (82a6a09cfa19c84e, the same as round 9's
  copies) and is given to the game by the folder's 8.3 path plus the long file name. The player's file was only read.
* Practical: the 8.3 path of the FILE (`BIG_33~1.CIV`) does not load. The game wants the `.CivBeyondSwordSave`
  extension and silently starts a new game instead (first try of run A, 19:48, aborted, `bench.py finish`).

## Script checks and fixes

* `strata_core1_layers.py`, plus my two narrowing scenarios `e1_candump.py` and `e1_detdump.py`, compile in the
  game's Python 2.4.1 (`C1\run\py24_core1.py`, result `C1\run\py24_result.txt`). `md5` is built into python24.dll.
  The layer API names it calls are all in the patch (`apply_patches8core1.py` loader lines). No change was needed.
* `parity8.py` (copy as delivered: `C1\run\parity8.py.as_delivered`). Two changes:
  1. options `maxwait=` / `timeout=` (default 600 / 1500 as before). The big save needs about 4 minutes to load on
     this PC, and det runs take 10-15 minutes. Run A used `maxwait=3600 timeout=3600`.
  2. options `det1turns=` / `det2turns=` to shorten a det run. Not used: the full 60 / 50 turns ran.
* `make_core1_xml.py`: run right before run B (see there).

## (a) run A - option entry not installed (19:52-21:15)

    python C1\parity8.py rebuilt8-e1 <SAVE> ref=rebuilt7g steps=save,roundtrip,det1,det2 tag=e1a maxwait=3600 timeout=3600

Output `C1\run\runA_parity8.out`; run folders `bench\out\e1a_*`.

**save FAIL - where.** The digest lines (`FP`) are identical at load and after each AI player's turn 3310. The
line after player 0's turn (`FP t3311 player=0`) differs only in its hash (cities, units, gold, population,
research, rates all equal). The city rows (`bench.log.cities.tsv`) differ in ONE row: player 0's city ID 245878 at
(52,17), whose last two columns are `nCan` (number of buildings `canConstruct(b, False, False, False)` allows) and
their hash: **527 under rebuilt7g, 528 under rebuilt8-e1**. Every other value of that city (population, food,
production, culture, yields, commerce, happiness, health, buildings owned / active, resources) is equal. So one
more building is constructible in one city after the human seat's (automated) turn.

Narrowing (scenario `e1_candump.py`, script `C1
un\candump.sh`: the same game, after player 0's turn every city's
list of constructible buildings): `e1n_can_7g` reproduces rebuilt7g's digest exactly (hash 1a6ca29b again, so the
reference is deterministic). `e1n_can_e1` reproduces rebuilt8-e1's (169128f0 again). In all 161 cities of player 0
the lists are equal except Karakorum (52,17): **only under rebuilt8-e1 can it build `BUILDING_HZ_HONEY_HUNTERS_CAMP`**
(`Modules\Horizons\Horizons_CZ_CIV4BuildingInfos.xml`). Its only non-tech prerequisite is `PrereqOrFeature`: a forest
or jungle. So during the turn a FEATURE changed on a plot near Karakorum under one DLL and not under the other.
Player 0 has no units in this run (the bench removes them), so that is the random feature growth / spread of the
plot turn, or an AI unit of another player. The same kind of difference appears in the det1 dumps below (features
of two plots differ at turn 381). Which plot was not narrowed further (two reruns used).

**det1 FAIL - where.** Narrowing reruns (det1's game for 2 turns, `C1\run\detdump.sh`, scenario `e1_detdump.py`):
* `e1n_det1_7g` (rebuilt7g again): T lines identical to run A's rebuilt7g det1 (`T 380 ... gold=981 fp=131694d5`,
  `T 381 ... fp=001f3bc3`), and C2C.log identical. **rebuilt7g is deterministic.**
* `e1n_det1_e1` (rebuilt8-e1): the game at creation is identical: every plot (type, terrain, feature + variety,
  bonus, improvement, route, owner, rivers), every player's gold / units / cities, every unit. **First difference:
  at BeginGameTurn 380 (after the first processed turn) player 1's UNIT_GUIDE (ID 8195) stands on (69,43) under
  rebuilt8-e1, on (69,42) under rebuilt7g.** All plots are still identical at that point. One turn later its path
  differs again ((70,44) vs (70,41)). Player 1 has 50 gold more (129 vs 79: a goody hut taken by the other path).
  Two plots differ: (37,14) feature 5 -> -1, and (50,17) feature 5 vs 4. Player 3 loses a UNIT_BRUTE in one game
  only. The first animal spawn line that differs in C2C.log (whales in turn 1) follows from the same split.
* Kind of value: an **AI unit's movement decision** (exploration). It is not a stored plot field. The DLL changes
  something an AI path or plot valuation reads while the map data is equal. My reading: the explore AI's
  plot / path scoring reads something the patch touched (revealed-state handling in `setRevealed`, the plot class
  layout after `m_pagingHandle`, or an uninitialised value that the layout shift exposes). Not verified; it needs the
  engine agent. The visible plot data is the same.

## (a) run B - option entry and text installed (23:16-00:05)

`C1
un
unB1.sh`: `xmlstage.sh in` (option file sha1 c78c36d07ae2 in place of f9b43978349b, text file added),
`parity8.py rebuilt8-e1 <SAVE> ref=rebuilt7g steps=det1,det2 tag=e1b maxwait=3600 timeout=3600 det1turns=15
det2turns=15`, then at once `dllswap.py use rebuilt7g` and `xmlstage.sh out` (option file f9b43978349b again, text
file gone). Output `C1
un
unB1.out`; run folders `bench\out\e1b_*`. `make_core1_xml.py` was re-run at 23:14
from the live files, right before: the option diff is the one entry appended last, as delivered.

## (c) and (b) - option entry and text installed (00:00-00:46)

`C1
un
unB2.sh` (stage, five `ab.py` runs, the picture run, restore). It was cut short by its last ab.py run (below);
the install was put back by hand at 00:47: `bench.py finish`, `dllswap.py use rebuilt7g`, `xmlstage.sh out`
(option file f9b43978349b, text file gone), bench clean.

* (c) `e1_old_7g`: rebuilt7g loads `<SAVE>` (the player's round-8/9 save, 189 cities), dump: 21,600 plots, md5
  c51e14c05d472df55d9e2a17ab348bfb, `OPTION unknown to this DLL`. `e1_old_8`: rebuilt8-e1 loads the same save:
  `PLOTS 21600 md5=c51e14c0...` (the same), `LAYERS rows=0`, `OK READ packing`, `OPTION index 95 = 0`,
  `OK roundtrip plots_old.tsv identical`. **PASS.** The "modifiers recalculated" question did not stop the ab.py
  runs: the human seat is on AI autoplay; the question is the human's and nobody answers it.
* (b) `e1_rt_write` (rebuilt8-e1): 12 owned land plots got `IMPROVEMENT_WATERMILL` (6) or watermill +
  `IMPROVEMENT_ARCHEOLOGICAL_SITE` (6) through the debug writer; the watermill of (46,5) was removed again, so the
  site moved down into place 0 (a repacked slot); every seeing team's memory followed (`0:25/19/-1 2:25/19/-1
  42:25/19/-1`). The primary data are unchanged (plots md5 = the old save's). Saved to
  `bench
10saves\e1_rt.CivBeyondSwordSave`. `e1_rt_read` (rebuilt8-e1): `LAYERS rows=12 md5=3ce7aca6...` = the
  write run's, `OK READ packing`, `OK roundtrip layers.tsv identical`, `OK roundtrip plots_old.tsv identical`.
  **PASS.**
* (b) optional `e1_rt_read7g`: rebuilt7g loading the layered save stops with the game's message box **"Unreadable
  Save Game! Save format is not compatible (SkipElement)"** (read with `probe
un\dlgtext.py`; the run was
  killed, nothing clicked). So an older DLL does NOT skip the unknown block as section 3 D4 expects. Wrong
  assumption in the text: an UNKNOWN element in the tagged save format seems to be fatal for the older reader; only a
  MISSING one is tolerated. That matters only for loading a round-10 save under an older DLL. The player will start a
  new game, but uninstalling round 10 then needs the saves of that game to stay with rebuilt8. For the engine agent:
  either accept that (and say so in the uninstall notes), or write the block in a form older DLLs skip, if the
  format has one. A save WITHOUT layers loads under rebuilt7g (run A roundtrip PASS).

## The new option (run B, picture run `e1b_optpic`, 00:53-01:01)

`C1
un
unB3.sh` (stage, picture run, restore). A new Duel game under rebuilt8-e1 with the entry installed:
`E1OPT 96 game options in the XML`, `index 95 type GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS default 1 visible 1
isOption 1`, `last entry: True`; description "Map - Several Improvements per Tile"; the help text resolves (its first
paragraph is in the log; the line ends at the first [NEWLINE]). Picture `C1
un\pics\e1_settings_page.png`: the
in-game Settings page lists "Map - Several Improvements per Tile" under Options (the only ON option of a bench game).
**Not shown:** the custom-game screen itself (the list with tick boxes and the help tooltip) belongs to the main menu;
a scenario cannot open it, and clicking through the menu needs a person.

## Turn times (observation only; the PC was loaded, the runs were not interleaved)

| game | rebuilt7g | rebuilt8-e1 |
|---|---|---|
| big save, load to the end of player 0's turn 3310 (fp runs / candump runs) | 34.6 s / 28.5 s | 30.5 s / 24.5 s |
| det1, 60 turns (run A), mean per turn | 1.71 s | 1.72 s |
| det2, 50 turns (run A), mean per turn | 4.91 s | 4.51 s |
| det1 / det2, 15 turns (run B), mean | 1.35 / 3.34 s | 1.39 / 3.80 s |

No sign of a slowdown. The games diverge from turn 1, so these are not the same games.

## For the engine agent (what to look at)

1. The divergence needs no layer and no option: identical map and units, then player 1's explorer (UNIT_GUIDE 8195)
   takes another step in the first turn (`bench\out\e1n_det1_*`, files `start_*.tsv`, `turn_380_*.tsv`). In the big
   save a feature (forest / jungle) changes differently near Karakorum during the human seat's automated turn.
   Candidates (my reading, not verified): something in the patched `setRevealed` / `changeImprovementInLayer` / plot
   layout that an AI path or plot-value routine, or a random draw, sees differently; or an uninitialised value
   exposed by the class growth (the new block sits in the MIDDLE of `CvPlot`, after `m_pagingHandle`, unlike the
   probe's block at the end). One useful split: a build with only the class-layout change (members, no code) would
   tell layout from logic.
2. The save block: older DLLs refuse it ("SkipElement" message box), not skip it as D4 says.
3. D10 (option enum order at 86 / 87) was not looked at in the game.

## End state (01:05)

* `dllswap.py use rebuilt7g`: DLL 10,326,016 bytes, sha1 e8f88e9b500dfb15d45e15c24c0abfe1dd49a872; DLL file time put
  back to the original. The option file is the live one again (sha1 f9b43978349b..., restored from
  `C1
unackup\CIV4GameOptionInfos.xml.live` with its time); `Horizons_GE_CIV4GameText.xml` removed.
* `fingerprint.py diff C1
unp_before_e1.json C1
unp_after_e1.json`: **added 0, removed 0, changed 0, unchanged
  7182**. `integrate.py check` exit 0 (`C1
un\integrate_check_after.txt`). No game running, `bench.py status`
  dirty False.
* Save copies deleted (`bench
10saves` removed again). The player's Saves folder held **16 files before and after**
  every run. Each bench run reported "16 files, 0 new, 2 changed, 0 missing": the engine's own WBQuickSave scratch
  file and AutoSave_Initial, which the bench restores.
* Stays: `HZ\engine\dll
ebuilt8-e1\` and the `dllswap.py` line 83 entry; my scenarios `C1\e1_candump.py`,
  `C1\e1_detdump.py`, `C1\e1_optpic.py`; scripts in `C1
un\`.

## Narrowing 2 (2026-11-17, after decision 26)

Setup as run A (option entry NOT installed). Before: no game, bench clean, rebuilt7g, option file f9b43978349b,
`C1
unp_before_n2.json` (01:00). Every run restores rebuilt7g at once (`C1
un
2run.sh`, `detdump.sh` +
dllswap).

### Split 1 - det1, 2 turns, `e1_detdump.py` under rebuilt8-gfxprobe (run `e1n_det1_gfx`, 00:57-01:03): DIFFERENT

**rebuilt8-gfxprobe splits from rebuilt7g at exactly the same place as rebuilt8-e1.** At creation, plots, players
and units are identical to rebuilt7g. At BeginGameTurn 380 the only difference is the same one as e1's:
player 1's UNIT_GUIDE 8195 on (69,43) instead of (69,42). Its turn_380 dumps are byte-identical to e1's,
`T 380 ... gold=1031` = e1's. From turn 381 it differs from BOTH (vs 7g / vs e1: players 1 / 4 lines, units 2 / 11,
plots 18 / 15). That is expected once the games split: the probe also lacks core1's code, so later decisions can
differ again.
=> **The fault is older than core1.** It is in what both rebuilt8 builds share and rebuilt7g does not: the build
tree (canonical Sources + G1 in a fresh copy, `c2cbuild8*`) or toolchain / deps; the probe's CvPlot growth is not
needed for it (core1's block and the probe's are in different places). core1's own code is not the first cause.
Candidate to check first (engine agent): whether canonical + G1 really is rebuilt7g's source. rebuilt7g's build copy
`c2cbuild7` no longer exists, so ENGINE_CORE1_BUILD section 1 could not byte-compare it.
(Side note: like every Classical-start det run, the game writes its start autosave
`AutoSave_Initial_BC-1063` into the player's Saves folder. bench.py moves it to `bench
un_saves\e1n_det1_gfx` and puts the
player's `AutoSave_Initial_BC-200000` back: "16 files, 1 new, 1 changed, 1 missing" at that moment, 16 files and the
original names afterwards - checked by listing the folder.)

### Split 2 - random-stream probe, det1 2 turns, `C1
2_stream.py` (runs `n2s_7g`, `n2s_e1`, 01:10-01:24)

This DLL reports no unit-move event to Python (`CvDllPythonEvents.cpp` has none; `selectionGroupPushMission` fires
only for MANUAL missions). The probe therefore draws at BeginGameTurn / PreEndGameTurn / EndGameTurn,
Begin/EndPlayerTurn, **plotRevealed** (an exploring unit reveals plots as it walks, so this is the closest thing to a
move event), unitCreated, cityDoTurn, combatResult, goodyReceived, improvementBuilt and unitKilled. The handlers are
registered in onStart, i.e. already inside game turn 380 (no Begin* draws for turn 380). Per-player unit lists are
taken at Begin/EndPlayerTurn of turn 381.

**Bracket: inside player 1's (team 1) unit moves of turn 380, with the random stream still identical.**
* `N2 00001`-`00027` are identical under both DLLs, labels AND numbers: player 0's reveals and its improvement 74
  at (46,41); team 1's reveals (65,40) ... (69,44); `00024 goodyReceived p1 (68,42) goody 0 r=435904`;
  `00025`-`00027 plotRevealed team1 (70,41) / (70,42) / (70,43)`, `00027 r=265776`. That is the guide stepping
  from the hut (68,42) to (69,42).
* `N2 00028`: **the same number (r=754400) under both DLLs, but a different label**: rebuilt7g `plotRevealed team1
  (66,45)`; rebuilt8-e1 `plotRevealed team1 (70,44)`, followed by (71,41), (71,42) (then e1 continues with 7g's
  (66,45) ... (65,45) six draws later).
* So the split is **a decision that differs without a stream shift**. After the guide (UNIT_GUIDE 8195) took the hut
  at (68,42) and stood on (69,42), rebuilt7g stops it there or moves another unit next (the next reveals are another
  unit's or the city's, around (66,45)). rebuilt8-e1 moves the guide on to (69,43) and further (reveals (70,44),
  (71,41), (71,42)). The same random numbers lead to a different AI choice: an exploration path / plot score
  differs between the builds, with equal map data and an equal random stream.
* Narrowing 3 (two more runs, `n2_stream2.py`): the same probe plus player 1's units with moves left, AI type and
  mission at onStart and at every team-1 reveal, to see whether the guide had moves left under rebuilt7g.

### Split 2, finer - `C1
2_stream2.py` (runs `n2s2_7g`, `n2s2_e1`, 01:27-01:41): the bracket named

The stream reproduces exactly (draws 1-27 and their numbers are the same as in the first pair). Player 1's units at
onStart, identical under both DLLs: settler 8192, composite bowman 8193 (UNITAI 10), work mammoth 8194 (UNITAI 3),
**UNIT_GUIDE 8195 (UNITAI 13)**, all on (67,43) with full moves (guide mv 200 = 2 moves), no missions.
* Draws 20-23 (reveals (69,41) ... (69,44)): the guide's first step, (67,43) -> (68,42), equal under both DLLs.
* **Draw 24 `goodyReceived p1 (68,42) goody 0 r=435904`**: equal under both. The guide takes the hut with its first
  move.
* **Draw 25 (`plotRevealed team1 (70,41)`, r=879120 under both)**: the guide's second step is already made, and here
  the builds differ: **rebuilt7g `UNIT_GUIDE (69,42) mv0 m0 (MOVE_TO) act6`, rebuilt8-e1 `UNIT_GUIDE (69,43) mv0 m0
  act6`**. The other three units are identical.
* After that everything follows from the different spot: e1 reveals (70,44), (71,41), (71,42) first (draws 28-30),
  then both go on with the settler / bowman mission (m22) and the same reveals around (66,45), shifted by three
  draws.

**So the first difference is the explore AI's choice of the guide's next plot right after it took the goody hut at
(68,42)** (player 1, game turn 380, the first processed turn). It is (69,42) under rebuilt7g and (69,43) under both
rebuilt8 builds, with the random stream identical up to and including that hut. No random number separates the
two choices, so this is a deterministic evaluation that comes out differently.
(69,42) and (69,43) are both one step from (68,42) and each reveals new plots, so a TIE between the two candidates
is likely. My hypothesis, for the engine agent to check, unverified: the explore code breaks such a tie by
iteration order or by comparing / hashing `CvPlot*` addresses (a set / map keyed by pointer, a "best so far"
compare with `>=`, a path-cache key). The two rebuilt8 builds both GROW `CvPlot` (probe: +36 bytes at the end;
core1: a block in the middle), which moves every plot's address. That would explain why split 1 says "older than
core1" and why both rebuilt8 builds make the same first choice. A test: a rebuilt7g build from the same tree with
only a dummy member appended to CvPlot.

### Narrowing 2 - end state (01:44)

Five game runs (split 1: 1, split 2: 4); rebuilt7g put back after each. Afterwards: `dllswap.py` rebuilt7g (sha1
e8f88e9b500d, file time reset), option file f9b43978349b (never changed in this job),
`fingerprint.py diff C1
unp_before_n2.json C1
unp_after_n2.json` **added 0, removed 0, changed 0, unchanged
7182**, `integrate.py check` exit 0, no game, bench clean, the player's Saves folder 16 files (the start autosaves of
the det games moved to `bench
un_saves\<run>` by bench.py, as in every Classical-start run).

## Parity 2 (2026-11-17, decision 29: rebuilt7h = 7g + `apply_patches8det.py`, rebuilt8-rc3)

Staged 01:50: `R10\engine\dll
ebuilt7h` (sha1 468032d4c5ad, 10,326,016 bytes) and `rebuilt8-rc3` (sha1
b1a184b308ac, 10,391,552 bytes), DLL + PDB, to `HZ\engine\dll\`; both added to `KNOWS_AUTOMATE_PERFORM`
(`engine\dllswap.py` line 83). Before: no game, bench clean, rebuilt7g, option file f9b43978349b, Saves 16 files,
`C1
unp_before_p.json`. Compare tool: `C1
un\cmpruns.py <run a> <run b>` (T lines + every dump file).

### P0 - rebuilt7h det1 twice, 15 turns, `e1_detdump.py` (runs `p0a_7h`, `p0b_7h`, 01:51-02:13): **FAIL - rebuilt7h is not deterministic**

* At creation identical (start plots / players / units), and at BeginGameTurn 380 identical (turn_380 dumps).
* **The end of the first processed turn already differs**: `T 380 ... units=43 gold=1003 fp=2f4ce387` (p0a) against
  `T 380 ... units=46 gold=1005 fp=19e5ba21` (p0b). From then on every turn differs (turn_381: players 4 lines,
  units 34, plots 12; 45 of 51 dump files differ by turn 394).
* For comparison: rebuilt7g reproduced itself exactly (`e1a_det1_rebuilt7g` = `e1n_det1_7g`, T lines and C2C.log).
  rebuilt7h's first turn also differs from rebuilt7g's (expected: the explore order changed on purpose).
* So the fix made the game vary from RUN TO RUN under the same DLL and XML. My reading (unverified): the new
  order still depends on something that changes between runs (an uninitialised value, a pointer, or a hash seed in
  the new code) where rebuilt7g's address order happened to be stable run to run. P1 / P2 are not meaningful until
  P0 holds. The random-stream probe on two rebuilt7h runs follows (Narrowing P0).

### Narrowing P0 - random-stream probe on rebuilt7h twice (`n2_stream2.py`, runs `p0s_a`, `p0s_b`, 02:15-02:36)

* **These two rebuilt7h runs are identical**: every draw of the stream (416 lines, md5 bd1bfec2), and `T 380 ...
  fp=0f39d4a6`, `T 381 ... fp=1ba944e4` in both. So rebuilt7h does NOT diverge in every run: the P0 pair (det
  dumps, 15 turns) did, this pair (probe, 2 turns) did not.
* Re-reading the earlier pairs for the same question (same DLL, same scenario, twice):
  - rebuilt7g: `e1a_det1_rebuilt7g` = `e1n_det1_7g` (T 380 / 381, C2C.log), and `n2s_7g` = `n2s2_7g` (all draws,
    T lines). **Same every time (3 pairs).**
  - **rebuilt8-e1 also varies from run to run**: `n2s_e1` vs `n2s2_e1` (the two probes differ only in logging that
    draws nothing). Draws 1-221 are equal, labels and numbers, up to `N2 00221 BeginPlayerTurn t381 p1`. At
    `N2 00222 cityDoTurn p1 Uppsalir (67,43)` the label is the same but the number differs (393488 vs 131968). So a
    different NUMBER of random draws happened inside player 1's turn 381 before its city's turn, in the AI's turn
    start. Also `T 380` differs (units 35 vs 36, gold 997 vs 1043), although no draw of turn 380 differs: a turn-380
    difference that draws nothing a probe sees.
* So run-to-run variation is not new with rebuilt7h: rebuilt8-e1 has it too. Every pair under rebuilt7g was the
  same. My reading (unverified): a second, run-varying order is involved, probably keyed on HEAP addresses of
  objects created during play (units, cities, groups). Those addresses can change from run to run if something
  timing-dependent (graphics / paging) allocates in between. rebuilt7g's plot-address order may have masked it, or
  its heap happened to be stable. The fix doc's other suspects (`CvUnit::collateralCombat`'s `std::map<CvUnit*,
  int>`, `CvPropertySolver`'s maps over game objects) are of that kind.
* Check next: rebuilt7g det1, 15 turns, compared with run A's 60-turn `e1a_det1_rebuilt7g`, to see whether
  rebuilt7g stays the same over 15 turns.

### rebuilt7g over 15 turns (run `p0c_7g`, 02:38-02:45)

`p0c_7g` (det1, 15 turns, `e1_detdump.py`) has **the same 15 T lines as run A's 60-turn `e1a_det1_rebuilt7g`**.
rebuilt7g has now come out the same in 4 of 4 repeat pairs. rebuilt7h (1 of 2 pairs different) and rebuilt8-e1
(1 of 1 pair different) vary from run to run.

### Parity 2 - stopped after P0 (P1 and P2 NOT run)

P0 is the precondition of P1 and P2 (both compare against rebuilt7h's own game), and rebuilt7h does not always
reproduce itself. Verdict: **the det fix changes the game as intended, but the new reference is not deterministic.
Run-to-run variation also exists in rebuilt8-e1, never seen in rebuilt7g.** For the engine agent: the varying
spot sits (from the e1 pair) inside an AI player's turn start, before its first city's turn, and is a different
NUMBER of sync random draws. In turn 380 it shows as a unit / gold difference without any draw a probe sees. Ideas
(unverified): a container keyed by heap addresses of objects made during play (units / groups / cities:
`collateralCombat`, `CvPropertySolver`, or any other `std::map` / `hash_map` / `set` over `CvUnit*` /
`CvSelectionGroup*` / `CvCity*`), which rebuilt7g's (unchanged) heap layout happened to keep stable.

End state (02:47): rebuilt7g in use (sha1 e8f88e9b500d, file time reset), option file f9b43978349b, no text file,
`fingerprint.py diff C1
unp_before_p.json C1
unp_after_p.json` **added 0, removed 0, changed 0, unchanged
7182**, `integrate.py check` exit 0, bench clean, no game, Saves folder 16 files. No save copy was made for this job.
`HZ\engine\dll
ebuilt7h\` and `rebuilt8-rc3\` and their dllswap entries stay.

## Trace 1 (2026-11-17, decision 30; ENGINE_PARITY_FIX section 7.5 / 7.6)

Staged 03:03: `rebuilt7g-trace` (sha1 dcad0034fa31), `rebuilt7h-trace` (44c5bb1508ff), `rebuilt8-ctl1` (6093cb127a37),
DLL + PDB to `HZ\engine\dll\`, all three added to `KNOWS_AUTOMATE_PERFORM`. Before: no game, bench clean, rebuilt7g,
option file original, no stage, `C1
unp_before_t.json`. Runner `C1
un	run.sh <run> <dll> <turns> [notrace]`
(writes `bench
ng_trace_on.txt` = the Windows path of `C1
un	race\<run>.txt`, no line end; runs det1 with
`e1_detdump.py` through `n2run.sh`, which puts rebuilt7g back; deletes the switch file).

### T1 first run `t1a_7htr` (rebuilt7h-trace, det1 2 turns, 03:03-03:08): THE GAME EXITED DURING THE XML LOAD

* The switch works: the trace file appeared at once with its header (`# Horizons RNG trace; dll ...\Assets\CvGameCoreDLL.dll
  loaded at 083e0000`, the column line) and, at the end, `# end, 0 draws traced`.
* But the game ended after 267 s (`GAME EXITED`, no bench.log). `xml.log` stops after 1,197 bytes, at
  `CIV4GraphicOptionInfos.xml SUCCEEDED` (the start of the XML load), no message box seen.

### T3 `t3_ctl1` (rebuilt8-ctl1 = rebuilt7g + one unused int in CvPlot, no trace, det1 2 turns, 03:09-03:15): SPLITS, as predicted

* The game ran normally (the PC and the install are fine).
* **Splits from rebuilt7g in the first turn at the known place**: turn_380 units differ in one line, player 1's
  UNIT_GUIDE 8195 on (69,43) instead of (69,42). `T 380 ... gold=959 fp=08d0e5d6` against 7g's `gold=981
  fp=131694d5`.
* Its turn-380 dumps equal both the probe's (`e1n_det1_gfx`) and e1's (`e1n_det1_e1`). Its T 380 line equals
  `e1n_det1_e1`'s; from turn 381 it differs from both (as e1 and the probe differ from each other). **A 4-byte
  change of CvPlot alone moves the game: (B) is confirmed.**

### T2 first run `t2a_7gtr` (rebuilt7g-trace, switch on, 03:15-03:19): the same early exit

`GAME EXITED after 254 s`. The trace file again has only the header and `# end, 0 draws traced`, and `xml.log` stops at the
same place (1,197 bytes, `CIV4GraphicOptionInfos.xml`).

### Control `t1n_7htr_noswitch` (rebuilt7h-trace WITHOUT the switch file, 03:20-03:26): the game runs normally

INIT, START NEW turn 380, `T 380 ... gold=1005 fp=19e5ba21`, `T 381 ... fp=0831e062`, DONE; no trace file. (Side note:
its T 380 equals P0's `p0b_7h` - one of the two different first turns rebuilt7h produced in P0; `p0a_7h` had
`fp=2f4ce387`.)

**Verdict Trace 1: the trace builds work only without the switch. With `bench
ng_trace_on.txt` present, both
rebuilt7g-trace and rebuilt7h-trace end the game silently right at the start of the XML load.** The trace file is
opened (header written) at the first draw, which happens that early, and closed with "0 draws traced", so the exit
follows the opening without a single draw being logged. Guess for the engine agent (unverified): the first draw
comes during the XML / global-init phase (before the game's random generators or `gDLL` are fully set up), and the
trace hook at that moment (opening the FILE, reading the game turn / active player for the line, or flushing)
touches something not yet there. Then the process ends (an exception swallowed by the exe's loader, no box). A
fix: start tracing only once a game exists (e.g. the first draw with `GC.getGame()` initialised and `getGameTurn()
>= 0`, or at `CvGame::init`), and guard the line fields. T1's pairwise comparison and T2 could not be run; the three
traced runs this needs (x2) wait for a fixed trace build. T3 is done (above).

End state (03:28): rebuilt7g in use (sha1 e8f88e9b500d, DLL file time reset), switch file absent, option file original,
`fingerprint.py diff C1
unp_before_t.json C1
unp_after_t.json` **added 0, removed 0, changed 0, unchanged
7182**, `integrate.py check` exit 0, bench clean, no game, Saves folder 16 files. The three DLL folders and their dllswap
entries stay in `HZ\engine\dll\`.

## Trace 2 (2026-11-17 05:05-06:25; trace DLLs version 2: rebuilt7g-trace sha1 0deb76eb7413, rebuilt7h-trace dc82bed6948e)

Restaged over the old copies in `HZ\engine\dll\` (sha1s checked). Runner `C1
un	block.sh` (det1, 2 turns,
`e1_detdump.py`, switch file written before / deleted after every run, DLL NOT swapped inside a block, a trap deletes
the switch and puts rebuilt7g back at the end). Option entry not installed, nothing staged. Traces
`C1
un	race	r2_*.txt`; comparison `C1
un	racecmp.py <a> <b> 381` (draws of turns <= 381; the games run on
until closed, so the tails differ in length); windows of 20 + 20 lines `C1
un	race\win_*`, named with
`tracenames.ps1` (works on a real trace: `win_*.named.txt`).

**The trace works now:** `# armed at game turn 380 (Soren seed 1c74150e, map seed ad079f13)`, then one line per draw
(turn 380: 4,519 draws), e.g. `1 S 3 0 52ab6b2f 380 0 002d16ed AI Target City`.

| run | DLL (order) | T 380 | T 381 | draws <= t381 | draw 4793 (range) |
|---|---|---|---|---|---|
| tr2_7h_1 | 7h-trace, first after the swap | fp=2f4ce387 (units 43, gold 1003) | fp=1f9bdbec | 9,854 | 6666 |
| tr2_7h_2 | 7h-trace | fp=19e5ba21 (units 46, gold 1005) | fp=0831e062 | 9,838 | 10000 |
| tr2_7h_3 | 7h-trace | fp=19e5ba21 | fp=0831e062 | 9,838 | 10000 |
| tr2_7h_4 | 7h-trace, first after 7g -> 7h-trace | fp=2f4ce387 | fp=1f9bdbec | 9,854 | 6666 |
| tr2_7g_1 | 7g-trace, first after the swap | fp=06fef205 (units 46, gold 909) | fp=01841dc0 | 10,205 | 6666 |
| tr2_7g_2 | 7g-trace | fp=06fef205 | fp=01841dc0 | 10,205 | 6666 |
| tr2_7g_3 | 7g-trace | **fp=131694d5** (units 48, gold 981 = plain rebuilt7g's game) | fp=001f3bc3 | 9,808 | 10000 |

* Pairs: 7h 2 = 3 and 1 = 4 (identical traces over all draws to turn 381); 7g-trace 1 = 2. Every differing pair (7h
  1/2, 3/4, 7g-trace 2/3, 1/3) has its **first differing draw at the same place: draw 4793, turn 381, player 1,
  `S`, label `AI Research Religion`, caller `CvPlayerAI::AI_techValue+0x2117`** (RVA 002daba7 in 7h-trace,
  002da327 in 7g-trace). The RANGE differs (6666 vs 10000; the seed before is equal, so the result follows the
  range: 4326 vs 6489). The 20 draws before are identical in both (the same AI_techValue loop: `AI Research`
  +0x270c, `AI Research Wonder Building` +0x1b05, `AI Tech Whore` +0x25a6). After it the next religion draw comes
  as `AI Research Religion (Favorite)` +0x20d7 range 1200 in the 6666 games and as the plain religion draw range 10000
  in the others.
* **Plainly: the games differ while the traces are equal.** All draws of turn 380 (4,519) and the first 274 of
  turn 381 are identical in every run, labels, ranges, results and callers. Yet the state at the end of turn 380
  differs (T 380 units 43 vs 46, gold 1003 vs 1005). The detdump of BeginGameTurn 381 shows what: in the
  "10000" game player 3 has a UNIT_BRUTE (id 16384) and the barbarian / native player 50 a UNIT_WARGALLEY (id 8193)
  that the "6666" game lacks; gold of players 4 and 6 differs (191 vs 214, 126 vs 105), player 6 has 3 vs 4 units.
  So in turn 380 something created units (and moved gold) WITHOUT drawing from either generator, differently from
  run to run. The religion range of turn 381 (a value computed from the game state, e.g. how many players can
  still found that religion) only reports that. **The variation is outside both generators.**
* Question 1 (cold start): the first run after a DLL change was the "6666" game in 3 of 3 traced cases (7h runs 1
  and 4, 7g-trace run 1), but 7g-trace run 2 (not first) was "6666" too, and the untraced `t1n_7htr_noswitch`
  (first after a swap) was the other game (19e5ba21). So **not a clean cold-start rule: two fixed games per build,
  taken in an irregular way**. Plain rebuilt7g gave its "10000"-type game (131694d5) in all 5 untraced runs.
* Next step suggested by 7.5's own rule ("variation draws nothing -> a state dump at the player-turn boundary"):
  dump units / cities / production / gold per player at every EndPlayerTurn of turn 380 under one build, in runs
  until both games appear, and find the first player whose state differs - the units appear without a draw, so
  look at city production completing (a unit finished in one game only) and unit creation by Python
  (`onUnitCreated` labels in the scenario).

End state (06:27): rebuilt7g in use (sha1 e8f88e9b500d, file time reset), switch file absent,
`fingerprint.py diff C1
unp_before_t2.json C1
unp_after_t2.json` **added 0, removed 0, changed 0,
unchanged 7182**, `integrate.py check` exit 0, bench clean, no game, Saves folder 16 files.

## Parity 3 (decision 35: a light sanity check, reported, not a gate; 05:30-06:00)

det1, 15 turns, `e1_detdump.py`, option entry not installed, nothing staged; runner `C1un\p3block.sh` (no DLL swap
inside a series; "cold" = first run after a DLL change). P0's two rebuilt7h runs (each after a swap) counted in.

| run | DLL | cold / warm | T 380 fp | T 394 fp (last) |
|---|---|---|---|---|
| p0a_7h | rebuilt7h | cold | 2f4ce387 | 0dbc5eb2 |
| p0b_7h | rebuilt7h | cold | 19e5ba21 | 06bd060f |
| p3_7h_1 | rebuilt7h | cold | 2f4ce387 | 0dbc5eb2 |
| p3_7h_2 | rebuilt7h | warm | 2f4ce387 | 0dbc5eb2 |
| p3_rc3_1 | rebuilt8-rc3 | cold | 19e5ba21 | 06bd060f |
| p3_rc3_2 | rebuilt8-rc3 | warm | 19e5ba21 | 06bd060f |
| p3_rc3_3 | rebuilt8-rc3 | warm | 19e5ba21 | 06bd060f |

**Same set of games: yes.** Every rc3 run is rebuilt7h's second game exactly (`p0b_7h` = `p3_rc3_1`: all 15 T lines
and all 51 dump files identical), and rebuilt7h plays the same two 15-turn games it showed before. With the option
off and no layers, rc3 plays rebuilt7h's game.
