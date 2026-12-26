# Round 10 "Strata", step E0 - the drawing probe in the real game (`rebuilt8-gfxprobe`)

Agent `r10-bench`, 2026-11-16 17:55-19:40. `R10\` = `HZ\content\r10\`; `run\` = `R10\engine\probe\run\` (copies of the
telling pictures in `run\pics\`, log extracts in `run\logs\`, side-by-side crops in `run\*.png`). Bench outputs stay in
`HZ\bench\out\r10probe*`.

## 0. Verdict

**The proxy plots work in the real game: no crash in any run, and the second and third models are drawn.** All seven
test plots drew what was intended. A proxy pointer never came back into game code (counter 0 and no `PROXY POINTER`
line in any of the three runs). P1-P6 pass, except the mouse half of P1 / P7, which was **not done**: during that
run another program took the foreground back and the guard refused every click. **P8 fails** (the point offset moves
nothing), so B5's shortcut is not available and the LSystem corner productions stay the method. One LSystem unit is
about 15 world units: `Translate 4,4` puts a model about 60 units east and 60 north of the plot centre.

| check | result | evidence |
|---|---|---|
| P1 drawn where intended | **pass** (pictures); hover not done | (a) farm + stone watchtower NW; (b) mine on hills + watchtower NW + Modern Windmill NE (two proxies); (c) town + turbine NE; (d) forest without a primary + watchtower NW; (e) fishing boats + sea mill near the centre (fallback placement, as designed); (f) farm + windmill in the centre leaf; (g) the dummy feature's watchtower in the centre. Sizes look right next to their hosts. Pictures: `run\pics\r1b_p1_overview_row.png`, `r1b_p1_b_close.png`, `r1b_p1_e_close.png`, `r1b_p1_g_close.png`, and on mainland plots `r3c_p1_b_close.png`, `r3c_p1_overview.png` |
| P2 animation | **pass** | The turbine turns only while its plot is WORKED, for real windmills and proxies alike. Run 3c: (h) a real Modern Windmill, worked, turns; (i) a farm + turbine proxy, worked, turns (`run\p2_i_proxy_worked.png`: 3 frames over 2.5 s, the blades move); (j) a real windmill, not worked, stands in the rest pose; so does every unworked proxy ((b) in runs 1b and 3c, `run\p2_b_blades.png`: 6 frames over minutes, identical). The proxy takes the host's worked state, as designed |
| P3 fog | **pass** | (d) fogged: the watchtower stays and darkens exactly like the host's trees (`r1b_p3_d_fogged.png`). Layer removed while fogged: still drawn (`..._fogged_removed`). Seen again: gone (`..._seen_again`); the builder is destroyed at that moment (`r1b_HorizonsVisualProxies.log`, destroyed 4) |
| P4 paging | **pass via a substitute**; real paging not exercisable | **Engine fact:** in this DLL paging only pages graphics IN. `CvPlotPaging::UpdatePaging` calls only `setRequireGraphicsVisible`, and that only shows graphics. Graphics are hidden ONLY by `EvictGraphics`, i.e. above `MAX_DESIRED_MEMORY_USED` (2 GB working set). So the ten camera trips of run 1b (48 plots away and back) changed nothing: builders alive 6, created 10, destroyed 4 before and after; the models were all there after (`r1b_p4_b_close.png`). ENGINE_MAP_GFX A3 ("out of range: hideGraphics(FEATURE)") is wrong for this tree. Substitute in run 3c: each host was un-revealed and revealed ten times (`setRevealed` -> `hideGraphics(ALL)` -> `updateGraphics`, the same teardown as an eviction). Result: created 88 = destroyed 80 + alive 8, dummy feature entity re-created 21 times, no crash, every model back (`run\p4r_b_before_unrev_after.png`). Working set: not measured |
| P5 save / load | **pass** | Run 2b loaded run 1b's save: proxies 0, builders 0, layers -1/-1 right after the load. The same setter calls drew everything again (7 proxies, 7 builders, 1 feature), no crash (`run\p5_b_before_after.png`) |
| P6 era | **pass** | Industrial -> Atomic for the owner: the host mine changes to the modern mine, and the (f) windmill PROXY changes from the stone windmill to the modern turbine; the farm's houses change too (`run\p6_b_f_era.png`, `run\p6_f_era.png`). The watchtower and turbine have no era variants and stay the same |
| P7 click / select / move | **counter 0 in all runs; mouse part not done** | Python selection of a unit on (b) and a move order: counter stayed 0. Run 1b's unit could not move because (b) was an island. The real mouse clicks were refused by `run\mouseserver.py`: "the game window is not the foreground window" for all 20 requests (`run\logs\r3c_mouse.log`). The game was put in front at "SCENARIO loaded" (19:20), but by the first mouse step (19:27:46) another program (class `Chrome_WidgetWin_1`) had the foreground again, and `finish` found it "already back". **Left for a person or a later run**: hover (a)-(g), left-click / right-click on the NE / NW models of (b) and (c), move a unit onto (b) by right-click; then `grep "PROXY POINTER" Logs\HorizonsVisualProxies.log` must find nothing |
| P8 point offset | **fail** (shortcut does not work) | (f) slot 0 offset (60,60), (-60,60), (0,0): the proxy builder was destroyed and re-created each time (log), but the windmill stays exactly in place. Picture difference in the windmill box 4.18 / 4.45 / 4.00 against the unchanged control 4.00; that is the water animation (`r1b_p8_f_offset_0.png` vs `r1b_p8_f_offset_60_60.png`). The exe does not place a builder at `getPoint()` (or ignores it) |
| (g) fallback dummy feature | **draws** | A second feature entity of `FEATURE_HZ_PROBE_WATCHTOWER` on a grassland plot shows the watchtower in the centre (`r1b_p1_g_close.png`), survives save / load (re-set) and 21 reveal cycles |

**Translate unit size:** `LSystem.log` does not log coordinates (it only shows the productions:
`HzLayerProd_MODERN_WINDMILL -> Leaf_HzLayer_NE_4x4 Finalized OK`, `run\logs\r1b_LSystem_extract.txt`). Measured on
the overview picture (`run\overview_row_crop.png`, zoom 0.4): the island centres are 2 plots = 360 units apart =
about 285 px. On (b) the NW watchtower base and the NE turbine base (Translate -4,4 and 4,4: 8 grid units apart at the
same depth) are about 97 px apart. 97 / 285 x 360 = about 123 units for 8 units, so **one unit is about 15 world
units (+-10 %)** and 4,4 is about 60 units off each axis, as ENGINE_MAP_GFX assumed. On a single-plot island the
NE model stands at the water's edge (`r1b_p1_c_close.png`), because the plot's land is smaller than 180 units. Seen
on the mainland (run 3c) it stands on land.

**Crash: none.** Runs `r10probe1b` (new game, 50 + 47 pictures), `r10probe2b` (load, 29 pictures), `r10probe3c`
(variant, 72 pictures): no crash or message box, `PythonErr.log` 0 bytes each time. `resmgr.log` lists only the known
core textures (`Wheat_farm_base.dds`, `Eurasian_Jav_Thrower_*`). The three shortened reruns for crash narrowing were
not needed.

## 1. Runs

| run | what | result |
|---|---|---|
| `r10probe1` | brief's command, probe_gfx.py as delivered | `PROBE no free land row near the capital - stop` (start on a coast, C2C_Pangaea 96x64; the bench's map is the same every time) |
| `r10probe1b` | probe_gfx.py with change 1 (below) | complete; P1 P2 P3 P4 P6 P7(Python) P8 + save |
| `r10probe2` | brief's run-2 command `load=<save>` | the exe answered with a message box "Failed reading worldbuilder file" (`load=` passes `/fxsload=`, which does not load a save in this build: memory `civ4-launch-and-altroot`). The run was stopped, `bench.py finish`, 16 save files, 0 new |
| `r10probe2b` | run 2 as `quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=<save>"` (the hook loads the save after a throwaway game) | complete; P5 |
| `r10probe3`, `3b` | variant v2 | 3: setup stop (the capital's west side is sea); 3b: `FRONT FAILED` (an elevated Task Manager window was in front; the bench stops cleanly) |
| `r10probe3c` | variant v2 | complete: P1 on mainland, P2 control, P4 substitute; mouse requests all refused (P7 row above) |

Commands (from `HZ\bench`; `<R10>` = the full path):

    python bench.py run r10probe1b turns=50 timeout=1500 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=<R10>\engine\probe\probe_gfx.py"
    python bench.py run r10probe2b turns=50 timeout=1200 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:loadfile=<bench>\out\r10probe1b\probe_gfx_p5.CivBeyondSwordSave" "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=<R10>\engine\probe\probe_gfx.py" "ctl:scn_mode=afterload" "ctl:scn_sites=<bench>\out\r10probe1b\probe_gfx_sites.txt"
    python bench.py run r10probe3c turns=50 timeout=1800 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=<R10>\engine\probe\probe_gfx_v2.py"
        + in parallel, once out\r10probe3c\bench.log exists:  python <R10>\engine\probe\run\mouseserver.py <bench>\out\r10probe3c 1700

Each run takes about 8 minutes to load on this PC (another agent was compiling at the same time). Timings are not
findings.

## 2. Changes to the scenario and new files

`probe_gfx.py` compiles in the game's Python 2.4.1 (`run\py24_r10.py` via `staging\QP\py_check\run_py24.ps1`, result
`run\py24_result.txt`). Changed in place:
1. `findRow`: a second pass that also takes water / peak plots (`clearPlot` makes them grassland / hills), over more
   offsets. It logs `PROBE findRow: no all-land row ...`. Side effect seen in run 1b: every test plot became a
   one-plot island.
2. `plotLine`: the plot-type label list was in the wrong order (PlotTypes 0 = PEAK, 2 = LAND), so run 1b's lines say
   "peak" for land plots. Only the label was wrong. Fixed before run 2b.

New, next to the original: `R10\engine\probe\probe_gfx_v2.py`. It picks land plots greedily near the capital (one
neighbour of the capital is converted where needed) and adds the P2 control (h, i, j, capital at population 12 so
that h and i are worked). It replaces P4 with the reveal cycles and adds `mouse()` steps for P1 hover and P7. One bug
remains in it: `_p7where` calls `CyUnit.isNone`, which does not exist (HOOKERROR in run 3c, harmless; use
`getID() >= 0` in a try). Tools in `run\`: `mouseserver.py` (mouse requests to the bench's game window only; it
refuses unless the game is the foreground window and the point lies over it; no keys), `imgdiff.py`, `crop2.py`,
`dlgtext.py` (reads the game's message boxes without input), `waitdone.sh`.

## 3. Findings for the next steps

* **The doc's run-2 command is wrong:** use `quickstart=1 "ctl:loadfile=<save>"`, not `load=` (ENGINE_PROBE_BUILD
  section 6.5).
* **Paging hides nothing below 2 GB working set** (P4 row). So proxies live as long as their host's FEATURE
  graphics, which in practice is the whole session once a plot has been near the camera. ENGINE_MAP_GFX's memory
  estimate ("<= ~707 hosts") does not hold: every proxy-carrying plot ever seen keeps its builders until eviction.
  Measure the working set with a few hundred proxies before Stage 3 ships.
* **Animation is worked-only** for the turbine, real or proxy: a complementary windmill on an unworked plot stands
  still, as today's windmills do.
* **The test LSystem moves the REAL Modern Windmill too** (run 3c (h), (j): primary drawn in the NE corner), because
  the corner production keys on the Type. This is the paper's risk E7, now seen: the real rules need a separate
  graphical-only Type, or a production condition, for "drawn as a complementary".
* **P8 failed**, so every proxied Type needs its LSystem production. Fallback-drawn Types such as the sea mill stay
  in the centre unless they get one.
* **Not exercised:** map teardown with live proxies (`~CvPlot` deleting them in `CvMap::uninit`). The bench ends the
  game with `taskkill /F`, and the load in run 2b tore down a throwaway map without proxies. A test should exit to
  the main menu or load a second save while proxies are alive. Also not exercised: map trades (fog refresh) and
  eviction under real memory pressure. `verify_dll.py rebuilt8-gfxprobe` (option-off parity) is still owed
  (ENGINE_PROBE_BUILD section 7).
* No DLL change is needed for what was tested.

## 4. The install, before and after

* Before (17:55): no game running, `bench.py status` dirty False, `integrate.py check` exit 0
  (`run\integrate_check_before.txt`), `tools\fingerprint.py take run\fp_before_probe.json --art` (7,182 files),
  DLL rebuilt7g 10,326,016 bytes sha1 e8f88e9b500d..., LSystem sha1 17fde5f0..., state in `run\state_before.txt`.
* Staged: the DLL folder was moved to `HZ\engine\dll\rebuilt8-gfxprobe\` (stays); `'rebuilt8-gfxprobe'` was added to
  `KNOWS_AUTOMATE_PERFORM` in `engine\dllswap.py` line 83 (stays); `dllswap.py use rebuilt8-gfxprobe`; LSystem backed
  up to `run\backup\CIV4PlotLSystem.xml.live` and replaced; the two `Horizons_ZP_*.xml` were copied in.
* Undo (19:38): `dllswap.py use rebuilt7g`; LSystem copied back from the backup (with its timestamp); both ZP files
  deleted; the DLL's file time set back to the original one (dllswap writes a new file).
* **Proof:** `fingerprint.py diff run\fp_before_probe.json run\fp_after_probe.json` = **added 0, removed 0, changed
  0, unchanged 7182** (not even a touched file); `Assets\CvGameCoreDLL.dll` 10,326,016 bytes, sha1
  e8f88e9b500dfb15d45e15c24c0abfe1dd49a872 (rebuilt7g); PDB sha1 97ecfd98... as before; `integrate.py check` exit 0
  (`run\integrate_check_after.txt`); no Civ4 process; `bench.py status` dirty False.
* The player's Saves folder held **16 files before and 16 after**. Every bench run reported "16 files, 0 new, 2
  changed, 0 missing": the 2 are the engine's own WBQuickSave scratch file and AutoSave_Initial, which the bench
  restores. `/ALTROOT` was not used, and no file of the player was opened.
