# Round 15 "The Long Voyages" - bench record (bench owner `r14-bench`, from 2026-12-06 16:10)

Written as I go, per `R15\BENCH_BRIEF_R15.md`. Every run has a "RUN <name> STARTED" line before it and every stage-off a
"RESTORED" line (checked: no game process, `test_stage.py status` nothing installed, `integrate.py check --dll rebuilt18`
exit 0, `dllswap.py status` rebuilt18, fingerprint = `content\r14\tools\_stageb\fp\after_patch_13_1.json`, no `.pyc`
under `Assets\Python`). Tools: `R15\bench\` (`go15.ps1` = go14 with round-15 paths; `fp15.py` fingerprint against the
patch-13.1 reference, LIVE:Assets keys; `r15_ref.py` reference tables from `final\` -> `bench\ref\`), scenarios
`R15\bench\scenarios\`, run outputs `R15\bench\runs\`, game logs per run in `HZ\bench\out\<run>\`.

## Before (16:2x)

- No game process. `dllswap.py status`: in use rebuilt18 (10,461,184 bytes, sha1 436ee9b6258d). `test_stage.py status`:
  no test install in place. `fp15.py before_U1`: 0 changed / 0 added / 0 removed of 10,194 LIVE:Assets files; 0 `.pyc`.
  Saves folder 351 files, 0 new / 0 missing (only the bench's own WBQuickSave changed). HorizonsDev Hidden. C: 152 GB free.
- The player's newest save is still `Saves\single\jeffr July 1, BC-4580.CivBeyondSwordSave` (2026-12-04 15:11, 3,198,497
  bytes): copied to `R15\research\save_copy_r15\newest.CivBeyondSwordSave`, sha1 A86DADA15BA7A5230BDA321EC64092104002228D
  (= round 14's copy). No stale `Xml_MissingTypes.log` in the Logs folder.
- References: `bench\ref\r15_items.tsv` = 63 buildings (48 markers + 8 buildings + 2 national wonders + 5 wonders), 1
  project, 55 triggers (54 + EVENTTRIGGER_HZ_LV_PULSE), 145 events; `bench\ref\r15_techs.tsv` = the 9 round-15
  technologies + the 5 older ones whose plan rows name one of them (plan `TECH_PLAN_R15.tsv`). Trigger technologies
  read offline from `final\` (the DLL binds `CvEventTriggerInfo::getPrereqAndTechs(i)` without a bound check,
  CvInfos.cpp 22236): every round-15 trigger technology lies at column 173 or later.

## U1 - load proof / U2 - census
- RUN r15_U1a STARTED 16:16:56 (U1 + U2: stage on - test_stage install --r15-unit exit 0, 82 files, log runs\stage_install_1.txt; NEW small C2C_Sol game, every seat AI, scenario r15_U12_census.py)
- **r15_U1a (DONE 16:19, 148 s; stage on): loads clean.** No error box. Watcher start -> INIT (main menu, XML +
  Python) 109 s, INIT -> new small game 46 s, peak virtual 2,813 MB (round 14's T2b: 2,742 MB; not a back-to-back
  pair, the PC was not checked quiet). Logs of the run (`HZ\bench\out\r15_U1a\logs`): `Xml_MissingTypes.log` NOT
  written (no file before the load, after the load and after the census); `PythonErr.log` 0 bytes; `resmgr.log` 0
  bytes; `xml.log` 0 error / fail / missing / not-found lines. `PythonDbg.log`: `load_module HzVoyages`,
  `HzVoyagesData`, `HzVoyagesScreen`. Saves 351 / 0 new.
- **U1 checks (in the game, lines "R15C" of bench.log):** the three modules imported (and HzCrescendo, HzHistory,
  HzDeepTime); `EVENTTRIGGER_HZ_LV_PULSE` present (index 890); `HzHistory.EXTRA_TABS` = 2 entries `(2, HzHistTabWorld,
  World, HzDeepTime)` and `(3, HzHistTabVoyages, Voyages, HzVoyagesScreen)` - **the Voyages tab once**;
  `HzCrescendo._RULES["landfall"]` = `_ruleLandfall` of module **HzVoyages**; `HzVoyages.report()` = an empty ledger and
  `hooked True`. (One "HOOKERROR in R15C report" line is my scenario's: `ships()` returns dicts, I indexed them.)
  **U1 PASS.**
- **U2 census (same run; dumps `tech_dump.tsv`, `reach.tsv`, `item_dump.tsv` in the run folder):**
  - **1,605 technologies, 1,485 enabled (not TECH_DUMMY)**, grid x 1-188 (column 187 holds no enabled technology, as in
    round 14's T2b dump: 188 columns); info-level reach fixpoint **1,485 / 1,485 reachable** (159 rounds).
  - **The nine technologies: cell = plan 9 / 9, OR = plan, AND = plan, reachable 9 / 9** (Mission Autonomy 171,17;
    Delay-Tolerant Networking 172,17; Local Interstellar Medium 173,17; Interstellar Dust Shielding 173,7; Atmospheric
    Biosignatures 182,19; Exocartography 183,11; Wait Calculation 184,3; Deep Space Parallax 184,17; Red Dwarf
    Habitability 184,19).
  - **The eight older technologies carry their new prerequisite (AND) 8 / 8:** Generation Ships <- Dust Shielding;
    Interstellar Deceleration <- Local Interstellar Medium; Interstellar Laser Links <- Delay-Tolerant Networking;
    Embryo Colonization <- Mission Autonomy; Stellar Husbandry <- Wait Calculation + Red Dwarf Habitability; Planet
    Scanning <- Atmospheric Biosignatures; Jovian Terraforming <- Exocartography; Artificial Stars <- Deep Space
    Parallax. Their full OR / AND lists = plan for the five plan rows (the three core ones checked for the new edge).
  - **Items: 63 / 63 buildings (48 markers in the engine = 48), 1 / 1 project (PROJECT_HZ_LV_ATLAS), 55 / 55 triggers
    (54 + the pulse), 145 / 145 events resolvable by Type; 0 absent.** Buttons: 63 / 63 buildings and the project
    have a button path that exists as a file under `<mod>\Assets`; the 145 events carry the core atlas button
    `,Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5` (the house form of
    events; triggers have no button). **The 5 movie defines resolve to files:** `Art/Movies/Horizons/hz_lv_project_lyra`,
    `hz_lv_project_hyperion`, `hz_lv_imap`, `hz_lv_life_interferometer`, `hz_lv_exo_earth_imager` (.dds, each exists).
  - **Nothing of round 15 before column 171:** every building's and the project's technology at column >= 171 (0
    earlier); the triggers' technologies (offline, `final\`): 173-184. **U2 PASS.**
- RUN r15_U3b STARTED 16:22:10 (U3: stage on, the player's save copy, recalculateModifiers() for the question, History World + Voyages tab at load and end, 10 turns all AI; scenario r15_U3_save.py)
- RUN r15_U3a STARTED 16:28:12 (U3 base: stage OFF - remove exit 0, 82 files, core tech file VERIFIED, stage_remove_1.txt; the same save, no recalc, History World tab; back to back after U3b)
- RUN r15_U3c STARTED 16:33:48 (U3 base, second of the mirrored pair: stage off)
- RUN r15_U3d STARTED 16:39:40 (U3 stage, second of the mirrored pair: stage ON again - install exit 0, 82 files, stage_install_2.txt)

## U3 - the player's save copy (stage on / off, rebuilt18, patch 13.1)

- Method (as round 14's T4): `go15.ps1 -Kind STAGE` = a FRESH copy of `save_copy_r15\newest` per run (sha1 checked),
  every seat on AI autoplay, 10 turns, scenario `R15\bench\scenarios\r15_U3_save.py` (round 14's T4 scenario with the
  round-15 references + a History-screen probe: `HzHistory.show()`, tab 2 World and tab 3 Voyages drawn, PythonErr.log
  line counts around each, `HzVoyages.report()`, then `hide()`; at load and at the end). **The recalculation question
  is answered through `CyGame.recalculateModifiers()`** (what the popup's Yes runs; T4's method - no click). Mirrored
  pairs, back to back: U3b stage / U3a base / U3c base / U3d stage.
- STAGE OUT after U3b (`test_stage.py remove` exit 0, 82 files, core tech file VERIFIED byte-identical; the tool's
  "revert left differences - RESTORED from the copy taken at install" note for CIV4TechInfos.xml and its .bak as in
  round 14; `stage_remove_1.txt`); `fp15.py after_remove_1`: 0 / 0 / 0, 0 `.pyc`. RUN r15_U3a STARTED (base).
- r15_U3a DONE; RUN r15_U3c STARTED 16:33 (base). r15_U3c DONE; STAGE IN (`install --r15-unit` exit 0, 82 files,
  `stage_install_2.txt`); RUN r15_U3d STARTED 16:39 (stage). r15_U3d DONE.
- **Load with the stage: no error box, no HOOKERROR / FATAL, PythonErr.log 0 bytes** (both stage runs); save load 6 s
  with and without the stage. `recalculateModifiers()` 12.2-12.3 s (round 14: 7.0 s; the PC was loaded, below).
- **Nothing lost: the state at load with the stage = without it, AND after the recalculation = before it**, field by
  field (`state_*.tsv`): 26 cities, 3,621 buildings (every city's list identical), the 21 civics, 210 technologies,
  gold, **current research Judaism (progress 0), research queue 1 entry (Judaism) - intact**; researchable now: the
  same 6. The 9 new + 8 re-linked technologies: none known, researchable, queued or in progress. No round-15
  building in any city.
- **History screen with the stage (at load and after 10 turns, both stage runs): opens; World tab (2) drawn in
  0.75 s at load / 0.00 s later, 12 widgets; Voyages tab (3) drawn in 0.05 s, 32 widgets; PythonErr.log 0 lines
  before and after; `HzVoyages.report()` = empty ledger, STATS pulse 0 / story 0 calls, hooked True; ledger rows 0
  - the tab opens EMPTY.** Without the stage the World tab draws the same (12 widgets, 0 errors); there is no tab 3.
  (The pulse never ran in this save: the trigger's technology Generation Ships is far ahead of the player - 0 calls.)
  What the empty tab LOOKS like is OWED (no foreground picture).
- **10 turns (1887 -> 1897), every seat AI:** both stage runs end in the same state (field by field), both base runs
  end in the same state; stage against base differs by a few AI choices (gold 234,222 / 234,204; one Tipi housing in
  San Diego; players 2, 4, 9 chose other technologies / one civic) - the extra types shift the AI's tie-breaks, as
  every round's stage did; nothing of round 15 is in play in this save. Turn 1897: Judaism at 2,980 beakers in all four.
- **Turn time (9 timed turns, first turn after the load left out): stage 11.90 s (U3b) / 11.65 s (U3d); base 12.30 s
  (U3a) / 11.94 s (U3c) - no measurable cost (stage mean 11.78 s against base 12.12 s).** Caveat: all four windows
  "NOT CLEAN" - other programs at 51-55 % of the PC throughout (a `gap` process ~24 %, svchost ~12 %), the same in all
  four runs, so the comparison holds; the absolute times are not this PC's quiet times.
- **Memory: peak virtual 3,193 / 3,216 MB with the stage, 3,201 / 3,201 MB without** (largest free block 827-852 MB).
  Main menu 106-116 s from the watcher's start in all four (Steam start included). **U3 PASS.**
- RUN r15_U4a STARTED 16:45:44 (U4: time lapse, NEW small game at ULTRAFAST, stage on; techs to column 185 granted; ships Lalande + Gliese 1061 (seed) and Alpha Centauri + Barnard (world) by the Depart mission at turn 1; Receiver turn 10, capital moved turn 13, recalc turn 17, Atlas turn 20; scenario r15_U4_lapse.py)
- RUN r15_U4b STARTED 16:52:35 (U4 second run: as U4a, but the Depart mission ALONE (no fallback), Voyage Precursors given at the start (the gate of The Fleet Is Away) to see Word of Landfall, recalculation with a happiness breakdown at turns 6 and 17, twice each)
- RUN r15_U4c STARTED 16:58:17 (U4 third run, the recalculation: as U4b to turn 15, recalculateModifiers() twice at turns 3 (halls, no marker), 12 (markers in the capital) and 14 (capital moved, markers still in the old one), with a happiness breakdown per city)

## U4 - time lapse (NEW small C2C_Sol game at ULTRAFAST, 25 %; stage on)

- Scenario `R15\bench\scenarios\r15_U4_lapse.py` (every seat AI, player 0 on autoplay): player 0's team granted every
  enabled technology up to column 185 (1,482); two Earth cities, A = capital (population 300, Worldship Yard), B; ships
  **Lalande 21185 + Gliese 1061 (seedships) and Alpha Centauri + Barnard's Star (worldships)**; every turn the
  ledger, `HzVoyages.newsLog`, the markers (which city), research, every payment (`HzVoyages._pay` wrapped to log; the
  module's own call), triggers fired / events occurred; the Long Watch Receiver put in the capital at turn 10, the
  Palace moved A -> B at turn 13. Checker `R15\bench\t4_check.py <run> ULTRAFAST 25` (ledger T / D / news turns
  against `ships_r15.tsv`, stage offsets by the plan's formula = [0, 2, 5, 9]; `markers.tsv` against plan B).
- RUN r15_U4a (16:45, the Depart pushed + a hall by changeHasBuilding when it was not there at once), r15_U4b (16:52,
  **the Depart mission alone** + Voyage Precursors given = the gate of The Fleet Is Away), r15_U4c (16:58, the
  recalculation, 15 turns). All three DONE, PythonErr.log 0 bytes, no FATAL; the only HOOKERRORs were my scenario's
  (U4b: a getter that is not bound, `CyPlayer.getExtraBuildingHappiness`; fixed for U4c).
- **Launch by the real Depart mission: works.** `CySelectionGroup.pushMission(MISSION_HZ_DEPART)` from the hook queues
  the mission (the player's turn is not active: CvSelectionGroup::startMission waits); it runs on player 0's next turn:
  U4b turn 2 - population 295 -> 223 (the four outcomes: 20 + 24 + 10 + 12 citizens + starvation), happiness timer 20
  (4 x the feast of 5 turns), the four Departure Halls in A; the pulse of turn 3 finds them, **ledger L = 2 = the turn
  of the Depart** (build year -> turn). (U4a: my fallback put the halls in at the end of turn 1, L = 1; the queued
  missions then ran as well and took the citizens a second time - a harness artefact, not the content's.)
- **Every news turn = `ships_r15.tsv` (ULTRAFAST) for all 4 ships in both runs (checker 0 failed):** T = tsv (Lalande 5,
  Alpha 7, Gliese 1061 7, Barnard 8), D = tsv (1), news = L + T + [0, 2, 5, 9] + D: U4b Lalande 8 / 10 / 13 / 17, Alpha
  and Gliese 1061 10 / 12 / 15 / 19, Barnard 11 / 13 / 16 / 20 - each handled by the pulse ON that turn (`newsLog`
  kind "news", one per stage, no catch-up). The run reached the last stage (Daughter World) of all four colonies.
- **Markers: exactly one per colony at any time, in the capital** (every turn checked over all cities: 0 extra copies,
  S1 -> S2 -> S3 -> S4 replace each other). **Values = plan B, 48 / 48** (engine: culture / research, global % of
  each, +1 happiness from Settlement on, great-people points and unit (artist / scientist), iCost -1; `markers.tsv`).
  In the capital the marker's `getBuildingCommerceByBuilding` = its value (e.g. Lalande S4 250 culture / 400 research).
- **The capital moved (turn 13): the markers stay in the old capital until the colony's next stage or the keep step
  (KEEP_PERIOD 4, turn 16 for player 0), then sit in the new capital** - U4b: 4 colonies in the old capital on turns
  13-14, 2 on turn 15, 0 from turn 16. Never two copies. (Design as written: `_keep` every 4 turns; for up to 3 turns
  the markers' city values - culture / research - sit in the old capital; the empire % and happiness count anyway.)
- **Forced recalculation changes nothing of round 15** (U4c, `recalculateModifiers()` twice each): at turn 12 (markers in
  the capital) and turn 14 (capital moved, markers in the old capital) commerce rates, marker values, happiness per
  city and the player's building / extra happiness are identical before, after the first and after the second
  recalculation. The FIRST recalculation of the game (turn 3, halls only, no marker) took 2 happiness from both
  cities and the second kept that - a core / harness effect with no round-15 marker present; U4a's single
  recalculation at turn 17 (happy 52 -> 50 in the capital) was that same first-time effect.
- **Bursts arrive, exactly the planned share** (every payment: progress before / after = cost x permille, U4a): 10 %
  at landfall (Lalande turn 7: +140,200 of 1,402,005), several messages of one turn paid together (turn 9: 10 + 10 +
  10 % = +420,601); **x 1.5 with the Long Watch Receiver** (turn 11: two footholds 20 % x 1.5 = +420,601; turn 12: 25 %
  -> 37.5 % = +525,751; turn 14 on Kardashev Ascension: 30 % x 1.5 = +20,250,000 of 45,000,000). With nothing left to
  research (all technologies known, turns 16+) the research stays owed (`due` 500 -> 750), as designed.
- **The feast at word of landfall:** the capital's happiness timer gains 5 turns (20 x 25 / 100) per landfall news
  (U4a turn 7 +5, turn 9 +10 for two, turn 10 +5).
- **The stories fire once each** (`isTriggerFired`, `getEventOccuredTurn`; no event twice): **26 of the 54 in both runs
  = all 12 star stories of the 4 stars (First Light, Word from, A Voice from) + 14 of the 18 programme stories**; the
  four that did not fire need rivals or all twelve ships (Rival Sail, Star Taken, Orphan, Last Ship) - U6. First Light
  on the rule's turn (U4a Lalande 6 = L + 5, capped at L + T + D - 1; Alpha / Gliese 8, Barnard 9). Gifts as in the
  XML where measurable: First Light of Lalande +12,006 culture in the capital that turn (event iCulture 12,000);
  The Year of the Colony = a golden age (not measured).
  **Observation (not a fault): "Word from" / "A Voice from" and the stage stories (Foothold / Settlement) fire ONE turn
  after their marker arrives** (U4a: Lalande S1 on turn 7 -> Word from on 8; S4 on 16 -> A Voice from on 17; Lalande S2
  on 9 -> Foothold on 10) - the LS header says "on the turn the stage marker arrives". Cause (source read, order
  inferred): `CvPlayer::doEvents` (c2cbuild18 CvPlayer.cpp 22825-22830) tests the iWeight -1 triggers in index order
  within the turn, and the LP / LS triggers (files `Horizons_LP_` / `_LS_`) evidently sit before LV's pulse (index 890),
  so their BuildingsRequired test runs before the pulse puts the marker in; one turn late, every time. A fix would be
  the coordinator's (e.g. the pulse trigger earlier in the load order); harmless as it stands.
- **Word of Landfall by the new rule** (U4b): The Fleet Is Away on turn 3 (the four halls of turn 2), **Word of Landfall
  (BUILDING_HZ_VOYAGE_LANDFALL) on turn 8 = the turn the first landfall news (Lalande) came home**; round 8's flat rule
  would have given it on turn 13 (40 x 25 / 100 = 10 turns after The Fleet Is Away). `_RULES["landfall"]` = HzVoyages'.
- **The Atlas project shows the planets** (U4a / U4b turn 20): `_atlas(0)` False -> True after `changeProjectCount`;
  planet blocks: Lalande 21185 3 lines (b, c confirmed; d candidate in grey), Alpha Centauri 4 (Proxima d, b confirmed;
  Proxima c "a disputed signal" + the JWST giant as candidates), Gliese 1061 3, Barnard's Star 4, Tau Ceti the plain
  sentence, TRAPPIST-1 7; the Voyages tab drawn in 0.12 s (4 rows, 4 ships, 7 long labels); a click on each of the 4
  rows (`voyagesInput` with the row's widget name) opens that star's card (0.02-0.03 s); Lalande's card with the
  Atlas = 14 lines. How it LOOKS (labels, grey lines, does the long card scroll at 1024 x 768) is OWED.
- Pulse cost here (1 player with the technology, 4 ships): first call 36 ms (caches), then about 0.3-0.4 ms per call
  (STATS); stories 13 calls per turn, under 0.1 ms each. U8 measures the real case.
- **U4 PASS** - with the one-turn lag of the marker stories as an observation for the coordinator.
- STAGE OUT 17:07 (`test_stage.py remove` exit 0, 82 files, core tech file VERIFIED, `stage_remove_2.txt`). **RESTORED:**
  no game process; `test_stage.py status` no test install in place; `integrate.py check --dll rebuilt18` exit 0
  (`runs\check_after_U4.txt`); `dllswap.py status` rebuilt18 (436ee9b6258d); `fp15.py after_U4` 0 changed / 0 added /
  0 removed of 10,194, 0 `.pyc`; Saves 351, 0 new / 0 missing; C: 152 GB free.
- RUN r15_U5a STARTED 17:11:19 (U5 make: stage OFF; NEW small ULTRAFAST game, player 0 departs 4 ships by the real mission (turns 1 and 4), Voyage Precursors; an AI gets Generation Ships + a Teegarden hall; saved on turn 11 to R15\bench\saves\u5_nostage_t11)
- RUN r15_U5b STARTED 17:17:51 (U5 make again: r15_U5a never saved - my scenario called CyGame.getGameYear, which does not exist; fixed to getGameTurnYear)
- RUN r15_U5c STARTED 17:22:27 (U5 load: stage ON; the r15_U5b save (turn 11, made without the stage: P0 halls Lalande + Alpha Centauri from turn 2, Gliese 1061 + Barnard from turn 5, The Fleet Is Away on turn 6; AI 1 Teegarden hall from turn 3) loaded; 9 turns; saved at the end for U9)
  (r15_U5a and r15_U5b ran with the stage OFF - nothing to restore; game closed after each, `.out` "settings restored".)

## U5 - Seeding a running game

Scenario `bench\scenarios\r15_U5_seed.py` (+ helpers `r15_lib.py`). **Make** (r15_U5b, stage OFF, NEW small C2C_Sol at
Ultrafast): player 0 given every technology to column 185, Rome pop 300 + Worldship Yard + Voyage Precursors; the REAL
Depart mission pushed for Lalande + Alpha Centauri on turn 1 (their halls stand from turn 2) and Gliese 1061 + Barnard's
Star on turn 4 (halls from turn 5); AI player 1 (Scandinavia) got TECH_HZ_GENERATION_SHIPS and a Teegarden's Star hall
in its capital on turn 3 (WorldBuilder way). Round 8 alone gave **The Fleet Is Away on turn 6**, no Landfall by turn 11;
saved on turn 11 (`bench\saves\u5_nostage_t11.CivBeyondSwordSave`, 1.16 MB). **Load** (r15_U5c, stage ON, RELOAD of
that save, 9 turns, no error: PythonErr.log empty, no HOOKERROR):
- **Activation** on the first pulse, turn 12: record `t0 12`, **`old [0]`** (team 0 held The Fleet Is Away).
- **Seeded entries, right launch turns** (all `seed 1`): Alpha Centauri L2 T7 D1, Lalande L2 T5 D1, Barnard's Star L5
  T8 D1, Gliese 1061 L5 T7 D1 (player 0), **Teegarden's Star L3 T11 D1 for AI player 1** (= the turns the halls rose;
  T / D = `ships_r15.tsv` T_ULTRAFAST / delay_ULTRAFAST).
- **Catch-up in one pulse, one message:** on turn 12 Lalande (S1 due 8, S2 due 10) and Alpha Centauri (S1 due 10, S2
  due 12) went straight to stage 2 (`newsLog (12, 0, key, 2, 'catchup')`), markers `ALPHA_CENTAURI_S2@cap`,
  `LALANDE_21185_S2@cap` only; player 0 got exactly ONE line for both ships - "While no one kept the ledger, word came
  home: Alpha Centauri (foothold), Lalande 21185 (foothold)." - plus one research line (560,802 = the bursts of the
  stages caught up). No Word-from / Foothold story fired for the skipped stages (stories have the marker gate).
- **Live news after that = the plan to the turn:** Gliese S1 13, Lalande S3 13, Barnard S1 14, Alpha S3 15, Gliese S2
  15, **Teegarden S1 15 (the AI's seeded ship)**, Barnard S2 16, Lalande S4 17, Teegarden S2 17, Gliese S3 18, Alpha S4
  19, Barnard S3 19, Teegarden S3 20 (all = L + T + offset [0,2,5,9] + D). One marker per colony, in the capital.
  38 messages in 9 turns (`runs\U5c_messages.tsv`), world news to the teams met ("the Roman ship has arrived ...").
- **Round 8's flat timer kept:** Word of Landfall for team 0 on **turn 16 = The Fleet Is Away (6) + 40 x 25 / 100**, not
  on the first landfall news (turn 13, Gliese S1) - the new rule is not applied to a team in `old`.
- Saved at the end (turn 20) with 5 colonies: `bench\saves\u5_stage_colonies.CivBeyondSwordSave` (for U9).
- Pulse (STATS): 18 calls in 9 turns, 336 ms in all; worst single call **126 ms** (a turn with 2-3 stages = markers
  and research bursts in a city of 300); see U8.
- **U5 PASS.**
- RUN r15_U78a STARTED 17:26:21 (U7 + U8: stage ON; the player save copy, 24 players all AI; Generation Ships to every team; tab with 0 / 1 / 12 ships, clicks, long cards at 1024x768, pulse cost per turn with 12 ships; trigger order; capital moved on turn +16)

## U7 + U8 - The tab and the cost (run r15_U78a)

Scenario `bench\scenarios\r15_U78_tab.py` on a fresh copy of the player's save (turn 1887, Snail, 18 major players
with cities, every seat AI, player 0 a human seat on autoplay); TECH_HZ_GENERATION_SHIPS (the pulse trigger's
technology) given to all 18 teams and nothing else; one ship for player 0 on turn 1888 (Lalande, unit made + consumed,
hall in Washington D.C.), eleven more on turn 1890 in the capitals of players 1-13 (one star each); launch turns then
shifted back so that a stage-1 news fell on every turn 1893-1905 (three ships with stage 2 as well). 25 turns, no
HOOKERROR, PythonErr.log empty.
- **Trigger order (coordinator point 1, now dumped, not inferred):** `EVENTTRIGGER_HZ_LP_*` = indices 836-853,
  `EVENTTRIGGER_HZ_LS_*` = 854-889, **the LV pulse = 890**, the DA pulse = 567. `CvPlayer::doEvents` (CvPlayer.cpp
  22825-22830) walks the iWeight -1 triggers in index order, so every LP / LS story tests its marker BEFORE the pulse
  of the same turn has placed it: the story fires on the next turn. That is the whole cause; fine as it is.
- **Capital moved (coordinator point 2):** Palace moved Washington D.C. -> New York on turn 1903 with the Lalande S1
  marker present. Same turn: the marker still in Washington (culture 40, research 60 from it, counted in the player's
  rates: research 3,077 -> 3,040 = the Palace's own change), player building happiness 4 = 4; next turn: marker in
  New York, Washington 0. With U4c (Lalande S3's +1 global happiness counted while the marker sat in old Rome):
  **CONFIRMED - while a marker waits in the old capital its values stay with the player: the empire-wide parts keep
  working and the city parts (culture / research / happiness of that city) are yielded by the old capital, which the
  player still owns.**
- **Tab opens** with 0 ships (status ok, 0 rows, 12 stars on the chart, 218 drawing lines, 32 widgets), 1 ship (1 row,
  38 widgets) and 12 ships (12 rows, 115 widgets, table bottom at y 716 of 768, `cut 0`, 7 long star labels).
  **Time to open:** History screen 0.06-0.26 s (0.26 the first time, it builds the Book), the Voyages page 0.01-0.07 s.
- **Clicks reach their cards (review_LO top item):** `voyagesInput(screen, "HzLORow" + code)` for all 12 rows -> 12 / 12
  open their own star's card; `"HzLOStar" + code` for all 12 star labels -> 12 / 12; done twice (without / with the
  Atlas). The letter codes survive (the exe cuts names at the first digit). How a real MOUSE click lands: **OWED**.
- **Long cards at 1024 x 768** (the bench game's own resolution; layout not wide: chart 354 px, card box 614 x 328 px,
  line 18 px -> about 87 characters x 18 lines): wrapped lines per card (estimate from text length) without the Atlas
  7-8, **with the Atlas 9-16 (TRAPPIST-1 16, Alpha / Barnard 13)** -> no card longer than its box by this estimate;
  whether the multiline box scrolls when one is, and whether the estimate holds in real pixels: **OWED (picture)**.
- Pictures: none - the background way gives white frames (bench\SHOTS.md, game not in front); the tab at 0 / 1 / 12
  ships, a card with the Atlas, the chart labels: **OWED to a person's eyes.**
- **U8 cost:** 18 players with the technology, 12 ships in the ledgers: the pulse = 18 calls per game turn, **2.0-5.9 ms
  per game turn for all players together (mean 3.2 ms)**; worst single call 1.6 ms; the stage stories (LP / LS)
  0-4.1 ms per turn; pulse + stories at most 10.0 ms in one turn (mean 4.3 ms) - **target below 20 ms: PASS**
  (`runs\U78a_pulse.tsv`, the module's own timer `HzVoyages.STATS`, as round 11's bench). (U5c's single 126 ms call was
  an Ultrafast turn with 2-3 stages delivered in a city of 300 citizens - markers + research bursts; U4's first call 36
  ms = the caches.) PC NOT CLEAN (others 56 % mean), peak working set 1,676 MB.
- **U7 PASS** (the drawing facts; looks OWED), **U8 PASS.**
- RUN r15_U6a STARTED 17:38:44 (U6 rivals: stage ON; the player save copy, every team granted every technology to column 180; phase A turns +0..+95 with the STAGED constants (lag 15, gap 12, margin 25, gold 100 %, x Snail 600 %); from +80 player 0 keeps the cheapest ship in its capital queue; phase B from +96: gap 2 and a HARNESS boost (largest AI city to 60 citizens, AI gold to 3,000,000) to drive the mechanism: reserve, human making, TRAPPIST-1 hall in an AI city +98, an AI at The Fleet Is Away +100, recalc +104, world news; ends +140 or 45 min)
- RUN r15_U6b STARTED 18:21:06 (U6 second run, the mechanism: stage ON; save copy; all teams granted to column 188 (all 12 ships); TRIAL lag 1 gap 1 (x 600 % = 6 turns); ONE AI boosted (300 citizens, 3,000,000 gold, Precursors) -> 4 ships by the rule, The Fleet Is Away, Landfall by the new rule; player 0 keeps the cheapest ship in its queue; then every AI boosted (60 / 3,000,000) -> the reserve)
- STAGE stayed ON from r15_U5c through U6 (one install at 17:21; restored at the end of the session, see below).

## U6 - Rivals

**Run r15_U6a** (scenario `bench\scenarios\r15_U6_rivals.py`): the player's save copy (Snail, speed 600 %, 17 AI
players + player 0 as a human seat on autoplay), every team granted every technology to **column 180** on turn 1887
(24,409 grants, 177 s) - available ships: Lalande, Gliese 1061, Alpha Centauri, Barnard's Star, Epsilon Eridani.
140 turns (1887-2027, 45 min), PythonErr.log empty, no HOOKERROR. Census every 20 turns (`runs\U6a_census.tsv`), the
rule's blocker for every AI look (`runs\U6a_rules.tsv`).
- **What the AIs really have** (largest city / treasury; price = `getUnitProductionNeeded` x AI_GOLD_PERCENT / 100):

  | turn | AI largest cities (17 AIs, sorted) | AI treasuries (gold) |
  |---|---|---|
  | +0 (1887) | 2-9 (median 7) | 3 - 25,947 (median 5,082) |
  | +40 | 4-13 (median 9) | 0 - 20,823 (median 6,583) |
  | +60 | 4-19 (median 10) | 0 - 23,036 (median 8,339) |
  | +80 | 6-20 (median 11) | 501 - 23,049 (median 7,384) |

  After the grant their gold per turn jumped to 109 - 4,899, but they spend it: treasuries stayed under 25,000. Prices
  at Snail at 100 %: **Lalande 79,200, Gliese 1061 92,400, Alpha Centauri 105,600, Barnard 171,600, Epsilon Eridani
  237,600 gold**; the staged rule needs a city of **35-37+** citizens for a seedship (10-12 + 25), 45+ for a worldship.
- **With the staged values (lag 15, gap 12, margin 25, gold 100 %) NO rival launched in 95 turns** (turns +0..+95).
  Blockers: the lag (15 x 600 % = 90 turns) until +90; then every look failed on BOTH citizens and gold, e.g. turn 1982
  `cheapest GLIESE_1061: pop 17 < 37, gold 12008 < 92400`; 15 looks found `no city` (every city of that AI in
  disorder - the rule's own test). In the player's own games the AIs lag far behind anyway (round 7's state dump of
  the old 161-city game, turn 3310: AIs in era 1-2, 0-11 cities, 550-367,221 gold): there no AI would even reach
  column 178.
- **What would launch, from these numbers** (AIs passing BOTH tests for the cheapest seedship, Lalande 10 citizens,
  79,200 at 100 %; largest city >= 10 + margin and gold >= price x percent):

  | margin \ gold % | 10 | 15 | 20 | 25 | 100 |
  |---|---|---|---|---|---|
  | 0 (+60 / +80) | 6 / 4 | 4 / 2 | 3 / 1 | 2 / 1 | 0 / 0 |
  | 3 | 5 / 1 | 3 / 0 | 2 / 0 | 2 / 0 | 0 |
  | 5 | 3 / 0 | 1 / 0 | 0 | 0 | 0 |
  | 25 (staged) | 0 | 0 | 0 | 0 | 0 |

  The big cities and the full treasuries sit in DIFFERENT AIs, so the two tests together are strict.
- **Recommended constants (my reading of these numbers):** **AI_LAG 15** (keep: 90 turns at Snail; the AIs need that
  time to grow anyway), **AI_GAP 12** (keep), **AI_POP_MARGIN 3** (citizens left after the ship's citizens leave; not 0
  - a city must not be emptied), **AI_GOLD_PERCENT 10** (Lalande 7,920 / Gliese 9,240 / Alpha 10,560 / Barnard 17,160
  gold at Snail). In this game that lets 1-5 of 17 AIs launch a seedship 60-80 turns after holding the technology;
  worldships (20-40 citizens) stay out of their reach unless they grow. AI_MAX_PER_TEAM 4 and AI_RESERVE 1 unchanged.
- **Phase B (turn +96, 1983): the mechanism, driven by a HARNESS boost** (gap 2; the largest city of 8 AIs raised to 60
  citizens, every AI treasury to 3,000,000 gold - not game values): **5 rival launches in 3 turns**, each by the rule
  and with its effects (`PythonDbg.log`: "HzVoyages: rival launch - player 4 sends the ship for LALANDE_21185 from Kyoto
  (turn 1984, 79200 gold)", then 16 Gliese 1061 92,400, 3 Alpha Centauri 105,600, 2 Barnard's Star 171,600, 10 Epsilon
  Eridani 237,600); ledger entries `ai 1` with L = the launch turn; after that no candidate was left (the other 7
  ships need technologies past column 180).
- **World news lines:** each launch sent one line to all 17 other living major players (player 0 included), e.g. "The
  Japanese Seedship Lalande 21185 has departed from Kyoto with 10 wardens and a cargo of frozen embryos aboard, bound
  for Lalande 21185, 8.3 light-years away. It will not arrive for about 200 years." (`runs\U6a_messages.tsv`, 85 lines).
- **A Departure Hall in a rival's Earth city** (TRAPPIST-1 hall put into Yax Mutal of player 1, grassland, turn 1985,
  WorldBuilder way): the next pulse wrote `TRAPPIST_1:o1 L1985 T582 D25 st0 ai 0 seed 0` - a normal entry for the AI;
  kept through a forced recalculation on turn 1991 (96 s in this game, ledger identical, hall still there). Note: the
  TRAPPIST-1 unit was never made, so `freeStars()` still counts that star as free (a WorldBuilder-only case).
- **Human with the ship in production:** player 0 kept Lalande in Washington's queue from +80. While it was there
  (turns 1982-1983) the rule passed Lalande over for the next ship (blockers name GLIESE_1061 although Lalande is
  cheaper). On turn 1984 player 4 took Lalande: at that moment player 0's queue no longer held it (`getUnitMaking` 0
  at the turn's end) - player 0 is on AI autoplay, whose city AI re-plans its queues (Firmament finding); a human's
  queue is not re-planned. Not proven either way here - repeated with the order re-pushed at every player's turn start
  in r15_U6b.
- **A rival at The Fleet Is Away** (harness: player 2, which had launched Barnard's Star itself, got 4 more ships made
  and consumed + halls + Voyage Precursors in Qosqo on turn 1987): **The Fleet Is Away for team 2 by turn 1992** (the next 5-turn sample); Word
  of Landfall not before the run's end (its first landfall news is due 2170). **This harness step bypassed the
  reserve** (4 stars taken outside the rule: free stars 7 -> 3 while the human need is 4) - an artefact of the test,
  not of the module; the reserve itself is tested in r15_U6b.
- Pulse in this run: 2,537 calls, 487 ms in 140 turns (3.5 ms per turn), worst call 54 ms (a launch turn).
- RUN r15_U6c STARTED 18:30:59 (= r15_U6b again. r15_U6b, 18:21: the game exited after 136 s during the quickstart Duel game, BEFORE the save was asked for (bench.log ends at START NEW; driver: GAME EXITED after 136 s); no PythonErr, no Windows error event - cause not found, counted as a crash of the exe at start. r15_U6c itself is a HARNESS ERROR of mine: double quotes inside my -Line text split the launcher arguments and the word game landed on -Save, so go15 copied nothing (save_r15_U6c.txt: copy of game sha1 empty) and the game was asked to load a file that does not exist; it exited 2 s after the LOADFILE request. Nothing of U6b / U6c counts.)
- RUN r15_U6d STARTED 18:36:00 (= r15_U6b, third try, same scenario and values)

**Run r15_U6d** (= the planned r15_U6b; scenario `bench\scenarios\r15_U6b_reserve.py`; save copy; every team granted to
**column 188 = all twelve ships**; TRIAL values set in the module's data for the session: **AI_LAG 1, AI_GAP 1** (x 600
% = 6 turns each), margin 25 and gold 100 % unchanged; HARNESS: AI player 1 boosted to 300 citizens + 3,000,000 gold +
Voyage Precursors; from turn +40 every other AI to 60 citizens + 3,000,000 gold; player 0 keeps Lalande - the cheapest
ship - in Washington's queue, re-pushed at every player's turn start). 56 turns, PythonErr.log empty, no HOOKERROR;
mean turn 16.1 s, peak virtual 3,292 MB.
- **Launches by the rule: 8** - player 1 alone: Gliese 1061 (1911), Alpha Centauri (1919), Luyten's Star (1927), i.e. one
  every 8 turns (gap 6 + the 4-turn look); first launch 1911, not 1895 - the cause was not logged in this run (no
  blocker log here). After the boost of all: players 4 Wolf 1061, 8 Gliese 1002, 16 TRAPPIST-1 (1928), 3 Barnard's
  Star, 11 Epsilon Eridani (1929).
- **The reserve holds:** free stars 12 -> 4 = the human need 4 (team 0 has no hall), and **no launch in the 14 turns
  after that** although 16 AIs had 60+ citizens and 3,000,000 gold (`runs\U6d_reserve.tsv`: free 4, need 4, launches
  8 from 1929 to the end at 1943). A human can still reach four: Lalande, Ross 128, Tau Ceti, Teegarden's Star stay free.
- **Human with the ship in production:** the queue order was in place at every AI turn start of all 56 turns
  (`runs\U6d_making.tsv`: `_humanMaking True` 1,311 times, False 0 - player 0's autoplay re-planned its queue every turn,
  the scenario put the order back at the next player's start) and **no AI took Lalande** although it is the cheapest
  ship and every AI could pay for it: the rule skipped it every time. (So in r15_U6a the order had indeed been gone.)
- A rival reaching The Fleet Is Away by the rule did not happen here (player 1 held 3 ships when the reserve closed);
  U6a showed it with a harness step. Word of Landfall for an AI team: not observed (its first landfall news is 100+
  turns away at Snail); the rule is the same code for every team (U4: human team).
- World news: 136 lines (each launch to all other living major players). Pulse: 1,025 calls, 0.86 s in 56 turns;
  **worst single call 165 ms** = a launch turn (initUnit, 300-citizen city losing its people, hall, culture, news to
  17 players) - once per launch, not per turn.
- **U6 verdict:** the rule works as specified (lag, gap, team cap, reserve, human making, news, halls, entries
  `ai 1`); **with the staged constants it never fires in the player's game** - see the recommended values above
  (AI_POP_MARGIN 3, AI_GOLD_PERCENT 10, lag 15 and gap 12 kept). Values tried: staged (15 / 12 / 25 / 100), gap 2
  (U6a phase B), lag 1 + gap 1 (U6d); margin and gold share were NOT varied in a run - their effect is computed from
  the census above.
- STAGE OUT 18:59 after r15_U6d (`test_stage.py remove` exit 0, 82 files, core tech file VERIFIED, `runs\stage_remove_3.txt`); `status`: no test install in place.
- RUN r15_U9a STARTED 18:59:14 (U9 removal: stage OFF; RELOAD of u5_stage_colonies (made with the stage on, 5 colonies in the ledger, markers in Rome); what does the game do)
- r15_U9a ended by the bench's TIMEOUT (900 s; game closed by the driver, settings restored). STAGE IN 19:15 for U9b (`runs\stage_install_4.txt`).
- RUN r15_U9b STARTED 19:15:14 (U9 return: stage ON again; RELOAD of the same u5_stage_colonies save; is the ledger whole)
- STAGE OUT 19:17 after r15_U9b (`runs\stage_remove_4.txt`, exit 0); status: no test install in place.
- RUN r15_U10a STARTED 19:17:21 (U10: stage OFF; the player save copy (from before round 15) loads and plays 3 turns)

## U9 - Removal and return (plan J5)

Scenario `bench\scenarios\r15_U9_return.py` (dumps the raw SdToolKit record, the ledger, halls and LV markers).
- **Stage OFF, save with colonies** (r15_U9a: `u5_stage_colonies`, turn 20, 5 entries, 5 LV markers in Rome): the game
  does NOT load it. After the load request it shows a Windows message box and waits (0 % CPU, game window responding)
  - title **"Unreadable Save Game!"**, text **"Save format is not compatible due to missing class
  EVENTTRIGGER_HZ_LP_SILENCE"**, one OK button (read from the dialog's controls with
  `scratchpad\wintext.py` - text only, no click, no picture). The bench closed the game at its 900 s timeout; nothing
  was written into the save. As with every round: a game with round 15 in it needs round 15 to load.
- **Stage ON again** (r15_U9b, same save): loads, no error, no HOOKERROR; **the ledger is whole** - raw record `t0 12
  old [0]`, 5 entries = U5c's end report exactly (Alpha L2 st4, Lalande L2 st4, Teegarden p1 L3 st3, Barnard L5 st3,
  Gliese 1061 L5 st3), 5 halls, 5 LV markers; and it goes on: Gliese 1061 reached stage 4 on turn 22 (= 5 + 7 + 9 + 1).
- **U9 PASS** (the save refuses to load without the stage, exactly as expected; the message names the first missing
  Type).

## U10 - Remove proof

- Stage OFF since 19:17 (`runs\stage_remove_4.txt`: 82 files removed, core tech file VERIFIED byte-identical,
  1,138,059 bytes, sha256 8b3a1a795875dfb8).
- **A save from before round 15 still loads** (r15_U10a, stage OFF: a fresh copy of the player's save, sha1
  A86DADA1...): START LOAD turn 1887, 24 players, 59 cities, 2,142 units; 3 turns played (1887 -> 1890), PythonErr.log 0
  lines, no HOOKERROR, DONE; 1,596 technologies / 8,352 buildings (= round 14's counts); no HzVoyages, no record, no LV
  Type known.
- **RESTORED (19:27):** no game process; `test_stage.py status` = no test install in place; `integrate.py check --dll
  rebuilt18` **exit 0** (`runs\check_after_U10.txt`); `dllswap.py status` = **in use: rebuilt18** (10,461,184 bytes, sha1
  436ee9b6258d); `fp15.py after_U10` against `after_patch_13_1.json`: **0 changed / 0 added / 0 removed of 10,194**, 0
  `.pyc` under Assets\Python; Saves folder 351 = manifest, 0 new / 0 missing (only the bench's WBQuickSave scratch file
  rewritten, as every run); HorizonsDev Hidden; C: 148 GB free. No foreign `Civ4BeyondSword.exe` was seen in this
  session.
- **U10 PASS.**

## VERDICT (r14-bench, 2026-12-06 19:30)

**INSTALL AFTER THESE FIXES:**
1. **Rival constants** in `HzVoyagesData.py` (coordinator's decision; data only): **AI_POP_MARGIN 25 -> 3, AI_GOLD_PERCENT
   100 -> 10**; keep AI_LAG 15, AI_GAP 12, AI_MAX_PER_TEAM 4, AI_RESERVE 1, AI_PERIOD 4. With the staged values no rival
   ever launched in the player's game (AI cities 4-20 citizens, treasuries under 25,000 gold against 35+ citizens and
   79,200+ gold); with the new values 1-5 of 17 AIs could launch a seedship 60-80 turns after holding the technology
   (U6 table). Without this change the rival half of the round (and its four stories) is dead weight in this game.

Everything else passed: U1 load clean, U2 census, U3 the player's save with the stage (no cost: 11.78 s against 12.12
s per turn, memory equal), U4 time lapse (news turns = `ships_r15.tsv`, one marker per colony, bursts x1.5 with the
Receiver, stories once each, Word of Landfall by the new rule, Atlas, recalculation neutral), U5 seeding (right launch
turns, one catch-up message, round 8's flat timer kept), U6 the rule's mechanism (reserve, human making, news, halls,
team cap), U7 the tab (12 / 12 rows and stars reach their cards, 0.01-0.07 s per page), U8 cost (3.2 ms per turn for 18
players and 12 ships, worst turn 10 ms with the stories; target 20 ms), U9 removal / return, U10 remove proof.

**Observations, no fix needed:** the stage stories fire one turn after their marker (trigger index order: LP 836-853 and
LS 854-889 before the pulse 890 - accepted by the coordinator); a marker waits in the old capital up to the next pulse
after a capital move while its values stay with the player (confirmed above); a launch or a multi-stage catch-up turn
can cost one pulse call 54-165 ms (once per event); a Departure Hall placed by WorldBuilder without its ship leaves the
star "free" for `freeStars()`; the AI's 300-citizen test city launched first 16 turns after it could (cause not
logged).

**Not tested here:** the four rival stories (Rival Sail, Star Taken, Orphan, Last Ship) - the U6 scenarios did not log
event firings; Word of Landfall for an AI team by the new rule (its first landfall news lies 100+ turns ahead at Snail).

**OWED to a person's eyes** (no foreground pictures in this bench): the Voyages tab empty / with 1 / with 12 ships (chart,
star labels, colours, the table at 1024 x 768); a colony card with the Atlas (grey candidate lines; does the box scroll
if a card is longer than its 18 lines - none was by the text estimate); a real mouse click on a row and on a star label;
the stage's 57 painted pictures (buttons; 20 art defines generated: 15 buildings, 5 splashes) and the 5 movies; the news and
catch-up messages and the stage stories' popups as the player sees them; round 13's patch 13.1 check pictures (still
owed from DECISIONS_R14 46).

## U11 - Decision 20's constants live + the four rival stories

- STAGE IN 19:46 from the re-assembled final\ (`runs\stage_install_5.txt`, exit 0); staged `Assets\Python\Contrib\HzVoyagesData.py` sha1 **e391e85f93d076c0819c774d50e124ba3b414027** = INSTALL_R15 section 6; AI_POP_MARGIN = 3, AI_GOLD_PERCENT = 10 (AI_LAG = 15 in the file).
- RUN r15_U11a STARTED 19:46:40 (U11: save copy, every team granted to column 180, AI_LAG 1 for the session only, NO boost; Worldship Yard for player 0; harness at +65 an AI with a ship destroyed, at +75 the untaken stars made for AIs without a hall)
- RUN r15_U11b STARTED 20:13:24 (U11 second run - r15_U11a was a partial HARNESS failure: my launch-city line called CyCity.isNone, which does not exist, so the regrowth of the launch cities was never logged; same set-up, no harness steps)

**Run r15_U11a** (scenario `bench\scenarios\r15_U11_rivals.py`; the player's save copy, Snail; every team granted to
column 180 on turn 1887 (24,409 grants); **AI_LAG set to 1 for the session only** (x 600 % = 6 turns, so the look comes
within the run; the file keeps 15); everything else as staged (gap 12, margin 3, gold 10 %, cap 4, reserve 1, period 4);
**NO city or gold boost**. Player 0's capital got a Worldship Yard (gate of The Star Is Taken; no AI has a yard).
Harness steps: turn 1952 (+65) player 6 (Jivaro, a rival with a ship under way) destroyed by `killCities` +
`killUnits`; turn 1962 (+75) the 10 stars nobody had taken: ship made + consumed + hall, one each for players 1, 2,
3, 4, 8, 9, 10, 11, 13, 14 (AIs without a hall). 91 turns (1887-1978). Event firings logged
(`runs\U11a_stories.tsv`: `isTriggerFired` + `getEventOccuredTurn` per player, the gift read in the picked city).
- **(a) Rivals by the rule, no boost: 2 launches** (`PythonDbg.log`): "HzVoyages: rival launch - player 6 sends the ship
  for LALANDE_21185 from Shuar (turn 1930, 7920 gold)" - Shuar had **13 citizens and 12,344 gold**, afterwards **3
  citizens** (13 - 10); "player 5 sends the ship for GLIESE_1061 from Paris (turn 1939, 9240 gold)" - Paris **14
  citizens, 11,094 gold** at the end of the turn before (so most likely 15 at the launch: the rule needs 12 + 3),
  **3** afterwards. Both left exactly the margin: 3 citizens.
  Regrowth was NOT logged in this run (my line called `CyCity.isNone`, which does not exist: a HOOKERROR every 5th turn,
  in my scenario only) -> second run r15_U11b.
- **(b) The four rival stories - each fired once per player, only where its rule and gates hold** (fired-vs-eligible
  mismatches: none, all 18 players x 4 stories):
  - **A Rival Sail:** 18 players - the 17 who had met Jivaro on 1930 / 1931 when Shuar's ship left (players 0-5 one turn
    later: their turns come before player 6's), and Jivaro itself on 1939 when Paris launched (its own ship does not count).
    Choice 1 every time: **happy timer +10** in the picked city (XML iHappyTurns 10).
  - **The Star Is Taken:** **player 0 only** (the only Worldship Yard), turn 1931; choice 1: **+10,000 culture** in
    Washington (XML iCulture 10000; +12,144 that turn with the city's own culture).
  - **The Orphan Ship:** after Jivaro's death the 17 players who had met it (all with Interstellar Laser Links from
    the grant): 16 on 1954, player 0 on 1955; choice 1 every time: **+10,000 culture** (exactly +10,000 in 12 cities).
  - **The Last Ship:** once all twelve stars were in the ledger, **the 11 players holding a Departure Hall** (5 with
    its own ship, 10 harness halls) on 1964; **player 0 (no hall) did not get it** - right by the XML gate (one of the 12
    halls). Choice 1 every time: **+15,000 culture** (exactly +15,000 in 8 cities).
  - **Choice 2 was never taken** (47 firings, the AI chose choice 1 each time - AI_chooseEvent; player 0 is on AI
    autoplay too) and the DLL gives Python no way to pick an event's choice (no applyEvent binding): the choice-2 gifts
    (Rival Sail: -15,000 gold speed-scaled + 2 free Great Engineers; Star Taken: 1 free Great Scientist; Orphan: none;
    Last Ship: 15 happy turns) are **OWED to a person's click**.
- **(c)** PythonErr.log 0 lines; HOOKERROR only my own line above (16 times); pulse 1,629 calls, 0.33 s in 91 turns,
  **worst call 58.6 ms**; stories 2,946 calls, worst 2.8 ms; HzVoyages messages 34.

**Run r15_U11b** (same set-up, logging fixed, no harness steps; 88 turns, 1887-1975): the SAME two launches (player 6
Lalande from Shuar 13 -> 3 citizens on 1930, 7,920 gold; player 5 Gliese 1061 from Paris on 1939, 9,240 gold, -> 3);
Rival Sail and The Star Is Taken fired as in U11a (19 firings, mismatches none). PythonErr.log 0, HOOKERROR 0, pulse
1,601 calls, **worst call 63.4 ms** (a launch turn), stories worst 4.0 ms.
- **The launch cities afterwards:** Shuar 3 -> 4 (+2 turns) -> 6 (+7) -> **7 (+12) and then 7 to the end** (45 turns);
  Paris 3 -> **5 (+8) and then 5 to the end** (36 turns). They regrow about half way within ~10 turns, then stay
  flat - the run does not show why (not analysed). Both cities stayed with their owners to the end.
- **What decision 20 gives in this game:** 2 of 17 AIs launched within 88 turns after the grant (with the look forced
  after 6 turns instead of 90), each from the first city that reached ship citizens + 3, paying 10 % (7,920 / 9,240
  gold of 12,344 / 11,094 held). With the real AI_LAG 15 the first look comes 90 turns after the technology, when
  more AI cities are past the margin (U6 census: 1-5 AIs).

- **RESTORED (20:48):** game closed; `test_stage.py remove` exit 0 (`runs\stage_remove_5.txt`, core tech file
  VERIFIED); `status` no test install in place; `integrate.py check --dll rebuilt18` **exit 0** (`runs\check_after_U11.txt`);
  `dllswap.py status` in use rebuilt18 (436ee9b6258d); `fp15.py after_U11`: **0 changed / 0 added / 0 removed of
  10,194**, 0 `.pyc`; Saves 351 = manifest, 0 new / 0 missing; HorizonsDev Hidden; C: 148 GB free. No foreign game seen.

**U11 PASS** - decision 20's constants work in a real run with no boost (2 rivals by the rule, cities left at exactly
3 citizens and regrowing to 5-7, 10 % gold paid); the four rival stories fire once each, to exactly the players their
rule and XML gates name (none to others: the AIs without a Worldship Yard got no Star Taken, player 0 without a hall
got no Last Ship), with the choice-1 gifts the XML gives. Nothing must change. OWED: the choice-2 gifts of the four
stories (no unattended way to pick a choice) and why the launch cities plateau at 5-7 citizens (worth a look, not a
fault of the rule).

## LIVE PROOF (round 15 installed 20:43; no test stage)

- Before (20:54): no game process; `test_stage.py status` = no test install in place; `fp15.py pre_live` against `R15\tools\_stageb\fp\after_r15.json`: 0 changed / 0 added / 0 removed of 10,274, 0 `.pyc`. Stale `Logs\Xml_MissingTypes.log` deleted. (`fp15.py` now takes the reference as an optional 2nd argument; the census scenario also prints the HzVoyagesData constants.)
- RUN r15_L1 STARTED 20:54:52 (L1: LIVE install, NEW small C2C_Sol game, census scenario)
- RUN r15_L2 STARTED 20:57:03 (L2: LIVE install, a fresh copy of the player save made 20:56 (save_copy_r15\live_l2, sha1 A86DADA1... = the player file of 12-04 15:11), recalculateModifiers() for the question, History World + Voyages tab at load and end, 5 turns all AI)
- **L1 (r15_L1, NEW small C2C_Sol game on the live install): loads clean.** `Xml_MissingTypes.log` NOT written; PythonErr.log 0
  bytes; resmgr.log 0 bytes; xml.log 0 error / fail / missing / not-found lines; no HOOKERROR. The three modules imported
  (and HzCrescendo, HzHistory, HzDeepTime); `EVENTTRIGGER_HZ_LV_PULSE` present (index 890); `HzHistory.EXTRA_TABS` 2
  entries, **the Voyages tab (code 3) once**; `HzCrescendo._RULES["landfall"]` = `_ruleLandfall` of **HzVoyages**;
  **`HzVoyagesData` AI_POP_MARGIN 3, AI_GOLD_PERCENT 10** (AI_LAG 15, AI_GAP 12, cap 4, reserve 1, period 4); 12 ships;
  1,605 technologies (1,485 enabled, 188 columns), 8,415 buildings - as in U1 / U2. **L1 PASS.**
- **L2 (r15_L2): a fresh copy of the player's save** (`research\save_copy_r15\live_l2.CivBeyondSwordSave`, copied
  20:56 from the player's newest save of 12-04 15:11, sha1 A86DADA15BA7A5230BDA321EC64092104002228D - the player's file
  only read): loads (turn 1887, 24 players, 59 cities, 2,142 units); the recalculation question answered by
  `recalculateModifiers()` (what its Yes runs; 9.4 s); **nothing lost** - player 0 at load = after the recalculation =
  U3's load: research Judaism (queue 1 entry), 210 technologies, 26 cities, 3,621 buildings, 6 researchable; History
  screen opens, World tab 12 widgets, Voyages tab 32 widgets, empty ledger; **5 turns** (1887 -> 1892, Judaism 2,975
  beakers); **PythonErr.log 0 lines, no HOOKERROR**; **turn time mean 8.35 s** (median 8.79, 4 timed turns; PC NOT
  CLEAN: other programs 40 %); peak virtual 3,188 MB. **L2 PASS.**
- **RESTORED (21:12):** game closed; `test_stage.py status` = no test install in place (never installed in this proof);
  `integrate.py check --deep --dll rebuilt18` **exit 0** (7,730 files, all the same byte for byte;
  `runs\check_live_proof.txt`); `dllswap.py status` in use rebuilt18 (436ee9b6258d); `fp15.py after_live` against
  `after_r15.json`: **0 changed / 0 added / 0 removed of 10,274**, 0 `.pyc`; Saves folder 351 = manifest, 0 new / 0
  missing (only the bench's WBQuickSave scratch file rewritten); HorizonsDev Hidden; C: 148 GB free. No foreign game seen.

**LIVE PROOF PASS** - round 15 as installed loads clean in a new game and with the player's save.

## PATCH 15.1 PROOF (decision 24; background, no foreground, no test stage; r14-bench 2026-12-06 23:14-)

- Before: no game process; the stale `Logs\Xml_MissingTypes.log` deleted (129 bytes, 22:03, written during the
  picture run r15pic_a: "info type 'TECH_HZ_KARDASHEV_ASCENSION' not found, Current XML file is:
  modules\Horizons\zDepend_Horizons_DT_CIV4SpawnInfos.xml" - a copy kept in the session scratchpad; see the note at the end).
- RUN r15_p151a STARTED 23:16:36 (B1 + B2: NEW Small C2C_Sol game, 1024 x 768, player 0 human (Rome), the interactive
  driver `r15_pics.py` in the BACKGROUND: new launcher `R15\bench\gobg.ps1` = gopic.ps1 without front / wake, with
  bgguard + memwatch). Ready 23:18:29; ended 23:19:26 (then_finish; settings restored).
- **B1 PASS.** The four patched modules import from `Assets\Python\Contrib` (HzHistory, HzVoyages, HzVoyagesScreen,
  HzDeepTime); the History screen at 1024 x 768 (font scale 0) drawn on each tab by code without an error: Book
  (code 0) 6 widgets, Ledger (1) 2, World (2) 12, Voyages (3) 32. Logs of this game: `Xml_MissingTypes.log` NOT
  written; PythonErr.log 0 bytes; xml.log 0 error / fail / missing / not-found lines; resmgr.log 3 lines, all core map
  textures ("Wheat_farm_base.dds", "shrine_Water_GLOSS.dds" x 2 failed to load - not patch files; the 22:20 game of the
  picture run had 1 such line).
- **B2 by code** (twelve ships + the Atlas unless said; the game's own functions and its LAST record of the drawn page):
  - **F1 PASS** - title "A History of Rome" (font `<font=2b>`), tabs Ledger, Book, World, Voyages: at 1024 the title
    is set LEFT at x 16-200, the leftmost tab ("Voyages") begins at about x 548 - 348 px apart (before: centred, on
    the tab). Centred where there is room: 1280 gap 72 px, 1366 115, 1920 392, 2560 712.
  - **F2 PASS** - 12 star labels, 5 with a planet count ("long"): each long label 6-7 px from its own star (touching
    places only); the 7 plain labels 6-7 px, one (Teegarden's Star, plain) 27 px; forced placements 0.
  - **F3 PASS** - columns now from the texts' needs (need 156/112/75/78/94/86/201 px, given 194/138/94/102/118/110/233
    of the 992 px table): at 1024 x 768 0 of 84 cells cut. By code with the same 84 cells: 1920 x 1080 (font scale 1
    or 2) 0 cut; 2560 x 1440 0 cut; 1366 x 768 11 cut and 1280 x 720 23 cut - there the table (764 / 712 px) is
    narrower than the 802 px the texts need, so cut where the width really runs out (e.g. "Alpha Centauri, 4.37 ly" ->
    "Alpha Centauri,."). Widths are the module's estimate; whether the game draws them that wide wants the owed X3 picture.
  - **F4 PASS** - player 0 Rome, COLOR_PLAYER_DARK_PURPLE (115, 0, 125): owner text now `<color=178,115,183>`,
    contrast on the panel 4.71 (was 1.58); line and dot take COLOR_MAGENTA (255, 0, 255), contrast on the plate 5.92
    (was 1.79). Checked with ONE ship (Alpha Centauri) - the row's `_ownerColor` gives exactly these.
  - **F5 PASS** - World tab (an Ice Age game): left column 492 px; "Real history: ..." (696 px) wrapped into 2 rows
    ("... about 26,000 to 19,000 years ago;" / "the sea about 120 metres lower"); widest row drawn 489 px.
  - **F6 PASS** - a launch BY THE RULE (`_pulse` of AI player 2, Korea, with AI_PERIOD set to 1 for the call;
    city size 30, gold, the ship techs, its tech record aged): Korea met by player 3, NOT by player 0 (human).
    Launched Lalande 21185; `_newsRecipients` = [3]; the messages actually sent (CyInterface wrapped for the call):
    one, to player 3 ("The Korean Seedship Lalande 21185 has departed from Seoul with 10 wardens ..."); player 0
    none. (Player 1 had no message either: not met.)
  - **F7 PASS** - `tools\civic_buttons_p151.py --check` exit 0: all eight `<Button>` paths read from the live
    `CIV4CivicInfos.xml` resolve to the placed files; the running game holds the same paths for Autonomous Swarms and
    Emulated Labor (the other six civic Types are named differently in the XML: CIVIC_AUTARKY, CIVIC_ECOSYNTHETIC ...).
- B3: a fresh copy of the player's save made 23:20 (`research\save_copy_r15\p151_b3.CivBeyondSwordSave` from
  `Saves\single\jeffr July 1, BC-4580` of 12-04 15:11, sha1 a86dada15ba7... = the same file as L2; the player's
  file only read). Its run: see below.
- 23:21-23:27: the B3 launch (`go15.ps1 -Kind STAGE -Turns 3`, scenario `r15_U3_save.py` with recalc + History
  probe, via the scratchpad wrapper `go_b3.ps1`) could NOT be started: the session's command-permission check gave
  no verdict eight times in a row (a service fault, not a refusal). No game started; run r15_p151a had already ended
  with settings restored. **B3 OWED**; the restore checks of this proof (fingerprint against `after_p151.json`,
  `check --deep`, `.pyc`, Saves 351) **OWED** with it - nothing was installed or changed by this proof except the
  new launcher `R15\bench\gobg.ps1`, the save copy above and bench output under `HorizonsDev\bench\out\r15_p151a`.
- The 22:03 missing-type line (settled by team-lead): the real Type is `TECH_KARDASHEV_ASCENSION` (core); the line came
  from a lookup of mine in the picture run by a wrong name (`TECH_HZ_KARDASHEV_ASCENSION`) - a harness artefact, not
  a fault of the content.
- RUN r15_p151b STARTED 23:27:49 (B3, after the command check came back: `go15.ps1 -Kind STAGE -Turns 3`, a fresh copy
  of `p151_b3` into `R15\bench\saves\run_r15_p151b`, sha1 A86DADA15BA7... checked; scenario `r15_U3_save.py` with
  scn_recalc=1, scn_hist=1, scn_max=3; every seat AI). Ended 23:30 (DONE R15S done; settings restored).
- **B3 PASS.** Loads at turn 1887 (player 0: Judaism, 210 techs, 26 cities, 3,621 buildings, 6 researchable = L2);
  History screen at load: World tab 12 widgets, Voyages tab 32, PythonErr 0 lines; `recalculateModifiers()` 7.74 s,
  state after it identical; **3 turns** (1887 -> 1890, Judaism 2,973 beakers, buildings 3,686); History at the end
  the same, ledger 0 rows, pulse hooked; **PythonErr.log 0 bytes**, no HOOKERROR; `Xml_MissingTypes.log` not written;
  resmgr.log 2,190 bytes of core art lines (18 empty scene-file names, shrine / wheat-farm / spear / plantation textures)
  as the player's world draws them - none a patch file.
- **RESTORED (23:31):** game closed; `test_stage.py status` = no test install in place; `integrate.py check --deep
  --dll rebuilt18` **exit 0**; dllswap in use rebuilt18 (436ee9b6258d); `fp15.py p151_proof` against
  `after_p151.json`: **0 changed / 0 added / 0 removed of 10,282**, 0 `.pyc` under Assets\Python; Saves folder 351 =
  manifest, 0 new / 0 missing (only the bench's WBQuickSave scratch file rewritten); HorizonsDev Hidden. No foreign
  game seen.

**PATCH 15.1 PROOF PASS** - B1, B2 (F1-F7 by code) and B3; the pictures X1-X7 stay owed.

## PATCH 15.2 PROOF (decision 28; background only - no foreground, no mouse; r14-bench 2026-12-07 09:55-09:59)

- Before: no Civ4BeyondSword.exe running; no stale `Xml_MissingTypes.log`.
- RUN r15_p152a STARTED 09:56 (`R15\bench\gobg.ps1 -W 1920 -H 1080`: NEW Small C2C_Sol game, player 0 human (Rome), the
  interactive driver `r15_pics.py`, window kept BEHIND by bgguard; no front, no wake, no mouse input). Ready 09:57:49;
  ended 09:59 (then_finish; settings restored).
- Set-up by script: twelve ships in the ledger (Rome 5, the met Vikings 7, ages varied, Alpha Centauri at stage 4), the
  Atlas. Voyages tab opened by code (`HzHistory.show()`, tab 3): **screen 1920 x 1080, font scale 2, WIDE layout**
  (chart (16, 56, 768), table (808, 56, 1096), card (808, 410, 1096, 626)); status ok, 12 rows, 10 Atlas labels, 0 forced.
- **The caption (patch 15.2):** `capH` 100 px = 4 rows of 24 px, at y 828-928 (page bottom 1036); the caption text (217
  characters, about 1,731 px by the module's width estimate) needs about 3 rows of the 768 px box - it fits (before
  15.2: a 2-row box at 1920, picture `X2_X3_tab_twelve_atlas_1920.png`). By the module's own `_layout`: 1920 x 1080 font
  scale 0-3 wide, capH 76 / 88 / 100 / 112; 1024 x 768 narrow, no capH (unchanged).
- **Picture: not possible in the background** - the shot of the tab came back one flat white colour
  (`P152_tab_twelve_1920_bg.BAD.png`, "UNIFORM"), as a window kept behind gives; I did not go to the foreground. The
  caption's look on screen stays owed to the next foreground look.
- Errors: none from round 15 or the patch. PythonErr.log 0 bytes; no `Xml_MissingTypes.log`; resmgr.log 162 bytes (the
  three core texture lines seen before); bench.log has only the known harness line of my own driver at start
  (`CyUnit.setActivityType` does not exist - the scenario's onStart, not game code), 0 handler errors.
- **RESTORED (09:59):** game closed; `test_stage.py status` = no test install in place; `integrate.py check --deep --dll
  rebuilt18` **exit 0**; dllswap rebuilt18 (436ee9b6258d); 0 `.pyc` under Assets\Python; fingerprint against
  `after_p152.json`: **0 changed / 0 added / 0 removed of 10,282**; Saves 351 = manifest (only the bench's WBQuickSave
  rewritten); HorizonsDev Hidden.

**PATCH 15.2 PROOF PASS (by code)** - the tab draws without an error in the wide 1920 layout and the caption box has room
for its text; the picture of it is owed.
