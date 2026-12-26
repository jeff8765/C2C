# Engine `rebuilt17` - the recalculation no longer doubles per-building commerce (round 14, engineer `r14-engine`, 2026-12-06)

Brief: the round-14 bench's engine finding (`content\r14\BENCH_R14.md`, "Engine finding", run r14_T57, lines
"R14S FAIL T7a"). Paths: `HZ` = `<mod>\HorizonsDev`, `T16` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild16` (read only,
= rebuilt16 = rebuilt16-rc3, DLL sha1 dfdc436ff5e3), `T17` = `...\c2cbuild17` (my tree). Line numbers are T16's
(unpatched) unless marked T17.

**Status: BUILT and STAGED (`HZ\engine\dll\rebuilt17\`), NOT installed, never run in the game.** Build record in section 6.

## 1. What was doubled (all callers, all siblings)

Notation for one player P, building T, commerce c:
`O` = P's per-building commerce change (`CvPlayer::m_ppiBuildingCommerceChange[T][c]`),
`V_X` = what city X holds for (T, c) (`CvCity::m_aBuildingCommerceChange`, read by `getBuildingCommerceChange`, counted
in X's commerce only while T is fully active - `CvCity.cpp` 12074 / 12193),
`A_X` = `X.hasFullyActiveBuilding(T)` = in the ledger, not disabled, not religiously limited (`CvCity.cpp` 14283-14292),
`E_X` = what is written into `V_X` directly, not through P: city events (`CvCity::applyEvent`, 18849), player events
(`CvPlayer::applyEvent`, 22477, per city), vote-source religion commerce (`CvCity::processVoteSourceBonus`, 15091),
Python (`CyCity.setBuildingCommerceChange`).

Every writer of `O`: `CvPlayer::changeBuildingCommerceChange` (27521-27540), called from `CvCity::processBuilding` 5136-5142
(the building tag `GlobalBuildingExtraCommerces`) and `CvPlayer::processCivics` 18377 (civic `BuildingCommerceChanges`).
Nothing else (traits, heritage, techs, Python: none - grep of all `Sources\*.cpp` and `Cy*.cpp`). It adds Δ to `O` and
pushes Δ into `V_X` of every city with `A_X` = 1. `CvCity::processBuilding` 4754 adds / takes `±O` into `V_X` whenever
X processes T in or out (built, destroyed, disabled / enabled, religiously limited / restored).

**Invariant I (normal play): `V_X = A_X * O + E_X`.** Each step keeps it: a change of `O` reaches exactly the cities with
`A_X` = 1; every change of `A_X` goes through `processBuilding(T, ±1)` (setHasBuilding, setDisabledBuilding with bProcess,
setReligiouslyLimitedBuilding), which moves `V_X` by `±O`.

| per-building value | stored / pushed | in `recalculateModifiers` | verdict |
|---|---|---|---|
| **`GlobalBuildingExtraCommerces`** (+ civic `BuildingCommerceChanges`), player `O` -> city `V_X` | pushed by `CvPlayer::changeBuildingCommerceChange` 27521; added again by `CvCity::processBuilding` 4754 | sources are re-processed city by city (`CvPlayer.cpp` 28865, loop `CvCity.cpp` 22371-22429) while every ledger building looks fully active | **DOUBLED** (section 2) - **fixed, item D1** |
| civic / event `BuildingCommerceModifiers`, player `m_ppiBuildingCommerceModifier` -> city commerce modifier | pushed by `CvPlayer::changeBuildingCommerceModifier` 27549; added by `processBuilding` 4756 | its only writers are `processCivics` 18369 and `CvPlayer::applyEvent` 22408, replayed AFTER all of the player's cities (`CvPlayer.cpp` 28874 / 28883); no building tag writes it | not doubled: nothing is pushed before a city re-processes |
| `GlobalBuildingProductionModifiers` + civic `BuildingProductionModifiers`, player `m_buildingProductionMod` | never pushed; read at use (`CvCity.cpp` 3954) | cleared, rebuilt once | not doubled |
| building `BuildingHappinessChanges` / civic, trait, event building happy and health, player `m_extraBuildingHappiness` / `Health` | the city total is RECOMPUTED from scratch (`CvCity::updateExtraBuildingHappiness` 8579, `...Health` 9311) | recompute | not doubled |
| city-level building yield / commerce / happy / health changes (events, vote sources) | written into the city only | replayed once, after the city's buildings (`CvCity.cpp` 22459, `CvGame.cpp` 11501) | not doubled |
| tech-driven per-building yields / commerce / modifiers (`TechYieldChanges100`, `TechCommerceChanges100`, `TechYieldModifiers`, `TechCommerceModifiers`) | `processBuilding` 5056-5095 adds them for known techs; the per-tech push lives in `CvTeam::setHasTech` (5243-5249), NOT in `processTech` (Toffer's comment there) | the recalculation replays `processTech` only (`CvTeam.cpp` 7812) | not doubled |
| tech `TechSpecialistChange`, team `m_ppiBuildingSpecialistChange` -> city max specialists | `processBuilding` 4774 adds the team value; `CvTeam::changeBuildingSpecialistChange` 7519 replaces old by new in fully active cities | the team value is zeroed (`CvTeam.cpp` 7780) before the players, so the cities add 0, then `processTech` (7812) moves 0 -> value once | not doubled |
| team `m_ppiBuildingCommerceModifier` | no writer at all (cleared, saved, loaded) | - | n/a |

So only one mechanism is doubled, and D1 fixes only that.

## 2. The cause, exactly

`CvGame::recalculateModifiers` (11398, flag `m_bRecalculatingModifiers` true 11404-11535) -> per team
`CvTeam::recalculateModifiers` (7718): `CvPlayer::clearModifierTotals` (28131: every city's `clearModifierTotals`, 22088,
empties `V` (22277), the disabled list (22273) and the religious-limit flags (22182); then `O` = 0, 28386), then
`CvPlayer::recalculateModifiers` (28734): traits, heritage, then **city by city** `CvCity::recalculateModifiers`
(22336: its ledger loop 22371 re-processes each valid building with `processBuilding(eTypeX, 1, false, true)` 22421),
then civics (28874), then player events (28883); then the team's techs (7812); then the game's vote sources (11501),
`checkBuildings(false)` (11520), the Python callback (11533).

From the clear until X's loop reaches T, T is in X's ledger and nothing disables it, so `A_X` = 1 and X receives every
push for T. When the loop reaches T, `processBuilding` adds the whole current `O` - which already contains every pushed
share. Doubled: each share of a source processed **in an earlier city**, or **earlier in X's own ledger**. Right: a
source processed after X's visit to T (one push). That is the bench's picture: city8193 (second city) got
Notary's Office gold 3 -> 5 (want 4), the capstone's own city (capstone after its targets in its ledger) stayed right,
and taking the capstone away afterwards left one share (5 -> 4, want 3).
A second, quieter form of the same thing: a building found obsolete (ledger entry removed, 22385) or replaced (disabled
without processing, 22413) at its visit keeps the shares pushed into it before the visit; invisible while it is not
active, it would come back on top of `O` if the building were ever enabled / gained again.

**Why not "no push while recalculating" (the bench's first idea).** It breaks the opposite order: a city visited
BEFORE the source's city adds `O` without that source's share, and the suppressed push never delivers it - and the civic
`BuildingCommerceChanges` (replayed after all cities, 28874) would reach no city at all. Skipping instead the add in
`processBuilding` while recalculating breaks every genuine processing that happens under the flag
(`changeHasBuilding` for an obsolete building's replacement 22427, religious disabling 22452, `checkBuildings` 11520).

## 3. The fix (item D1, `apply_patches17recalc.py`, one file, +14 lines, no header)

`CvCity::recalculateModifiers`, first statement inside the ledger loop (T17 22373-22386), before the validity test:

    for (int iHzC = 0; iHzC < NUM_COMMERCE_TYPES; iHzC++)
    {
        if (getBuildingCommerceChange(eTypeX, (CommerceTypes)iHzC) != 0)
        {
            setBuildingCommerceChange(eTypeX, (CommerceTypes)iHzC, 0);
        }
    }

i.e. drop the pushed part, then let `processBuilding` add `O` once. (`setBuildingCommerceChange` with 0 erases the
entry; its `updateBuildingCommerce` does nothing under the recalculation flag, 12325, and the game recomputes every city
afterwards, `CvGame.cpp` 11537-11549.) Cost: a few lookups in a small vector per ledger building, only in a recalculation.

## 4. Proof

**Lemma (what X holds at the visit).** When X's loop reaches T, `V_X(T, c)` = the sum of `O`-pushes into X for T since
the clear. Because: the clear emptied `V_X`; no `E` writer runs before the visit (city events at the end of X's own
recalculation 22459, player events after civics 28883, vote sources after all teams 11501, Python at the very end
11533; `setHasReligion` - the other vote-source caller - is not called by a recalculation); `processBuilding` writes
`V_X` only for the building it processes (4754), and T is processed only after the visit; the only other writer is the
push. So D1 removes exactly the pushes - nothing of `E`, which is replayed later.

**Normal add** (city X builds T, or a source S is built anywhere) - before = after: D1 is not on this path.
`setHasBuilding` -> `processBuilding(T, +1)`: `V_X += O` (I holds). S built in Y: `O += Δ`, Δ pushed into every
fully active T (I holds).

**Normal remove** (T or S destroyed, sold, lost with a city, disabled, religiously limited) - before = after: D1 is not
on this path. `processBuilding(T, -1)`: `V_X -= O`; S lost: `O -= Δ`, pushed `-Δ` into every fully active T. City
captured: the old owner's processing out and the new owner's `setHasBuilding` -> `processBuilding(+1)` with the NEW
owner's `O` (I holds for both players). D1 changes no function used by normal play: `CvCity::recalculateModifiers` is
called only from `CvPlayer::recalculateModifiers` 28865 <- `CvTeam::recalculateModifiers` 7804 <-
`CvGame::recalculateModifiers` 11491 (grep: no other caller; `CyGame.recalculateModifiers`, Ctrl+Shift+R and the
asset-change question all land in `CvGame::recalculateModifiers`).

**Recalculation, before (rebuilt16):** `V_X = O + (sum of shares pushed before X's visit to T) + E` for an active T -
doubled shares; `V_X` = stale pushes (+E) for a T obsolete or replaced at its visit.

**Recalculation, after (rebuilt17):** at X's visit to T, by the lemma D1 sets `V_X = 0`. Then:
- T valid -> `processBuilding(T, +1)`: `V_X = O(now)`; every later change of `O` is pushed while `A_X` = 1, every later
  change of `A_X` (religious limiting 22452, `checkBuildings` 11520) goes through `processBuilding` with `±O` as in
  normal play -> I holds.
- T obsolete -> ledger entry removed, `V_X = 0`, never pushed again (`A_X` = 0) -> I holds (`A_X * O` = 0).
- T replaced -> disabled without processing, `V_X = 0`, no push while disabled; enabling later adds `O` -> I holds.
- a building first gained after the loop (an obsolete building's replacement, 22427): never in the ledger before, so
  nothing was pushed; `processBuilding` adds `O` -> I holds.
- `O` itself is rebuilt from zero once per active source and civic (never doubled: the bench's "own commerce" PASS).
- `E` is replayed afterwards, once.
So every city ends with `A_X * O + E` - the state of a game that was never recalculated. **Twice:** the clear resets
`O` and `V` to zero each time and the same sequence runs, so a second recalculation gives the same numbers.

Limits (pre-existing, unchanged, not this fix): values Python wrote into a city (`CyCity.setBuildingCommerceChange`:
Nazca Lines `CvEventManager.py` 1421-1430 / 2248-2258, three random events in `CvRandomEventInterface.py` 2346 / 2850 /
2941) are lost by ANY recalculation (the clear empties them and nothing replays them) - in rebuilt16 and rebuilt17 alike.
A building whose `GlobalBuildingExtraCommerces` names ITSELF and is religiously limited / restored can be off by its own
share (`setReligiouslyLimitedBuilding` processes before it flips the flag) - normal play, not the recalculation.

**Save format: unchanged** - no member, no stream field, no header touched; the same values are saved (`CvCity.cpp`
17773). A save that rebuilt16 RECALCULATED carries the doubled values; it loads in rebuilt17 unchanged and is repaired by
the next recalculation in rebuilt17 (Ctrl+Shift+R once after installing). Saves move freely between rebuilt16 and
rebuilt17.

## 5. Bench test for the staged DLL (bench agent; nothing of this was run)

Use the staged DLL with dllswap only (integrate's records keep rebuilt16), game closed:
`python engine\dllswap.py use rebuilt17` -> "in use now: rebuilt17 (... sha1 <section 6>)"; after the tests
`python engine\dllswap.py use rebuilt16` -> sha1 dfdc436ff5e3. Round 14 content must be in the game (installed, or the
stage as for r14_T57). All logs: no HOOKERROR / Traceback, PythonErr.log 0 bytes.

- **(a) T7a now passes.** Re-run the r14_T57 scenario (`content\r14\bench\scenarios\r14_T57_spot.py`, go14 kind NEW,
  new run name, e.g. r17_T57). PASS = the three lines "R14S PASS T7a BUILDING_HZ_CAPSTONE_DEED / _MEASURE / _INDEX
  per-building bonuses once, both cities, unchanged by recalc, gone when removed" and their "own commerce" PASS lines;
  every "R14S T7a ..." row has `recalc == after` and `removed == before` in BOTH cities (r14_T57 had e.g. city8193
  Notary's Office after [4,0,0] recalc [5,0,0] removed [4,0,0]; want recalc [4,0,0] removed [3,0,0]).
  The rest of that run (T7b-e, ladder, T5) must give r14_T57's results.
- **(b) Without recalculation nothing changed.** In the same two runs (r14_T57 on rebuilt16, the new one on rebuilt17)
  every T7a row's `before`, `after` and `delta` are equal per (capstone, building, city order) - no recalculation has run
  at that point. And: load the player's save copy (`content\r14\research\save_copy_r14\newest`, a FRESH copy) once with
  rebuilt16 and once with rebuilt17, no turn, no recalculation, and dump for every city of every player
  `getBuildingCommerceByBuilding(c, b)` for every building it has and every commerce, plus `getCommerceRate(c)`:
  the two dumps identical (set equality per city, `c2c-address-order-parity`).
- **(c) Normal play totals.** NEW game, scenario on turn 0: player 0 cities A, B, C, player 1 city D (`initCity`); the
  gate buildings of Capstone Deed in A, Notary's Office (+1 gold per the deed) in A, B, D. Per step record the Notary's
  gold in A, B, D (getBuildingCommerceByBuilding):
  1. A builds the deed (`changeHasBuilding`): A +1, B +1, D +0 (other owner).
  2. A loses the deed: A, B back to before.
  3. A builds it again; C builds a Notary's Office: C gets +1 at once.
  4. Player 1 takes B (`GC.getPlayer(1).acquireCity(B, True, False)`): B's Notary drops to base (player 1 has no deed); A unchanged.
  5. Player 1 takes A (the deed's city): player 0's C drops by 1; player 1's A, B, D each +1 once.
  6. `CyGame().recalculateModifiers()`: every value of step 5 unchanged.
  (`acquireCity` makes a NEW city object - fetch A / B again by plot after steps 4 and 5. Run the same scenario on
  rebuilt16 too: steps 1-5 must give the same numbers there; step 6 is where rebuilt16 doubles.)
- **(d) Twice.** After (a)'s and (c)'s recalculation, a second `recalculateModifiers()`: every recorded value unchanged.
- **(e) The player's save.** Fresh copy of the save copy (go14 kind STAGE, every seat AI): load in rebuilt17,
  `recalculateModifiers()`, dump as in (b); recalculate again: dump identical; play 10 turns: no crash, no Traceback.
  Optional, the size of the repair: the same with rebuilt16 - its per-building values are >= rebuilt17's, the
  difference only in buildings named by some `GlobalBuildingExtraCommerces` / civic `BuildingCommerceChanges`.
- **(f) Saves.** At the end of (e) rebuilt17 writes a save (`CyGame().saveGame(<bench path>)`); load it again in
  rebuilt17 (kind RELOAD): its dump = the dump written before saving; one turn plays. A rebuilt16 save in rebuilt17:
  the save copy in (b) / (e) is one. Put the player's Saves folder back as every run does.

Pass = all of (a)-(f). Then install (game closed), as round 13's section E:

    E0  tools owner: add 'rebuilt17' to tools\hz_r12.py ENGINE_PREFIX and tools\strata_unit.py DLL_PREFIX (integrate
        refuses names that do not start with those, today 'rebuilt15' / 'rebuilt16')
    E1  python tools\integrate.py engine status
    E3  python engine\verify_dll.py rebuilt17 <a save copy> steps=iface      -> "iface PASS exports: 1302 vs 1302 names"
    E4  python tools\integrate.py engine use rebuilt17                       -> "in use now: rebuilt17 (... sha1 <6>)"
    E5  python tools\integrate.py check                                      -> exit 0
    then, in the game: Ctrl+Shift+R once (repairs values an earlier rebuilt16 recalculation doubled)
    revert: python tools\integrate.py engine use rebuilt16     (bench only: python engine\dllswap.py use rebuilt16)

## 6. Build record

**rebuilt17** (`HZ\engine\dll\rebuilt17\`: DLL, PDB, `build17_FinalRelease.log`, `rebuilt17.patch`, RECIPE.txt, sha1.txt,
`scripts\` = `apply_patches17recalc.py` + `r17patch.py` + `build17.sh` as built; the same three scripts in `HZ\engine\`).
- Tree: `T16` robocopied to `T17` (13,709 files, 1.537 GB; C: 164 GB free before), `T17\Build\unity\Unity*.cpp` deleted
  (they `#include` absolute `c2cbuild16` paths - round 13's trap), regenerated by FBuild with `c2cbuild17` paths (checked).
  `T16` untouched (its DLL is still dfdc436ff5e3).
- Patch: `python engine\apply_patches17recalc.py --src=<T17>\Sources` -> "applied: D1"; again -> "applied already".
  Proof: a fresh copy of `T16\Sources` + the script = `T17\Sources`, 0 files differing; against `T16` 1 file changed
  (`CvCity.cpp`), **+14 / -0 lines** (`rebuilt17.patch`, 24 lines, sha1 d5352550734f); no header changed.
- Build: `bash engine\build17.sh 17` 05:48:05 - 06:19:31 (full build, every unity), `exit=0`, "FBuild: OK"; warnings
  the same as rebuilt16-rc1's full build (C4244 `CvPlayer.cpp` 7229, LNK4089).
- **DLL 10,457,088 bytes, sha1 `0c6e281e9dce661da64450a6985afb75b287f1f4`**; PDB 83,266,560 bytes, sha1
  `d9a6db543032d472d9b9830ff56c510215d2e433`; log sha1 9ba6f0f84d50. (Same size as rebuilt16 - section padding;
  different bytes.)
- The change is in the code: function sizes from the PDBs (engine\symaddr.ps1's method): `CvCity::recalculateModifiers`
  2,511 -> **2,559** bytes; `CvCity::processBuilding` 7,199, `CvCity::setBuildingCommerceChange` 188,
  `CvPlayer::changeBuildingCommerceChange` 238, `CvGame::recalculateModifiers` 1,995 - unchanged.
- Interface: `engine\pecompare.py` (what `verify_dll.py ... steps=iface` runs) against the original DLL and against
  rebuilt16: machine same, **exports 1302 vs 1302 names, only in either: 0, ordinals equal, "compatible at the interface
  level"**. I ran pecompare directly, not verify_dll.py: verify_dll's cleanup always calls `bench.py steamstop`, and
  `bench\steam_started_by_bench` exists (a bench run started Steam at 01:32) - it would have closed Steam under the
  bench. The install step E3 runs verify_dll itself.
- `dllswap.py status`: "in use: rebuilt16 (... dfdc436ff5e3)", "available: rebuilt17 10457088 bytes, sha1 0c6e281e9dce".
  **NOT installed, nothing run in the game, `<mod>\Assets` not touched.**
