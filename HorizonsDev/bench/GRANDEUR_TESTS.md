# Round 11 "Grandeur" - tests in the real game (bench owner `r11-bench`)

`HZ` = `<mod>\HorizonsDev`, `B` = `HZ\bench`, `S` = `B\scenarios`, `R11T` = `B\r11tools`. Brief:
`HZ\content\r11\BENCH_BRIEF_R11.md`; results as they come: `HZ\content\r11\BENCH_R11.md`. Every check is one line
`R11 OK <test> ...` / `R11 FAIL <test> ...` in `B\out\<run>\bench.log` (`findstr /B "R11" bench.log`); `R11 <test> ...`
is information.

## Tools

| file | what |
|---|---|
| `R11T\go.ps1 <key>` | one bench run per key (table below); refuses while any Civ4BeyondSword.exe runs; save copies by `Fresh` (sha1 of the copy = the player's save, else nothing starts) into the scratchpad `r11bench\saves` |
| `R11T\waitrun.py <run> --max 520` | the foreground wait (repeat until "driver finished"); reports a game dialog box (error) and cleans up after it; prints the memwatch SUMMARY |
| `R11T\memwatch11.py <run>` | started by go.ps1 beside every run: the bench's OWN game only; every 2 s working set, private, VIRTUAL size (VirtualQueryEx walk below 4 GB), largest free block; wall time of the bench.log markers; priority AboveNormal; `runs\mem_<run>.txt` |
| `R11T\techgraph_r11.py offline` / `game <dump> --compare` | the technology tree the stage gives (core backup + weave patch + TX module) / the game reports: plan column and era of all 518 plan rows, every enabled tech reachable from the save's 136 techs, every prerequisite enabled and in an earlier column, nothing of round 11 at column 24 or earlier |
| `R11T\compare_r11.py <run dir>` | B2 offline half: `grandeur_data.py`'s dump against `S\r11_lists.tsv` (K1-K5) |
| `S\make_r11_lists.py` | `S\r11_lists.tsv` from STAGING (58 batches) + TECH_PLAN_R11.tsv: 1,532 rows (X 202, B 572, U 180, UM 154, P 58, V 65, O 3, J 26, C 9, R 14, I 9, IM 26, D 9, T 62, E 63, K 10, H 63, PL 7) |
| `R11T\py24_r11.py` | Python 2.4 compile check of every scenario in the game's python24.dll (`staging\QP\py_check\run_py24.ps1`) |
| `S\grandeur_lib.py` | round 9's `firmament_lib.py` with R11 prefixes and the three new categories' defaults |

## The tests (brief B1-B8) - scenario, what it asserts, length

| brief | key (`go.ps1`) | scenario / mode | asserts | run length |
|---|---|---|---|---|
| A3 | A3S1 A3S2 A3N1 A3N2 | `grandeur_mem.py` | memory 60 s after load / start, load times - no stage (done, BENCH_R11 A3) | 4-5 min each |
| B1 load | B1S1 B1S2 B1N1 B1N2 | `grandeur_mem.py` | the same four with the stage: virtual size vs A3; STOP if a Giant Sol game is within 250 MB of 4 GB (virtual > ~3,846 MB or largest free < ~250 MB) | 4-5 min each |
| B1 load | B2D (its LOAD part) | `grandeur_data.py` LOAD | no XML error box (waitrun), `Xml_MissingTypes.log` not written at this start (its time stamp, round 7's rule), PythonErr.log empty at start and end; offline: `resmgr.log` / `xml.log` of the run name no round-11 file | (in B2D) |
| B1 save | B1P, then B1R | `grandeur_save.py` play / reload | the copy loads, 10 turns under autoplay end, saved to a NEW name (scratchpad), reloads and plays 2 turns; PythonErr empty; the recalculation question cannot be answered unattended (see "Owed by hand") | 15-25 min + 5 min |
| B2 | B2D | `grandeur_data.py` (LOAD DUMP OPT SWEEP UM TRAD JB) | TYPES every listed Type exists; OPT the three categories displayed Family / Urbanism / Doctrine, 11 civics each, every player on the default, 21 categories; SWEEP column-by-column grant of all techs to player 0 (coastal capital): UHIDE no round-11 unit hidden by its upgrades when it is born, all visible some time; UEDGE the 19 merge edges into earlier-pack units: source not hidden before its new target is born; R29B the Crowdfunding Platform constructible in some column (else the round-7 re-home of Blockchain Financial Services is withdrawn); ALLB / ALLJ every Earth building / project visible some time; UM free promotions on creation; TRAD 30 capstones give their tradition through addProductionExperience; JB the 3 AnyonePrereqProject chains | ~10 min |
| B2 offline | - | `compare_r11.py out\r11b2_data` | K1-K5 (types and texts, unit / building / civic / project details, the tech tree against the weave output and reachability) | seconds |
| B3 | B3N then B3R | `grandeur_lg.py` newgame / reload | G1 selfCheck [] and table sizes 69 / 60 / 14; G2 no pulse call before a column-25 tech; G3 the new-map look (14 seen, none missing, no deposit); G4 Age of the Kiln = n turns; G5 lengthened; G6 three capstones -> three consecutive Ages; G8 met / unmet AI (messages recorded through a forwarding CyInterface); POPUP no LG event on record (= no popup); COST pulse ms; G7 the reload keeps the record, no Age repeated | 6 + 4 min |
| B3 save | B3SY B3SN B3SA, then B3SR | `grandeur_lg.py` save (yes / no / auto) / savereload | G9 / G9b / G9c on the player's save copy (Giant): the reading 14 turns, ONE question, nothing before the answer, deposits one per turn on clean plots (checked on the map each turn), "no" places nothing and round 7's set holds no WM resource, under autoplay without the test switch nothing is asked or placed (review B5), the reload: no second question, no deposit in the reload turn; the per-turn pulse cost on the Giant map | 20-40 min each |
| B4 | B4 | `grandeur_stories.py` | S1 the pacer on turns 1..96 for all 60 (slot (8r+2) % 48), no two of an era on one slot; S2 one event, texts resolve, picture on disk, paced, costless; S3 each story fired by CyPlayer.trigger for player 0 at its column: off-slot nothing, on-slot it fires and the XML's effect is found once | ~6 min |
| B5 | B5N, B5L | `grandeur_ai.py` | MOVE no exception / hang; RES round-11 techs per AI; MAKE round-11 items made (engine events) and `ai_never.tsv`; LADDER rung start -> highest for Language / Family / Urbanism / Doctrine per AI; G10 stories only on slots, never two of one era in one turn | B5N 150 turns Standard (~1-2 h), B5L 60 turns Industrial start (~1 h) |
| B6 | B6S, B6S1366, B6S1920, B6C, B6CLOW | `grandeur_pictures.py` screens / city | the tech screen at 181 columns (scroll positions + the three longest arrows), the civics screen in both displays and the Foreign Advisor at 1600, 1366, 1920; the city screen with WM resources (1600 and 1024 for the small font), WM / JC pedia pages, a JC HQ, three WN improvements drawn, six splashes, the build list with six round-11 units; every picture LOOKED at | 3-5 min each, foreground, all in one session |
| B7 | B7S (stage), B7B (after B8) | `grandeur_save.py` play | LANG the ladder as the game holds it (stage: v1); FRONT columns 25-30 costs of round-11 vs other techs; TURNS ten turns timed back to back with / without the stage | 15-25 min each |
| B8 | - | install plan section 2 | stage OFF, fingerprint diff 0/0/0, `check --deep` 0, `dllswap status` rebuilt14 | 5 min |

## Owed by hand (cannot be done unattended - for the smoke-test list N1-N8)
- The "Should the modifiers be recalculated?" question of a loaded save: only a click answers it (C2C's
  BUTTONPOPUP_MODIFIER_RECALCULATION -> `CvMessageControl::sendRecalculateModifiers`; no Python path). The unattended
  save runs play WITHOUT the recalculation. In the B6 foreground session a guarded click into the bench's own game
  window (r10's `mouseserver.py`) can answer it, if time allows.
- The surveyors' question as a HUMAN sees it (popup text, picture, help line "14 kinds ...") - only with a human seat.
- Tile help text of a WM resource at the small font (needs the pointer over the tile).

More offline tools: `R11T\logs_r11.py <run> [<baseline run>]` (PythonErr, Xml_MissingTypes freshness against
audio.log, xml.log failures naming round 11, resmgr.log lines naming a round-11 file - only those the baseline lacks),
`R11T\sweepcmp_r11.py <stage run> <base run>` (the column sweeps of `grandeur_data.py` with and without the stage, unit
by unit and building by building: hidden in the birth column / never visible WITH the stage only = a round-11 fault
candidate; base run = `out\r11base_data`, every unit of the game swept).

## Dry runs on the game WITHOUT the stage (phase A2, 2026-11-28 19:50-20:10)
- `r11dry_data` (twice): 0 exceptions; dump 19,430 rows; the sweep grants 1,140 techs in 4 s; ruling 29 b ALREADY on
  today's grid: the Crowdfunding Platform (Direct Merchandising, column 115, obsolete at column 134) comes after its
  replacement Blockchain Financial Services (visible from column 111) and is still constructible in columns 115-133
  in a powered city that has not built Blockchain; with Blockchain in the city it is not (CvCity.cpp 2956 - a replaced
  building is refused only where its replacement stands, or for a player with the modder option "hide replaced
  buildings"). First UEDGE rule was wrong (counted units hidden by their OLD targets) - rewritten from the engine's
  rule (a new edge can only hide a unit whose only upgrade it is).
- `r11dry_ai`: 10 turns, one exception on a missing Type in the end report (fixed).
- `r11dry_save`: the save copy loads (4 s), 3 turns (8-12 s each), saved to a new name in 0.8 s; language ladder v1.
- `r11dry_pic`: 16 of 16 real pictures (1024x768; the tree is 59,656 px wide - about 2.7 columns per 1,024 px), the
  sweep over the whole tree without an exception, civics screen (the player's list display shows one category with a
  scroll bar), Foreign Advisor.
- `r11base_data`: the base sweep for `sweepcmp_r11.py` (every unit).
