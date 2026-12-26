# Round 9 "Firmament" - tests in the real game (bench owner `r9-bench`)

`HZ` = `<mod>\HorizonsDev`, `B` = `HZ\bench`, `S` = `B\scenarios`, `R9T` = `B\r9tools` (launcher `go.ps1 <key>`, watcher
`waitrun.py <run>`, priority helper `boost.ps1`, UserSettings guard `usguard.py`, offline checks `r9_offline.py`, Python
2.4 syntax check `py24_r9.py`). Brief: `HZ\content\r9\BENCH_BRIEF_R9.md`. Every check is one line `R9 OK <test> ...` /
`R9 FAIL <test> ...` in `B\out\<run>\bench.log` (`findstr /B "R9" bench.log`); `R9 <test> ...` is information.

## Load proof on the real install (2026-11-16 15:03-15:59): PASSED - game = round 9 installed, bench clean

Round 9 really installed at 15:01 (`tools\R9_TOOLS.md` section 16); no test stage put in or taken out, nothing removed.
Before: no game process, `bench.py status` dirty False, `integrate.py check` exit 0, C: 294 GB free.

* **New Sol game (`r9lp_check`, `go.ps1 LP1` = Stage 1.1's `firmament_check`, 5 turns): 21 OK / 0 FAIL.** No message
  box; buildings 7,188 (round 8: 6,814, +374); 28 of 28 kinds counted by the engine = the installed XML; **all 442
  round-9 Types present**; 374 buildings with their XML class, technology and cost; texts, art, resources,
  improvements, builds, workers, BA's trigger / wrappers / HzFirmament OK; PythonErr.log empty; `Xml_MissingTypes.log`
  not written; xml.log clean (48 lines naming round-9 files, 0 failed). resmgr.log 3 lines (Wheat_farm_base,
  shrine_Water_GLOSS) - core textures known from earlier runs, none naming a Horizons file.
* **A copy of the player's save (`r9lp_save2`, `LP3`, fresh copy, sha256 checked, deleted afterwards): loads (189
  cities on the map, buildings 7,188) and plays two turns** (BeginGameTurn 3310 and 3311, player 0 on autoplay, the
  round-7 question answered "no"; round 9's question not yet due); PythonErr.log empty; resmgr 1 known core line. (A
  first try, `r9lp_save` with ab.py's default setup, played the AIs' turn 3310 and player 0's turn 3311, PythonErr
  empty, then waited at the human seat because my stop line never came - stopped, `bench.py finish`, copy deleted.)
* **Help dump of the installed round (`dump9i`, `LPD`, 260 s) into `B\out\r9_dump_installed\`: byte-identical to the
  test-stage dump** (`help_dump_r9.tsv`, 3,207 lines, same sha256); 0 errors.
* After: no game process, `bench.py status` dirty False, **`integrate.py check --deep` exit 0**, UserSettings 30 files 0
  changed, `B\r9saves` empty, **Saves folder 16 files** before and after every run.

## OVERALL VERDICT FOR ROUND 9 (2026-11-16, end of the bench's work)

**Round 9 works in the real game, and the one content fault the bench found (BA, `isWorkingPlot`) is fixed and
confirmed.** The AIs use it, but only as a side dish.

* **Passed:** Stage 1 (loads; the engine holds what the files say; 1,789 of 1,791 building checks, the 2 FAILs one live
  engine behaviour and one test fault); Stage 2 (megacity before / after: food ceiling +1 to +3, every ratio measured -
  the research / gold ratios went to the player as a decision); Stage 3 (six new Sol maps, signs, workers, buildings,
  goods over routes: all OK); Stage 4 (the player's save: loads, round 8's numbers unchanged until round 9 builds,
  turn time unchanged, the 29 popups unchanged; BA's fault found there); the picture run (all six owed sets, looked at
  frame by frame) and the three moved bodies (below); **BA's fix on the player's save (below): the first copy of each of
  the four reachable resources lands inside a habitat's radius, PythonErr empty**; Stage 5 (below): 100 turns of 8 AIs
  on a new Sol map, no Python error, no missing type, nothing new in resmgr.log; turn time against the round-8
  baseline not comparable (the PC was at 100 % CPU from other sessions during the baseline) - the round-9 game was not
  slower (17.3 s against 27.4 s a turn).
* **Stage 5's answer to "do the AIs use the round":** yes for buildings - **35 round-9 buildings completed, by all 8
  AIs (3-7 each), the first at t+31-t+43**, all in their habitats; but that is 35 against 218 other late buildings
  standing in the same habitats at t+100 (14 %). **Charters: 1** (a Charter Retreat at t+99, line depth 1): the heads
  need a Bernal Sphere, which no habitat had before t+60 and all 8 had at t+90. **BR resources: 0 improved by AI
  workers** - of 48 copies only 3 lay inside anybody's borders, and those 3 could not be improved (missing technology
  twice, a plot outside every work radius that already carries another improvement once). **Trade goods: 3** (two
  Utility Robot Works = Service Bots, one Vacuum Arc Furnace = Plasma Generators).
* **Why so little - with the numbers:** NOT cost (the cheapest round-9 building takes 3-7 turns in every habitat, 3,105
  hammers against 670-930 a turn), NOT technology (the 8 AIs knew the technology of 154 round-9 buildings from turn 1;
  105-118 were buildable in each habitat). **It is the AI's building value**: the engine's own city-AI log (one turn,
  t+40, all 8 habitats' queues emptied) shows the AI never asks its general question in these cities; it asks by focus -
  production first in all 8 - and under the production focus a live FutureBuildings7 building (Containerless Melt
  Foundry, +100 % production) is worth 177,068-502,305 against the best round-9 one (Utility Robot Works) 4,483-5,974, so
  round 9 scores 27-107 times lower; 70-72 of the ~95 valued round-9 buildings are worth 0 or less under that focus.
  Where the focus fits (happiness, 3 of 8 cities), a round-9 building ranks first (Citizens' Jury Hall, value 841-1,022).
  Of the 21 buildings the 8 habitats pushed that turn, 4 were round 9 (19 %), while round 9 made 48 % of the
  candidates.
* **Still unseen:** an AI worker building any BR improvement (never happened in 100 turns); charter lines past their
  first step under the AI; the small font (GameFont_75) glyphs; AI habitats beyond cislunar space (the AIs founded none
  in 100 turns); a human playing a whole new game with the round (decision 28's case) - Stage 5 is the nearest stand-in.

## Final stage (2026-11-16 11:04-15:00): DONE - game = round 8 baseline, bench clean

Order as the coordinator asked, ONE test stage (11:05-13:55, `test_stage.py install BS BL BM BI BE BH BC BG BZ BR BX
BY BQ BA BK` on the 11:00 re-assembly; `HzFirmament.py` line 382 in the game read `city.isWorkingPlot(pPlot)` = the fix);
then `test_stage.py remove` (exit 0, fonts and the 6 changed mod files VERIFIED byte-identical, 581 files out):
**fingerprint diff added 0, removed 0, changed 0, unchanged 6,604**; no manifest; UserSettings 30 files, 0 changed;
`bench.py status` dirty False; no game process. The round-8 baseline game ran AFTER the removal. **The player's Saves
folder held 16 files before and after every run** (`R9T\runs\batch.log`; bench.py 1 new / 1 changed / 1 missing in
the long runs = its own autosave moved to `B\run_saves\<run>` and `AutoSave_Initial` restored - the 16 names checked
by hand, all there). Engine `rebuilt7g`.

### 1. The three moved bodies (`r9_pictures3`, 11:05-11:13, session unlocked, `ctl:wake=1 ctl:front=1`)

`S\firmament_pictures.py` with `ctl:scn_only=CENTAUR_PLANETOID,JUPITER_FAMILY_COMET,SCATTERED_DISC_OBJECT` (models
only). 6 pictures in `B\out\r9_pictures3\shots\`, looked at one by one: **all three bodies now float clear above their
improvement's tower, nothing overlaps, readable on black at both zooms.** `model_centaur_planetoid_close.png` (red ice
ball over the Volatile Extraction Rig, a gap between them), `model_jupiter_family_comet_close.png` (the two-lobed nucleus
with its jets, well above the rig), `model_scattered_disc_object_close.png` (white globe over the Ice Dwarf Station; the
Oort field's rocks behind it); `_default.png` of the comet and the disc object show the pairs small and clean. The
harness rejected `model_centaur_planetoid_default` as "same as previous" because the camera was already there - the
frame (`model_centaur_planetoid_default.BAD.png`) is right: two red bodies, the station under the second.

### 2. BA's fix on the player's save (`r9s4_fix`, 11:13-11:27, a fresh copy, deleted after)

**Configuration run: round 7's question answered "no", round 9 asks the next turn** (`ctl:scn_r7=2`, as the
coordinator described it; in `go.ps1` that is the S4R72S setup, and my key S4R71 is the "yes" variant - so I ran the
described path under the new key `S4FIX`, 4 turns). Turn 3311: round 7 answered "no"; turn 3312: round 9 answered,
39 copies placed; PythonDbg: **"the Lodes survey - 39 finds of 14 resources placed, 4 of them near a habitat"** (before
the fix: 0). **First copies, all on player 0's plots, each inside a habitat's work radius:** Geostationary Arc (17,74)
Chatelperron; Lagrange Point (45,77) Roskilde; Minimoon (39,76) Heliopolis; Graveyard Orbit (52,77) Sparta (the
scenario printed the city's owner as -1 - a print fault; the 9 orbital cities on that map are all player 0's). The next
turn the habitats offer the buildings (P6 OK: Geostationary Power Relay in Chatelperron, Minimoon Ore Works in
Heliopolis, Kordylewski Dust Survey in Roskilde). **PythonErr.log: 0 lines - no "safe default used".** The two FAIL
lines are the known ones: PLACE "39 > 38" (accepted earlier) and P1 "answered by AI players" (the `bGlobal` record, a
test fault - the callback ran once, `surveyLog` 1).

### 3. Stage 5 - 100 turns of 8 AIs on a new Sol map

    go.ps1 S5R9 / S5B: bench.py run r9s5_r9|r9s5_base turns=104 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_TRANSHUMAN ctl:scenario=S\firmament_ai.py ctl:scn_turns=101 ctl:scn_every=10 ctl:scn_base=0|1

A new Sol Standard game, 8 AI civilizations (Rome, Scandinavia, Korea, Hittites, Kongo, Mapuche, Japan, Shawnee),
Transhuman start, map seed 20261111 / sync seed 424242 - **the game is deterministic** (the three round-9 runs had
identical T lines turn for turn), so the round-9 run, the two probe runs and the baseline start from the same state.
The AIs found their capitals first; on the first turn every AI gets one cislunar habitat (12 citizens, colony core,
culture 50,000) - in the baseline too. (First attempt 11:28 gave the habitats in onStart, so they became the AIs'
capitals and nobody settled Earth - stopped, `bench.py finish`.)

**Against the round-8 baseline of the same game (r9s5_base, 13:56-14:58, after the stage was removed):**

| | round 8 (base) | round 9 |
|---|---|---|
| PythonErr / HOOKERROR from game code / missing types | 0 / 0 / 0 | 0 / 0 / 0 |
| turn time, mean (median, max) | 27.4 s (27.1, 42.5) | 17.3 s (17.2, 26.4) |
| t+100: cities / units / population (whole map) | 29 / 871 / 534 | 28 / 812 / 518 |
| t+100 habitats (sum of 8): late buildings standing | 250 | 218 + 35 round 9 = 253 |
| t+100 habitats (mean): population / hammers | 50 / 914 | 50 / 881 |

**Turn time is NOT comparable this time**: the PC ran at 100 % CPU from other sessions during the baseline (and the
round-9 probe run of the same turns slowed from ~14 s to ~30 s a turn the same way) - all that can be said is that the
round-9 game was not slower. The two games are the same until t+10 and drift apart after (the AIs' choices differ):
the habitats end with the same population (50) and about the same number of late buildings (253 against 250) - round
9 took the place of other buildings - and 4 % fewer hammers (881 against 914), because what round 9 displaced were
partly production buildings.

**What the AIs did with round 9 (r9s5_r9, 11:42-12:20; table by `R9T\s5report.py r9s5_r9`):**

| AI | round-9 buildings done | first | charters | other late buildings in the habitat | round 9 buildable | habitat pop / hammers |
|---|---|---|---|---|---|---|
| 0 Rome | 3 | t+40 | 0 | 28 | 117 | 50 / 903 |
| 1 Scandinavia | 7 | t+43 | 0 | 27 | 111 | 49 / 843 |
| 2 Korea | 4 | t+39 | 0 | 28 | 117 | 51 / 847 |
| 3 Hittites | 5 | t+39 | 0 | 24 | 116 | 51 / 832 |
| 4 Kongo | 6 | t+41 | 1 (Charter Retreat, t+99) | 25 | 116 | 52 / 906 |
| 5 Mapuche | 4 | t+35 | 0 | 25 | 115 | 49 / 930 |
| 6 Japan | 3 | t+37 | 0 | 31 | 114 | 50 / 853 |
| 7 Shawnee | 3 | t+31 | 0 | 30 | 118 | 51 / 934 |

35 in all (8 BL, 8 BH, 8 BC, 7 BS, 3 BI, 1 BG; none of BE BM BX BY BZ BQ BR's buildings); by the AIs' era: 34
Nanotech, 1 Transhuman (the era the engine reports for them; the game started at Transhuman). The most taken: Cosmic-Ray
Genomics Lab (all 8 AIs, t+31-t+48), Citizens' Jury Hall (all 8, t+55-t+74), Ring Playing Fields (7), Laser Ranging
Station (3), Utility Robot Works (2); once each: Vacuum Arc Furnace, Holographic Star Atlas, Citizen Sky Survey, Radio
Quiet Array, Quantum Repeater Telescope, Second Career College, Charter Retreat. Over time
(all 8 habitats): t+30 0 round-9 / 106 other late; t+40 5 / 137; t+60 18 / 176; t+100 35 / 218. The cheapest buildable
round-9 building took 19 turns at t+1 (3,105 hammers / 161), 3-4 turns from t+50 on.

**Why not more - the AI's own numbers (`r9s5_diag`, `S\firmament_aidiag.py`, `R9T\aidiag.py r9s5_diag`).** The same
game to t+40; there every habitat's queue was written down and emptied, and the engine's city-AI log was switched on
for one turn (BUG option `Autolog__LogLevelCityBBAI` 3 in memory, `GC.refreshOptionsBUG()`, the INI's dirty flag put
back, off again the next turn). Per habitat ~218 candidates, 104-105 of them round 9 (`diag_candidates.tsv`). The AI
chooses by focus, never by its general call in these cities: production (flag 0x4) in all 8, then food + production +
research (0x16) in 4, happiness (0x80) in 3, property (0x40000) in 6. The ranking score is value x (100-125 %) x 100 /
(turns + 3) (`CvCityAI.cpp` 4237-4257).

| habitat (hammers) | production focus: top | its value | best round 9 | its value | ratio of scores | what it pushed (round 9) |
|---|---|---|---|---|---|---|
| Ostia (731) | Containerless Melt Foundry | 197,156 | Utility Robot Works | 5,974 | 27 x | 3 (Cosmic-Ray Genomics Lab) |
| Borg (752) | the same | 232,264 | Vacuum Arc Furnace | 1,745 | 107 x | 1 (Utility Robot Works) |
| Pyongyang (723) | the same | 208,803 | Utility Robot Works | 5,358 | 32 x | 6 (none) |
| Kanesh (765) | the same | 177,068 | Utility Robot Works | 5,282 | 30 x | 2 (Citizens' Jury Hall, #1 under happiness, 1,022) |
| Mbanza Soyo (801) | the same | 324,159 | Utility Robot Works | 4,941 | 59 x | 2 (Cosmic-Ray Genomics Lab) |
| Lumaco (672) | the same | 193,354 | Utility Robot Works | 5,873 | 30 x | 3 (none) |
| Osaka (726) | the same | 202,811 | Utility Robot Works | 5,663 | 29 x | 1 (none) |
| Prophetstown (805) | the same | 502,305 | Utility Robot Works | 4,483 | 101 x | 3 (none; Jury Hall #2 under happiness, 841) |

Under the production focus 70-72 of the ~95 valued round-9 buildings are worth 0 or less (they give research, culture,
gold, happiness - not hammers); under happiness round 9 leads (Jury Hall #1-#2, Ring Playing Fields #2-#3). **The cause
is the value, not the cost or the technology**: round 9 is 48 % of the candidates and 19 % of what was pushed (4 of 21).
The Containerless Melt Foundry (FutureBuildings7, +100 % production, +20 hammers) outweighs everything; the AIs built
it first in most habitats (Ostia was building it at t+50).

**Charters (`r9s5_br`, `S\firmament_aibr.py`, the same game to t+90):** all 8 heads' technologies known in every habitat
from t+10; the heads need a Bernal Sphere (round 3, 5,255 hammers): habitats with one 0 of 8 at t+30, 3 at t+60, 8 at
t+90 - from then every habitat could start all 8 heads, and by t+100 one did (Kongo's Charter Retreat). **So the
charters wait on the Bernal Sphere (gate) and then on value** (not measured after t+90).

**BR resources (`r9s5_br`, probes at t+10 / 30 / 60 / 90, unchanged throughout):** 48 copies on the map, **3 inside
anybody's borders, 0 improved**: two Extinct Comets (Rome (70,14) - outside every work radius; Mapuche (94,17) - in
Lumaco's radius) need `TECH_NANOMINING`, which neither knew in 90 turns (canBuild False); a Lagrange Point of the
Shawnee (70,26) - technology known, but outside every work radius and the plot already carries improvement 177, canBuild
False. Each owner had 3 Magsail Workers that can build the improvement, idling stacked on one plot next to the habitat.
**So: the resources lie outside the AIs' small cislunar borders (45 of 48), and the 3 inside fail on technology (2) and
on the work radius (1).** BZ / BR's buildings that need them: none built.

**Errors:** PythonErr.log empty in every run (r9s5_r9, r9s5_diag, r9s5_br, r9s4_fix, r9_pictures3); 0 HOOKERROR from
round-9 code; `Xml_MissingTypes.log` not written (left-over of 11-15 19:49); resmgr.log only core art (tiger_blink,
Wheat_farm_base, Great_Spy_Ancient ...; 91 "Scene file '' failed" lines) - the baseline has the same kind (98 "Scene file ''" lines; the core unit textures
differ only because different units were on screen); no round-9 art name in any resmgr.log. The scenario's own table
writer raised 10 HOOKERRORs in r9s5_r9 (`writeTable` - the marks list shared a key with the lists table; a test fault,
fixed for the later runs; the marks themselves are in bench.log).

## Picture run (2026-11-16 10:19-10:47): DONE - game = round 8 baseline, bench clean; Stage 5 NOT started

The session stayed locked through the 20-minute wait (09:58-10:18, every 30 s); `deskstate.py` read **unlocked at
10:19**, a minute after the wait ended. Stage 5's baseline game had just been launched by the batch and had not reached
the game yet: stopped (driver killed, `bench.py finish`: state dirty False, no game process) and the PICTURE RUN done
instead, as the coordinator's first instruction ("now, before anything else"). Stage 5 is still owed.

Test stage in 10:22-10:48 (same commands); after `test_stage.py remove`: **fingerprint diff added 0, removed 0, changed
0, unchanged 6,604**; UserSettings 0 changed; no manifest; bench dirty False; no game process; **Saves folder 16 files**
(both picture runs: bench.py 0 new / 0 missing). Engine `rebuilt7g`.

    python -u bench.py run r9_pictures2 turns=50 timeout=1500 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=S\firmament_pictures.py" "ctl:scn_lists=S\r9_lists.tsv"

`S\firmament_pictures.py`: new Sol Duel game, player 0 human, debug mode; the setup (every technology, BR's 14 placed in
pairs - alone / with the improvement - on their own terrains, a Carbonaceous Asteroid on an asteroid field and a
Scattered-Disc Object on an Oort cloud, a Solarsail worker on the Heliopause, a cislunar habitat of 60 with every BR
resource and BI good) is done while player 0 is on AI autoplay, so the era and natural-wonder popups it causes are
dropped. **First run `r9_pictures` (10:22): discarded for the models** - era / natural-wonder popups covered several
frames, the camera had not settled after 2 s (wrong place in some frames), the city screen opened on its "management"
tab, and the survey had no question because the pictures' own BR copies stood on the map; fixed in `r9_pictures2`
(10:35): 44 pictures, 1 rejected (a splash taken twice, identical - expected). I looked at every picture of the final
run (models through `out\r9_pictures2\sheets\models_0..2.png`, contact sheets of all 32 model frames): **no white or
black frame, no popup over any model frame, the game window in front throughout.**

| set | pictures (`B\out\r9_pictures2\shots\`) | what they show |
|---|---|---|
| (2) models, 14 resources | `model_<resource>_default.png` / `_close.png` (28) | every resource model draws on its plot, readable on black at both zooms, beside its improvement on the next plot. Lagrange Point: green ring with a pale body and debris; Geostationary Arc: a lit arc with gold satellites; Minimoon: grey body inside a dashed orbit; Graveyard Orbit: dead satellites and a rocket stage; Low-Energy Corridor: a pale star of crossing paths; Extinct Comet: a dark nucleus with a faint tail; Carbonaceous Asteroid: a dark flat body with pale specks (dark but legible); Earth Trojan: grey body with a dotted line to a blue point; Trojan Swarm: a reddish cluster; Centaur: red-and-white globe; Jupiter-Family Comet: a dark double nucleus with jets; Scattered-Disc Object: a white globe; Gravitational Focus: a thin gold hoop on a light streak; Heliopause: a translucent blue-violet sheet |
| (2) doubts of MODELS_R9.md | `model_heliopause_close.png`, `model_gravitational_focus_*`, `model_carbonaceous_asteroid_*`, `model_centaur_planetoid_close.png`, `model_jupiter_family_comet_close.png`, `model_scattered_disc_object_close.png` | **the Heliopause sheet does NOT hide units** (the Solarsail worker on the plot stands clear in front of it); the focus hoop reads as a ring, not as a slab; the dark carbonaceous body is visible on black (pale specks) but weak among an asteroid field; **on the three condenser plots (Centaur, Jupiter-Family Comet, Scattered-Disc Object: Volatile Extraction Rig / Ice Dwarf Station) the body sits ON TOP of the condenser tower**, covering its top - both stay recognisable, the body hides the tower's crown |
| (2) feature plots | `model_carbonaceous_asteroid_on_asteroids_*`, `model_scattered_disc_object_on_oort_cloud_*` | on the asteroid field the dark body is half lost among the field's rocks (the rig too); on the Oort cloud the white globe stands out clearly; nothing is hidden entirely inside the feature model |
| (1) glyphs | `city_screen_buildings_mapbonuses.png`, `pedia_bonus_hz_lagrange_point.png`, `pedia_bonus_hz_heliopause.png` | **the 14 row-13 glyphs draw in the city screen's resource list**, one distinct sign per resource (green Lagrange ring, Heliopause crescent, focus ring, comets, rocks ...), beside the resource names; in the pedia the Lagrange Point's sign stands left and right of its title and under its improvement. Only the normal font (1600 x 900) - the small font `GameFont_75.tga` needs a low-resolution run, NOT done |
| (3) icons | `city_screen_buildings_mapbonuses.png`, `city_screen_wonders_products.png`, `pedia_building_hz_charter_academy.png` (charter), `pedia_building_hz_commons_broadcasting_trust.png` (National Wonder) | the habitat's building list full of the new painted icons (Academy Charter in production, 16 turns), the wonders tab with the new wonder icons, BI's four goods in the products list; both pedia pages complete (cost, effects, requirements "Bernal Sphere", "> 30 citizens", strategy and history texts, requirement buttons) |
| (4) splash | `splash_glasers_powersat_0s.png` | Glaser's Powersat: the painted splash (a solar panel array over Earth, the rectenna beam) with its help text |
| (5) survey popup | `survey_popup.png`, `survey_popup_b.png` | **BA's question to the human player**: the painted event picture (a survey craft at a rocky body, a habitat behind), the text, the choice "Send the prospectors" and its help line naming all 14 resources. Taken in a NEW game (BR copies taken off the map, trigger fired for the human), NOT on the player's save - there C2C's "recalculate modifiers?" question stands first in the popup queue after any asset change and no unattended run can answer it (tapestry-bench-findings) |
| (6) guide pages | `pedia_concept_hz_firmament_overview.png`, `pedia_concept_hz_firmament_charters.png` | BK's overview page (the round in one paragraph, the 25 pages as links) and the charters page |

**The five for the player:** `city_screen_buildings_mapbonuses.png` (glyphs and icons together), `survey_popup_b.png`,
`model_lagrange_point_close.png`, `splash_glasers_powersat_0s.png`, `pedia_concept_hz_firmament_overview.png` (all in
`B\out\r9_pictures2\shots\`). For BR / the model painter: the condenser bodies sit on the tower's crown, and the
carbonaceous body is weak on an asteroid field - cosmetic, nothing hidden.

## Picture run (2026-11-16 09:56): NOT STARTED - the session is LOCKED

`python bench\deskstate.py` at 09:55:42 and three more times over the next minute: `lock locked`, `logonui_running
True` (the coordinator saw it unlocked about 09:00; it has locked again since). No game was started, the test stage
was not installed. The six owed picture sets of Stage 3 stay owed. State at 09:57: game = round 8 baseline
(fingerprint against the pre-stage snapshot: added 0, removed 0, changed 0, unchanged 6,604; no test stage manifest),
bench dirty False, no game process, Saves folder 16 files.

## Status (2026-11-16 09:55): STAGE 4 DONE - game = round 8 baseline, bench clean; session LOCKED (no pictures); ONE CONTENT FAULT (BA)

* **CONTENT FAULT, batch BA (owner r9-python): the first-copy guarantee never works in the real engine.**
  `HzFirmament._cityPlots` (staging\BA\Python\Contrib\HzFirmament.py lines 383 and 388) calls
  `city.isWorkingPlot(i)` with a plot INDEX; the engine's Python export takes a `CyPlot`
  (`CvPythonCityLoader.cpp` 336 -> `CyCity::isWorkingPlot(const CyPlot&)`, `CyCity.h` 391; the doc string there says
  "iIndex", the signature does not). Every orbital city raises `ArgumentError`, `_orbitalCities` falls back to its safe
  default (no habitat), PythonErr.log gets "HzFirmament: orbital city failed - safe default used", and the survey
  reports **"39 finds of 14 resources placed, 0 of them near a habitat"**; `surveyReport()` shows 0 orbital cities for
  every resource. BA's offline tests passed because their fake engine accepted an int. Suggested fix:
  `city.isWorkingPlot(city.getCityIndexPlot(i))` in both places (my own scenario had the same mistake and works with
  that form). After the fix: re-run S4R72S (+ S4P5) and S4R71 - nothing else of this stage depends on it.
* Smaller, for BA / BR: both placements put **39** BR copies into the player's map (prospectors_BR.md: 24-38) - one
  over (Scattered-Disc Object 6 copies).
* Engine `rebuilt7g`, untouched. Test stage in 07:10-07:14 (timing A), 07:19-09:52; out between them for the A/B
  pairs; after the last `test_stage.py remove` (exit 0, fonts and the 6 changed mod files VERIFIED byte-identical):
  **fingerprint diff added 0, removed 0, changed 0, unchanged 6,604**; no `test_stage_manifest.json`; UserSettings 30
  files, 0 changed; `bench.py status` dirty False; no game process.
* **The player's save was only read** (each run got a fresh copy in `B\r9saves`, checked by sha256 82A6A09CFA19C84E
  before use; every copy deleted once its result was recorded - the folder is empty). **The Saves folder held 16
  files before and after each of the 12 runs** (`R9T\runs\batch.log`, bench.py 0 new / 0 missing each time).
* Session LOCKED all the time: the six owed pictures (Stage 3 list; the survey popup among them) are still owed.

| FAIL | class | owner |
|---|---|---|
| r9s4_r72s / r9s4_auto `PLACE` (no first copy near a habitat; 39 > 38) and `LOG` (PythonErr: `isWorkingPlot`) | CONTENT - see above | BA |
| r9s4_r71 `LOG` | the same fault (round 7's placement calls BA's guarantee through the HzTapestry insertion) | BA |
| r9s4_r71 `REACH`, `PLACE` (exceptions) | test fault: my scenario made BA's `isWorkingPlot` mistake - fixed for the later runs | bench |
| r9s4_r72s `P1` "answered by AI players 1-5" | test fault: the trigger is `bGlobal` (as round 7's), so the engine records the event for every player once one player answers; the callback ran ONCE (`surveyLog` 1 entry, one "the Lodes survey" line in PythonDbg.log), and `canSurvey` is False for any AI by design | bench |

## Stage 4 - the player's game (`S\firmament_save.py`, copies of `jeffr March 21, AD-0895`, turn 3310)

    R9T\batch.ps1 -Keys S4FP8,S4POP8,S4T8A          (no stage)         R9T\batch.ps1 -Keys S4T9A      (stage)
    R9T\batch.ps1 -Keys S4T8B                       (no stage)         R9T\batch.ps1 -Keys S4T9B,S4FP9,S4POP9,S4R71,S4R72S,S4P5 ; then S4AUTO   (stage)
    python R9T\fpcmp9.py r9s4_fp8 r9s4_fp9 ; python R8T\timing.py r9s4_t8a r9s4_t9a r9s4_t8b r9s4_t9b
    python R8T\savepopups.py <pop save> ; python R9T\impr9.py <run>

**It loads, and before any round-9 building exists every city's numbers equal round 8 (r9s4_fp8 / r9s4_fp9, digests
from the load through every player's turn 3310 to player 0's turn 3311).** 18 of 18 player lines equal (cities, units,
gold, population, research, rates); 378 of 378 city rows equal in every field (food, production, commerce, culture,
happiness, health, buildings, maintenance, resources, production choice ...) except: (a) "can construct" of player 0's 9
orbital cities, +85 / +88 buildings (the round-9 buildings they may now build) at load and at turn 3311 - expected;
(b) the hash of ACTIVE buildings in 8 AI cities after their turn 3310 - the same buildings with indices shifted by the
374 round-9 buildings that load before later Horizons files (5 of the 8 hashes differ by exactly 374, the others by
374 x 32: two consecutive shifted indices); counts of buildings and active buildings equal.

**Turn time, back to back (ab.py's standard: AI players of the loaded turn, then player 0's turn 3311):**

| run | stage | player 0's turn | AI players of the loaded turn | load -> player 0's turn end |
|---|---|---|---|---|
| r9s4_t8a | no | 2.86 s | 4.86 s | 16.8 s |
| r9s4_t9a | round 9 | 2.62 s | 4.50 s | 14.9 s |
| r9s4_t8b | no | 2.66 s | 4.44 s | 15.0 s |
| r9s4_t9b | round 9 | 2.60 s | 4.45 s | 14.8 s |

**Round 9 costs no measurable turn time.** Running meanwhile: other Claude Code agents, Chrome, OneDrive sync (PC about
18 percent busy), no renders. Whole game turns in the long runs: 87-180 s (mean 111 s over 51 turns; the first one,
the loaded turn with round 7's grants, 176-180 s).

**First-turn popups for the human seat (crescendo_save.py popups mode, r9s4_pop8 / r9s4_pop9): 29 = 29, the same 29**
(1 recalculation question + 28 pack events) with and without round 9. Round 7's "Prospectors" question is still
pending in this save (it stands in both lists), so **round 9's survey does not come in that turn** - BA's case B: it
waits while round 7's question is new.

**BA's case table on the save (player 0 counted as human by the test switches of both rounds; the AI answers):**

| run | round 7's question | round 9's question | BR copies placed |
|---|---|---|---|
| r9s4_r71 (round 7: choice 1) | answered in the loaded turn: "151 deposits of 31 resources placed" (TR's 17 + BR's 14) | **never came in 10 turns** (P4 part 1) | 39 by round 7's placement |
| r9s4_r72s (round 7: choice 2, "the maps are full enough") | declined in the loaded turn | **came the next turn (3311), answered once with choice 1** (P4 part 2, P1); callback 0.07 s (P3); not again in 52 turns (r9s4_auto) | 39, "0 near a habitat" (the fault) |

**Placement** (`B\out\r9s4_r72s\br_after.tsv`, every copy with owner, improvement, feature and the orbital city whose
radius holds it): Geostationary Arc 2, Lagrange Point 2, Minimoon 2, Graveyard Orbit 2, Low-Energy Corridor 3, Extinct
Comet 2, Carbonaceous Asteroid 2, Earth Trojan 1, Trojan Swarm 3, Centaur 3, Jupiter-Family Comet 3, Scattered-Disc
Object 6, Gravitational Focus 3, Heliopause 5 = 39. **Only one copy stands in an orbital city's radius** (a Minimoon at
(50,77), player 0's own plot, Sparta) - by chance; the guarantee (one copy of each reachable resource near a habitat,
owner's plots first) did not act (fault above). Never on a city plot. **P5**: the game saved 3 turns after the
placement and reloaded (r9s4_p5): 39 of 39 copies on the same plots. **P6**: the turn after the placement Sparta offers
the Minimoon Ore Works (the only city with a copy on its own plot).

**What the player's orbital cities can reach.** Player 0: 161 cities - 139 on Earth, 9 cislunar habitats, 6 on the
Moon, 5 on Mars, 2 on Venus; the 9 habitats are the only orbital cities of all players. BZ's lines: **near-Earth 9;
sunward 0, the belt and the giants 0, the far dark 0** (no deep-space city). BR's resources (a plot of the resource's
terrain in the radius): **Geostationary Arc, Lagrange Point, Minimoon, Graveyard Orbit - all 9 habitats; the ten
deep-space resources - none.**

**Trade goods and Earth (decision 14):** a Carbonyl Refinery put into the habitat Kazallu: a turn later Carbonyl Iron
is in Kazallu and in 4 more of the 9 habitats, in **none of the 139 Earth cities** and none of the Moon / Mars / Venus
cities; no Earth city is connected to Kazallu's plot. In this game a good made in orbit stays in orbit.

**Ten turns (r9s4_r71) and fifty (r9s4_auto) without anything of round 9 but the survey:** round 9 has no other
trigger; no round-9 building was completed by anybody (so no wonder movie); PythonErr carries only the BA fault.

**Fifty turns of AI play after the survey (r9s4_auto, 52 BeginGameTurns 3310-3361, player 0 on AI autoplay with its
automated units kept):**
* BR copies every 10 turns: 39 / 39 / 39 / 39 / 39 / 39 - **no discovery trickle in 50 turns** (decision 20: nothing
  to damp in this game).
* **No player started or built a round-9 building or charter in 50 turns** (every city's queue and buildings read at
  load and every 10 turns, for all 11 players; Sparta did not take up its Minimoon Ore Works either).
* Player 0's workers (impr9.py: plots at load against the end): 79 improvement changes, all live types on Earth
  (Suburbs 29, Vertical Farm 11, Hybrid Forest 10 ...); **the four BR copies on player 0's plots stayed unimproved**
  (Geostationary Arc, Minimoon, Lagrange Point, Carbonaceous Asteroid - no BR improvement anywhere after 50 turns);
  player 0 has no round-3 habitat improvement on its plots (0 at load), so none was replaced.

Files: `S\firmament_save.py`, `R9T\fpcmp9.py`, `R9T\impr9.py`, `R9T\go.ps1` keys S4*, `B\out\r9s4_*`.

## Status (2026-11-16 06:55): STAGE 3 DONE WITHOUT PICTURES - game = round 8 baseline, bench clean; the session was LOCKED

* **The Windows session was locked the whole time (`deskstate.py`: lock locked), so no picture was taken.** Picture
  tests still owed (they need an unlocked session, `ctl:wake=1 ctl:front=1`):
  1. BR-G2 glyphs: the 14 signs of font row 13 in the city bar, the pedia's resource list and a help line, at both font
     sizes (GameFont.tga and the small GameFont_75.tga - the latter needs a low screen resolution);
  2. BR-G4 the 14 resource models on space plots: each alone, with its improvement, on an Oort / asteroid feature plot,
     at default zoom and close (no slab, nothing hidden in the feature model, readable on black);
  3. new icons in a city screen and in the pedia (a sample of the 403 buttons);
  4. one wonder splash screen;
  5. the survey popup (`EVENTTRIGGER_HZ_LODES_SURVEY`; it only comes in a game without BR's resources - the player's
     save, Stage 4);
  6. a guide page (one of BK's 25 concept pages in the pedia).
* Engine `rebuilt7g`, untouched. Test stage in 05:48-06:26 (same commands); before the install the game equalled the
  Stage-2 end state (fingerprint diff 0 / 0 / 0); after `test_stage.py remove` (exit 0, fonts and the 6 changed mod
  files VERIFIED byte-identical, 581 files out): **fingerprint diff added 0, removed 0, changed 0, unchanged 6,604**;
  no `test_stage_manifest.json`; UserSettings 30 files, 0 changed; `bench.py status` dirty False; no game process. The
  six baseline games after the removal (round 8, the same seeds) started and ran normally.
* **The player's Saves folder held 16 files before and after every one of the 15 runs** (`R9T\runs\batch.log`; bench.py
  0 new / 0 missing each time).
* With the stage: 8 runs (`r9s3_d1`, `_d1b` = earlier versions of the work run; `r9s3_d1c`, `_d2`, `_d3`, `_s1`, `_s2`,
  `_s3` final): **every check OK in the final runs (r9s3_d1c 15 / 0, the five map runs 5 / 0 each)**, PythonErr empty,
  0 HOOKERROR, no missing types, resmgr only known lines. Offline: `map_report.py` 3 OK / 0 FAIL. **No content fault.**

| FAIL (all test faults, fixed or explained) | what |
|---|---|
| `r9s3_d1` G6 | a culture-0 city still owns its two rings, so "an unowned plot" was never unowned - re-done with the plot claimed by another player's city of great culture (OK in d1b / d1c) |
| `r9s3_d1` TG | `CyPlot.getPlotGroup` does not exist in Python - replaced by `isConnectedTo` (OK in d1b / d1c) |
| `r9s3_d1b` TG "Earth capital" | the test player's first city was the habitat the scenario founded, not an Earth city - fixed in d1c, where the player had no Earth city at all: the Earth part of decision 14's question is not shown here (Stage 4, the player's real network) |
| offline `r9_offline.py mapcmp`, live Earth resources outside the BR simulator's 12-seed range (wheat, poultry, rabbit, tin, stone ...) | test fault: the same resources are outside in the round-8 baseline games of the same seeds - the simulator models Earth placement loosely; the BR resources themselves are all inside its ranges |

## Stage 3 - the map, signs, workers, buildings, goods (`S\firmament_map.py`)

    R9T\batch.ps1 -Keys S3D1B,S3D2,S3D3,S3S1,S3S2,S3S3 (+ S3D1C)        the stage in
    R9T\batch.ps1 -Keys S3BD1,S3BD2,S3BD3,S3BS1,S3BS2,S3BS3             the same seeds, the stage out (scn_base=1)
    python -u bench.py run r9s3_d1c turns=14 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=1 syncrandseed=1 "ctl:scenario=S\firmament_map.py" "ctl:scn_lists=S\r9_lists.tsv" ctl:scn_work=1 ctl:scn_turns=12
    python R9T\map_report.py ; python R9T\r9_offline.py mapcmp <runs> ; python R9T\r9_offline.py logs <run> ALL

**BR-G3 new Sol maps (Duel and Standard, map / sync seeds 1, 2, 3): OK.** Every BR copy stands on a terrain its XML
allows, in open space (cislunar / solar-system categories), none on Earth or a body. Copies per resource inside
REVIEW_BR's range (Duel 1-3, Standard 2-4) and inside BR's own simulator min-max for every resource on every map:

| map | BR copies | on a feature plot | per resource (Geostationary Arc ... Heliopause in LODES order) |
|---|---|---|---|
| Duel 1 | 31 | 3 | 2 3 3 2 2 3 3 2 2 2 2 2 1 2 |
| Duel 2 | 28 | 0 | 2 2 3 2 3 2 2 1 2 2 2 2 1 2 |
| Duel 3 | 31 | 4 | 2 2 3 2 2 3 2 2 3 2 2 3 1 2 |
| Standard 1 | 49 | 2 | 3 4 4 3 4 4 4 2 4 4 4 4 2 3 |
| Standard 2 | 48 | 3 | 2 4 4 3 4 4 4 2 4 4 4 4 2 3 |
| Standard 3 | 48 | 5 | 2 4 4 3 4 4 4 2 4 4 4 4 2 3 |

The live resources of open space (P2K's Metallic Asteroid and Organic Volatiles; Extraterrestrial Microbes on
Standard) against the round-8 game with the same seeds: **unchanged** (Duel 8 / 8 on each map, Standard 17 / 17 and
2 / 1 / 2). All live map resources together per seed: Duel 459 / 441 / 447 -> 458 / 443 / 445, Standard 745 / 793 / 785 ->
748 / 790 / 784 - the random sequence of later resources shifts, as REVIEW_BR 1 said (files `B\out\<run>\map_bonuses.tsv`,
`br_plots.tsv`).

**BA P9 - a new map with round 9 never asks: OK on all six maps.** `HzFirmament.canSurvey` for the active player made
"human" (`setTestMode(True)`) = False (no BR resource without a copy); in 6 / 12 turns no player received
`EVENT_HZ_LODES_SURVEY_1/2`; `surveyLog` empty. (P8 was shown in Stage 1; P10 - removal - is the test stage's removal
before each baseline game: hooks and HzTapestry blocks reverted byte for byte, the game loads.)

**BR-G2 glyphs, script side (no picture): OK.** BR's 14 characters are 575-588 (cells -100 ... -87); every one is drawn
at all four font sizes with a resource glyph's width (17 / 17 / 21 / 21 like wheat; an unmapped code 0). The whole
sweep of codes 240-1100 at the four sizes against the round-8 game (`r9b3_d1`): **exactly the 14 codes 575-588 changed
(0 -> drawn), nothing else** - no live sign moved (`glyph_widths.tsv` of both runs). That the glyphs LOOK right is
picture test 1.

**Each resource with and without its improvement (yields, no picture):** on a cislunar plot of a habitat, food /
production / commerce - alone -> with its improvement: Geostationary Arc 0/1/4 -> Platform 2/19/25, Lagrange Point
0/2/3 -> Depot 2/45/47, Minimoon 0/3/1 -> Capture Rig 2/49/43, Graveyard Orbit 0/2/2 -> Salvage Tender 2/46/46,
Low-Energy Corridor 0/0/4 -> Beacon 1/21/46, Extinct Comet 1/1/1 -> Asteroid Processing Rig 3/34/28, Carbonaceous
Asteroid 1/2/1 -> 3/35/28, Earth Trojan 0/2/2 -> 2/35/29, Trojan Swarm 0/3/2 -> Trojan Mining Station 2/37/24, Centaur
1/1/2 -> Volatile Extraction Rig 3/31/28, Jupiter-Family Comet 1/1/2 -> 3/31/28, Scattered-Disc Object 1/2/1 -> Ice
Dwarf Station 3/33/25, Gravitational Focus 0/0/5 -> Focal Station 1/26/38, Heliopause 0/0/4 -> Heliopause Station
1/26/39 (every technology known; food never more than 3).

**BR-G5 workers: OK.** A Lagrange Point under a Space Solar Array in a habitat's radius (trajectory route on it): the
only BR build offered there is the Lagrange Depot; on the plain array plot next to it none. Three Solarsail workers of
the AI player: **the array became the Lagrange Depot in turn 3** (r9s3_d1c; turn 1 in r9s3_d1), the plain array plot
kept its array, and the city then has the Lagrange Point (count 1). Of the BR improvements on the map after 12 turns
(1-3), none stands on a plot without its own resource.

**BR-G6 a building needing its resource: OK.** Geostationary Arc on a ring-2 plot claimed by another player's city:
the Geostationary Power Relay is NOT buildable; the plot made the city's own: buildable one city turn later. (Resource
taken off the map -> switched off and not buildable the next turn: Stage 1 BR6, all 14.)

**Trade goods over a trajectory route (decision 14's open question, REVIEW_BI, REVIEW_BE): OK.** Carbonyl Iron (BI)
and Lightsail Film (live) made in a cislunar city reach a deep-space city on inner-solar-system terrain joined to it by
a trajectory route of six plots (orbital trajectory on cislunar plots, solar trajectory on inner-system plots), and do
not reach a habitat without a route; **the deep-space city can then build the Lightsail Regatta Club** (REVIEW_BE's
question: a deep-space colony gets Lightsail Film over a route). Whether goods reach EARTH cities was not shown (no
Earth city of the test player; Stage 4).

Files: `S\firmament_map.py`, `R9T\map_report.py`, `R9T\r9_offline.py mapcmp / glyphcmp`, `R9T\go.ps1` keys S3*,
`R9T\runs\batch.log`.

## Status (2026-11-16 05:45): STAGE 2 DONE - game = round 8 baseline, bench clean

* Engine `rebuilt7g`, not touched. Test stage in 04:47-05:38 (the same commands as Stage 1); before the install the
  game equalled the Stage-1 end state (fingerprint diff 0 / 0 / 0); after `test_stage.py remove` (exit 0, fonts and the
  6 changed mod files VERIFIED byte-identical, 581 files out): **fingerprint diff added 0, removed 0, changed 0,
  unchanged 6,604**; no `test_stage_manifest.json`; UserSettings 30 files, 0 changed; `bench.py status` dirty False; no
  game process. Plain new game after the removal (`r9b_after2`, 05:39-05:42): starts as before (buildings 6,814),
  PythonErr empty, resmgr only known lines.
* **The player's Saves folder held 16 files before and after every run of this stage** (bench.py: 0 new / 0 missing in
  each; `R9T\batch.ps1` counts it before and after each run and stops on a change - it never had to).
* 12 game runs with the stage, **all checks OK (0 FAIL), PythonErr empty, 0 HOOKERROR**, `Xml_MissingTypes.log` never
  written, resmgr only lines known from runs without round 9 (`r9_offline.py logs <run> ALL`).
* **No content fault.** Food ceiling: +1 to +3 citizens everywhere (guide: at most 15). The Venus Spin Works: buildable.
  **For the coordinator**: measured in the game, round 9's flat research and gold land on top of the megacity's large
  percent modifiers, so AFTER modifiers the round adds 0.63 (research) and 0.70 (gold) of what the live late
  buildings add in a cislunar 340 city (0.76 / 1.40 in deep space) - while the flat and percent parts separately are
  where the files say (research base 0.31 against 0.30 predicted, research percent 0.30 against 0.29; the round's base
  research at 340 citizens +4,879 = exactly section 5's figure). Production stays at 0.22 (under half). Culture x3.7
  (decision 23 accepted it). Happiness 0.55 and health 0.39 of the live late sums (section 5 predicted 1.16 / 0.66).

## Stage 2 - the megacity before and after (`S\firmament_mega.py`)

Method. New C2C_Sol Duel game per measured city (a world wonder, once built, can never be built again in that game:
`CvCity::setupBuilding`, `CvCity.cpp` 14390-14398, keeps its created count when it is taken away - the first try
r9s2_mega / r9s2_mega2, all cities in one game, built far fewer wonders and is discarded). The city is founded on turn
0 (BR's resources of its category put into its radius before), measured on turn 1 with every technology. Build-out:
every building `canConstruct(i, bContinue=True)` allows, repeated until nothing more can be built; every resource that
some live building asks for handed out as a free resource (385; round-9 goods and BR resources excepted - they come
from the makers and the map); culture 50,000,000; game option "no wonder limit" (every wonder counts); no religion,
corporation or trade route. S0 = every live building of the eras before Nanotech, S1 = + every live building of
Nanotech-Stellar (**before**), S2 = + every round-9 building (**after**); all at 340 citizens, citizens re-assigned
after each step. Unhappiness (453) and sickness do not change. Section 5's prediction column = `python
tools\slots_check_r9.py` section 5 (r9 / live at 340 citizens; percent modifiers).

    R9T\batch.ps1 -Keys S2C,S2S,S2E1,S2E2,S2E3,S2E4      (04:57-05:20)     R9T\batch.ps1 -Keys S2R1,S2R2,S2R3,S2R4   (05:21-05:37)
    python -u bench.py run r9s2_cis turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=S\firmament_mega.py" "ctl:scn_lists=S\r9_lists.tsv" ctl:scn_mode=cis
        (modes: cis, sol, era1 ... era4, r3era1 ... r3era4)
    python R9T\mega_report.py          -> the tables below (R9T\runs\mega_report.md); every snapshot in B\out\<run>\mega_snapshots.tsv

Cislunar city (r9s2_cis): 6 live buildings before Nanotech, 338 live Nanotech-Stellar, **329 round-9 buildings built
(250 ordinary, 37 National, 42 World Wonders) - exactly section 5's count of 329 for a cislunar city**; the 45 not
built are the deep-space / terrain / feature / BR-solar-gated ones. Deep-space city on inner-solar-system terrain
(r9s2_sol): 246 live late, **339 round-9 built** (261 / 37 / 41); 35 not built (cislunar-only and outer / far-dark
gates).

| cislunar, 340 citizens | before (S1) | after (S2) | after / before | live late adds (S0->S1) | round 9 adds (S1->S2) | r9 / live in the game | r9 / live predicted (flat; percent) |
|---|---|---|---|---|---|---|---|
| food | 44125 | 44340 | 1.00 | +28277 | +215 | 0.01 | 0.01; 0.00 |
| production | 8606 | 10388 | 1.21 | +8273 | +1782 | 0.22 | 0.24; 0.07 |
| research | 54022 | 88206 | 1.63 | +53901 | +34184 | 0.63 | 0.30; 0.29 |
| research: base before modifiers | 16223 | 21102 | 1.30 | +15994 | +4879 | 0.31 | |
| research: modifier (percent) | 333 | 418 | | +280 | +85 | 0.30 | |
| gold | 20223 | 34291 | 1.70 | +20219 | +14068 | 0.70 | 0.21; 0.22 |
| gold: base before modifiers | 11112 | 15658 | 1.41 | +11097 | +4546 | 0.41 | |
| gold: modifier (percent) | 182 | 219 | | +155 | +37 | 0.24 | |
| culture | 3011 | 11195 | 3.72 | +3011 | +8184 | 2.72 | 0.59; 4.07 |
| culture: base before modifiers | 5476 | 9651 | 1.76 | +5476 | +4175 | 0.76 | |
| culture: modifier (percent) | 55 | 116 | | +15 | +61 | 4.07 | |
| espionage | 1085 | 2710 | 2.50 | +1083 | +1625 | 1.50 | 1.23; - |
| espionage: base before modifiers | 912 | 1950 | 2.14 | +908 | +1038 | 1.14 | |
| espionage: modifier (percent) | 119 | 139 | | +50 | +20 | 0.40 | |
| happiness | 858 | 1124 | 1.31 | +484 | +266 | 0.55 | 1.16; - |
| health | 903 | 1077 | 1.19 | +443 | +174 | 0.39 | 0.66; - |
| maintenance (gold) | 49 | 37 | 0.76 | +32 | -12 | -0.38 | - |
| defence (percent) | 680 | 906 | 1.33 | +650 | +226 | 0.35 | 0.32; - |
| espionage defence (percent) | 61 | 219 | 3.59 | +53 | +158 | 2.98 | - |
| buildings | 348 | 677 | 1.95 | +338 | +329 | 0.97 | - |
| production: modifier (percent) | 879 | 938 | | +780 | +59 | 0.08 | |
| unhappy / sick (unchanged) | 453 / 367 | 453 / 367 | | | | | |

| deep space (inner solar system), 340 citizens | before (S1) | after (S2) | after / before | live late adds (S0->S1) | round 9 adds (S1->S2) | r9 / live in the game | r9 / live predicted (flat; percent) |
|---|---|---|---|---|---|---|---|
| food | 47996 | 48222 | 1.00 | +32127 | +226 | 0.01 | 0.01; - |
| production | 9831 | 11925 | 1.21 | +9358 | +2094 | 0.22 | 0.21; 0.09 |
| research | 43047 | 75892 | 1.76 | +42989 | +32845 | 0.76 | 0.06; 0.28 |
| research: base before modifiers | 13536 | 18738 | 1.38 | +13427 | +5202 | 0.39 | |
| research: modifier (percent) | 318 | 405 | | +265 | +87 | 0.33 | |
| gold | 7151 | 17158 | 2.40 | +7150 | +10007 | 1.40 | 0.47; 0.30 |
| gold: base before modifiers | 5036 | 9586 | 1.90 | +5031 | +4550 | 0.90 | |
| gold: modifier (percent) | 142 | 179 | | +115 | +37 | 0.32 | |
| culture | 2882 | 10551 | 3.66 | +2882 | +7669 | 2.66 | 0.62; 3.73 |
| culture: base before modifiers | 5241 | 9506 | 1.81 | +5241 | +4265 | 0.81 | |
| culture: modifier (percent) | 55 | 111 | | +15 | +56 | 3.73 | |
| espionage | 575 | 1337 | 2.33 | +573 | +762 | 1.33 | 0.88; - |
| espionage: base before modifiers | 834 | 1807 | 2.17 | +830 | +973 | 1.17 | |
| espionage: modifier (percent) | 69 | 74 | | +0 | +5 | - | |
| happiness | 801 | 1066 | 1.33 | +427 | +265 | 0.62 | 1.51; - |
| health | 779 | 959 | 1.23 | +319 | +180 | 0.56 | 1.05; - |
| maintenance (gold) | 21 | 14 | 0.70 | -10 | -6 | 0.61 | - |
| defence (percent) | 175 | 401 | 2.29 | +145 | +226 | 1.56 | 0.89; - |
| espionage defence (percent) | 61 | 219 | 3.59 | +53 | +158 | 2.98 | - |
| buildings | 255 | 594 | 2.33 | +246 | +339 | 1.38 | - |
| production: modifier (percent) | 864 | 938 | | +765 | +74 | 0.10 | |
| unhappy / sick (unchanged) | 453 / 362 | 453 / 362 | | | | | |

Reading the tables: "after / before" is what a player sees; "r9 / live in the game" sets what round 9 adds against
what the live late buildings add in the same city - the guide's deciding test. The flat and percent rows are the like
for like with the files: research base 0.31 (predicted 0.30), research percent 0.30 (0.29), gold percent 0.24 (0.22),
culture percent 4.07 (4.07), production 0.22 (0.24), food +215 (section 5: +215), defence +226 (+226). The totals differ
from the flat ratio because round 9's flat commerce is multiplied by the city's whole modifier (live +333 percent
research), while the live late buildings bring most of that modifier themselves - an order effect of "round 9 on top".
Gold base 0.41 (predicted 0.21) and happiness 0.55 / health 0.39 (predicted 1.16 / 0.66) differ because the game's
live late buildings give less gold and more happiness / health than the file sums say (the model counts every live
building; the game needs their resources, gates and power - see the live columns). Maintenance falls by 12 gold.

**Food ceiling** (cislunar 340 city, all live buildings): 464 -> 465 (+1); deep space 468 -> 470 (+2). Happiness
ceiling 1000 or more both before and after (the search stops at 1000; with every live building and 385 resources the
city is far from unhappy).

### Round 3's era ceilings with round 9 (where happiness binds)

**Round 3's own setup** (`orbitals_eras.py`: colony core + every habitat building known by then, no resource, no other
live building; then every round-9 building that setup allows, grown step by step: a population gate opens only above
the city's size) - round 3's ceilings come back exactly (52 / 132 / 334 / 444 then; production 228 / 739 / 4,016 /
5,465 then):

| stage | live buildings | + round 9 | food ceiling before -> after | happiness ceiling before -> after | binding | at the before ceiling: happy - unhappy | production / research / gold / culture at the ceiling, before -> after |
|---|---|---|---|---|---|---|---|
| end of Nanotech [round 3's setup: core + habitat buildings] | 8 | 133 | 53 -> 55 (+2) | 44 -> 110 | happiness / food | -10 -> +71 | 231 / 106 / 14 / 0 -> 592 / 903 / 578 / 278 |
| end of Transhuman [round 3's setup: core + habitat buildings] | 19 | 219 | 132 -> 135 (+3) | 77 -> 198 | happiness / food | -67 -> +77 | 746 / 335 / 124 / 132 -> 1442 / 2760 / 1435 / 814 |
| late Stellar (all but the capstone) [round 3's setup: core + habitat buildings] | 29 | 304 | 334 -> 335 (+1) | 278 -> 569 | happiness / food | -52 -> +203 | 4033 / 2506 / 676 / 742 -> 5466 / 11326 / 4235 / 4409 |
| with the capstone [round 3's setup: core + habitat buildings] | 29 | 305 | 444 -> 445 (+1) | 407 -> 709 | happiness / food | -35 -> +228 | 5487 / 2960 / 899 / 984 -> 7142 / 12466 / 4837 / 5048 |

**With every live building of the era** (and 385 resources), then round 9 (`era1 ... era4`):

| stage | live buildings | + round 9 | food ceiling before -> after | happiness ceiling before -> after | binding | at the before ceiling: happy - unhappy | production / research / gold / culture at the ceiling, before -> after |
|---|---|---|---|---|---|---|---|
| end of Nanotech | 145 | 146 | 69 -> 71 (+2) | 118 -> 200 | food / food | +58 -> +150 | 1086 / 3245 / 7332 / 164 -> 1546 / 5490 / 10678 / 811 |
| end of Transhuman | 256 | 238 | 156 -> 158 (+2) | 237 -> 404 | food / food | +83 -> +238 | 2611 / 12125 / 12206 / 915 -> 3463 / 21787 / 19144 / 2921 |
| late Stellar (all but the capstone) | 343 | 325 | 356 -> 358 (+2) | 816 -> >= 1000 | food / food | +269 -> +534 | 8205 / 53218 / 20021 / 2868 -> 9894 / 87266 / 34082 / 10930 |
| with the capstone | 344 | 326 | 465 -> 466 (+1) | >= 1000 -> >= 1000 | food / food | +327 -> +601 | 10419 / 56657 / 21754 / 3415 -> 12325 / 91747 / 36397 / 12318 |

* In round 3's setup **happiness binds before round 9 in every era** (happy - unhappy at the food ceiling -10 / -67 /
  -52 / -35) and **round 9 lifts the happiness ceiling above the food ceiling in every era** (44 -> 110, 77 -> 198,
  278 -> 569, 407 -> 709): with round 9 built, food binds. The food ceiling itself moves by +1 to +3.
* With every live building and resource, food binds before and after; round 9 adds +1 / +2 citizens.

### The Academy line (REVIEW_BG point 2)

Cislunar 340 city, everything built (r9s2_cis): research **88,206 with the five Academy buildings, 85,838 without:
+2,368 = 2.7 percent of the city's research**; base research +318 (flat 165 + 20 + 25 hundredths x 340 = 153 per
citizen), research modifier +5 points (418 against 413 percent). The reviewer expected about 1,200 after modifiers; it
is 2,368, because the city's research modifier is +418 percent. Not running away (2.7 percent of the city); whether
to cut the Stellar Lyceum 25 -> 15 hundredths (it would take about 140 research off) is the coordinator's call.

### The Venus Spin Works beside Venus

C2C_Sol Duel has 21 Venus plots. The first unowned featureless solar-system plot with a Venus plot in its radius:
(26,6), inner solar system, with VENUS_LOWLANDS at (28,6) and (28,7) - nothing made by the script. A city there with
every technology: **The Venus Spin Works is buildable (canConstruct True)** (r9s2_sol; Stage 1's sweep showed it with a
Venus plot made next to a city, and refused in a city without one).

### Runs of Stage 2

| run | mode | result |
|---|---|---|
| `r9s2_mega`, `r9s2_mega2` | all cities in one game (04:47, 04:52) | discarded: world wonders could be built only once in the game (see Method); their numbers are not used |
| `r9s2_cis`, `r9s2_sol` | the two 340 cities, the Academy line, Venus | 3 / 0 and 3 / 0 |
| `r9s2_era1` ... `era4` | every live building, then round 9 | 2 / 0 each |
| `r9s2_r3era1` ... `r3era4` | round 3's setup, then round 9 | 2 / 0 each |
| `r9b_after2` | plain new game after the removal | clean, buildings 6,814 |

Files: `S\firmament_mega.py`, `R9T\mega_report.py` (tables), `R9T\batch.ps1` (runs keys one after the other; checks
game process, bench state, disk, and the Saves count before and after each run), `R9T\runs\batch.log`.

## Status (2026-11-16 04:35): STAGE 1 DONE - game = round 8 baseline, bench clean

* Engine `rebuilt7g` throughout (sha1 e8f88e9b500d), not touched. The test stage was in from 04:05 to 04:31
  (`tools\test_stage.py install BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK` / `remove`); after the removal
  `fingerprint.py diff tools\fp_before_teststage_r9.json tools\fp_after_teststage_r9.json` (with `--art`): **added 0,
  removed 0, changed 0, unchanged 6,604**; remove: fonts VERIFIED byte-identical, the 6 changed mod files byte-identical,
  581 files and 14 empty art folders taken out; no `tools\test_stage_manifest.json`; `usguard.py check`: UserSettings 30
  files, 0 changed; `bench.py status` dirty False, no game running. A plain new game after the removal (`r9b_after`,
  04:32-04:35): starts as before (buildings 6,814 = round 8), PythonErr empty, resmgr 15 lines all known from earlier
  runs, `Xml_MissingTypes.log` not written. The priority helper is stopped (`R9T
unsoost.stop`).
* With the stage: 5 game runs; the last full run of each scenario: **r9s1_check2 21 OK / 0 FAIL, r9s1_bld2 1,789 OK /
  2 FAIL, dump9 clean**; offline 13 OK / 0 FAIL. **No content fault found.** The 2 FAILs of r9s1_bld2: one ENGINE
  behaviour (live, not round 9), one test fault - table below. PythonErr.log empty and 0 HOOKERROR in every run;
  `Xml_MissingTypes.log` not written by any run (the file is the left-over of 2026-11-15 19:49); no message box.
* The player's Saves folder held 16 files at every check of this stage (bench.py's manifest: 0 new / 0 missing in each
  run). NOTE for the coordinator: it held 4,079 files until round 8's run r8p2_garden (2026-11-15 17:53) and 16 from run
  r8p2_rule8 (18:21) on; the folder `Saves\single` was last written 2026-11-15 18:08:53; no run reported a missing file
  (each compares only within itself) and the recycle bin holds none. The player's save `jeffr March 21, AD-0895` is
  still there. Not caused by this stage; I did not look further.

| FAIL (r9s1_bld2) | class | owner |
|---|---|---|
| `PB ... base commerce (getBaseCommerceRate) at once`: after a partner wonder is taken away, the partner cities' cached base commerce keeps the bonus (e.g. +5 culture) although the per-building value is back | ENGINE behaviour, live: `CvCity::setBuildingCommerceChange` (`CvCity.cpp` 18973-19014) calls `updateBuildingCommerce()` BEFORE it erases an entry that falls to 0, so the cached sum stays stale until the next refresh - every game turn (`CvGame::setGameTurn`, `CvGame.cpp` 3350). Same for every live `GlobalBuildingExtraCommerces` and event building-commerce changes. At most one turn of extra commerce after a partner wonder is lost | engine (later engine round), not round 9 |
| `PB one turn later the partner copies ... yield what they yielded before`: 12 of 13 equal; `SPACE_COLONY_MARTIAN` research 120 -> 170 | test fault: the live Martian colony core's own research grew over the turn (its tech-dependent commerce), not the partner bonus | bench |

## The stage and the runs

    python tools\fingerprint.py take tools\fp_before_teststage_r9.json --art          6,604 files
    python tools\test_stage.py install BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK  581 files: 499 painted pictures, 0 stand-ins,
        defines for 374 buildings, 4 goods, 95 splashes; 39 model files; HzFirmament.py; BA's core patch (CvRandomEventInterface.py,
        HzTapestry.py); 14 glyph cells -100 ... -87 painted into both fonts (log R9T\runs\stage_install.log)
    python S\make_r9_lists.py                       -> S\r9_lists.tsv (from the INSTALLED files)
    python B\r8tools\r8_counts.py B\out\r9s1_ref     -> kinds_expected.tsv (validator totals of the installed XML)
    ... runs (R9T\go.ps1 <key>, each watched by R9T\waitrun.py) ...
    python tools\test_stage.py remove ; fingerprint take / diff ; R9T\usguard.py check

| key | run | when | what | result |
|---|---|---|---|---|
| B0 | `r9b_load` | 04:00, no stage | plain new game C2C_Sol Duel, 3 turns (baseline of resmgr / xml logs) | clean; resmgr 16 lines (base-game textures) |
| S1C | `r9s1_check` | 04:06 | `S\firmament_check.py` (Stage 1.1) | 17 OK / 2 FAIL - both test faults (`hasBuild` needs `BuildTypes(...)`; the resource NIF has no Python getter) - fixed |
| S1B | `r9s1_bld` | 04:11 | `S\firmament_buildings.py` (Stage 1.2) | 1,772 OK / 16 FAIL - test faults (SH: a city modifier already present; CQ: the AI seat re-plans the control city's queue; PB: commerce read after the removal) - fixed |
| S1B2 | `r9s1_bld2` | 04:18 | the same, fixed | **1,789 OK / 2 FAIL** (table above) |
| S1C2 | `r9s1_check2` | 04:23 | the same, fixed | **21 OK / 0 FAIL** |
| DUMP9 | `dump9` | 04:27 | the catalogue's help dump (Stage 1.3) | clean, 0 errors |
| B1 | `r9b_after` | 04:32, stage removed | plain new game again | clean; buildings 6,814 (round 8) |

    python -u bench.py run r9s1_check2 turns=5 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=S\firmament_check.py" "ctl:scn_ref=B\out\r9s1_ref"
    python -u bench.py run r9s1_bld2 turns=10 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=S\firmament_buildings.py" "ctl:scn_lists=S\r9_lists.tsv"
    python -u bench.py run dump9 turns=2 timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:dump=B\out\r9_dump\help_dump_r9.tsv" "ctl:scenario=S\firmament_dump.py" "ctl:scn_more=B\out\r9_dump\help_dump_more_r9.tsv"
    python R9T\r9_offline.py logs <run> ALL ; python R9T\r9_offline.py models

Conditions: the Windows session was LOCKED (`deskstate.py`), so no pictures (none are part of Stage 1); CPU about 30
percent busy; the game ran at AboveNormal (`R9T\boost.ps1`).

## Stage 1.1 - it loads, and the engine holds what the files say (r9s1_check2, offline)

* **Load**: no message box; `xml.log` (2,721 lines) reads all 24 round-9 XML files, 0 FAILED lines;
  `Xml_MissingTypes.log` not written; `PythonErr.log` empty at start and after 2 turns; `resmgr.log` 3 lines, all of
  them in earlier runs without round 9 (`shrine_Water_GLOSS.dds`, `Wheat_farm_base.dds`), none names a Horizons file
  (the sweep run: 17 lines, likewise).
* **KIND 28 of 28 kinds** = the validator's total of the installed XML (core + switched-on modules): BuildingInfo
  7,188 (6,814 + 374), BonusInfo 968 (950 + 18), ImprovementInfo 301 (290 + 11), BuildInfo 341 (330 + 11), EventTrigger
  975 (+1), Event 2,292 (+2), the other 22 kinds unchanged. **C1**: Types with `_HZ_` per kind = the installed Horizons
  files (Building 1,720, Bonus 76, Improvement 40, ...).
* **TYPES**: all 442 round-9 Types resolve; **374 buildings: 279 ordinary, 40 National Wonders, 55 World Wonders, each
  in its XML class** (per batch ordinary/NW/WW: BC 29/5/0, BE 28/5/0, BG 40/0/0, BH 28/5/0, BI 28/5/0, BL 29/5/0, BM
  28/5/0, BQ 0/0/21, BR 14/0/0, BS 28/5/0, BX 0/0/16, BY 0/0/18, BZ 27/5/0); technology and iCost of all 374 = XML.
* **TEXT**: 439 items (374 buildings, 18 resources, 11 improvements, 11 builds, 25 pages) - every name / pedia / strategy
  a text. **BK**: 25 concept pages in the engine (325 in all).
* **ART**: every button and wonder movie of the 403 round-9 items is a file on disk; offline (`r9_offline.py models`):
  the 25 BR art defines (14 resources, 11 improvements) - every NIF / button exists (the resources' own `hz_bn_*` models;
  the improvements use live models, packed in FPKs, that live art defines name too).
* **RES**: BR's 14 are map bonuses (in `GC.getMapBonus`), BI's 4 goods are not; placement order, reveal / trade
  technology, terrains and yields = XML. Font characters: BR 575 ... 588 (= the row-13 cells -100 ... -87), BI's goods
  779 (the shared glyph, as round 3's goods). Whether the glyphs DRAW is BR-G2 (Stage 3, pictures).
* **IMP**: the 11 BR improvements are valid and trading exactly for their own resources (no other bonus, no terrain makes
  them valid), bonus yields = XML; the 11 builds: improvement and time = XML.
* **WRK (BR-G1b)**: Solarsail worker 20 builds, Magsail 35, Nanoworker 36 = the union of every definition (MM, P2K, OT,
  WI, BR): BR's 11 present, round 3's four (Habitat Outpost / Cluster / Archipelago, Mirror Swarm) present, WI's three on
  Magsail and Nanoworker present - nothing lost by the merge.
* **BA**: `EVENTTRIGGER_HZ_LODES_SURVEY` and its two events in the engine; `HzFirmament` imports, its LODES = BR's 14
  in file order; `CvRandomEventInterface` holds the 4 `hzFirmament*` wrappers; offline P8 `apply_core_patch_ba.py check`
  on the staged game: both files "applied".

## Stage 1.2 - every building where and when its XML says (r9s1_bld2)

Method: round 7's Stage 2a sweep (`S\tapestry_buildings.py`, as round 8 reused it) copied to `S\firmament_buildings.py`
+ `S\firmament_extra.py`, rows from `S\r9_lists.tsv`. New game C2C_Sol Duel; the test player is given, building by
building in the order of the technology columns (123 ... 164), every technology of the earlier columns plus the
building's own; a city of the building's map category (on its gate terrain where it has one, with a gate feature /
terrain made on the plot next to it) is given what the XML asks for. Space cities with BR's 14 resources in the radius
were founded a turn earlier (the raw-vicinity cache).

| test | result | what it shows |
|---|---|---|
| B1 | 374 / 374 | every round-9 building is buildable at its column where its XML puts it (cislunar / solar-system / outer / transneptunian / Callisto / Mercury / Jupiter cities, Venus plot next to a solar-system city for The Venus Spin Works) |
| B1e | 374 / 374 | built: the engine's info = the XML, the city's totals move as written (36 lines name effects that also depend on per-citizen / bonus tags - not judged, as round 7); not measurable from Python: iAllCityDefense, iBombardDefense, iExperience, iHappiness/HealthPercentPerPopulation, iLineOfSight, iRevIdxLocal |
| B1r | 374 / 374 | removed again: every total back |
| B3 | 51 / 51 | every population gate: not buildable at N, buildable at N + 1 - the 8 charters at > 30, their steps at > 40 / 90 / 160 / 240 (8 each), the 11 others (> 10 ... > 250) |
| B5 | 423 / 423 | not buildable elsewhere: every space building refused on Earth; 49 gated ones also refused in a BARE city of their own category without the gate in its radius (terrain, feature, BR resource); 7 buildings gated on cislunar terrain have no bare cislunar city (any cislunar radius holds that terrain) - noted, not tested |
| B8 | 124 / 124 | every building with a required building in the city is refused without it (each charter step without its predecessor and without its charter) |
| FB | 22 / 22 | every made resource is counted in the city (Solar Fuel Reserve: Helium-3 +2) |
| CH | 3 / 3 | one cislunar city of 241 citizens took all eight charters and all 32 steps in order (40 buildings, each buildable in its turn, active); shrunk to 10 citizens: all 40 stand and stay active, at once and one turn later |
| CQ | 1 / 1 | Biomimetics Atelier (gate > 40) queued at 45 citizens, city shrunk to 35: dropped at the next city turn; the engine's continue test refuses it at 35 and allows it at 45 (`CvCity::doCheckProduction` 16318-16325 pops by `canConstruct(b, bContinue)`). The control city's queue (45) was re-planned by the AI seat - not usable as a control |
| GD | 11 / 11 | BI's 4 goods: each maker gives the city its good; every user (9) buildable through the made good with nothing handed out, active; makers taken away -> the goods gone, all 9 users switched off at the next city turn; makers back -> all active again |
| PB | 14 / 16 | all 13 partner wonders: every active copy of the partner building in three other cities (Earth, cislunar, solar system) yields exactly the stated commerce more (BC 2, BE 4, BX 2, BY 4, BZ 1); per-building value back at once on removal; the 2 FAILs above |
| SH | 8 / 8 | every UnitCombatProdModifiers (decision 21) acts: Shipyard Charter +5 Early Spaceships, Evolved Hull Design Bureau +3 / Series Hull Line +5 Nuclear Spaceships, Picket Fleet Academy +5 Antimatter Spaceships, Fusion Drive Proving Ground and Medusa +15, Maglev Hull Cradles and Light Sail Loft +3 space workers - measured as the production a unit of that combat needs (`getProductionNeeded`) |
| FL | 3 / 3 | the 10 static flammability buildings (-140 in sum) in one of two twin orbital cities: difference -140 at once, after one and after two turns - given once, not per turn |
| PR | 2 / 2 | BM's 6 Preparedness sources (+45 a turn) in an orbital city: Preparedness 42 against 2 in its twin after one turn, 83 against 4 after two - the property acts in space cities |
| BR6 | 1 / 1 | the 14 BR buildings standing; their resources taken off the map: at the next city turn every one is switched off and cannot be built |
| C1, setup, LOG | 4 / 4 | counts; every 'in the radius' resource had a plot; PythonErr empty |

Not covered here (by the brief's stage order): BR-G6's "resource on an UNOWNED plot" (Stage 3), the glyphs / models /
pictures (Stage 3), the megacity sums (Stage 2), the player's save (Stage 4).

## Stage 1.3 - the catalogue's help dump (dump9)

Hook dump: building 1,720, unit 226, project 39, bonus 76, leader 29, civ 20, feature 46 items, 1,051 symbols, 0
errors; `S\firmament_dump.py` (round 8's `catalog\dump_r8.py` + concept pages + builds): tech 316, civic 118, promotion
101, unitcombat 30, religion 6, corporation 8, specialist 3, improvement 40, route 3, heritage 6, concept 185, build 43 -
0 raw TXT_KEY, 0 errors. **All 439 round-9 items are in the dump, none with a raw TXT_KEY**; empty help texts only where
live items have none too (the 4 BI goods like every round-3 good; the BR builds like 40 of the 43 pack builds). Files
(written by the TEST STAGE, not the real install - `catalog\help_dump.tsv` was not touched):
`B\out\r9_dump\help_dump_r9.tsv` (1,274,389 bytes), `B\out\r9_dump\help_dump_more_r9.tsv` (1,041,354 bytes).

## Files of Stage 1

| file | what |
|---|---|
| `S\make_r9_lists.py` -> `S\r9_lists.tsv` | the round-9 rows (buildings with partner / ship / property / made-resource keys, resources, improvements, builds, workers, other Types) from the installed files |
| `S\firmament_lib.py` | round 7's helpers with R9 lines |
| `S\firmament_check.py` | Stage 1.1 |
| `S\firmament_buildings.py` + `S\firmament_extra.py` | Stage 1.2 (round 7's sweep + B8 FB CH CQ GD PB SH FL PR BR6) |
| `S\firmament_dump.py` | Stage 1.3 |
| `R9T\go.ps1`, `waitrun.py`, `boost.ps1`, `usguard.py`, `r9_offline.py`, `py24_r9.py`, `handles.py`, `fpcmp.py` | launcher, watcher, priority, UserSettings guard, offline checks, Python 2.4 syntax check (all five scenarios OK in the game's python24.dll) |
| `B\out\r9s1_ref\kinds_expected.tsv` | the validator's totals with the stage in |
