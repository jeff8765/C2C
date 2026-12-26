# "Sun Room" - growing the map for the Sun (coordinator, 2026-12-08)

`HZ` = `<mod>\HorizonsDev`, `R16` = `HZ\content\r16`, papers of this job in `R16\grow\`. Rules:
`R16\AGENT_RULES_R16.md`; decisions in `R16\DECISIONS_R16.md` from 26 on; the study is
`R16\research\MAP_GROW_R16.md`. Agents end their turn with a report; no messages.

## The order (the player, 2026-12-08, their words)

"I'd like to keep the earth as is, so I can keep playing my current game, but it might be feasible to make the
map significantly bigger to give the sun more space depending on how memory look" - and, after the study:
"Sounds good let's give A a try and move mercury and Venus along with the sun".

A = the running game's map grows EAST by 24 columns (164 x 164 -> 188 x 164), converted once by a new engine
build when the save loads; a larger Sun is drawn in the new east room, sized for about 200-250 places (not the
maximum); Mercury and Venus move beside it; Earth and everything on it stay exactly as they are; the old Sun,
Mercury and Venus become empty space. New games get the same corner from the map script. If the first load
test fails, the fallback is B (no growth, Sun repainted in the north-east outer region) or new games only.

## Safety rules of this job (above all others)

1. The player's saves are never opened for writing, moved or deleted. Work on COPIES in
   `R16\research\save_copy_r16` (and new copies under `R16\grow\saves`).
2. A build that can grow a map must NEVER be able to convert the player's real game by accident. The SPIKE
   build grows only while the marker file `C:\Users\jeffr\HorizonsStore\bench\grow_spike.on` exists (its text =
   the number of columns); the bench creates it right before its run and deletes it right after; the spike DLL
   is swapped in only for that run and `rebuilt18` is back before the bench ends its turn. The FINAL build gets
   its own switch by a later decision.
3. `c2cbuild18\Sources` stays read-only: a build works on its own copy of the tree.
4. Only the bench (`r16-look`) starts the game and swaps DLLs, and only when a decision names it.

## Part E - the engine spike (`r16-eng`)

A throwaway engine build `spike19` that ONLY grows: when a save with a 164-wide grid is read and the marker of
safety rule 2 exists, the map becomes 164 + k columns wide (k from the marker, 1..36), every old plot keeps its
(x, y), the new plots get a neutral start (the study's section 3.1), and whatever must be recalculated after
the read is recalculated (areas, plot groups, visibility, counters - the study's sections 1, 3 and 7). No
painting, no Python, no new Python calls beyond what a log needs. It writes one line to a log of its own
(old and new size, plots created) so that the bench can tell that the growth happened. Without the marker it
must behave exactly as `rebuilt18`.

Build it with the machine's existing pipeline (`HZ\engine`: build scripts, `verify_dll`, `dllswap` - read the
memory notes `c2c-performance-findings.md`, `cavalcade-round.md` (rebuilt17 / 18, `HZ\content\r14\ENGINE_R17.md`),
`deep-time-round.md` (rebuilt16), `save-compaction-rebuilt9.md` for the build gotchas and the harness), from a
COPY of `c2cbuild18`. Verify it offline as far as the save harness goes (`HZ\engine\savetools` and the
python24 / save harness the earlier engine rounds used: read the player's save COPY with and without the
marker, write it out, read it back - whatever the harness can do without the game). Register it for `dllswap`
under the name `spike19` but do NOT swap it in.

Paper `R16\grow\ENGINE_SPIKE.md`: the diff (file, line, why), what was verified offline and how, the exact
`dllswap` commands for the bench and for the way back, and the checklist for the bench's load test (what to
read from the running game to prove the conversion: grid size, a sample of Earth plots / cities / units at
their (x, y), the new plots, areas, the minimap, signs, a save and a reload that does not grow again). Report:
at most ten lines.

## Part L - the layout (`r16-design`)

The design of the new corner, for the converted game AND for new games (one layout, one shared helper later).
Paper `R16\grow\LAYOUT_SUNROOM.md`, at most 250 lines, numbers from the emulation
(`R16\research\_work_r16-eng\grow_sun_east.py`, `_work_census\sol_geo.py`, `giant_geo_opt1.json`):

- L1 The Sun in the east room of a 188 x 164 grid (Earth's layout square unchanged at x 0..163): centre,
  radius, plots; a ring 2 deep of clean inner-system space giving **200-250 places**, with a free band around
  it (no belt asteroids, no cislunar plots, no foundable oddities inside ring depth 3); how round and how
  large it reads next to Earth (radius about 53) and Mars (bearing 15, must keep its gap). Give two or three
  candidates with a picture each (your own drawing from the emulation, north up) and recommend one.
- L2 Mercury and Venus beside the new Sun: where, how large (Mercury is 29 plots today and one city freezes a
  third of it - a somewhat larger Mercury is welcome; the natural wonder Caloris moves with it), the steps
  from the Sun, what becomes of the old discs (plain space) and of Earthworks' Venus record (`sol.b`).
- L3 The bands of the widened east side (inner / NEA / belt / outer / TNO / Oort) and their features, so that
  the strip does not look like an empty margin.
- L4 Other sizes and options: what the map script's "Sun room" gives on each world size and with each
  `EARTH_OPTIONS` value (table of Sun radius and places), and the default for NEW games.
- L5 Pace: with about twice the places, what happens to the swarm's length - keep `COHORT_COST` and the stage
  percentages, or retune (the round's numbers: `<mod>\Assets\Python\Contrib\HzSunwardData.py`,
  `R16\plan\constants_r16.tsv`, the bench's measured pace in `R16\BENCH_R16.md`)? The Swarm tab's chart with a
  radius of about 12 and 200-250 places (`HzSunwardScreen.py`): does it scale?
- L6 Rule 11 and the running game: which plots the painting pass would write in the player's game (old Sun,
  old Mercury, old Venus, the east band, the strip), and the proof that none is a city plot, a city's
  neighbour, owned, improved or under a unit (the census's save reader `_work_census\save_plots.py` on the
  save copy - list any unit standing in space).
- L7 Decisions for the coordinator, each with a recommendation.

You design; you build nothing and do not start the game. Report: at most ten lines.

## Part T - the load test (`r16-look`, the bench; decision 29)

The question: does the game accept a save whose map was grown from 164 x 164 to 188 x 164 while loading?
Paper `R16\grow\LOADTEST_SPIKE.md` (RUN STARTED / ENDED lines as in the bench paper). Read
`R16\grow\ENGINE_SPIKE.md` first (the swap commands, the checklist, what the log must say).

- T0 Before: no game running (a game that is not yours: wait, never close it), no test stage, `dllswap status`
  = rebuilt18, `integrate.py check --dll rebuilt18` exit 0, fingerprint = `after_r16.json`, a manifest of the
  player's Saves tree (every file: path, size, time).
- T1 REFERENCE, engine rebuilt18, no marker: load the save copy `research\save_copy_r16` and dump the state by
  Python to a file: grid size; for every plot (x, y) its plot type, terrain, feature, improvements, owner,
  bonus, river flags; every city (owner, x, y, name, population); every unit (owner, type, x, y); per player
  gold, score, number of techs, number of cities; the number of areas and each plot's area size; the signs.
  Memory after load (private, virtual, largest free block if you can read it), the time of 5 turns, memory
  after them. Pictures: the minimap, the Sun, the old east edge. Close the game.
- T2 THE TEST: create `C:\Users\jeffr\HorizonsStore\bench\` and the marker `grow_spike.on` with the text 24,
  `python engine\dllswap.py use spike19`, start the game at once and load the SAME copy.
  Does it load? The spike's log line (expected: 3936 new plots). The same dump: grid 188 x 164; EVERY old
  (x, y) identical to T1 in every dumped field; cities, units and players identical; the 3,936 new plots as
  the spike's paper says; areas. Pictures: the minimap (does it show the wider map?), the main view at the old
  east edge and inside the strip (does the terrain draw, any hole, any flicker?), the Sun, one Earth city, the
  signs. Memory as in T1. Python errors after load (Deep Time's and Earthworks' records are NOT remapped in
  this spike: errors or wrong plots from them are EXPECTED - write them down, they are not a failure of the
  test). 5 turns: errors, times, memory. Save as a NEW file whose name starts with `grow_spike_`.
- T3 RELOAD: delete the marker, load the `grow_spike_` save with spike19: 188 x 164, no second growth, the dump
  equals T2's after-5-turns state as far as you dumped it. Close the game. `dllswap use rebuilt18` at once.
- T4 With rebuilt18 and no marker: does the `grow_spike_` save load in the plain engine (grid 188)? One line.
- T5 After: the marker and every file your runs created in the player's Saves tree are gone (move the
  `grow_spike_` saves to `R16\grow\saves\`; the manifest of T0 must match exactly: same files, sizes, times),
  `dllswap status` = rebuilt18, `integrate.py check` exit 0, fingerprint = `after_r16.json`, 0 .pyc,
  `bench.py finish` if needed.

The spike DLL is in the game ONLY between your own swap and your own swap back, with your own game running in
between; if anything interrupts you, the first thing you do is close your game, swap back and delete the marker.
Verdict line: LOADS / DOES NOT LOAD / LOADS WITH FAULTS (list). Report: at most twelve lines; no messages.

## THE BUILD (decision 30, after the load test passed) - patch 16.1 "Sun Room"

Three builders in parallel, each in its own folder under `R16\grow\` (`eng\`, `layout\`, `py\`), staging as in
the round (`R16\grow\staging\<part>`; nothing under `<mod>\Assets`, `PrivateMaps` or `HZ\tools` changes before
Stage B). The contract between them is `R16\grow\INTERFACE_GROW.md`: read it first, write into it at once
whatever another builder needs from you (names, signatures), and read it again before you finish. Python 2.4
for everything the game runs. Accepted design: `grow\LAYOUT_SUNROOM.md` + decision 28. Facts: the study
`research\MAP_GROW_R16.md`, `grow\ENGINE_SPIKE.md`, `grow\LOADTEST_SPIKE.md`.

### Part F - the engine `rebuilt19` (`r16-eng`, folder `grow\eng`)
- From a fresh copy of `c2cbuild18` (not the spike's tree; port the spike's change): the FINAL grow rule of
  `INTERFACE_GROW.md` section 1 instead of the marker file; nothing else of the load path changes.
- The fog export of `INTERFACE_GROW.md` section 2.
- Build, verify (`verify_dll`, interface unchanged apart from the additions), register as `rebuilt19` for
  `dllswap` AND make `integrate.py` accept the name the way rebuilt16-18 were added (as a patch file for Stage
  B, not applied to `HZ\tools` by you). Not swapped in, game not started.
- Paper `grow\eng\ENGINE_R19.md`: diff with reasons, what was verified, swap and install commands, what the
  bench must prove (the grow rule's every branch: a save that must grow, saves that must NOT - a new 164-wide
  game made by the new script with "Sun room" off, a 188-wide game, another map script, another size).

### Part H - the layout helper, the map script, the painter (`r16-census`, folder `grow\layout`)
- `HzSolLayout.py`: `grow\_work\sunroom.py` as the ONE shared rule (Python 2.4, no game imports in its
  geometry part), checked against the designer's tables in `grow\_work\out\` for every size and option.
- `PrivateMaps\C2C_Sol.py` v5 (staged copy): the option "Sun room" (on by default) through the helper; with
  the option off a new game is byte-for-byte today's v4 map (prove it on the emulation for all sizes).
- `HzGrow.py`: the one-time pass in a grown game (section 3 of the interface): calls the remap first, then
  paints (the bands of the east side, the new Sun, Mercury 61, Venus 69 with their natural wonders, the old
  three discs to plain inner space, about 12 resources where `canHaveBonus` allows), every write through the
  rule-11 guard (never a city plot or its 8 neighbours, never an owned or improved plot, never under a unit -
  skipped plots are logged and retried at later loads), then sets its done flag; safe to run twice; a log.
  An offline test under python 2.4 with a fake map built from the save copy's plots
  (`_work_census\save_plots.py`): the painted result equals `sunroom.py`'s picture plot for plot.
- The installer side for Stage B (batch codes, files, the map script's place in the fingerprint tools).

### Part R + P - records and round 16's patch (`r16-py`, folder `grow\py`)
- `HzGrowRemap.py` (section 3 of the interface): every plot-indexed record re-indexed from width 164 to 188 -
  Deep Time (`base` / `known` / `road` and its baseline string), Earthworks (and its `sol` part cleared for a
  rescan after the painting), Sunward if a record is active, and anything else you find by reading every
  Horizons module and the core's stored data for plot indices (list what you read). An AUDIT that proves each
  remapped key points at the same (x, y) as before, a done flag in the same save, safe to run twice, no
  exception ever leaves it (a failed record is reported and left untouched). Tests under python 2.4 with the
  real record shapes.
- Round 16's patch in copies of the installed SW / SU files (decision 28.4 + 25 + 22.2): beam points by share
  (`REF_PLACES` 104); rivals buy `max(1, round(places / 104))` fields per purchase turn; the veil written from
  the rim inward; rivals' field writes count against `FEATURES_PER_TURN` (12); FOG: every team that holds a
  field sees the Sun's plots and the ring (to depth 3) in full colour through the engine's new call - counted
  once per team and plot, kept right over save / load, harmless without rebuilt19 (the call missing = no
  sight, no error) and after the last field is lost by... (fields are never lost: say so if that is true);
  the tab's texts for points by share. All checks (119 + 83 + new ones) under python 2.4.

Then: ONE reviewer (`r16-rev-py`) on all three parts; Stage B (`r16-census`); the bench (`r16-look`) on a COPY:
converted copy = unconverted copy at load in every Earth-side number, the remap's audit, the painted corner
plot for plot against `sunroom.py`, 20 turns against two unconverted runs, memory, save / reload, new games on
three sizes, the fog call, pictures; the live install on the coordinator's word with the game closed. The
player's real save converts only when THEY load it after the install; their old save files stay as they are.

## Part B - the bench of patch 16.1 (`r16-look`; paper `R16\grow\BENCH_161.md`)

Read: decisions 26-34 and later, `grow\INSTALL_161.md` (your commands: test stage, `dllswap use rebuilt19` /
`use rebuilt18`, the restore checks), `grow\eng\ENGINE_R19.md` (cases B1-B11), `grow\REVIEW_161.md` section "For
the bench", `grow\LAYOUT_SUNROOM.md` (what the corner must look like; its UNVERIFIED list),
`grow\layout\LAYOUT_BUILD.md` ("for the bench"), your own `grow\LOADTEST_SPIKE.md` (the dump tools; remember
`ctl:autoplay=0`). The safety rules of this plan hold: COPIES of the save only; rebuilt19 and the test stage are
in the game only around your own runs; nothing your runs create stays in the player's Saves tree; before you
end a turn: game closed, stage out, rebuilt18 back, fingerprint = `after_r16.json`.

- P1 **Does it grow, and only when it must** (ENGINE B1-B11): the player's copy grows to 188 x 164 with the
  define set (B1 settles the option-count risk - if it does NOT grow, stop, restore, report at once); it does
  not grow without the define, at another size, with another script, as a new v5 game with "Sun room" off, or
  twice.
- P2 **The conversion of the player's copy.** Reference dump with rebuilt18 + the installed round (as in the
  spike test). Then the patched game: at load every old Earth-side plot, city, unit and player equals the
  reference except the planned 644 old space plots; the remap's audit lines; the painted corner compared PLOT
  FOR PLOT with `sunroom.py`'s table (Sun 577 plots at (169, 70), Mercury 61 with Caloris, Venus 69 with
  Maxwell Montes, bands, 14 resources or the ones `canHaveBonus` refused, the old three discs plain space);
  rule 11: no written plot is a city plot, a city's neighbour, owned, improved or under a unit; how long the
  load takes with the pass; the message the player sees; the log.
- P3 **It keeps working.** 20 turns on the converted copy and on TWO unconverted runs, back to back: errors,
  turn times, memory (private, virtual) at load and after 20 turns, Earth-side numbers inside the spread of the
  two unconverted runs (say which numbers differ and why). Save, reload: no second growth, no second remap,
  no second painting, the done flags. A save made between remap and painting cannot be made by hand - skip.
- P4 **Records with content** (the player's game has none): a bench game on a 164 x 164 v4 map with a Deep
  Time record (Ice Age start), an Earthworks record and a Sunward record with fields, saved with rebuilt18,
  then converted: Deep Time's next climate changes land on the same (x, y) as in an unconverted run of the
  same save; Earthworks' record points at the same plots; the painter REFUSES because of the fields and says
  so; nothing is written wrongly while it waits.
- P5 **New games** with the v5 script on three sizes (one of them Giant) with "Sun room" on, and one with it
  off: the corner as designed, starts are sane, turn 1-10 clean, memory at start (the widest grid is 200 x 176),
  HzGrow marks itself done at once.
- P6 **The swarm on the big Sun** (a new v5 Large or Giant game, technologies granted): 232 places (or that
  size's count), stages by percent, beam points by share (an entire swarm = 156), rivals' purchases per
  period, the veil closing from the rim, the write budget of 12 with the per-turn times, the tab's chart and
  its draw time at 1024 x 768 and 1920 x 1080.
- P7 **Fog** (REVIEW "For the bench"): with a field and no unit near, the Sun and the ring are in full colour
  for that team and not for another; after save / load; first contact when a foreign border reaches the
  sighted area (E1 - expected, write down what the player sees); without rebuilt19 (plain rebuilt18 + the
  patched files): no error, no sight.
- P8 **Pictures** (foreground): the whole grown map in the minimap; the new Sun at zoom 0.45 and far; Mercury
  and Venus; the old Sun's place; the strip's corners; the swarm at stages 2 and 5 on the new Sun in sight and
  in fog-sight; the tab. One contact sheet `R16\grow\SHEET_BENCH_161.png`.
- P9 **The way back.** Stage out + rebuilt18: the unconverted copy loads as ever; a converted save loads in
  plain rebuilt18 + round 16 without the patch (what does the player see - errors, a waiting swarm?);
  fingerprint = `after_r16.json`.

Verdict in the paper: INSTALL / INSTALL AFTER THESE FIXES / DO NOT INSTALL, and what is owed to a person's
eyes. Report after P3 (twelve lines) and at the end (twelve lines). If one item stalls for more than about
twenty minutes, write what happened and go on.
