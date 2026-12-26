# PROBES_DT - engine probes for batch DT (round 13 "Deep Time"), in priority order

r13-eng, 2026-12-05. For the bench owner. The questions Q1-Q9 come from `content\r13\research\ENGINE_MAP_CLIMATE.md`
(section "Probes for the bench"); Q10 is the live run of the module. ONE scenario file holds them all:
`HZ\staging\DT\_work\probes_dt.py` (Python 2.4, tabs, compiled in python24.dll: `_work\py24_compile.txt`). It runs in
the bench hook (`ctl:scenario=`), picks probes with `ctl:scn_dt=Q1,Q2,...`, and writes lines `DTP ...`,
`DTP PASS ...` / `DTP FAIL ...`, `DTP DONE <probe>`. It never saves; give it a new game or a COPY of a save.

Stage: engine rebuilt15b (r15 E1 `reshape`, E2 area repair). "DT stage" = the bench's test stage with batches DM
(map script v4 + `HzDeepTimeRules.py`) and DT (this folder) installed. Probes marked (no DT) need no DT files.
Sizes below are the bench's usual ones; WorldSize Giant = 200 x 200 on C2C_Sol (Gigantic crashes, never use it).

| # | probe | run on | why it is first / what DT depends on |
|---|---|---|---|
| 1 | Q6 GameStart order, plot strings | new game, C2C_Sol, World age = Ice Age (map option 1 = 0, the default); DT stage | DT activates at GameStart from the plot strings; if they are gone or GameStart comes too early, the Ice Age is lost |
| 2 | Q10 DT live | new game as Q6, 120 turns autoplay | everything at once: schedule, forecasts, pulses, reload, timings per turn |
| 3 | Q9 cut-plot path | COPY of a save, (no DT) | the held drownings use Python unit moves + `setPlotType(.., False, True)` + one `recalculateAreas` |
| 4 | Q1 stage cost | COPY of the player's Giant save, three runs `scn_units=0 / 5 / 20` (no DT) | the per-turn budget (decision 9) assumes ~45 reshapes per turn are cheap |
| 5 | Q5 recalculateAreas | COPY of a 164 x 164 and a 200 x 200 save, then 5 AI turns (no DT) | E2 must keep maintenance; one rebuild per pulse end |
| 6 | Q3 setXY with cargo / stack | COPY of a save with a coastal capital (no DT) | DT moves ships off new sea ice and units off held drownings with `setXY(x, y, False, True, False)` |
| 7 | Q2 reshape(-1, -1) refresh | same run as Q1 (`scn_dt=Q1,Q2`) | DT refreshes each held plot this way after the rebuild |
| 8 | Q4 pictures | COPY of a save, picture run (only with the user's permission for foreground / wake) | how 100+ changes in one turn, fogged plots and the minimap look; then reload |
| 9 | Q8 overlay (adapted) | picture run as Q4; DT stage for the second half | was "200 signs"; DT uses the plot overlay instead (`addColoredPlotAlt`, layer NUMPAD_HELP) |
| 10 | Q7 NPC units | two new games, same seed: Ice Age and Holocene (map option 1 = 1), 50 turns | the glacial map changes where animals spawn (decision 17: no spawn rule on the shelf) |
| - | DT-1 shelf picture | see `content\r13\INTERFACE_DT_DM.md` DT-1 | the terrain's seams (STEP 1) |

## Run lines

`<bench>` = `HorizonsDev\bench`, `<P>` = `HorizonsDev\staging\DT\_work\probes_dt.py`. The usual bench keys apply
(`turns=`, `timeout=`, `quickstart=1`, `ctl:autoplay=`, `ctl:loadfile=<copy>`); the probe keys are
`ctl:scn_dt`, `ctl:scn_units`, `ctl:scn_n`, `ctl:scn_turns`.

```
Q6   python bench.py run dt_q6 turns=3 timeout=900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD "ctl:scenario=<P>" "ctl:scn_dt=Q6"
     then the same with ctl:loadfile=<the autosave of turn 1 or 2, copied> - both runs' Q6 lines
Q10  python bench.py run dt_q10 turns=120 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_GIANT "ctl:autoplay=1" "ctl:scenario=<P>" "ctl:scn_dt=Q10" "ctl:scn_turns=120"
Q9   python bench.py run dt_q9 turns=3 timeout=1200 "ctl:loadfile=<copy>" "ctl:autoplay=1" "ctl:scenario=<P>" "ctl:scn_dt=Q9"
Q1   python bench.py run dt_q1_u0 turns=3 timeout=1200 "ctl:loadfile=<copy of the Giant save>" "ctl:autoplay=1" "ctl:scenario=<P>" "ctl:scn_dt=Q1,Q2" "ctl:scn_units=0"
     (again with scn_units=5 and 20; a turn time before the probe = run with ctl:scn_dt= empty)
Q5   python bench.py run dt_q5_164 turns=6 timeout=1800 "ctl:loadfile=<copy 164>" "ctl:autoplay=1" "ctl:scenario=<P>" "ctl:scn_dt=Q5"   (and the 200 x 200 copy)
Q3   python bench.py run dt_q3 turns=2 timeout=900 "ctl:loadfile=<copy>" "ctl:scenario=<P>" "ctl:scn_dt=Q3"
Q4   picture run: as SHOTS.md "Picture runs that work" + "ctl:scenario=<P>" "ctl:scn_dt=Q4,Q8" "ctl:scn_n=120"
Q7   python bench.py run dt_q7_ice turns=50 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD "ctl:autoplay=1" "ctl:scenario=<P>" "ctl:scn_dt=Q7" "ctl:scn_turns=50"
     and dt_q7_holo with the map option World age = Holocene, same seed
```

The bench's own run-line syntax for map options and seeds rules over these lines; nothing in them is new.

## What each probe does and what to look for

**Q6** (`q6()` in onStart and again at the active player's first `onPlayerBegin`): logs the turn, whether plot 0
holds the header `HzDT1H:`, how many `HzDT1:` strings there are, the record `("Horizons", "deeptime")` (v, ice,
stored plots, epoch, queue), whether HzDeepTime is loaded, the active player's units and cities. With DT installed:
PASS = the record exists with `ice=1`, about 1600 (Standard) / 3000-3500 (Giant) stored plots, and NO string left.
Also look at PythonDbg.log: `HzDeepTime: Ice Age map: N stored plots` and `activated at turn 0` must come before
the first `BeginGameTurn` work. FAIL modes: strings present but no record (GameStart before the map script's strings,
or the module not registered), record with `ice=0` on an Ice Age map, strings gone after a reload without a record.

**Q10** (DT live): every 2 turns the active team gets every tech of the next column (`setHasTech`, so the DLL fires
`techAcquired` as in play). DT's `_pulseStep`, `_begin` and `_context` are wrapped for timing; each turn logs
`DTP Q10 turn T column C state S pulse (turn, id, walked, applied, skipped, held, cost spent, last, credit) (decision 23) timings [...]`.
Look for: T1 forecast near column 6 and its begin 8 turns later; `_pulseStep` ms per turn (target: under 300 ms at
Giant, with ~45-130 plots per turn); the pulse-end turn of T1 / T3 / T4 (held drownings + ONE `recalculateAreas`,
expect ~4 s at Giant by paper P4); `_context` ms (once per session and after a load); no PythonErr.log line starting
`HzDeepTime`; messages in the event log (forecast, begin, "The sea has taken N plots"). Then load the autosave of
the middle of a pulse and play 5 turns: the pulse goes on (same `pulse` position), no plot changed twice.

**Q9** (cut plot, B.3 path): finds the land plot nearest the capital whose drowning rebuilds the areas, puts a new
land unit on it, then exactly DT's path: units off by `setXY` (cargo skipped), `setPlotType(PLOT_OCEAN, False, True)`,
`setTerrainType(coast, False, True)`, river edges cleared, ONE `recalculateAreas()` (timed), `reshape(-1, -1)`.
PASS lines: the unit alive on land; the plot water with an area; `wouldRecalculateAreas(PLOT_LAND)` True afterwards;
every player's `getTotalMaintenance()` unchanged. Look also for asserts / a crash, and play 3 turns after it.

**Q1** (stage cost): plans `scn_n` (100) land plots near the capital that drown outside-in without an area rebuild,
puts `scn_units` new land units on the first plots, retiles 3 x `scn_n` land plots to tundra (`setTerrainType`,
timed), then `reshape(PLOT_OCEAN, coast)` on the plan (timed). PASS = every placed unit alive and on land. Compare
the three runs' reshape ms (unit walk cost) and the bench's time of the NEXT turn against a run without the probe.

**Q5**: one `recalculateAreas()` timed, the number of areas, each player's maintenance before / after (PASS = same,
E2), then 5 AI turns: the bench's turn times and any assert. Paper P4 measured 3.59 s on 164 x 164 on rebuilt14.

**Q3**: a sea unit with cargo space is made in the (coastal) capital, two land units are loaded with
`setTransportUnit`, the ship is moved by `setXY(.., False, True, False)` to water 2-5 plots out: PASS = the cargo is on
the new plot and still loaded. Then three land units in the capital, ONE moved with bGroup False: PASS = the other two
stay. Look for asserts in the log.

**Q2** (after Q1 in the same run): if the capital is not coastal, one adjacent plot is drowned; then
`reshape(-1, -1)` on every non-city plot within 2 (timed in microseconds): PASS = True and nothing changed; the line
shows the capital's `isCoastal(10)` and `canConstruct(harbour)` before / after (the build list must see the coast
at once).

**Q4** (pictures): drowns `scn_n` (120) plots near the capital in one turn, `look` there, `shot q4_live_now`, 3 s,
`shot q4_live_3s`; drowns the coast around a revealed-but-not-visible plot and pictures it (`q4_fogged`). By hand
after it: save as a NEW file, reload, picture the same places (`q4_reload_*`). Look for: water drawn at once (no land
ghost), coast seams, the fogged plots showing water at once (paper: no per-team terrain memory), the minimap
updated in every frame, the same after the reload.

**Q8** (overlay, adapted from "200 signs"): 500 plots coloured with `addColoredPlotAlt(.., PLOT_STYLE_BOX_FILL,
PLOT_LANDSCAPE_LAYER_NUMPAD_HELP, colour, 0.35)` (timed), picture `q8_overlay`; with DT installed also
`HzDeepTime.overlay(True)` and picture `q8_dt_overlay` (0 plots = nothing forecast at that moment - then run it in the
Q10 game near a forecast). By hand: Alt+Ctrl+F twice (on / off; whether the exe owns that chord is UNVERIFIED - BUG
reports "shortcut ... already assigned" in the log if another module took it); the History screen's World tab
button "[Show the forecast on the map]" does the same.

**Q7**: logs every NPC player's unit count at the start and at turn `scn_turns` (50), then ends the run. Two runs,
same seed: Ice Age vs Holocene. Look for a much lower animal count on the Ice Age map (no spawn rule on the shelf or
on the larger cold belts) and whether the predator phase starts at the same turn.

## Results go to

`DTP` lines in the bench log of each run; pictures in `bench\out\<run>\shots`. DT reads them back as: Q6 -> keep or
move activation (onGameStart vs the first BeginGameTurn), Q10 / Q1 -> `HzDeepTimeData.SPAN` (minimum), `TURN_BUDGET` / `COST_*` (decision 23; BUDGET_MIN is gone),
Q9 / Q5 -> the held-drowning path (fallback: drop area-cutting plots from Act I), Q3 -> `_evacuate`, Q4 / Q8 ->
messages and the overlay, Q7 -> the tools agent's spawn work (decision 17).
