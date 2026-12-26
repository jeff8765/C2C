# Round 7 "Tapestry" - tests in the real game (bench owner)

`HZ` = `<mod>\HorizonsDev`, `B` = `HZ\bench`, `S` = `B\scenarios`, `SP` = the session scratch folder
`C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\3bb01d25-e586-4d85-a19b-6e63cb65e3d3\scratchpad`
(copies of its tools: `B\r7tools`). Brief: `HZ\content\r7\BENCH_BRIEF_R7.md`. Every check is one line
`R7 OK <test> ...` / `R7 FAIL <test> ...` in `B\out\<run>\bench.log` (`findstr /B "R7" bench.log`); `R7 <test> ...`
without OK / FAIL is information; `TXB ...` and `R7 OK TX <id>` are the TX author's own probe.

## Status (2026-11-14, 17:40): STAGE 1 DONE. The test stage is REMOVED; the game folder equals the baseline.

* Stage installed 16:15, removed 17:29 (`test_stage.py remove`, exit 0: core tech file "VERIFIED byte-identical", the
  four patched Python files byte-identical, 222 files taken out). Fingerprint after the remove and again at 17:39
  (`B\out\r7_stage1\fp_after.json`, `fp_end.json`) against the baseline of 11:19 (`fp_before.json`): 4,075 files,
  0 added, 0 removed, 0 changed. `<mod>\UserSettings` identical to its snapshot. `bench.py` state dirty False, no game.
* With the stage: 9 runs, **289 OK / 5 FAIL** lines in the game (91 of the OK lines are the TX author's probe, which
  passed in all three runs it rode along: 69, 12 and 10 checks) and **102 OK / 0 FAIL** offline. None of the 5 FAIL
  lines is a content fault: 3 are a threshold that the game WITHOUT round 7 fails in the same way (baseline run
  `r7ai0`), 2 are faults of my checks; each is explained below. No Python exception in any run (`PythonErr.log`
  empty in every run, 0 `HOOKERROR`), no message box, no crash, `Xml_MissingTypes.log` never written.
* What deserves attention is under "Findings": above all **F1** (the player's own save: tech sharing hands the
  player 16 of the new technologies WITH splash screens before the Old Books popup comes).

## The stage

    cd HZ
    python tools\hz_validate.py staging\TX | TV | TI          16:12: TX 0 errors / 1 warning, TV 0 / 0, TI 0 / 0
    python SP\weave_probe.py                                   (see the next paragraph)
    python tools\test_stage.py install TX TV TI --weave SP\weave_probe
        -> 226 files (211 stand-in pictures), HzTapestry.py copied, 4 Python files patched, core tech file patched
           (1,113,000 bytes), tech unit preflight ok, "placeholder texts of the weave: 564 keys installed"
    python bench\scenarios\tapestry_offline.py snap            what was installed + the plan files -> B\out\r7_stage1\ref
    copy staging\TX\_work\bench\tapestry_probe.py bench\scenarios\        (the version of 15:00)
    ... the runs ...
    python tools\test_stage.py remove ; python tools\fingerprint.py take / diff ; python SP\usguard.py check

**Why `--weave`:** the weave's own placeholder text file (`content\r7\weave\out\Horizons_TX_placeholder_CIV4GameText.xml`)
has been EMPTY since 14:54 - all 564 text keys of the 141 technologies are now defined by the staged thread batches,
and those are not part of this stage. A plain `install TX TV TI` would have given 141 technologies whose names are raw
`TXT_KEY_` strings. `SP\weave_probe.py` builds a probe copy of the weave output: module tech file, patch script and
its data are byte-identical copies (sha256 compared; `tapestry_offline.py snap` confirms "module file as the weave
emitted it: yes", emit of 15:38, cost factor 1.0, plan sha256 7ca67b88e496f487); only the placeholder file is written
anew - the 141 display names from `TECH_PLAN_R7.tsv` and one placeholder sentence each for pedia text, quotation and
strategy (valid against `Civ4Gametext.xsd`). **A later stage that installs TX without all thread batches needs the
same, or the weave must emit placeholders on request.**

## The runs (`SP\go.ps1 <key>` holds each command; `SP\waitrun.py <run>` watches it)

| key | run | when | game | game lines OK / FAIL | offline |
|---|---|---|---|---|---|
| A | `r7a` | 16:17, 259 s | new, C2C_Sol Duel | 46 / 0 | `t1` 4 / 0, `logs` 10 / 0, `reach` 2 / 0, `civics` 3 / 0 |
| B | `r7ai` | 16:22, 549 s | new, C2C_Continents Small, 61 turns of AI play | 86 / 3 (mine 17 / 3, probe 69 / 0) | `logs` 10 / 0 |
| C | `r7rt` | 16:34 | the save run B wrote | 1 / 0 | `roundtrip r7ai r7rt` 1 / 0, `logs` 10 / 0 |
| D | `r7late` | 16:39, 282 s | new, start in the Industrial era, 3 turns | 37 / 0 (mine 25, probe 12) | `logs` 10 / 0 |
| E | `r7sa` | 16:44, 18 min | copy of the player's save, AI at the controls, turns 3310-3313 | 46 / 1 (mine 36 / 1, probe 10 / 0) | `savecmp r7base r7sa` 1 / 0, `logs` 10 / 0 |
| F | `r7sc` | 17:03 | copy of the player's save, player 0 human in its turn | 32 / 1 | `logs` 10 / 0 |
| G | `r7srt` | 17:10 | the save run E wrote (the big game) | 1 / 0 | `roundtrip r7sa r7srt` 1 / 0, `logs` 10 / 0 |
| P | `r7pic` | 17:14, 244 s | new, C2C_Sol Duel, 1600 x 900, player 0 human | 10 / 0; 12 pictures | `logs` 10 / 0 |
| Q | `r7picq` | 17:25 | copy of the player's save, player 0 human, 1600 x 900 | 30 / 0; 1 picture | `logs` 10 / 0 |
| B0 | `r7ai0` | 17:30, 428 s | the game of run B WITHOUT the stage (after the remove) | 11 / 2 | - |

    A   python bench.py run r7a turns=150 timeout=1800 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=S\tapestry_check.py"
    B   python bench.py run r7ai turns=90 timeout=3300 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_SMALL "ctl:scenario=S\tapestry_ai.py" "ctl:scn_turns=60" "ctl:scn_boost=200" "ctl:scn_savefile=SP\saves\r7ai_out.CivBeyondSwordSave"
    C   python ab.py r7rt SP\saves\r7ai_out.CivBeyondSwordSave "ctl:scenario=S\tapestry_roundtrip.py" "ctl:killhuman=0" "stop=^R7RT DONE" maxwait=800
    D   python bench.py run r7late turns=30 timeout=1800 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_SMALL Era=C2C_ERA_INDUSTRIAL "ctl:scenario=S\tapestry_ai.py" "ctl:scn_turns=3"
    E   python ab.py r7sa SP\saves\r7_a.CivBeyondSwordSave "ctl:scenario=S\tapestry_save.py" "ctl:scn_pass=a" "ctl:scn_names=1" "ctl:scn_more=2" "ctl:scn_savefile=SP\saves\r7sa_out.CivBeyondSwordSave" "stop=^R7S DONE" turns=9 maxwait=2400
    F   python ab.py r7sc SP\saves\r7_c.CivBeyondSwordSave "ctl:scenario=S\tapestry_save.py" "ctl:scn_pass=c" "stop=^R7S DONE" maxwait=900
    G   python ab.py r7srt SP\saves\r7sa_out.CivBeyondSwordSave "ctl:scenario=S\tapestry_roundtrip.py" "ctl:killhuman=0" "stop=^R7RT DONE" maxwait=900
    P   python bench.py run r7pic turns=50 timeout=700 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=S\tapestry_check.py" "ctl:scn_tests=T4" "ctl:scn_shots=1"
    Q   python bench.py run r7picq turns=6 timeout=900 quickstart=1 WorldSize=WORLDSIZE_DUEL screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=R7 TX engine calls" "ctl:loadfile=SP\saves\r7_b.CivBeyondSwordSave" "ctl:killhuman=1" "ctl:livelog=1" "ctl:scenario=S\tapestry_save.py" "ctl:scn_pass=c" "ctl:scn_noqueue=1" "ctl:scn_wait=20" "ctl:scn_shots=1" "ctl:scn_finish=1"
    B0  as B, without the save, run name r7ai0

The save copies `SP\saves\r7_*.CivBeyondSwordSave` are copies of round 5's copy of the player's save (turn 3309,
sha256 82a6a09cfa19c84e...), checked byte-identical before each use; the original was never touched.

## What stage 1 proved, step by step (evidence: `B\out\<run>\bench.log` and the files named)

**1. T1 load (run A).** No message box. 1,085 tech infos: the 944 core ones keep their indices, the 141 new ones are
944..1084; 965 enabled. Every prerequisite entry resolves; `getLeadsToTech` of each prerequisite names its dependant
(2,226 pairs). All 141 new technologies have name, pedia text, quotation, button, sound, advisor, era, cost, an odd
row, bTrade and a help text (`out\r7a\tech_help.tsv`). `xml.log`: `Horizons_TX_CIV4TechInfos.xml` read, "SUCCEEDED",
then `SetGlobalClassInfo (/Civ4TechInfos/TechInfos/TechInfo)`; the same for the two civic files, the two civic OPTION
files (their first use in a module - they load), and TX's event files; 518 "Load XML file" lines, none FAILED.
`Xml_MissingTypes.log` was not written. Offline (`tapestry_offline.py t1 r7a`, dump `out\r7a\tech_dump.tsv`):
**the engine holds exactly the installed files** (patched core file 944 + module file 141, in file order: cell, era,
cost, disabled flag, OR list, AND list - 0 differences) **and exactly the weave's plan** (`grid_after.tsv`: 681
technologies moved; `changes_existing.tsv`: 146 prerequisite lists changed; `TECH_PLAN_R7.tsv`: 141 new - 0
differences); 965 enabled cells in columns 1..149, no cell twice.
Civics: 253 in 17 categories; Foreign Affairs = id 15 (column title "Frgn."), Justice = id 16 ("Just."), as the
authors expected; all 70 new civics have index 183 or higher, category, technology (the two defaults none), texts
and a help text (`civic_help.tsv`); engine = plan and = the installed XML for category, technology and upkeep level.

**2. Reachability (run A, `out\r7a\reach.tsv`).** A test civilization (one of the pack's own, Armenia, added with
`CyGame.addPlayer`) gave itself everything `canResearch(tech, True, False)` allowed, round after round: **965 of 965
enabled technologies in 140 rounds**, the 141 new ones among them, each technology after its prerequisites (180 of
these pairs have a NEW prerequisite; offline: all 180 "required by" pairs of the plan hold), every technology of an
era after that era's gateway (10 gateways, rounds 17 / 30 / 40 / 50 / 63 / 74 / 89 / 102 / 114 / 127), each gateway
after the one before; the player's era rose exactly with the gateways (0 -> 10). The capstone became researchable in
round 140 (it was not granted). Only two technologies also need a building (Waterproof Concrete, Lead Glass - both
old); no new one does.

**3. T3 research by the engine's own code.** `pushResearch` (run A): Warfare (column 15) queues 68 technologies with
Signaling; Enlightenment (61) 331 with 43 new ones; Organic Photonics (104) 614 with 106; Phasing (147) 905 with 140 -
every forced ancestor before its dependant. Several per turn: an AI with 4,000 research on its palace finished up to
44 technologies in one turn (run A) and researched Signaling in the ordinary way; in run B every one of six AIs
researched 35-37 new technologies by its own choice (first: Signaling in turns 18-20), up to 10-11 technologies a
turn. The human queue (run F, the player's save): the five cheapest new technologies - Surgery, Terrace Farming, The
Arch (9,585 each), Treaties (15,660), Geography (36,840) - against 3,253,379 research per turn: **all five finished
in ONE turn**, each announced (five splash popups), the queue then empty. *Not tested: "a building of a staged batch"
- this stage has no building batch. The civic counterpart holds: over 9 turns `canDoCivics` agreed with the
technology of each of the 68 new civics.*

**4. G0 / G1 / G3 civics (run A).** Every living player, NPC included, holds Blood Feud and Isolation (9 players in
run A with the added Armenia, 12 in runs D and E) and no slot is empty. The test civilization with every technology
adopted each of the 68 new civics by script and dropped it again: **92 totals (modifiers, happiness, health,
maintenance, upkeep, specialist slots of the player and both cities) are back at their start value every time**;
`canDoCivics` True for all; anarchy for a single switch 0 turns for 17 civics, 2-3 turns for 51; upkeep 1-2 gold a
turn each (old civics 0-6) (`out\r7a\civics_g3.tsv`; offline: no anarchy exactly where `iAnarchyLength` is 0, no
upkeep exactly where there is no `Upkeep`). A revolution by the engine's own code into the latest new civic of all
17 categories at once: anarchy 6 turns = the formula, counting down 6, 5, ... 0; civic upkeep 0 -> 24.

**5. T2 / G2 and the Old Books on a copy of the player's save (runs E, F; baseline `r7base`).** The save loads.
At load it is identical with and without the stage in every line of the state listing (`savecmp`: 1,860 owned or
started technologies, 12 player lines with era, research, queue length, tech score, overflow and gold, 180 civic
slots, 6 queue entries). No team owns a new technology; `canResearch` and the adjacency list agree with the
prerequisite lists for all six players; **112 new technologies are researchable for player 0 at once** (adjacency
list 118 entries). All 12 players hold the two defaults. Gaps at load: player 0 127, the AI players 13 / 15 / 16 /
1 / 25. With the AI answering (run E): the four AI players with 3 or more gaps were asked during the loaded turn
3310 and entered 13 (0.16 s), 15, 16 (1.11 s) and 25 (0.88 s) technologies; Brazil (1 gap, no city) was not asked;
player 0 was asked at the start of turn 3311 and entered **111 technologies in 49.66 s** (the other 16 had come by
tech sharing, F1). The 69 technologies of the four AI grants were recorded one by one with bAnnounce False (run F);
player 0's 111 go through the same call. No splash screen was opened (the AI held the seat);
`PythonErr.log` empty; nobody was asked again in turns 3312 and 3313; the probe: PASS. The second answer: run F
(player 0 human when its turn starts) - the trigger is true for the human player, nothing is entered, no choice is
recorded, 106 gaps stay (111 in run Q, where nothing was researched). **The second button itself was not pressed: nothing
unattended can press it** (the AI is never offered it, Python cannot answer a popup).

**6. T6 and T7.** T6, new game: the save of run B (turn 60; 216 "team x new technology" lines, 30 new civics in use,
a new technology in a research queue) loads in run C with the same state in all 2,158 lines. T6, the big game: the
save of run E (turn 3311; every team past its Old Books; player 0 running five new civics set by script; 219 lines
with new technologies, a new technology queued; 6.2 MB) loads in run G with the same state in all 2,311 lines.
T7 (run D, start in the Industrial era): each of six players owns every enabled technology of the earlier eras at
turn 0 - 364 old + 63 new, nothing missing, nothing of a later era; no gaps; 43 new civics adoptable; the probe: PASS.

**7. T5 / G5, 61 turns of AI play (run B; baseline B0).** Six civilizations (two of the pack's own). A Prehistoric
start reaches no civic and hardly a new technology in 60 turns, so every palace got a research bonus (200 a turn,
+13 percent a turn); the civilizations chose every technology and civic themselves and ended in the Renaissance with
309-321 technologies. Every AI acquired new technologies (35-37); none sat without research for two turns in a row;
**all six adopted new civics by themselves** (6-13 each, 4-6 in use at the end); the Old Books stayed silent for 61
turns (no gap, nobody asked). Flipping: F4.

**8. T4 / G4 pictures (runs P, Q; `out\r7pic\shots`, contact sheet `_sheet.png`).** 12 real frames at 1600 x 900:
the tech tree at the first column, at the inserted columns 26 (Tokens and Seals, Caravan Trade, Glazing, Dyeing
between Trade / Metal Casting / Textile Loom and Abacus / Piracy / Sericulture), 60 and 103, at the era border in
column 33 (Classical Lifestyle alone in its column) and at the last column 149 (Kardashev Ascension), each with
the minimap; no cell overlaps another, the long arrows of old technologies pass through free cells of the inserted
column. `CvTechChooser.scroll()` over the whole tree in 80 steps and past both ends (panel 69,900 px wide, largest
offset 67,834): **no exception, `PythonErr.log` empty - the fix of this morning holds with 149 columns.** The pedia
page of Signaling (Prehistoric, cost 115, requires / leads to) and of the civic Synthetic Jurists (category Justice,
High Upkeep, effects, the author's history text); the civics screen in the list display (Government: Oligarchy,
Merchant Republic, Constitutional Monarchy and Liquid Democracy stand BETWEEN the old civics, in tech order - checked
by script for all 17 categories: new between old in 15) with the text panel (Rehabilitative Justice against Blood
Feud) and in the icon display; the Foreign Advisor's Info tab with 17 titles, "... Garb. Frgn. Just. Favorite
Civics", an icon under each (row 1,440 px wide at 1600). *Not in the pictures: the two new categories in the civics
screen - they are the last two of 17 and lie below the visible part in both displays (the list shows Government and
the start of Rule, the icon display eight rows); showing them needs scrolling, which the harness may not do.* The
same screens were also driven without pictures in run A (1024 x 768): 0 exceptions.

## Findings

**F1 (TX, coordinator) - tech sharing gives the player 16 of the new technologies WITH splash screens, before the
Old Books popup.** The player's team evidently has the engine's tech sharing with a threshold of two teams - it
receives every technology that two teams it has met know (`CvTeam::updateTechShare`, `CvTeam.cpp` 5764-5803:
`setHasTech(tech, true, NO_PLAYER, true, true)`; the counts below fit exactly, which building gives it was not looked
up). The AI players get their Old Books in the
loaded turn, one after the other; each time a second AI team owns a technology, the player's team gets it from the
engine - announced. Run F logged it before player 0's turn: `team 0 acquired 16 technologies (player 0, bAnnounce
True)`: Signaling, Outrigger Canoes, Brickmaking, Spinning, Dairying, Wayfinding, Charcoal Burning, Oil Pressing,
Lime Mortar, Tokens and Seals, Caravan Trade, Dyeing, Scribal Schools, Abacus, Water Clocks, Glazing (13 during
Mongolia's grant, 2 during Sumeria's, 1 during the Ottomans'). For a human player `CvEventManager.onTechAcquired`
queues a technology splash for each (bAnnounce and the active player; unless the player has switched the splash
screens off), and by the source the announce branch of
`setHasTech` adds a "change civics" popup for the five civics they open (Corvee, Pastoralism, Palace Economy,
Commodity Money, Tablet Houses). In these runs the AI held the seat during the AI turns, so the popups were dropped;
the events and their flags are measured, the popups themselves are not seen. So the real order for the player is:
"Should the modifiers be recalculated?" at load (picture `out\r7picq\shots\oldbooks_popup.png`) - End Turn - 16
splash screens - then the Old Books offering 111. The grants themselves are silent as designed. The probe's line
"16 of its 127 gaps were researched in the ordinary way before the question" means these 16.

**F2 (TX) - the grant takes 50 seconds in the player's game.** 111 technologies in 49.66 s = 0.45 s each (161
cities); the 13 shared ones cost another 5.8 s inside Mongolia's grant. The PC was at 100 percent CPU from other jobs
(the game at raised priority), so a quiet PC will be faster, but "a moment" it is not. `P 0 end` of that turn 76.9 s
against 29.5 s in the baseline, 17.6 s and 34.9 s in the two turns after.

**F3 (TX) - what the player gets with the second answer.** 111 (112 at load) cheap technologies researchable at
once, a research list of 118 entries; five of them finish in one turn with a splash screen each (run F).

**F4 (TV, TI) - civic flipping: the old game does it, the new civics join in.** Two of the six AIs (Hittites, Kongo)
revolt almost every turn late in the run - WITHOUT round 7 as well (baseline B0, same map and leaders): they
evidently pay no anarchy, and then the AI switches for any gain (ENGINE_FACTS_R7_CIVIC trap 10).

| | Rome | Scandinavia | Korea | Hittites | Kongo | Mapuche |
|---|---|---|---|---|---|---|
| revolutions in 61 turns, without / with round 7 | 8 / 13 | 8 / 14 | 7 / 14 | 31 / 34 | 28 / 34 | 8 / 15 |
| civic changes, without / with | 29 / 37 | 28 / 34 | 29 / 38 | 56 / 54 | 40 / 55 | 31 / 37 |
| changes undone within 5 turns, without / with | 0 / 1 | 0 / 0 | 0 / 1 | 8 / 0 | 1 / 4 | 0 / 0 |

Without round 7 the Hittites went Vassalage <-> Bureaucracy four times in seven turns. With it Kongo went Matriarchy
-> **Mandate of Heaven** (turn 42) -> Matriarchy (45) -> Mandate of Heaven (47) -> Sovereignty (54) -> Mandate of
Heaven (55), and took **Council of Elders** in turn 34 to drop it in turn 35 (`out\r7ai\civic_changes.tsv`,
`out\r7ai0\civic_changes.tsv`; `SP\civic_flips.py`). The four ordinary AIs made about twice as many revolutions as
without round 7 (13-15 against 7-8) - more civics to move to, and 17 of the new ones cost no anarchy. Whether that is
too much is a design question; it is not flipping (0-1 changes undone).

**F5 (TV, TI) - which new civics the AI wants.** (a) Start in the Industrial era (run D): in its first revolution
every AI took 7-8 new civics; 6 of 6 took **Palace Economy** (an Ancient civic), Settler Charters, Rag and Bone and
Balance of Power, 5 of 6 Mass Mobilization and Grain Dole. (b) Turn 60 of run B: all six ran Resident Aliens and Rag
and Bone. (c) The test civilization with every technology (run A, `out\r7a\civic_ai.tsv`, ranked in
`civic_rank.tsv`): no new civic is the AI's first choice in any of the 15 old categories (best ranks 2-13 of
12-18; AI value of the 68 new civics: median 32, of the 183 old ones 48, the top old civic of seven categories above
1,000), and its
AI left all 17 new civics of the scripted revolution at the first chance. (d) The AI that plays the player's
161-city empire (run E) took Non-Alignment and Predictive Policing in the new categories and no new civic in the 15
old ones - there it made the same 11 changes as in the baseline. So early new civics look dominant to the AI for a
long time, late ones unattractive at the end. (All of this is the AI's rating in test empires, not a balance verdict.)

**F6 (engine report)** - `ENGINE_FACTS_R7_TECH` (d) T1 says `TECH_DUMMY == 943`; in the engine it is 942 and
`TECH_KARDASHEV_ASCENSION` is 943 (the last core entry), with and without the stage. Harmless.

**F7 (not round 7, not followed up)** - the picture of the player's game shows a map sign "+4P (TXT_KEY_SIGN" near
Houston: a raw text key in an existing sign.

## The five FAIL lines

| run | line | verdict |
|---|---|---|
| `r7ai` | `R7 FAIL G5 player 3 (HITTITES)`: 34 revolutions, 9 in some 10 turns | my threshold ("8 or more revolutions in 10 turns"). The game without round 7 fails it for the same player (`r7ai0`: 31 revolutions, 9 in 10 turns, 8 changes undone). Not a content fault; see F4 |
| `r7ai` | `R7 FAIL G5 player 4 (HZ_KONGO)`: 34 revolutions, 4 changes undone within 5 turns | as above (`r7ai0`: 28 revolutions, 8 in 10 turns); the undone changes involve Mandate of Heaven - the observation of F4 |
| `r7ai` | `R7 FAIL G5 player 5 (HZ_MAPUCHE)`: 8 revolutions in some 10 turns | threshold only: 15 revolutions in 61 turns, none undone |
| `r7sa` | `R7 FAIL TX the engine called the grant 5 times ... all with bAnnounce False ['HZ_SIGNALING', ...]` | **test fault**: the check counted every technology any team acquired while a grant ran. The announced ones are team 0's 16 shared technologies (F1); the 180 technologies of the granted teams are all silent. Check corrected (it judges the granted team alone and reports the others) and confirmed in runs F and Q |
| `r7sc` | `R7 FAIL TX the popup was built for the human player 0 with choice 2 ...: canDefer True in every call (4)` | **test fault**: the four calls were the AI players' own (False by design). For player 0 the popup made no call in the 25 s the script waited (its window was not in front); in run Q, with the window in front, the recalculation question was on screen and again no call came. Check corrected |

## Timings (the PC was at 100 percent CPU from other jobs all day; the game ran at priority AboveNormal; nothing here was taken back to back - indicative only)

* game start to the scenario: 2-2.5 minutes; `tapestry_check.py` onStart 9.3 s (the walk through 965 technologies 6.2 s)
* AI game, mean turn over 60 turns with six civilizations: 5.80 s with the stage, 4.39 s without (the staged game also
  ended with 309-321 technologies against 278-290)
* the player's save: `P 0 end` 29.5 s baseline; with the stage 76.9 s in the turn of the grant, then 17.6 s and 34.9 s;
  a human-run turn 5.0-8.6 s; whole game turns 474 s and 250 s (yesterday without round 7 on a quieter PC: 190 s, 148 s)
* per turn afterwards: the Old Books trigger test for all 40 player slots 0.0007 s, the Prospectors' 0.0004 s, the
  story pacer nothing (no story staged); `gapReport` for six players 0.005 s
* saving the big game 9.0 s (6.2 MB)

## Not done in stage 1

* the second answer of the Old Books, and a picture of the Old Books popup (the recalculation question is in front)
* G2's "answer the recalculation question once with yes and once with no" - needs a person
* T3's building, TX's Prospectors (P1 / P2 pass as "no new resource, nobody asked"), the story pacer (S1 / S2 pass
  with 0 stories): their batches are not in this stage
* T8 / G7 (removal after use), G8, G10; AI play on the player's save beyond three turns (one game turn took 4-8 minutes)
* pictures of the two new categories in the civics screen (scrolling)
* any back-to-back timing

## Files and tools

| file | what |
|---|---|
| `S\tapestry_lib.py` | helpers shared by the scenarios |
| `S\tapestry_check.py` | new game: T1, G0, G1, T3, REACH, G3, the screens (T4; `scn_shots=1` = the picture run) |
| `S\tapestry_ai.py` | new game, the civilizations play: T5 / G5, T7 when the game starts in a later era, the Old Books silent, T6 save |
| `S\tapestry_save.py` | a copy of the player's save: `scn_pass=base` / `a` (AI answers) / `c` (player 0 human) |
| `S\tapestry_roundtrip.py` | T6: loads a save and lists the state |
| `S\tapestry_offline.py` | offline: `snap`, `t1`, `logs`, `reach`, `civics`, `savecmp`, `roundtrip` (header says how) |
| `S\tapestry_probe.py` | the TX author's probe as of 15:00, run inside runs B, D (new-game mode) and E (save mode) |
| `SP\go.ps1`, `waitrun.py`, `boost.ps1`, `usguard.py`, `weave_probe.py`, `civic_flips.py`, `civic_rank.py`, `sheet.py`, `handles.py` | launcher, watcher (reports a message box of the game with its text), priority helper, UserSettings guard, probe copy of the weave output, analyses, contact sheet, open files of the game process; copies in `B\r7tools` |
| `B\bench.py` | new key `ctl:frontwhen=<text>` (bring the window to the front only when `<text>` is in the log; backup `bench.py.before-frontwhen.bak`; see `SHOTS.md`) |

Data worth keeping from run A: `tech_dump.tsv` (the engine's tree), `tech_help.tsv` and `civic_help.tsv` (the game's
own help text of the 141 technologies and 70 civics - catalogue material, with placeholder tech texts), `civic_dump.tsv`,
`civics_g3.tsv` (what each new civic changed in the test empire), `civic_ai.tsv` / `civic_rank.tsv`, `reach.tsv`.

## Things the scripts had to learn (dry runs on the game without round 7, 15:29-16:02: `r7base`, `r7dryA`, `r7dryB`, `r7dryC`)

* `GC.getInfoTypeForString` of a name that does not exist writes a line into `Xml_MissingTypes.log`; the game writes
  that file only when a type is missing, so a copy older than the run's start means "nothing was missing".
* `canResearch(tech, True, True)` also asks for a technology's buildings; the walk uses `(tech, True, False)`.
* The first `setCivics` of a player makes every city check its buildings; one unmeasured switch comes first.
* `CvCivicsScreen.setCivicText` exists for the list display only.
* `onTurn(n)` of the hook is the engine's BeginGameTurn: every player has FINISHED game turn n.
* The game's loading box is a dialog window without a button; an error box has a button (`waitrun.py`).
* A late start writes the engine's first autosave under another name into the player's Saves folder; `bench.py`
  moved it to `B\run_saves\r7late` and put the player's own file back (its normal procedure).
* The offline diff was proven before the stage: fed with the weave's own output it finds 0 differences against the
  plan files, and it reports a dropped prerequisite, a moved cell and a changed cost (`SP\offline_selftest.py`);
  against the game without the stage the engine's 944 technologies equal the core file (`t1 r7dryA --baseline`).

## Incidents

* 11:52 the first baseline attempt: with every core busy Steam needed 7.5 minutes to start the game; the driver gave
  up before the save was loaded. Since then `boost.ps1`.
* 12:33 the second: the game stopped during its start, after "CIV Init" and before "Mod Loaded", with a box
  "Microsoft Visual C++ Runtime Library - Runtime Error! ... terminate it in an unusual way" - on the unchanged
  round-6 install. **Not seen again in the 17 starts since (10 of them with the stage); cause unknown.**
* 13:30 usage limit during a diagnostic start (`r7diag`; it ended by itself and restored everything).
* 15:25 `waitrun.py` took the game's loading box for an error box and stopped a healthy run (clean finish); fixed.
* 17:21 the first picture run on the save ended as `FRONT FAILED`: the window was called to the front while the game
  was busy with the turn of the 161-city empire, and Windows' stand-in "Ghost" window was in front instead. The
  repeat with a later moment worked.
* 17:39 `bench.py steamstop` closed the Steam client, which a bench run had started on 2026-11-13 (its mark file).
