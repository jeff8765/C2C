# Round 14 "Cavalcade" - bench record (bench owner `r14-bench`, from 2026-12-06)

Written as I go. Every run has a "RUN <name> STARTED" line before it and a "RESTORED" line after it (checked: no game
process, `test_stage.py status` nothing installed, `integrate.py check` exit 0, `dllswap.py status` rebuilt16, bench
not dirty). Tools and scenarios of this round: `R14\bench\` (scripts), `R14\bench\scenarios\`, run outputs
`R14\bench\runs\`, game logs per run in `HZ\bench\out\<run>\`.

## T1 - frontier re-read (offline, 2026-12-06 ~03:30)

- The player's newest save is still `Saves\single\jeffr July 1, BC-4580.CivBeyondSwordSave` (2026-12-04 15:11:52,
  3,198,497 bytes); nothing newer by the player (the newer `WorldBuilder\WBQuickSave` is the bench's own game start of
  01:49). Copied (copy only) to `R14\research\save_copy_r14\newest.CivBeyondSwordSave`: sha1 A86DADA15BA7A5230BDA321EC64092104002228D
  = round 13's copy byte for byte. Saves folder: 351 files (baseline for "0 new" after every run).
- Tool: round 13 / 14 census `read_save.py` (unchanged) -> `save_copy_r14\save_r14.json`; `R14\bench\t1_frontier_r14.py`
  (frontier.py's reading of team 0; live grid = census `techs_live_r14.tsv`, round 14's grid = `weave\grid_after.tsv`
  x_new, edges from `TECH_PLAN_R14.tsv` required_by, checked against `final\...\Horizons_TX_CIV4TechInfos.xml` and
  `weave\out\core_patch_techs.json`). Output `R14\bench\runs\t1_frontier.txt`.
- **Frontier: turn 1887, team 0 knows 210 technologies; highest known column 32 in round 12's live grid AND 32 in
  round 14's grid** (Cloud Patterns, Treaties; researching Judaism, column 32 in both). No progress stored on any
  unknown technology. (Round 14's seven new columns all lie after live column 46, so columns 1-46 do not move.)
- **Round 14 against the frontier: 0 of 112 round-14 technologies known, 0 researchable at once; the lowest sits at
  round-14 column 46 = live column 40 (Standard Measures).** Cut-off 40 holds with 8 columns of margin.
- **Installed technologies that gain a round-14 prerequisite: 97 = 73 that gain an AND (the 73 of decision 36.1) +
  24 whose OR alternative is swapped to a round-14 tech (`a=` edges).** All 97 edges are in final's TX / the core
  patch as planned (97 of 97). **None is known, researched or holds progress; the lowest sits at live column 48
  (Civil Service, Engineering; round-14 column 49).** So no known tech gets an unknown prerequisite and the tech being
  researched (Judaism) is untouched. T1 PASS.
- Not read offline: the research QUEUE (read_save.py does not decode it) - read in the game in T4.

## T2 - load proof (+ T3 census in the same new game)

- State before T2 (03:5x): no game process; `test_stage.py status` no test install; `dllswap.py status` rebuilt16 (sha1
  dfdc436ff5e3); `bench.py status` not dirty (last r13_D2r); `integrate.py check --dll rebuilt16` exit 0; HorizonsDev
  Hidden; C: 164 GB free. Fingerprint `R14\bench\runs\fp_before_T2.json` (`tools\fingerprint.py take --art`, 9,366
  files) against `tools\fingerprint_after_install_r13.json`: added 0 / removed 0 / changed 0.
- Stale `Xml_MissingTypes.log` (12-05 21:52, six lines from r13's C8d0 reads of DT types without a stage; kept as
  `R14\bench\runs\Xml_MissingTypes_stale_before_T2.log`) deleted from the Logs folder.
- Tools: `R14\bench\go14.ps1` (= go13.ps1 with round-14 paths), scenario `R14\bench\scenarios\r14_T23_census.py`
  (new small C2C_Sol game, every seat AI; logs, counts, civics per category, engine tech dump + info-level reach
  fixpoint, every round-14 building / civic as the engine holds it, then the run ends), reference
  `R14\bench\ref\*.tsv` from `final\` by `R14\bench\t3_ref_r14.py` (510 buildings, 51 civics, 112 plan techs).
- RUN r14_T2a STARTED (no stage = rounds 1-13 as installed; baseline of load time and counts).
- **r14_T2a (DONE, no stage):** XML + Python to the main menu (watcher start -> INIT) **63 s**, INIT -> new small game 25 s,
  peak virtual 2,695 MB. Xml_MissingTypes.log: no file; PythonErr 0. Engine: 1,484 technologies (1,364 enabled, not
  TECH_DUMMY), max grid x 181, 7,842 buildings (2,374 BUILDING_HZ_), 366 civics in 21 categories (max 21), 2,417 units;
  info-level reach 1,364 / 1,364. Saves 341 / 0 new.
- STAGE IN (04:0x): `test_stage.py install --r14-unit` exit 0: 883 files (799 painted pictures, 0 stand-ins; art defines
  510 buildings + 126 splashes); tech unit r14 swapped for the installed r12 one (944 core + 652 pack; core file patched,
  1,106,602 -> 1,138,059 bytes; preflight ok). Log `R14\bench\runs\stage_install_1.txt`.
- RUN r14_T2b STARTED (stage on, the same scenario, back to back after T2a).
- **r14_T2b (DONE, stage on): loads clean.** No error box; `Xml_MissingTypes.log` NOT written (no file after the load
  and after the census); PythonErr.log 0 bytes; `resmgr.log` 0 bytes; `xml.log` 0 error / fail / missing / not-found
  lines (181 new lines against T2a = the 82 round-14 module + text files read "SUCCEEDED"). **Load time: XML + Python
  to the main menu 71 s against 63 s without the stage (+8 s), INIT -> new game 27 s against 25 s; peak virtual
  2,742 MB against 2,695 MB (+47 MB).** One back-to-back pair (the PC was quiet: nobody else running); the T4 runs
  add save-load pairs.

## T3 - content census in the game (from r14_T2b's dumps; `R14\bench\t3_compare_r14.py r14_T2b` ->
## `R14\bench\runs\t3_compare_r14_T2b.txt`; 0 FAILS)

- Counts: **1,596 technologies, 1,476 enabled (not TECH_DUMMY) = 1,476 expected**; max grid x 188 (181 before);
  buildings 8,352 (+510), civics 417 (+51), units 2,417 (unchanged). **Civics per category: max 21**; 13 categories at
  21 (Agriculture, Currency, Economy, Education, Garbage, Government, Military, Power, Religion, Rule, Society,
  Welfare, Workforce); Language 19, Immigration 20, Foreign / Justice / Purpose 20, Family / Cities / Doctrine 15.
- Every technology's cell in the engine = `weave\grid_after.tsv` (1,596 / 1,596). The 112 round-14 technologies:
  cell = plan 112 / 112, OR + AND = plan 112 / 112. Every `required_by` edge of the plan is in the engine's lists
  (155 / 155: AND gains, the 24 OR swaps with the old OR gone, edges between round-14 techs). **Info-level reach
  fixpoint: 1,476 / 1,476 enabled technologies reachable, 112 / 112 round-14.** No raw TXT_KEY name, no ':' in a
  round-14 tech name.
- Buildings: **510 / 510 resolvable by Type**; every button path exists as a file under `<mod>\Assets` (510 / 510, no
  two share a path); prereq tech as written 510 / 510; **capstone gates (`PrereqAmountBuildings` ->
  `getPrereqNumOfBuildings`) 26 / 26 with the written building and count, no extra entry**; **`PrereqOrTerrain` 16 / 16
  as written - the Pass thread (JP) 7 buildings, each Hill + Peak**; `ObsoletesToBuilding` 26 / 26; **Film Archive ->
  Television Archive (ZK -> ZL): obsoletes to and replacement = `BUILDING_HZ_TELEVISION_ARCHIVE`**; no raw TXT_KEY
  name; 126 / 126 wonders / capstones have a movie path from the engine (`Art/Movies/Horizons/hz_*.dds`).
- Civics: **51 / 51 resolvable**, button files exist 51 / 51, category + tech as written.
- Cut-off: no round-14 building or civic on a technology before column 40. The earliest homes: buildings on
  Academies / Historiography / Star Catalogues (40), Philosophy (41), Military Treatises (44), Automata / Court
  Ceremonial (45); the civic Client Kingdoms on Provincial Administration (42) - all 8+ columns past the frontier (32).
  **T3 PASS.**

## T4 - the player's save copy with round 14

- Method: `go14.ps1 -Kind STAGE` = a FRESH copy of `save_copy_r14\newest` per run (sha1 checked), every seat on AI
  autoplay (player 0 re-set at its turn start, as r13's C5 / D3), 10 turns, scenario `R14\bench\scenarios\r14_T4_save.py`
  (state at load / after the recalculation / at the end -> `state_*.tsv` in the run's out folder). **The recalculation
  question is answered through `CyGame.recalculateModifiers()`** (the Python binding of rebuilt14+ that runs exactly
  what the popup's Yes / Ctrl+Shift+R runs) - no click and no window in front needed. Stage runs call it, no-stage runs
  do not (the player gets no question without an asset change). Pairs run back to back, mirrored.
- RUN r14_T4b STARTED (stage on, recalc).
- r14_T4b (DONE, stage, recalc): see the T4 results below. STAGE OUT (`test_stage.py remove` exit 0: 883 files; core
  tech file VERIFIED byte-identical, = the archived round-12 unit VERIFIED; the tool's own note "the revert left
  differences - RESTORED from the copy taken at install" for CIV4TechInfos.xml and its .bak, then byte-identical).
  Scenario fix after T4b: "can research" now `canResearch(t, True, False)` (right now; T4b used False = ever).
- RUN r14_T4a STARTED (no stage, no recalc).
- r14_T4a DONE (results below). RUN r14_T4c STARTED (no stage, no recalc; second pair, mirrored order).
- r14_T4c DONE. STAGE IN again (`install --r14-unit` exit 0, 883 files, `stage_install_2.txt`). RUN r14_T4d STARTED (stage, recalc).
- r14_T4d DONE. STAGE OUT (`test_stage.py remove` exit 0, 883 files, core tech file VERIFIED, `stage_remove_2.txt`).

### T4 results (runs r14_T4b stage / r14_T4a base / r14_T4c base / r14_T4d stage; `bench\out\<run>\state_*.tsv`;
### timings by `bench\r11tools\timing_stats.py`)

- **Load with the stage: no error, no HOOKERROR / FATAL, PythonErr.log 0 bytes, Xml_MissingTypes.log not written** (both
  stage runs). Save load 2-4 s with and without the stage.
- **Recalculation:** `recalculateModifiers()` ran in 7.0 s (both stage runs); the state after it = the state before it.
- **Nothing lost (stage at load AND after the recalculation = no stage at load, compared field by field):** 26 cities,
  every city's building list identical (3,621 buildings), the 21 civics identical, 210 technologies, gold 245,156,
  **current research Judaism (progress 0), research queue = 1 entry (Judaism) - intact and still valid**. Technologies
  researchable right now: the same 6 with and without the stage (Magic, Central Heating, Linguistics, Judaism,
  Monarchy, Fish Salting). **The 97 re-linked technologies (T1): none known, none researchable now, none queued, none
  with progress** - sane. No round-14 building in any city at load or after 10 turns.
- **10 turns (1887 -> 1897), every seat AI:** all four runs end with Judaism at 2,980 beakers, 210 techs, 26 cities. The
  two no-stage runs end identical; the two stage runs end identical to each other; stage vs no stage differ in ONE AI
  choice: San Diego builds Tipis (core housing) and P0's gold is +18 (cause not separated: the recalculation or the
  bigger building list in the AI's choice; it is a core building, not round-14 content).
- **Turn time (turns 2-10 mean; the first turn after the load apart):**

  | run | stage | first turn | turns 2-10 mean | 10 turns total | other programs' CPU |
  |---|---|---|---|---|---|
  | r14_T4b | yes | 9.2 s | 6.97 s | 71.9 s | 35 % |
  | r14_T4a | no | 10.7 s | 7.78 s | 80.7 s | 42 % |
  | r14_T4c | no | 10.0 s | 6.80 s | 71.2 s | 35 % |
  | r14_T4d | yes | 9.3 s | 6.83 s | 70.8 s | 35 % |

  **Stage mean 6.90 s against no stage 7.29 s; the cleanest pair (T4c / T4d, back to back, equal PC load) 6.80 vs 6.83 s =
  +0.03 s per turn. The expected +0.8 s is NOT seen in this save** - within the noise (+-0.5 s; the PC carries three
  `gap.exe` compute jobs, ~18 % of the PC, not ours). Caveat: the save sits in the Ancient era, where no round-14
  building is buildable; a late-era cost can only be measured in T6.
- **Memory:** peak virtual 3,235 / 3,235 MB with the stage against 3,213 / 3,213 MB without (+22 MB); peak working set
  1,636 / 1,634 against 1,625 / 1,628 MB (+8 MB). Far below the 3,846 MB stop line.
- **Load time (XML + Python to the main menu), all six launches:** stage 71 / 71 / 69 s (mean 70.3), no stage 63 / 68 / 72 s
  (mean 67.7): about +3 s (+4 %), inside the run-to-run spread.
- Saves: every run "341 files, 0 new" (bench's check); Saves folder 351 files before and after. Nothing saved by me.
- **T4 PASS.**

- **T1-T4 RESTORED (04:5x):** no game process; `test_stage.py status` no test install; `dllswap.py status` rebuilt16
  (sha1 dfdc436ff5e3); `integrate.py check --dll rebuilt16` exit 0; `bench.py` not dirty; fingerprint
  `runs\fp_after_T4.json` against `runs\fp_before_T2.json`: **added 0 / removed 0 / changed 0 / unchanged 9,366**;
  C: 163 GB free. Kept for T5-T8: `R14\bench\` (go14.ps1, scenarios, ref tables, scripts), the save copy.

## T5-T8 (coordinator's second message, 2026-12-06)

- Stage ON again 03:44 (`test_stage.py install --r14-unit`, exit 0, 883 files; `runs\stage_install_3.txt`). No other game
  process before; C: 163 GB free.
- RUN r14_T57 STARTED 03:44:31 (kind NEW: small C2C_Sol, every seat AI; scenario `scenarios\r14_T57_spot.py`: T7 spot checks at
  turn 0, ladder values at turn 1, then T5 tech chooser opened by Python)
- r14_T57 DONE after 250 s ("R14S done"; 16 PASS / 3 FAIL, the 3 FAILs = one engine finding below). PythonErr.log 0 bytes,
  no HOOKERROR / Traceback, Xml_MissingTypes.log not written; resmgr.log 6 lines, all CORE textures of the map
  (Wheat_farm_base, plantation2a, Great_Spy_Ancient_DIFF x2, shrine_Water_GLOSS x2) - none of round 14. Saves: bench
  restored the 10 autosaves the new game's rotation had deleted + AutoSave_Initial (its own backup); afterwards the
  Saves folder = the manifest before the run (351 files; only the WorldBuilder scratch file differs, as in every run).

### T5 results (tech screen; run r14_T57, stage on; offline from the T2 dumps)

- **Offline, the whole grid (r14_T2b `tech_dump.tsv`, hidden = disabled and era >= Galactic, the screen's own rule):**
  1,476 visible cells in 187 used columns (1-188; column 187 empty, as column 180 is in round 13's grid), rows 1-19.
  **No overlap anywhere** (no two cells of one column less than 2 rows apart; round 13's grid: 0 too). Columns 182-188 (the
  last seven): 6 / 9 / 6 / 5 / 2 / 0 / 1 cells, all apart. **1,483 arrows (652 into round-11..14 HZ techs), none backwards
  or within one column**; spans 1 col 1,336, 2 cols 107, 3 cols 30, 4 cols 5, longer 5. AND-prerequisite icons per cell
  at most 5 (as before). Long arrows whose run passes a cell of the same row: 29 (round 13's grid: 28) - cosmetic, not new.
- **In the game:** `CvScreensInterface.showTechChooser()` opened the screen (maxX 69,930 px at 1024 x 768); every cell
  drawn by the screen's own `refresh(all, True)` in 37.3 s with **no Python error: 1,476 of 1,476 cells**; the screen
  object, counted through a wrapper, drew **4,354 arrow pieces for the 1,483 arrows**; `scrollTo(end)` = maximum scroll
  68,536, **the last technology (Kardashev Ascension, column 188) inside the window**; screen hidden and closed cleanly.
- Pictures: **OWED** - the game draws nothing while another window has the foreground (SHOTS.md), and foreground
  sessions are not allowed for this bench. What a picture would show (cells, arrows, scroll end) is proven above by code.
- **T5 PASS (pictures OWED).**

### T7 results (spot checks by Python in run r14_T57: new small C2C_Sol game, cities made by `initCity`)

| check | result |
|---|---|
| JD Capstone Deed: Notary's Office +1 gold, Cadastral Office +1 gold, Parcel Map Office +1 research, in the capstone's city AND the other city | **PASS** when built: each delta exactly the XML value, once, in both cities; own commerce 3/0/2; taken away -> back to before |
| JM Capstone Measure (Weigh House, Scale Works, Weights and Measures Office, Hallmarking Hall) | **PASS** when built (6 building-city pairs, each once); own 0/3/0 |
| NX Capstone Index (Classified Reading Room +4 research +1 culture, Library School +4, Documentation Centre +4) | **PASS** when built (5 pairs, each once); own 0/6/3 |
| ... the same after `recalculateModifiers()` | **FAIL - ENGINE, not round 14** (see below): in the OTHER city every per-building bonus counts TWICE after the recalculation (e.g. Classified Reading Room research 7 -> 11, Notary's Office gold 4 -> 5); the capstone's own city stays right |
| Library of Congress | **PASS**: no free Library (0 -> 0); research modifier of its city 48 -> 58 (+10), other city 74 -> 74, player -26 -> -26 (local only); own commerce 0 / 11 / 4 |
| Index Medicus with a Healthcare Megacomplex | **PASS**: city with Hospital + Medical Clinic + Megacomplex (active: only the Megacomplex) research 141 -> 143 = +2 once (decision 34 holds); city with a Hospital only +2; Index Medicus taken away -> back |
| ladder rung at 16 and 160 cities (Scandinavia 16 cities, Korea 160 cities by `initCity`, both every technology of era <= 7; `AI_civicValue` read at turn 1, after their own civics turn) | **PASS for all 13 round-14 rungs**: each above the rung before at 16 AND at 160 cities, e.g. Transit-Oriented Development 339 / 3,380 vs Town and Country Planning 335 / 3,327; Language Revitalization 855 / 8,395 vs Plain Language 814 / 8,163 (both AIs ADOPTED it in turn 0 - the offline model's "AI stall" lines are not borne out); Corps System 179 / 1,018 vs Drill and Volley 171 / 1,010. Table `bench\out\r14_T57\ladder_values.tsv` |
| ... the rung AFTER a new one (AI view) | two small stalls at 160 cities in Family: Protected Childhood 2,309 < Married Women's Property 2,323 (-0.6 %), Habitat Natalism 2,902 < Multigenerational Homes 3,061 (and a tie 412 / 412 at 16). At 16 cities every following rung climbs. NOT a rule breach (the rule is about the new rung against the one before); noted for decision 30 |
| World Wonder splash movie | **PASS**: Library of Congress -> `Art/Movies/Horizons/hz_library_of_congress.dds` (172,928 bytes); all **126 of 126** round-14 movie defines resolve to a file under `Assets` |
| space rule (also T6's last question) | **PASS**: player 0 given every technology; one Earth city and one each on Lunar regolith, Martian plains, cislunar space, inner solar system. canConstruct (cost ignored) of the 510: Earth city 187 Earth + **0 space**; Lunar **0 Earth** + 2 Lunar; Martian **0 Earth** + 1 Martian; Cislunar 12 + the 2 that list Earth AND Cislunar; Solar System the same. No building outside its map categories |

**Engine finding (the recalculation doubles `GlobalBuildingExtraCommerces`; pre-existing; not a round-14 defect).**
Source (c2cbuild16): `CvCity::processBuilding` adds the owner's per-building change when a city processes a building
(`CvCity.cpp` 4754: `changeBuildingCommerceChange(eBuilding, c, iChange * owner.getBuildingCommerceChange(eBuilding, c))`),
and `CvPlayer::changeBuildingCommerceChange` (`CvPlayer.cpp` 27521-27540) pushes a new change at once into every city that
HAS the building. During `CvGame::recalculateModifiers()` the cities are re-processed one after the other, so a city
processed after the source building's city receives the change twice (pushed by the source, then added again when it
re-processes its own copy); cities processed before it get it once. By the source a later recalculation clears the totals
(`CvPlayer.cpp` 28386) and gives the same doubled state again (it does not grow - not measured); taking the source building away afterwards leaves one share behind. It hits every user of the tag:
83 core buildings, about 340 in the installed modules, and round 14's 63 (26 capstones, Index Medicus ...). It shows only after a
recalculation (Ctrl+Shift+R or the "recalculate?" question after an asset change - which installing round 14 asks once).
Fix belongs to a later engine round (e.g. skip the push in `CvPlayer::changeBuildingCommerceChange` while
`GC.getGame().isRecalculatingModifiers()`, or let the source not push during the recalculation). Log lines: `bench\out\r14_T57\bench.log`
"R14S FAIL T7a ...".
- **T7 PASS for round 14's content (every check); one engine finding (above) for a later engine round.**

### T6 runs

- RUN r14_T6a STARTED 03:56:58 (kind STAGE = fresh copy of the save copy, every seat AI, stage ON; scenario `scenarios\r14_T6_soak.py`: recalculation, then every civilization granted every enabled technology of era <= 7 = up to column 144 of round 14's grid (column 137 of round 13's); turns until 2,700 s of turn time have passed)
- r14_T6a DONE ("R14A done": 209 turns 1887 -> 2096 in 2,704 s of turns; no HOOKERROR / Traceback). Saves: the 10 rotated autosaves + AutoSave_Initial restored by the bench.
- Stage OFF 04:51:43 (`test_stage.py remove` exit 0: 883 files removed, core tech file VERIFIED byte-identical, r12 unit VERIFIED; `runs\stage_remove_3.txt`); status = no test install.
- RUN r14_T6b STARTED 04:51:43 (kind STAGE but stage OFF = the round-13 game; fresh copy of the same save copy; same scenario, same recalculation and same era <= 7 grant; exactly 209 turns; the scan list = 3,200 installed buildings of eras 2-7 (`ref_base`, `t6_baselist.py`) as the AI-uptake baseline)
- r14_T6b DONE ("R14A done": exactly 209 turns 1887 -> 2096, 2,516 s of turns; no HOOKERROR / Traceback; PythonErr.log 0
  bytes). The round-13 game (stage off) loaded the save copy and played 209 turns - this is also T8's "a round-13 game
  still loads". Saves: the bench restored the rotated autosaves; the Saves folder = the manifest (351 files, only the
  WorldBuilder scratch file differs).

### T6 results (AI soak; `runs\t6_r14_T6a.txt` = per civilization, `runs\t6_compare.txt` = stage against no stage)

- **Set-up:** the player's save copy (turn 1887; 18 civilizations + 1 that split off later = 19; player 0 America 26
  cities, the AIs 1-4 cities each), every seat AI. `recalculateModifiers()` in both runs, then EVERY civilization was
  granted every enabled technology of **era <= 7 (Information) = up to column 144 of round 14's grid** (= column 137 of
  round 13's grid, so both runs get the same 1,047 core technologies; the stage run in addition the 88 round-14
  technologies of those eras): 18,811 grants in 115 s. Run r14_T6a WITH the stage until 2,700 s of turns had passed
  (209 turns), then r14_T6b WITHOUT the stage, back to back, from a fresh copy of the same save, the same 209 turns. Out
  of reach by design: round 14's eras 8-10 (64 buildings, 24 technologies, Four-Day Week and Moonshot Missions): no
  civilization researched past era 7 in 209 turns (all ended on the Nanotech era gate).
- **Turn time, late game (126 turns compared: the first turn and the turns that carry the scenario's building scan
  left out):** stage **12.48 s** against no stage **11.81 s = +0.67 s per turn (+5.7 %)**, median of per-turn
  differences +0.77 s; by thirds +0.29 / +0.41 / **+1.32 s** (turns 2028-2097). Equal PC load in both (other programs 34.7
  / 34.6 %, three `gap.exe` jobs not ours). The two games diverge (the stage AIs build round-14 buildings), so part of
  the growth is the games', not the content's. This is the cost the T4 brief expected (+0.8 s) - it shows only once
  round-14 content is reachable (T4's Ancient save: +0.03 s). **Memory:** peak virtual 3,340 MB against 3,311 MB
  (+29 MB), working set 1,756 / 1,743 MB; stop line 3,846 MB.
- **What the AI builds (stage run; "could" = distinct round-14 buildings a civilization could build at one of the scans
  every 5 turns or built; "built" = distinct ones it built):**

  | civilization | Classical | Medieval | Renaissance | Industrial | Atomic | Information | total |
  |---|---|---|---|---|---|---|---|
  | 0 America (26 cities) | 17 / 2 | 30 / 8 | 40 / 3 | 45 / 6 | 80 / 2 | 28 / 0 | 240 / 21 |
  | each of the 18 AIs (1-4 cities) | 13-14 / 0 | 26-28 / 0-1 | 28-36 / 0 | 31-37 / 0 | 54-77 / 0 | 19-29 / 0 | 172-218 / 0-1 |
  | **all 19** | 268 / 2 | 511 / 19 | 624 / 3 | 651 / 6 | 1,316 / 2 | 451 / 0 | **3,821 / 32** |

  Per civilization row by row: `runs\t6_r14_T6a.txt`. Built: 32 (civilization, building) pairs of 21 distinct ORDINARY
  buildings - Bellfounder's Loam Yard (JL) by 12 civilizations, the rest once each, all by America except one per AI
  (Weigh House, Scale Works, Weights and Measures Office, Notary's Office, Land Registry, Mountain Road Depot, Drove
  Road Station, Coaching Inn of the Pass, Signal Box, Signal Works, Chiming Tower, Cloth Hall, Worsted Mill, Specimen
  Room, Truce Observers' Post, Tunnel Portal Works, Weir Keeper's House, Colour Standards Office, Carpenter's Framing
  Yard, Building Archive). **No world wonder (48 were buildable), no national wonder, no capstone** (no gate - 2 + 2
  copies of two buildings - was met in 209 turns).
- **Against the installed content of the same eras (no-stage run, 3,200 installed buildings of eras 2-7, pairs that
  stood at the load left out):** the AIs built **4.3 %** of the new (civilization, building) pairs they could build
  (Classical 5.0, Medieval 7.2, Renaissance 3.6, Industrial 5.9, Atomic 1.2, Information 1.0 %; 5 of 356 buildable world
  wonders), against **0.8 %** for round 14 (0.7 / 3.7 / 0.5 / 0.9 / 0.2 / 0.0 %). **The AI picks round-14 buildings about
  a fifth as often as comparable installed buildings.** Not an error; a balance / AI-value note for a later pass (their
  value to the AI, not their function).
- **Civics (decision 30, one by one):**
  1. *Does an AI climb each pack ladder without stalling?* After the grant every AI went straight to the highest rung
     it had: Language -> **Language Revitalization (round 14) by all 19**; Urbanism -> Transit-Oriented Development
     (round 14) by 9, Compact City or Grand Manner by the rest; Doctrine -> Networked Forces (all); Family -> Beanpole
     Families (all). The other new rungs (Married Women's Property, Family Allowances, Parental Leave, Improvement
     Commissions, Functional City, Corps System, Flexible Response, AirLand Battle) sit BELOW the top reachable rung, so
     an AI that jumps does not stop on them - as intended. **No AI stalled on a new rung.** Two (America at turn 2055,
     Siam at 2048) later stepped DOWN from Language Revitalization to Plain Language (the rung before) and stayed there.
     With T7's values (every new rung above the one before at 16 and 160 cities) this is the AI's whole-set choice in
     those empires, not a broken rung. Note for decision 30.
  2. *Do AIs ever pick Four-Day Week, Hazardous Waste Manifests, Race to the Moon?* **No.** Hazardous Waste Manifests
     (era 7) and Race to the Moon (`CIVIC_HZ_SPACE_RACE`, era 6) were available to every civilization for 209 turns and
     never adopted; Four-Day Week (era 8, Automated Robotics) was never reachable in this soak.
  3. *Is Detente's free military upkeep too strong?* **Never adopted** by any of 19 AIs in 209 turns (available, era 6),
     so the soak shows no sign of it being too strong for the AI; the player's side is not measured here.
  - Adopted round-14 civics in all: Language Revitalization 19, Transit-Oriented Development 9, Pay As You Throw 2,
    Developmental State 1, Development Assistance 1 (then left for Solar Compact). **Flip-flops (A > B > A) involving a
    round-14 civic: 0.** 46 of the 51 round-14 civics were never chosen (list in `runs\t6_r14_T6a.txt`).
- **Errors:** none (no HOOKERROR, no Traceback, PythonErr.log 0 bytes in both runs).
- **Space rule:** no round-14 space-only building was buildable or built in any city of the save (it has no off-Earth
  city); the positive / negative proof on real space plots is T7's (PASS).
- **T6 PASS** (no error, no misplaced building, no flip-flop; turn cost +0.67 s late game; notes: low AI uptake,
  two step-downs from Language Revitalization, decision-30 civics never chosen).

### T8 results (remove proof)

- Stage OFF since 04:51 (before r14_T6b): `test_stage.py remove` exit 0, core tech file VERIFIED byte-identical, the r12
  tech unit VERIFIED; `test_stage.py status` = no test install.
- **Fingerprint** `runs\fp_after_T8.json` against `runs\fp_before_T2.json`: **added 0 / removed 0 / changed 0 / unchanged
  9,366** - `<mod>\Assets` is exactly what it was before T2.
- **A round-13 game still loads:** r14_T6b loaded the player's save copy with the stage off and played 209 turns, no
  error (above).
- `integrate.py check --dll rebuilt16` exit 0 (`runs\check_after_T8.txt`); `dllswap.py status` = rebuilt16 (sha1
  dfdc436ff5e3); no game process; bench state not dirty; Saves folder = its manifest (351 files); C: 163 GB free.
- **T8 PASS.**

## VERDICT: INSTALL

Reasons: T1-T8 pass for round 14's content. The frontier is safe (nothing at or below the player's column 32); the
pack loads with no XML / Python / art error; the census matches the plan (1,476 technologies, 510 buildings, 51 civics,
26 gates, 16 terrain lists); the player's save loads with nothing lost; the tech screen draws all 188 columns without
overlap or error; capstones, Library of Congress and Index Medicus give exactly their XML values once; every new ladder
rung beats the rung before at 16 and 160 cities; all 126 splash movies resolve; no building is buildable outside its
map categories; the AI soak ran 209 late turns without an error or a flip-flop; the stage comes off without a trace.
Cost: +0.67 s per late turn (+5.7 %), +29 MB peak memory, about +3 s load.

Not blockers - for later rounds (none of them is a round-14 defect that a fix pass must clear first):
1. ENGINE: `recalculateModifiers()` doubles `GlobalBuildingExtraCommerces` in cities processed after the source
   city (T7; pre-existing, hits 83 core + ~340 installed + round 14's 63 buildings). The install asks the player the
   recalculation question once; the same doubling already follows every earlier recalculation.
2. AI uptake: round-14 buildings are chosen about a fifth as often as installed buildings of the same eras; no wonder or
   capstone in 209 turns (T6). A later AI-value / cost look.
3. Decision 30: Hazardous Waste Manifests, Race to the Moon and Detente never adopted; two AIs stepped down from
   Language Revitalization to Plain Language; at 160 cities the AI ranks Protected Childhood and Habitat Natalism below
   the new Family rung before them (T7).
4. Pictures of the tech screen OWED (T5; no foreground session allowed).
5. resmgr.log: 6 CORE map textures missing in a new game (not round 14).

- **T5-T8 RESTORED (05:38):** no game process; stage off (`test_stage.py status`: no test install); `dllswap.py status`
  rebuilt16; `integrate.py check` exit 0; fingerprint 0 / 0 / 0 against before T2; Saves folder 351 = manifest.

## T9 - live load proof (round 14 INSTALLED 06:06, decision 38; coordinator's third message)

- Before: no game process; engine rebuilt16 (sha1 dfdc436ff5e3); no `Xml_MissingTypes.log` in the Logs folder; the player's newest save unchanged (sha1 A86DADA1... = the save copy); live `Assets` (size:mtime, fp_r14 method, `bench\t9_fp.py`) = the installer's `tools\_stageb\fp\after_install.json`: 0 changed / 0 added / 0 removed of 10,194. (One read-only `test_stage.py status` was run at 06:13:56 out of habit - it changes nothing; not used again.)
- RUN r14_T9a STARTED 06:13:56 (kind NEW, installed game, scenario `r14_T23_census.py`: logs, counts, census)
- RUN r14_T9b STARTED 06:15:53 (kind STAGE = fresh copy of the save copy in the INSTALLED game, every seat AI; scenario `r14_T4_save.py` with scn_recalc=1, 5 turns)
- **r14_T9a (new small C2C_Sol game, installed game): DONE, clean.** `Xml_MissingTypes.log` not written; PythonErr.log 0
  bytes; xml.log 0 error lines; resmgr.log EMPTY; no HOOKERROR. Census: 1,596 technologies, **1,476 enabled**, max column
  188, all 1,476 reached; **510 of 510 round-14 buildings, 51 of 51 civics resolvable**; civics per category max 21.
  `tech_dump` / `bld_dump` / `civ_dump` / `reach` are **byte-identical to T2b's** (the stage run). `t3_compare_r14.py
  r14_T9a`: every check OK, "FAILS: none" (cells, plan, 155 edges, buttons, 26 gates, 16 terrain lists, ZK->ZL, 126
  movies, cut-off).
- **r14_T9b (fresh copy of the save copy, installed game, `recalculateModifiers()` in place of the question, 5 turns):
  DONE, clean.** PythonErr.log 0 bytes, no HOOKERROR, no Xml_MissingTypes.log; recalculation 7.7 s. **`state_load.tsv` and
  `state_recalc.tsv` are byte-identical to T4d's (the T4 stage run)**: 26 cities, 3,621 buildings (every city's list),
  the 21 civics, 210 technologies, gold 245,156, research Judaism with queue 1 intact, the same 6 researchable
  technologies, the 97 re-linked technologies plain unknown. After 5 turns (1887 -> 1892): Judaism 2,975 beakers, queue
  intact, 26 cities, 3,685 buildings, no round-14 building. Turns 2-5 mean 7.24 s; load to menu 76 s. resmgr.log: the
  same core textures as the no-stage T4 runs (14 distinct names, none of round 14).
- **After T9 (06:19):** no game process; `integrate.py check --dll rebuilt16` exit 0 ("generation installed: r14";
  `runs\check_after_T9.txt`); `dllswap.py status` rebuilt16 (sha1 dfdc436ff5e3); Saves folder 351 files = the manifest
  (only the WorldBuilder scratch file, as in every run; the bench restored the rotated autosaves); live `Assets`
  fingerprint `runs\fp_after_T9.json` = the installer's `after_install.json`: **0 changed / 0 added / 0 removed of 10,194**.
  `HZ\engine` (r14-engine's rebuilt17 work) not touched.
- **T9 PASS: the installed round 14 loads and plays the player's game exactly as the test stage did.**

## T10 - why the AI rarely builds round-14 buildings (coordinator's fourth message)

- Before: no game process; live `Assets` = `after_install.json` (0/0/0 of 10,194, `runs\fp_before_T10.json`).
- RUN r14_T10 STARTED 06:22:51 (installed game, fresh copy of the save copy, every seat AI; scenario `scenarios\r14_T10_aidiag.py`: recalculation + T6's era <= 7 grant, America's 5 largest cities + 3 AI capitals measured through the engine's city-AI log for one choice, then 30 turns watched)
- r14_T10 FAILED at its start (06:26): the scenario's queue printer read a unit order's `iData1` as the unit type (C2C packs the type in its low 16 bits, `CvStructs.h` OrderData) -> AttributeError before the city-AI log was switched on; game stopped by me 06:27, driver restored the autosaves. Fixed (`iData1 & 0xFFFF`)
- RUN r14_T10b STARTED 06:28:13 (same scenario and keys)
- r14_T10b done 06:44 (30 turns, 1887 -> 1917). Its one logged choice (turn 1888) holds NO building value: after the era grant every city of every civilization pushed a city-defence unit first (BBAI.log: 'pushes production of unit Modern APC with UNITAI city defense' in every city) - the 30-turn history and the world gains are kept. The scenario got `ctl:scn_diag=K` / `scn_diaglen` to log later turns.
- RUN r14_T10c STARTED 06:44:45 (same start; queues emptied and city-AI log on at turn t0+10 for 3 turns, end at t0+13)
- r14_T10c done 06:52: city-AI log on turns 1897-1899 holds again NO building value - all five American cities and Keleia kept pushing 'Modern APC with UNITAI city defense' ('requests 468 floating defender strength at priority 800', threat level 61 of total 3,688); Bangkok / Thebes stayed empty or on Pioneers. The scenario got `ctl:scn_def=N` (N best city-defence units in every city of every civilization after the grant).
- RUN r14_T10d STARTED 06:52:21 (same start + `scn_def=4`; log on turns t0+1..t0+3; 30 turns)
- r14_T10d (06:52-06:59, stopped by me after the log turns): 212 Mechanized Infantry given (4 per city); Washington now 'adequately defended', but turns 1888-1890 again hold no building value: every measured city's queue stayed EMPTY and the log has 3 pushes in 53 cities - the grant's civic switches put the civilizations into ANARCHY, and `CvCityAI::AI_chooseProduction` returns at once in anarchy (CvCityAI.cpp 811-813). Driver restored the autosaves.
- RUN r14_T10e STARTED 06:59:30 (same start + `scn_def=4`; queues emptied and log on turns t0+10..t0+12; 30 turns)
- r14_T10e done 07:15 (30 turns, defenders given): log turns 1897-1899 empty again; the measured cities' production heads stay EMPTY from the queue clearing until turn 1913-1915 (Keleia 1913, the five American cities 1915) - i.e. about 26 turns of anarchy after the grant; then they choose Alkali Works / Steam Cracker (pack), Foundry / Steel Smith / University / Mining Camp (core). The scenario got `scn_diag=-1` (start the log on the first turn no measured civilization is in anarchy) and an ANARCHY line per turn.
- RUN r14_T10f STARTED 07:16:08 (same start + `scn_def=4`, `scn_diag=-1`, log 3 turns, end 4 turns after the log starts, cap 60 turns)
- r14_T10f done 07:26: anarchy measured (ANARCHY lines): all 18 civilizations from the grant to turn 1909, the last one out at 1919 (player 0: 26 turns). Log turns 1915-1917 (3,566 value lines in the 8 cities): every choice came from the FIRST building call, 'really easy production trumps everything' (`AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2)`, CvCityAI.cpp 1649; flags 00000004 only): Smith (Steel) 75,000, Steam Cracker 26,641, Alkali Works 15,591, University, Foundry, Mining Camp. Tables `runs\t10_values_r14_T10f.txt`. The scenario got `scn_give` (the buildings that scored above 0 in that call, 810 city-building pairs, `ref\t10_give_production.tsv`, are given to the measured cities at the log start so the log reaches the later focus calls).
- RUN r14_T10g STARTED 07:31:36 (as T10f + `scn_give`)
- r14_T10g done 07:41: 810 production-call buildings given; the measured cities chose AGAIN only through production-focus calls (newly enabled Electroplating Works, Assembly Plant, Engineering School, Mathematics Department, International Port, Nano Research Department); of 53 cities only Pak Kret (Thai) reached later calls (flags 00000002 food, 00000016 food+production+research = the economy call, 00004000 world wonder, 00040000 property). Tables `runs\t10_values_r14_T10g_00000016.txt` and below.

### T10 results (all measured; nothing in the game's files changed)

Tools: `scenarios\r14_T10_aidiag.py` (keys `scn_def`, `scn_diag`, `scn_diaglen`, `scn_after`, `scn_give`), `bench\t10_offline.py`
(XML: cost / flavor / prerequisites -> `runs\t10_offline.txt`, `runs\t10_buildings.tsv`), `bench\t10_values.py <run> [flags]`
(BBAI.log join -> `runs\t10_values_*.txt|tsv`). Values = the engine's own "base value" / "final value" lines
(CvCityAI.cpp 4262 / 4354); ranking score = final x 1.125 x 100 / (turns + 3) (4380-4399).

**1. The soak itself (artefacts, measured on T6's start = save copy + era <= 7 grant):**

| what | measurement |
|---|---|
| anarchy | the grant's civic switches put ALL 18 civilizations into anarchy from turn 1888; still 18 of 18 at 1909, last out at 1919 (player 0: 26 turns). `CvCityAI::AI_chooseProduction` returns at once in anarchy (811-813): T6 lost ~26 of its 209 turns (T6b built 41 new pairs in turns 1888-1896, all found at the 1892 scan) |
| defence wave | without extra defenders America's five largest cities pushed 'Modern APC with UNITAI city defense' every turn for 30 turns (T10b: 177 of 240 city-turns a unit, 58 empty, 5 a building; 'requests 468 floating defender strength'); T10b's 53 cities completed 59 priced buildings in 30 turns, all core, half of them animal camps / enclosures |
| backlog | 650-860 buildable buildings per measured city (r14 153-212 of them); 84-121 per city score above 0 in the production call |
| who decides | in 3 logged turns ALL choices of the 8 measured cities came from production-focus calls (flags 00000004; the first is 'Really easy production trumps everything', `AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2)`, 1649); after giving them every building with a production value (810 pairs) they chose production buildings again; 1 city in 53 reached the economy call |

**2. Values in the deciding call (flags 00000004, T10f, 8 cities, ordinary buildings):**

| group | n | value > 0 | value/1000 hammers, median of those > 0 | p90 | cost median |
|---|---|---|---|---|---|
| core | 1,163 | 19 % | 156 | 839 | 2,280 |
| pack (rounds 1-13) | 1,063 | 25 % | 32 | 131 | 3,480 |
| round 14 | 1,276 | 26 % | 26 | 67 | 5,298 |

Per era (value/1000h among > 0, round 14 / pack / core): Classical 60 / 77 / 59, Medieval 52 / 50 / 351, Renaissance
37 / 32 / 548, Industrial 22 / 37 / 150, Atomic 12 / 13 / 274, Information 6 / 10 / 44. Round 14 = the pack in the AI's
eyes; core is 5x ahead because its winners are a few outliers: Smith (Steel) 75,447 (35,300 per 1000h), Foundry, Town
Clock, University (+ 'enables' halves), Factory, Levee - production % modifiers, resource makers and enablers. Same
effect, same price per unit: a +2 production-yield building is worth ~50-60 per production point in all three groups
(Washington); round 14's production-yield buildings cost more (median 4,350 vs pack 3,090, core 2,460 = later
columns), so per hammer they earn 0.44 vs 0.60 vs 0.94 production per 1000 hammers. Best round-14 building per city
ranks 5-14 (Bellfounder's Loam Yard in 5 of 8 cities = the one T6 saw 12 civilizations build); the AI builds the
top few. Economy call (flags 00000016, Pak Kret, 257 joined): value > 0 r14 36 % / pack 31 % / core 21 %; mean
value/1000h 8.6 / 7.2 / 192 (core = Arboretum 7,103, Inventor's Workshop 3,567, Apiary 2,579, Community Garden 895);
best r14 ranks 8 and 9 (Academy Prize Committee, Cossist's Study).

**3. The five candidates, one by one:**

- **(a) cost:** against neighbours of the same kind on columns c-1..c+1 (pack included) round 14 = 1.00 (all eras, all
  kinds, `runs\t10_offline.txt`). Against CORE ordinary buildings on columns c-2..c+2: 0.92-1.00 in every era except
  Atomic 1.41 (111 buildings; r14 Atomic uptake in T6 0.2 % vs pack 1.4 / core 1.3 %) and Transhuman 1.47 (29). 100 of
  327 round-14 ordinary buildings are above 1.05 x the core median (64 Atomic, 27 Transhuman), median factor 0.71.
- **(b) effects:** value per unit is the same across groups (above); what differs is WHICH effects: round 14 leans on
  culture / gold / research commerce (41 / 43 / 30 % of its buildings), properties (67 %), commerce % (12 %) - effects
  the production call scores 0 or near it (com_cult > 0 in 8 %, com_res 15 %, happy 12 %, health 9 %, gp_rate 0 % of
  carriers) - and has almost no food (3 %) or yield % modifiers (1 %, the strongest scored effect: median 87 per 1000h
  for r14's 16). `GlobalBuildingExtraCommerces` (12 % of r14, 3 % of core) is never read by the building value at all
  (no reference in CvCityAI.cpp; data member `m_aGlobalBuildingCommerceChanges`, CvBuildingInfo.cpp 2113): value 0.
- **(c) flavor:** does NOT enter the production choice. `AI_scoreBuildingsFromListThreshold` uses
  `AI_buildingValueThreshold` (no flavor); flavor is added only in `AI_buildingValue` (4660-4669), used for free
  buildings, tech value (CvPlayerAI 5792), civic value (13955 ff.) and unit AI. Round 14's lower flavor sums (ordinary
  5.0 vs pack 6.5, core 3.6) change nothing here - core has the lowest and builds most.
- **(d) gates:** of round 14's era 2-7 buildings, 204 were never buildable anywhere in T6's 209 turns: 136 behind a
  building prerequisite (round 14 ordinary 29 % carry one, pack 48 %, core 73 %), 28 obsolete by a granted technology
  (with replacements - a soak artefact: buildable before that tech in a real game), 33 need power (`bPrereqPower`; r14
  16 %, pack 7 %, core 17 %), 13 bonus / terrain gates, 1 other (Al-Qarawiyyin). The uptake shares only count buildable pairs.
- **(e) wonders:** NOBODY builds world wonders in this soak: T6 new pairs core 1 of 1,078, pack 2 of 2,546, round 14 0 of
  670 (0.5 expected at the pack's rate). Mechanism: the world-wonder call scores a wonder only in a city of production
  rank <= 3 (+10, then its full value: 4994-4999), the opportunistic wonder build needs production rank <= 2-3, size > 3
  and a roll (3336-3378), and the production call comes first; in Pak Kret's wonder call all 31 r14 and 59 pack wonders
  scored 0, 3 of 29 core. Value or cost of round 14's wonders is not the cause.

**4. T6 recounted by group (new pairs only):** ordinary core 4.8 % (151 / 3,164), pack 2.9 % (80 / 2,771), round 14
1.0 % (32 / 3,151); at the pack's per-era rates round 14 would have built ~75 (era mix: 36 % of its pairs are Atomic,
where everyone builds 0.2-1.4 %). Infill vs thread (deciding call): infill 81 % at value 0, thread 72 %; best batches
JP / JM / JY / JD (value/1000h median 21-31, 9-50 % at 0: production or gold yields), worst JE / JG / JN / JR / JU / NK /
ZJ (100 % at 0).

**5. Verdict on the cause:** the "fifth" is mostly the soak and the engine's production-first cascade, not round 14's
numbers: 26 turns of anarchy, a defence wave, and a backlog of ~800 buildings judged first by production value,
where every group's non-production buildings score 0 and the few core outliers win. Within the AI's value function
round 14 is priced and valued like the pack (median value per hammer 26 vs 32 among those that score; more of
round 14 scores at all). The remaining real gap against the pack is its era mix (Atomic-heavy) and its effect mix
(commerce / property / specialists rather than production or food).

**6. ONE uniform correction:** clamp every round-14 ORDINARY building's `iCost` to at most the median `iCost` of core
ordinary buildings on technologies in columns c-2..c+2 (100 buildings change, 64 Atomic + 27 Transhuman, median
factor 0.71; wonders and capstones untouched). Expected effect, recomputed on T10f's measured values: round-14 Atomic
value per 1000 hammers (median of those > 0) 12.1 -> 15.3 (pack 13.2), all eras 25.5 -> 27.3; the best round-14 rank per
city is unchanged in 7 of 8 cities (Keleia: 3 instead of 2 round-14 buildings in its top 20). So it is a fairness fix
for the one mis-priced column range, NOT an uptake fix: no uniform price or flavor pass makes the AI pick commerce or
property buildings while production buildings are on offer. Not recommended: a flavor rule (flavor is not in the
choice). If uptake itself matters, it needs either a production / food component on chosen kinds (a design change
against the PRIMER's 'no stronger than live neighbours') or an engine change to the cascade (r14-engine's field).

- **After T10 (07:53):** no game process; `integrate.py check --dll rebuilt16` exit 0 (`runs\check_after_T10.txt`);
  `dllswap.py status` in use rebuilt16 (sha1 dfdc436ff5e3); Saves folder 351 files = the manifest (0 missing, 0 new,
  only the WorldBuilder scratch file changed, as in every run; the bench restored the rotated autosaves after each of
  the 7 runs); live `Assets` fingerprint `runs\fp_after_T10.json` = `after_install.json`: **0 changed / 0 added / 0
  removed of 10,194**. `HZ\engine` not touched. C: 161 GB free. The player's saves untouched (copies only).

## T11 - engine rebuilt17 (decision 39, `ENGINE_R17.md`; coordinator's fifth message)

- Before: no game process; `dllswap.py status` in use rebuilt16 (dfdc436ff5e3), available rebuilt17 sha1 0c6e281e9dce (= ENGINE_R17.md section 6). Engine swaps by `engine\dllswap.py use` only (paper section 5); `verify_dll.py` never run.
- Scenarios: `scenarios\r14_T11_engine.py` (NEW game: (g) capstones + Index Medicus with the source first / middle / last of 5 cities, two recalculations each; (k) a Python-written value; (c) steps 1-7 of the paper) and `scenarios\r14_T11_save.py` (save copy: complete per-city commerce dump at load / after recalc 1 / recalc 2 / after N turns / before a save; `gbec.tsv`).
- (h) NOT TESTABLE with installed content: no XML file under `Assets` carries a civic `<BuildingCommerceChanges>` (grep of every *.xml: 0 files), so `CvPlayer::processCivics` 18377 never pushes in this game; changing content is outside this task.
- RUN r16_T11e STARTED 07:52:47 (rebuilt16; kind NEW; r14_T11_engine.py)
- r16_T11e done 08:01 (rebuilt16; 3 PASS / 12 FAIL, PythonErr.log 0 bytes): every capstone position doubles at the recalculation as in T7a; Index Medicus gives +2 once BEFORE a recalculation and 0 after it (the scenario now logs its and the Hospitals' has / active state per step); (c): in step 5 player 1's taken A has no deed (a national wonder does not change owner), so step 6 had nothing to double - the scenario now gives player 1 its own deed in A (step 5b) before step 6. Re-run on both engines.
- RUN r16_T11e2 STARTED 08:02:21 (rebuilt16; kind NEW; r14_T11_engine.py with step 5b and Index Medicus state rows)
- r16_T11e2 done 08:11 (rebuilt16; 3 PASS / 12 FAIL): capstones double as before; (c) steps 0-7 incl. 5b all follow the invariant and step 6 / 7 leave step 5b unchanged EVEN in rebuilt16 (player 1's taken A is last in player 1's city order, so its deed is processed after every Notary - the order rebuilt16 gets right); Index Medicus: after any recalculation every Hospital / Clinic / Megacomplex AND Index Medicus itself are has 1 / active 0 in these new size-1 turn-0 cities (the recalculation's building checks disable them - not a commerce question), so (g) for Index Medicus is moved to the save copy (America's real cities): `r14_T11_save.py` `scn_gtest=1` runs (g) for the three capstones and Index Medicus there, after the 10 turns.
- RUN r16_T11s STARTED 08:12:38 (rebuilt16; kind STAGE = fresh save copy; r14_T11_save.py: dumps load / recalc1 / recalc2, 10 turns, dump end, (g) on the save)
- r16_T11s done 08:22 (rebuilt16): dumps load / recalc1 / recalc2 / end (59 cities, 6,797 city-buildings), recalc 5.9 s; (g) on the save: capstones BAD in 36-100 of 78-104 pairs per position (doubling); Index Medicus 0 pairs (America has no Hospital in 4580 BC) - the save (g) now prepares Hospitals, their bonuses and the source cities' prerequisites.
- ENGINE SWAP 08:24: `dllswap.py use rebuilt17` -> 'in use now: rebuilt17 (10457088 bytes, sha1 0c6e281e9dce)'
- RUN r17_T11s STARTED 08:23:14 (rebuilt17; kind STAGE; r14_T11_save.py as r16_T11s + saveGame at the end + (g) with Index Medicus prepared) - back to back with r16_T11s for (j)
- RUN r17_T11e STARTED 08:33:12 (rebuilt17; kind NEW; r14_T11_engine.py, same as r16_T11e2)
- r17_T11s done 08:32 (rebuilt17; PythonErr.log 0 bytes, no HOOKERROR): recalc 8.4 / 7.4 s; save written to `C:\Users\jeffr\HorizonsStore\r14_T11\t11_r17.CivBeyondSwordSave` (3,266,837 bytes; outside the Saves folder); (g) on the save: **0 BAD** for every capstone and Index Medicus with the source city first (1 of 26), middle (14) and last (26) of America's city order - 78 / 104 / 78 / 26 city-building pairs per position, all active, delta = the XML value once, unchanged by two recalculations, back to the start when removed (rebuilt16, same save: 36-100 BAD per position).
- r17_T11e done 08:42 (rebuilt17; 12 PASS / 3 FAIL, PythonErr.log 0 bytes): (g) all 9 capstone positions PASS (rebuilt16 r16_T11e2: all 9 FAIL); the 3 FAILs = Index Medicus in turn-0 size-1 cities, IDENTICAL to rebuilt16 (Hospitals + Index Medicus has 1 / active 0 after any recalculation in both engines; passed on the save above); (k) identical in both: Python's +7 on a Notary's stored change (0 -> 7) is gone after the recalculation (0), commerce 3 -> 10 -> 3 - not made worse; (c) rows 0-7 (incl. 5b) byte-identical to rebuilt16's.
- RUN r17_T57 STARTED 08:42:43 (rebuilt17; kind NEW; r14_T57_spot.py unchanged = paper test (a) / (b))
- RUN r17_T11r STARTED 08:52:01 (rebuilt17; kind RELOAD of the rebuilt17 save t11_r17; dump at load, one turn) = paper test (f)
- r17_T57 done 08:51 (rebuilt17): 19 PASS / 0 FAIL (rebuilt16 r14_T57: 16 / 3). r17_T11r done 09:01 (RELOAD of t11_r17 in rebuilt17): dump at load = dump before the save, 0 differences in 59 cities / 6,936 city-buildings; one turn played; PythonErr.log 0 bytes.
- (j) first pair r16_T11s / r17_T11s: 6.17 / 6.64 s mean of 9 turns, both NOT CLEAN (other programs 37-39 %); the two 10-turn games ended with the same buildings in every city (dump end: only the 63 doubled shares differ). Second pair in reverse order (rebuilt17 first) to cancel drift: r17_T11j, then r16_T11j.
- RUN r17_T11j STARTED 09:01:39 (rebuilt17; (j) repeat, reverse order: as r17_T11s without (g) and without the save)
- r17_T11j done 09:10 (rebuilt17): mean 6.07 s (9 turns), recalc 5.9 / 6.2 s, NOT CLEAN (others 30 %).
- ENGINE SWAP 09:11: `dllswap.py use rebuilt16` (back for r16_T11j and the restore).
- RUN r16_T11j STARTED 09:11:02 (rebuilt16; (j) repeat, reverse order: as r17_T11j)
- r16_T11j done 09:20 (rebuilt16): mean 6.22 s, recalc 6.9 / 7.0 s, NOT CLEAN (others 33 %).

### T11 results - engine rebuilt17 (ENGINE_R17.md tests (a)-(f) + the coordinator's (g)-(k))

Swap by the paper's direct command (`engine\dllswap.py use rebuilt17` / `use rebuilt16`); `tools\hz_r12.py` and
`strata_unit.py` already list `rebuilt17`, but `integrate.py check --dll rebuilt17` was not needed and not run.
Comparison tool: `bench\t11_dumps.py <runA> <tagA> <runB> <tagB> [explain]`, outputs in `bench\runs\t11_cmp_*.txt`.

| test | rebuilt16 | rebuilt17 | result |
|---|---|---|---|
| (a) r14_T57 re-run | 16 PASS / 3 FAIL (T7a) | r17_T57 **19 / 0**; every T7a row recalc = after, removed = before | PASS |
| (b) T7a before / after / delta; save copy loaded with no recalculation | - | 16 / 16 T7a rows equal; dump_load of 59 cities / 6,797 city-buildings / 24 players **identical** | PASS |
| (c) normal play steps 0-7 incl. acquireCity (trade) and 5b | invariant holds | t11_rows `c` lines byte-identical to rebuilt16 | PASS |
| (d) second recalculation | unchanged | unchanged (engine game and save: recalc1 = recalc2, 0 differences) | PASS |
| (e) save copy: recalc, recalc again, 10 turns | - | recalc1 = recalc2; 10 turns + a further 10 (r17_T11j), no crash, PythonErr 0 bytes | PASS |
| (f) saveGame under rebuilt17, RELOAD in rebuilt17 | - | dump at load = dump before save, 0 differences in 6,936 city-buildings; one turn played | PASS |
| (g) capstones + Index Medicus, source first / middle / last, after recalculations | engine game 9 / 9 capstone positions FAIL; save 36-100 BAD pairs per position | engine game 9 / 9 PASS; save **0 BAD** in all 12 positions (78 / 104 / 78 / 26 pairs) | PASS |
| (h) civic BuildingCommerceChanges | - | no `<BuildingCommerceChanges>` in any XML under Assets | NOT TESTABLE |
| (i) save copy after recalculation, rebuilt16 vs rebuilt17 | - | 63 city-buildings in 25 of America's cities differ: Stele culture -2 (22), Monument culture -2 (25, stored 2 -> 0, inactive), Apiary gold -1 (16) = the doubled shares of Legacy Megaliths (+2 culture to Steles / Monuments) and Apiary of Tel Rehov (+1 gold to Apiaries); **63 / 63** rows = A - B > 0, a sum of per-source shares, same active flag; 25 / 25 city rows: base commerce difference = the sum of their building differences, modifiers / yields / happiness / health equal; player 0: gold 3,188 -> 3,167, culture 3,628 -> 3,565; no other player differs | PASS |
| (j) 10 turns back to back, ABBA order | 6.17, 6.22 s (mean 6.20) | 6.64, 6.07 s (mean 6.36) | +0.16 s, inside the run-to-run spread (rebuilt17 alone 6.07-6.64); all 4 runs NOT CLEAN (others 30-39 %); the patch is not on the turn path; recalc 5.9-7.0 s vs 5.9-8.4 s, same spread |
| (k) Python-written stored change lost by a recalculation | Notary 0 -> +7 -> recalc -> 0, commerce 3 -> 10 -> 3 | identical | not made worse |

Also seen: a recalculation of the unfixed rebuilt16 changes 70 city-building rows of the save; rebuilt17 changes 7
(Storyteller 5, Bonfire 1, Knowledge Inheritance 1), and rebuilt16 changes those same 7 - they are recalculation
effects outside the fix. The two 10-turn games (r16_T11s / r17_T11s) ended with the same buildings in every city;
only the 63 doubled shares differ. Index Medicus in brand-new size-1 cities shows has 1 / active 0 after any
recalculation in BOTH engines (Hospital's bonuses Furniture / Bricks / Cement are missing there): a test-setup
matter, passed on the save with those bonuses given.

Not covered: a picture of the game under rebuilt17 (bench runs only); games other than the player's save copy and
the small NEW game.

**Verdict: INSTALL rebuilt17.** Every test passed or was identical to rebuilt16 except where rebuilt17 is right and
rebuilt16 doubled; no state changed beyond the doubled shares; saves move between the engines; no turn time cost
measured. The install then needs `integrate.py check --dll rebuilt17` (r14-tools' tools accept the name).

- After T11 (09:22): game closed; `dllswap.py status` = rebuilt16 (sha1 dfdc436ff5e3); `integrate.py check --dll rebuilt16`
  exit 0 (`bench\runs\check_after_T11.txt`); Saves 351 = manifest (only WBQuickSave changed, as always); C: 159 GB free.
  Fingerprint: the swap back had left the live `Assets\CvGameCoreDLL.dll` with a new mtime (content = rebuilt16, sha1
  checked); I set its mtime back to the install value 1796549069, after which `t9_fp.py after_T11` = 0 changed / 0 added /
  0 removed of 10,194. Test save `C:\Users\jeffr\HorizonsStore\r14_T11\t11_r17.CivBeyondSwordSave` kept outside Saves.

## T12 - engine rebuilt18 (ENGINE_R18.md section 4 (a)-(e) + (f) limited-wonder rule + (g) T7 capstone check) - r14-bench, 2026-12-06

- Before (10:45): no Civ4 process; `dllswap.py status` = rebuilt16 (dfdc436ff5e3); `integrate.py check --dll rebuilt16` exit 0 (`bench\runs\check_before_T12.txt`); fingerprint `before_T12` = after_install 0 / 0 / 0 of 10,194; Saves 351 = manifest; C: 156 GB free. Staged `engine\dll\rebuilt18\CvGameCoreDLL.dll` sha1 436ee9b6258da1cc458345cafa28d47eadc9e5d4 = the paper's.
- Scenarios: `scenarios\r14_T12_values.py` (NEW game, (a)3 / (a)4: 7 Earth cities A, B1-B5, C of player 0, techs to the five buildings' era, gates, stages 1-4 = gates only / targets to B1-B3 / Capstone Deed built in A / taken away; city-AI log on; BBAI.log cut into stages by its size) and `scenarios\r14_T12_game.py` (save copy, (a)1 / (a)2 / (c) / (e) / (f): every queue emptied at the start, city-AI log on for the whole run, carriers counted at start and end, optional save). Method deviation from the paper's (a)1/2: no era grant on the save (T10: the grant forces ~26 turns of anarchy, no choice in them); the whole 40-turn AI game is logged instead, first turn = the comparison turn.
- ENGINE SWAP 10:45: `dllswap.py use rebuilt17` (0c6e281e9dce).
- RUN r17_T12v STARTED 10:45:33 (rebuilt17; kind NEW; r14_T12_values.py = (a)3 / (a)4 reference)
- r17_T12v done 10:55 (rebuilt17, PythonErr 0 bytes): grant era <= 7 (1,135 techs), A = Rome, C = Sutrium; Capstone Deed / Measure / Index and E-ELT `canConstruct` 1 in A at the start, Madison Avenue 0 (needs 6 Advertising Agencies after map-size scaling), C can build Notary's / Cadastral, not Parcel Map / Market. BBAI.log is written only at the end (size 0 at every turn start), so stages are cut by A's one choice per turn. A chose ONLY units after stage 1 (financial-difficulty gold call, city defence, 'Celebrity with UNITAI property control' = the emergency property branch, CvCityAI.cpp 1677): no call that scores limited wonders (only flags 0 / WONDEROK / WORLDWONDER do, 4221-4234), so no capstone value line. Scenario v2: gold kept >= 5 M, bad properties of player 0's cities set to 0 every turn, more defenders / counters / workers / hunters.
- RUN r17_T12v2 STARTED 10:57:14 (rebuilt17; kind NEW; r14_T12_values.py v2)
- r17_T12v2 done 11:07 (rebuilt17, PythonErr 0 bytes): with gold, properties zeroed and 77 units given, A (Rome) still chose a few production-focus buildings, a Robotic Work Crew and then 'Celebrity with UNITAI property control' every turn (the emergency property branch fires on a property the scenario does not zero); C (Sutrium) reached production / property calls and once a gold call (Notary's 65, Cadastral 116, before the deed). **(a)3 / (a)4 as written are not measurable through the city-AI log in a new game:** a limited wonder gets a value line only in a call with flags 0 / WONDEROK / WORLDWONDER (CvCityAI.cpp 4221-4234), which A never reached in 2 x 5 turns, and the log has no number for the cached all-focus pass ('Calc value for' lines only). No Python getter for a building value exists (CyCity / CyPlayer bindings checked; the debug value in the building help needs Ctrl held). The A1 / A2 terms are instead measured where the AI really values carriers and targets: the 40-turn logged AI game on the save copy ((a)1 / (a)2 / (f) below). No rebuilt18 values run made.
- RUN r17_T12c STARTED 11:08:01 (rebuilt17; kind STAGE; r14_T12_game.py: every queue emptied, city-AI log on, 40 turns, carriers counted = (c) / (a)1 / (a)2 / (f) reference)
- r17_T12c done 11:17 (rebuilt17, 40 turns 1887 -> 1927, PythonErr 0 bytes).
- ENGINE SWAP 11:17: sha1 of the staged DLL re-checked = 436ee9b6258da1cc458345cafa28d47eadc9e5d4; `dllswap.py use rebuilt18`.
- RUN r18_T12c STARTED 11:17:19 (rebuilt18; as r17_T12c + saveGame at the end for (e))
- r18_T12c done 11:31 (rebuilt18, 40 turns, PythonErr 0 bytes, no HOOKERROR); save `C:\Users\jeffr\HorizonsStore\r14_T12\t12_r18.CivBeyondSwordSave` (3,421,991 bytes, outside Saves).
- RUN r18_T57 STARTED 11:32:06 (rebuilt18; kind NEW; r14_T57_spot.py = paper test (d))
- r18_T57 done 11:40 (rebuilt18): 19 PASS / 0 FAIL; all 54 R14S lines (timings removed) and ladder_values.tsv identical to r17_T57 = test (d) PASS.
- RUN r18_T11e STARTED 11:40:13 (rebuilt18; kind NEW; r14_T11_engine.py = (g), against r17_T11e)
- r18_T11e done 11:49 (rebuilt18): 12 PASS / 3 FAIL, `t11_rows.tsv` identical to r17_T11e's (timings removed): the 9 capstone positions PASS, (c) / (d) / (k) as rebuilt17, the 3 FAILs the known Index Medicus set-up of the new game = test (g) PASS (equal to rebuilt17).
- RUN r18_T12f STARTED 11:49:30 (rebuilt18; T10f set-up = era <= 7 grant + 4 defenders per city, log on from the first turn out of anarchy for 8 turns, EVERY queue emptied then (new key scn_clearall) = (a)2 / (f) with the capstones and core carriers available)
- r17_T12c / r18_T12c analysed (`bench\t12_log.py game`, paired first-turn check `scratchpad`-free inline): every queue of 53 cities emptied, 66 cities choose in turn 1 under both engines. **(a)1:** of 3,466 (city, building, focus flags) value lines present in both first-turn logs 3,457 are identical; 9 differ by 0-2 % (Rock Gatherer, Tannin Maker, Tar Pit, Barter Post ... production-focus lines in Brigantion, Lyon, Napata, Osaka, Saqsaywaman - none a carrier or a target of a carrier anyone owns). They all come after the first changed choice: player 0's capital Washington D.C. chooses first and picks **Serpent Mound** on rebuilt18 where rebuilt17 picks Ifugao Rice Terraces (Serpent Mound carries +1 / +2 on Tumulus and Ancient Customs, which America owns) - from there the random stream and the game differ (4 of 66 first choices differ, all after Washington). Not separated by a second rebuilt17 run (address-order parity); read as drift, not as a value change of untouched buildings. **(a)2 in this save:** only 3 carriers exist at the start (America: Legacy Megaliths, Apiary of Tel Rehov; Jivaro: Cuevas de la Arana) and no limited-wonder carrier ever got a value line (the first-turn targets, 198 pairs, are equal - mostly production-focus calls, which do not count commerce); the effect shows as Washington's choice. **(c)** 40 turns: carriers built - rebuilt17 1 (America: Cahokia Mounds), rebuilt18 2 (America: Cahokia Mounds + Serpent Mound); every other civilization 0 in both. Washington built its two wonders in about the same span on both engines (rebuilt17: Cahokia then Ifugao; rebuilt18: Cahokia and Serpent Mound together), then the same ordinary list (Town Hall, Candlemaker's, Vault Builders', Ox Wagon Yard ...). No crash, PythonErr 0 bytes, no HOOKERROR in either. Turn times of these logged runs (9.9 / 10.8 s) are not comparable: another program ('gap', ~30 % of the PC) ran meanwhile.
- r18_T12f done 12:10 (rebuilt18, PythonErr 0 bytes): grant + 4 defenders, anarchy to turn 1915, every queue emptied then, 8 logged turns: 35,370 value lines, 97 % production-focus (flags 00000004), the rest 00000016 / 00040000 - again NO call that scores limited wonders, and no carrier among 1,469 buildings gained (T10g on rebuilt16 likewise 0 of 2,180). Not repeated on rebuilt17 (nothing to compare).
- RUN r18_T12e STARTED 12:12:53 (rebuilt18; RELOAD of the rebuilt18 save t12_r18, dump at load, one turn = (e))
- r18_T12e done 12:22 (rebuilt18 loads its own save: turn 1927, 68 cities, 7,447 city-buildings; one turn played; PythonErr 0 bytes).
- RUN r18_T12b1 STARTED 12:22:13 (rebuilt18; (b) pair 1 leg 1: save copy, 10 turns, no log, no recalculation)
- r18_T12b1 done 12:31: mean 9.38 s (9 turns), NOT CLEAN (others 53 %: a program 'gap' ~26 %, not mine, running since before T12).
- ENGINE SWAP 12:31: `dllswap.py use rebuilt17`.
- RUN r17_T12b1 STARTED 12:31:38 (rebuilt17; (b) pair 1 leg 2)
- r17_T12b1 done 12:40: mean 9.43 s, NOT CLEAN (others 57 %, gap 30 %).
- RUN r17_T12b2 STARTED 12:40:57 (rebuilt17; (b) pair 2 leg 1)
- r17_T12b2 done 12:50: mean 9.01 s, NOT CLEAN (others 57 %).
- RUN r17_T12e STARTED 12:50:16 (rebuilt17; RELOAD of the rebuilt18 save t12_r18, dump at load, one turn = (e))
- r17_T12e done 12:59 (rebuilt17 loads the rebuilt18 save: dump at load = rebuilt18's own load dump, 0 differences in 68 cities / 7,447 city-buildings / 24 players; one turn played; PythonErr 0 bytes).
- ENGINE SWAP 12:59: `dllswap.py use rebuilt18`.
- RUN r18_T12b2 STARTED 12:59:45 (rebuilt18; (b) pair 2 leg 2)
- r18_T12b2 done 13:08: mean 19.71 s - INVALID: the PC load rose meanwhile (others 67 %: a game client at 19 %, a second 'gap' process started 12:51; neither mine). Both pairs' 10-turn games ended identical between the engines (dump end: 0 differences), so the turn times compare the same game.

### T12 results - engine rebuilt18

| test | result |
|---|---|
| (a)1 untouched values identical | first logged turn of the save, 66 cities: 3,457 of 3,466 value lines identical; the 9 others (0-2 %, production-focus, no carrier or owned target) all come after the first changed choice (Washington D.C. picks Serpent Mound instead of Ifugao Rice Terraces) - drift, not a code effect (not separated by a second rebuilt17 run) |
| (a)2 carriers / targets | the city-AI log NEVER scored a limited-wonder carrier in 40 + 40 logged turns of the save, nor in 8 logged turns of the era-7 granted world (35,370 lines, 97 % production-focus); 198 first-turn target lines equal (production-focus calls do not count commerce). Seen as a choice: America's capital, which owns 54 Tumulus / Ancient Customs copies, takes Serpent Mound (A1: +1 research / +2 culture per copy) where rebuilt17 took Ifugao |
| (a)3 / (a)4 with / without copies; deed's targets | NOT MEASURED: in two new-game runs the city never reached a call that scores limited wonders (only flags 0 / WONDEROK / WORLDWONDER do), and C reached one gold call before the deed only; no Python getter for a building value exists |
| (b) turn time | pair 1 (rebuilt18 first): 9.38 / 9.43 s (-0.5 %); pair 2: rebuilt17 9.01 s, rebuilt18 19.71 s INVALID (load jump); all runs NOT CLEAN (others 53-67 %). No cost seen in the valid pair; not a clean measurement - the paper's <= +2 % is NOT shown |
| (c) 40-turn AI game | no crash, no error; carriers built: rebuilt17 1 (America: Cahokia Mounds), rebuilt18 2 (America: Cahokia Mounds + Serpent Mound); every other civilization 0 / 0 |
| (d) rebuilt17's T7a | r18_T57 19 / 0, every line equal to r17_T57: PASS |
| (e) saves | rebuilt18 save loads in rebuilt18 and rebuilt17 with identical dumps (68 cities, 7,447 city-buildings); the save copy (rebuilt16) loads in rebuilt18: PASS |
| (f) limited-wonder rule | no carrier value line exists to read (above), so no measured largest / smallest. Observed: the one carrier choice (Washington, 2 wonders) took the same ~13 turns rebuilt17 spent on Cahokia + Ifugao; then the same ordinary list. Sized from the formula on the save's real counts: the largest A1 input any civilization has is America's 125 x +1 gold (Guild of Goldsmiths) -> 4 x 125 x 131 % = 655 before the general pass's /2 x commerce weight, i.e. about 330 - against the final values of chosen buildings in the save (median 157, 90th percentile 1,388, max 9,701): enough to make the carrier a contender in America's top-4 gold cities (intended), and -330 (never chosen) in the other 22. A negative value only removes the carrier itself from that city's list: no other building's value changes, so it cannot change what a non-top city builds otherwise. Culture is set to 0, not negative, in non-top cities (Legacy Megaliths / Cahokia type carriers). |
| (g) T7 capstone spot check | r18_T11e = r17_T11e line for line (9 / 9 capstone positions PASS): PASS |

**Verdict: INSTALL rebuilt18.** Reasons: everything rebuilt17 does is unchanged ((d), (g), the recalculation lines of
r18_T11e); saves move both ways ((e)); outside carriers and their targets the values are the same ((a)1, and the
proof of ENGINE_R18.md section 3); the only behavioural change seen is the intended one - an AI capital building a
carrier whose targets it owns - and it displaced nothing for longer than rebuilt17's own wonder; no crash or error in
6 rebuilt18 runs. Limits I could not close: the value numbers of (a)2-(a)4 and (f) were never visible in the log, and
(b) has only one clean-ish pair under a loaded PC. If the coordinator wants (b) proved to the paper's +2 %, it needs a
quiet PC; nothing seen suggests a cost.

- After T12 (13:11): game closed; `dllswap.py use rebuilt16` -> rebuilt16 (sha1 dfdc436ff5e3); the live DLL's mtime set
  back to the install value 1796549069 (content checked first); `integrate.py check --dll rebuilt16` exit 0
  (`bench\runs\check_after_T12.txt`); fingerprint `after_T12` = 0 / 0 / 0 of 10,194; Saves 351 = manifest; C: 153 GB
  free. Test save `C:\Users\jeffr\HorizonsStore\r14_T12\t12_r18.CivBeyondSwordSave` kept outside Saves. Tools:
  `bench\t12_log.py`, `scenarios\r14_T12_values.py`, `scenarios\r14_T12_game.py`; `r14_T10_aidiag.py` got the key
  `scn_clearall`.
