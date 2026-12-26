# Batch SU - notes of the Python author (`r16-py`), 2026-12-08

Status: WRITTEN AND TESTED under python24 (65 checks, 0 failed). Nothing installed, the game not started.
REVIEWED 2026-12-08 by `r16-rev-py`: three fixes (no-events notice, colour cache by colour type, our row never hidden),
caption text, 18 new checks; 83 checks, 0 failed - `_work\review_SU.md`.

## Files (under `content\r16\staging\SU\`)
- `Python\Contrib\HzSunwardScreen.py` - the Swarm tab: `draw(scr)`, `handle(scr, name) -> bool` (SW registers them:
  `HzHistory.registerTab(4, "HzSwarmTab", "Swarm", draw, handle)`, HzSunward.py 2265-2267).
- `XML\GameText\Modules\Horizons\Horizons_SU_CIV4GameText.xml` - 37 keys `TXT_KEY_HZ_SU_*` (ASCII, no percent sign).
- `_work\gen_su.py` (writes the GameText; `--check`: drift, a key the screen names but lacks, a bad text).
- `_work\py_check\test_su.py`, `run_py24.ps1` (copied), `out_py24.txt`.
- The installer adds the two files to round 16's file list; no fenced block (the tab is registered by SW).

## Read
PY_BRIEF_R16 (SU), PYTHON_SPEC_R16 11, CONTENT_PLAN_R16 G and D, ENGINE_SWARM E8 / E9, live `HzVoyagesScreen.py`
(patches 15.1 / 15.2 in it), `R15\PICTURES_R15.md` (V3, V13, patch 15.1 look, owed look), live HzHistory.py 2358-2580
(title rule, registry, drawTabs, drawPage), ScreenResolution.py 40-68 (font lists by width), r15 LO test harness.

## What the page shows (plan G)
Left: a chart (draw control, no image, on a BLACK50 panel): the Sun's plots as a disc of their area (striped from The
Veil on), each place a dot at its offset from the centre, north up - grey dot = open berth, square in the builder's
colour (patch 15.1's contrast rule) = field, white frame = a city on a ring plot, dark cross = not free. Caption under
it. Right, one column: stage heading, bar with a tick per threshold, thresholds, fields / places / open berths,
forecast (or "entire"), the Keystone line; our mass (stock, cap, per turn, quarries by stage, Cohorts affordable); the
dial - four rows "Research [-] 5/8 [+] gives ..." (a [-] / [+] that cannot move is a dim label) and a hint; the empires
at the Sun (fields, share, beam points; unknown powers merged into one row, fallen empires last; as many rows as the
column holds, then "and N more").
Not active: a plain notice (HzSunward absent / no record / still surveying / no Sun on this map).

## Round 15's faults and how each is kept out (tested at 1024x768, 1280x720, 1280x768, 1366x768, 1280x1024,
## 1600x900, 1920x1080, 2560x1440 with the font lists of ScreenResolution.calibrate)
- Title over the tabs (V3): HzHistory's own patch-15.1 rule; test P1 runs the LIVE `_tabsLeft` / `_titlePlace`
  with five labels: the title always ends 16 px before the leftmost tab (448 at 1024), "A History of Rome" is never
  cut, a very long name is cut with "..."; P2: the fifth slot ends at x 408 as plan G says.
- Cells cut although there is room (V13, 1280 / 1366): every single-line text goes through `_text`, fitted to its own
  room; the test audits each one: inside its room, and cut only if the full text does not fit (A2: nothing is cut at
  any size with the normal names; E2: very long names are cut only where proven necessary).
- Caption needing three rows / a scroll bar (15.2): every multi-line box is as high as its estimated rows (+1 spare row
  for the caption); the test recomputes the rows for every box.
- A label 2 px past the chart edge (owed look): the chart has no labels at all - dots and lines only, every line
  clamped into the canvas; the fake screen faults any line outside it.
- Also tested: no two texts / boxes on one another; the column's blocks in order and above its end; the chart clear of
  the column; every widget through `scr.add`.

## Clicks
Widget names letters only: `HzSwDial{Res,Ind,Sail,Mir}{Up,Down}`. `handle` calls `HzSunward.requestDial(viewer, use,
step)` (single player: `setDial` at once; network: SW's mod net message) and `scr.drawPage()`.

## Departures and limits
1. The dial calls `requestDial` (SW's API), not `setDial` / `sendModNetMessage` itself: the same two paths, kept in one
   place.
2. In a network game the page is redrawn at the click, before the net message has come back, so it shows the old dial
   until the next redraw (single-player games, the player's case, are exact). UNVERIFIED in a network game.
3. "A ring city as a square": the API gives no city flag, so the page asks the map for the "blocked" places only
   (`CyMap.plot(...).isCity()`, wrap-aware).
4. The tab label stays SW's literal "Swarm" (no text key), as SW registers it.
5. "What each use gives now" is computed from the markers the capital holds and the numbers of plan D (600 research
   per point, 1 percent per 4 points; 80 hammers and 1 percent per industry unit; sails min(60, points) percent; 5
   percent per mirror unit) read from HzSunwardData, with the same values as fallbacks.

## What only the game can prove
The width estimates (r15's measured model) on the real fonts at every size; the look of the disc, the dots and the
striped veil; contrast of the dots on the panel; the [-] / [+] clicks; the page in a network game.

## Tests (`_work\py_check\test_su.py`; python24.dll 2.4.1; strict fakes, round 15's fake screen)
Z1-Z3 import costs nothing, no handler, letter-only names; A1-A3 x 8 sizes: full page, no fault, nothing cut, the
content; B1-B6 row contents, own colour contrast, what each use gives, clickable vs dim buttons; C1-C4 clicks, all
eight buttons, no module, a failing call; D1-D5 the four notices at every size, no field yet, no part, the four
Keystone cases, the veil; E1-E6 21 empires, colours past the colour list, long names, cities and blocked places, a
wrapping map, failing API calls; F1-F2 cost (740 lines, 10 API calls per drawing at 1024; nothing while closed); P1-P2
title against five tabs (live HzHistory code); I1-I6 the REAL staged HzSunward.py in SW's fake world: page at every
size, real numbers, two clicks through the real setDial (markers swap), a network click, turns with the tab closed,
every text key present.

Last output:
```
interpreter: Python 2.4.1
RESULT: 65 checks, 0 failed
```
