# Batch SU (the Swarm tab) - Python review by `r16-rev-py`, 2026-12-08

Reviewed as a stranger: `Python\Contrib\HzSunwardScreen.py`, `_work\gen_su.py`, `_work\py_check\test_su.py`, against the
staged SW module as it is after the SW review (eight fixes, decision 16) and the live `HzHistory.py`. Nothing installed,
the game not started, nothing written outside `R16`.

| run | result |
|---|---|
| author's 65 checks against the CURRENT SW `HzSunward.py` (before any change) | `RESULT: 65 checks, 0 failed` (`py_check\out_before_review.txt`) |
| after the review (65 + 18 new RV checks) | `RESULT: 83 checks, 0 failed` (`py_check\out_py24.txt`) |
| the new checks against a scratch copy with the three fixes taken out | 4 fail: RV2, RV7, RV8, RV11 (each fix is tested by at least one check that fails without it) |

## 1. Engine and live-code facts used

| call / fact | source |
|---|---|
| `CyGlobalContext.getColorInfo(i)` answers None past the end of the list | CyGlobalContext.cpp 428-431 |
| `getPlayerColorInfo(i)` answers None out of range (the screen then gets an AttributeError, caught: grey) | CyGlobalContext.cpp 445-448 |
| `CvColorInfo.getColor`, `CvPlayerColorInfo.getColorTypePrimary` | CyInfoInterface3.cpp 324, 332 |
| `CyPlayer.getPlayerColor`, `getCivilizationAdjective` | CvPythonPlayerLoader.cpp 374, 51 |
| `CyMap.plot(x, y)` answers None off the map; the screen wraps and bounds-checks first | CyMap.cpp 305-312; CyMapInterface.cpp 52, 64-65, 80 |
| `CyPlot.isCity` (read only) | CvPythonPlotLoader.cpp 51 |
| `CyGame.getActivePlayer`, `isOption` | CyGameInterface.cpp 153, 173 |
| `CyTeam.isHasMet` | CyTeamInterface.cpp 134 |
| no event trigger runs under GAMEOPTION_NO_EVENTS, so SW never makes a record | CvPlayer.cpp 22801-22804 (SW review) |
| the screen calls `setText`, `setLabel`, `addMultilineText`, `addPanel`, `addDrawControl`, `addLineGFC` | exe side (CyGInterfaceScreen is not in the DLL source): UNVERIFIED from source; same calls and argument order as the live `HzVoyagesScreen.py`, which round 15 pictured |
| registry: `registerTab` replaces a code; `_hzDrawExtra` / `_hzExtraInput` catch the tab's exceptions | HzHistory.py 2423-2466 |
| `drawPage`: an unregistered tab code falls through to the Book | HzHistory.py 2571-2580 |
| clicks: a registered tab's `handle` is asked before the screen's own names | HzHistory.py 2718-2729 |
| tabs and title: `drawTabs` 12 px a letter + 40; patch 15.1's `_tabsLeft` / `_titlePlace` | HzHistory.py 2513-2556, 2358-2420 |

## 2. The same four promises for the tab

- **A turn never stops on our exception.** The module registers no handler and calls nothing at import (Z1, Z2). It runs only
  inside HzHistory's click and draw code. `draw` and `handle` catch everything themselves, and HzHistory catches again
  (2445-2448, 2460-2464). Proven.
- **A save is never harmed.** The page reads only. Its one write is `HzSunward.requestDial`, which is SW's (reviewed):
  `setDial` in single player, a mod net message in a network game (I3, I4, RV16). The screen keeps no state in the save.
- **A city's nine plots are never touched.** The screen calls no plot writer. Its one map call is the read-only
  `CyMap.plot(x, y).isCity()` for blocked places (E3, E4).
- **Cost.** Nothing runs while the tab is closed (F2, I5). One drawing at 1024 x 768 costs:
  - the player's 104 places: 874 fake-screen and text calls, 10 API calls, 740 chart lines (F1);
  - 392 places on an 80 x 80 map: 2,145 screen calls and 2,036 chart lines, plus 95 calls of the fake game (RV18).

  After fix 3 below, each drawing costs 4 extra calls per empire row (one colour lookup per owner, not per dot).

## 3. The page broken on purpose (new checks RV1-RV18; "real" = the staged SW module in SW's fake world)

| case | result | check |
|---|---|---|
| no fields at all | stub: D2 (stage none, 104 grey berths, dial 8/0/0/0, "nothing yet"); real: RV16 (our part, 0 fields) | D2, RV16 |
| one empire | one row "Roman (us)"; real game of one player too | RV1, RV13 |
| eighteen empires | 14 rows + "and 4 more" at 1024; **FIXED**: our row was hidden under "and N more" when we had the fewest fields | RV2 |
| 40-character names (18 empires, Keystone holder too) | every cut proven necessary by the audit; the Keystone line wraps whole in its box | RV3 |
| a destroyed leader | its fields move to "fallen empires" (last, beam "-"), its name leaves the page | RV14 (real) |
| a map without a Sun | the real scan ends dormant -> the "no Sun" notice at every size | RV12 (real) |
| the tab before the gate technology | nobody has it: no record -> "no empire has begun"; only an AI has it: chart + stage, "no part yet", no dial | RV10 (real) |
| a game without random events | **FIXED**: no record ever, and the page said "the swarm opens with Mercury Disassembly". It now gets its own notice | RV7, RV11 (real) |
| a dial click with 0 beam points | the dial moves (7/1/0/0), no marker set, "The beam: 0 points", "nothing yet" x 4 | RV5, RV16 (real) |
| a human who has met nobody | one "unknown powers" row, no foreign name on the page, light-grey squares, Keystone "held by an unknown power" | RV6, RV15 (real) |
| 8 / 104 / 400 places | 8 (a one-plot Sun, MIN_PLACES): cell 131 px, 182 lines; 104: cell 26 px, 740 lines; 392: cell 7.7 px at the smallest size, so the 5 px squares never touch | RV4, RV17 + RV18 (real) |
| the module absent while the History screen opens | not installed: no tab, and drawPage falls back to the Book. Installed, but HzSunward gone: the tab opens on "not available" and a dial click is refused, nothing logged | RV9 (live registry block), D1, C3 |
| an owner who changes colour (another game loaded in the session, or a dead slot reused) | **FIXED**: the colour cache was keyed by player number for the whole session | RV8 |

## 4. Round 15's four picture faults

- **Title over the tabs (V3).** The tab uses HzHistory's own patch-15.1 rule, untouched. P1 runs the live `_tabsLeft` /
  `_titlePlace` with the five labels at eight sizes. The title always ends at least 16 px before the leftmost tab
  (x 408 at 1024, plan G), and "A History of Rome" is never cut. Covered in code; the picture is owed (bench).
- **Cells cut although there is room (V13).** The width model is the patch-15.1 model that the owed look confirmed
  (R15 PICTURES P152: 1366 and 1920, 0 cells cut). SU's copy is the same, with "[", "]" narrow and "+" wide. Every
  single-line text goes through `_fit`, and the audit proves each cut necessary (A2, E2, RV3).
- **Caption rows / scroll bar (15.2).** The caption box is as high as its estimated rows plus one spare row.
  - The other boxes (stage, mass, hint, notice) get exactly their estimated rows. The estimate cannot come out short:
    the model over-estimates each width by 8 per cent, and greedy word wrap never needs more rows when every word is
    narrower.
  - One assumption: the box's real inner margin is at most `BOX_PAD` = 12 px (UNVERIFIED). That goes to the bench.
- **A label past the chart edge (owed look).** The chart has no labels at all. Every line is clamped into the canvas, and
  the fake screen faults any line outside it (all A / E / RV runs). Proven.

## 5. Changes (all in `staging\SU`, each marked "review r16-rev-py")

1. `_page`: when there is no record and `GAMEOPTION_NO_EVENTS` is on, the page shows the new notice
   `TXT_KEY_HZ_SU_NO_EVENTS` ("Random events are switched off in this game, so no swarm can be built around the Sun. The
   Dyson Swarm Coordinator carries the Swarm Keystone by itself.").
   - Why: decision 16.1 kept the swarm off in such games; the old notice promised that the technologies would open it.
   - New `_noEvents()` reads `CyGame.isOption`.
2. `_owners`: when the rows overflow, our own row takes the last row shown. The cell tuples carry an "ours" flag.
3. `_ownerColors`:
   - the session cache is keyed by colour type, not by player number;
   - one lookup per owner per drawing (`_state["drawn"]`, emptied by `draw`), so the dots do not each repeat it.
4. `gen_su.py`:
   - adds the key;
   - the caption now says that light grey is an empire we have not met or one that has fallen. Before, a grey square
     could be taken for a grey berth dot.
   - The GameText was regenerated: 38 keys, `--check` exit 0.
5. `test_su.py`: RV1-RV9 (stub, before part 2) and RV10-RV18 (real SW, after I6).

## 6. Found sound

- The API is used as SW defines it: `summary`, `chart`, `owners`, `playerInfo`, `stageName`, `requestDial`.
- Every key read exists (HzSunward.py 2105-2229). Every failing call degrades as intended: E5 gives a plain notice,
  E6 "no part".
- "What each use gives" matches the XML of batch ST:
  - research: `BEAM_R_B1` 600 research; `R_B4` 2,400 + 1 percent; `R_B8` 4,800 + 2 percent. So R x 600 and (R // 4) percent;
  - industry: `I_Bk` frees `RECTENNA_Bk`, 80 x k hammers + k percent in space categories;
  - sails: `min(60, S)` percent (HzSunward.py 1683-1685);
  - mirrors: 5 percent per unit (HzSunwardData.py 50-51).
- Clickable names are letters only. Labels with digits are not clickable, and a click on one comes to `handle` cut to
  letters, is refused, and HzHistory returns 0.
- Unicode civilization names, and "%" passed through `getText` arguments (established use: MoreCiv4lerts.py 157,
  CvVictoryScreen.py 1397).

## 7. Open / limits (no change made)

- Network game: the page is redrawn before the net message comes back (author's note 2). This is decision 16.4's known
  multiplayer limit.
- Once any AI knows Mercury Disassembly, the chart and the stage show to a player with no part. The stage NEWS reaches
  only players who know Swarm Orchestration (`_checkStage` -> `_knowers`). I judge this acceptable: the Sun and its
  berths are on the map for everyone. It is not a defect.
- The Sun is drawn as a round disc of its plots' area at the record's centre. A Sun cut by the edge of a non-wrapping map
  would look round, with ring dots at their true offsets, some inside the disc. The player's Sol map is not such a map
  (UNVERIFIED for custom maps).
- Dots keep their size whatever the cell. With 8 places they are 5 px dots in a 131 px grid (sparse, but correct).

## 8. Decisions for the coordinator

None needed. The three fixes stay inside SU and change no API.
