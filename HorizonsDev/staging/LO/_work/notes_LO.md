# Batch LO - notes (round 15 "The Long Voyages": the Voyages tab, HzVoyagesScreen.py)

Author `r15-tab`, 2026-12-06. `SRC` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources` (rebuilt16, read only).
Nothing outside `R15\staging\LO` was written. The game was not started; no install / assemble / engine tool was run;
batch LV was read, never edited.

## 1. Files

| file | what |
|---|---|
| `Python\Contrib\HzVoyagesScreen.py` | the tab: chart, table, card, Alt Ctrl V popup, `register(eventManager)` (833 lines) |
| `XML\GameText\Modules\Horizons\Horizons_LO_CIV4GameText.xml` | 56 keys `TXT_KEY_HZ_LO_*` (generated) |
| `Modules\Horizons\Horizons_LO_CIV4ArtDefines_Interface.xml` | `INTERFACE_HZ_LO_SKY_CHART` -> `Art/Interface/Screens/Horizons/hz_lo_sky_chart.dds` (generated; NOT in the brief's list - the tools agent must install it with the batch) |
| `_work\gen_lo.py` | writes the two XML files; `--check` writes nothing; also checks every key the module asks for exists, no text is unused, no stray `%`, and the module's star table equals `stars_LO.tsv` |
| `_work\fetch_stars.py`, `_work\stars_LO.tsv`, `_work\web\*.wiki` | the twelve stars' Wikipedia pages (raw wikitext, fetched 2026-12-06) and the coordinates taken from their Starbox templates |
| `_work\art_LO.tsv` | one request: the chart's background plate (`hz_lo_sky_chart`, kind "plate", 1024 master -> 512 DDS) |
| `_work\py_check\test_lo.py`, `wrap_lo.py`, `run_py24.ps1`, `out_py24.txt` | tests under the game's python24.dll (section 6) |

Run order: `python _work\gen_lo.py` -> tests. Without the plate picture the chart draws on a plain canvas.

## 2. Sources of what the tab shows

Star directions (J2000, degrees; Starbox `ra` / `dec` of each article, refs given there: Hipparcos 2007 for Alpha
Centauri A and Epsilon Eridani, Gaia DR3 / EDR3 for the rest; GJ 1061 and GJ 1002 are the articles' titles):
Alpha Centauri 219.902 / -60.834, Barnard's Star 269.452 / 4.693, Epsilon Eridani 53.233 / -9.458, Ross 128
176.935 / 0.805, Tau Ceti 26.017 / -15.938, Teegarden's Star 43.254 / 16.881, Lalande 21185 165.834 / 35.970,
GJ 1061 53.999 / -44.513, Luyten's Star 111.852 / 5.226, Wolf 1061 247.575 / -12.663, GJ 1002 1.680 / -7.538,
TRAPPIST-1 346.622 / -5.041. Distances: the ledger's (`HzVoyagesData.SHIPS`, the live texts' light years), not
re-fetched.

The twelve fact lines (`TXT_KEY_HZ_LO_FACT_*`) use only sentences of the fetched pages (spectral class from the
Starbox `class`; planet status from the lead / planetary-system section), matched against the truth table
(`R14\research\INTERSTELLAR_OPTIONS.md` 4) and LS's corrections: Alpha Centauri A / B no confirmed planet, the
possible giant near A "not yet known for certain to be a planet", Proxima two confirmed; Barnard four sub-Earth
planets, older claims not borne out; Epsilon Eridani b "most astronomers now regard it as confirmed"; Ross 128 b
2017, ~9.9 days; Tau Ceti "more than ten times as much dust", "no unambiguous evidence of planets"; Teegarden
discovered 2003 in asteroid-survey data, "at least three planets"; Lalande published 1801, "two known planets and
one candidate"; GJ 1061 magnitude ~13 (telescope), distance by RECONS 1997, three planets 2019, d in the
conservative habitable zone (GJ 1002 article); Luyten two confirmed + two candidates, b in the habitable zone;
Wolf 1061 three planets announced December 2015 from ten years of HARPS data; GJ 1002 two Earth-mass planets 2022,
not transiting; TRAPPIST-1 seven transiting terrestrial planets 2016 + 2017, periods 1.5-19 days, no atmosphere
shown (LS notes). No person is named.

## 3. Engine facts used

`CyGInterfaceScreen` and `CyPopup` are exe classes (no definition in SRC): every screen call copies a form the
LIVE game already runs.

| call | where proven |
|---|---|
| `addDrawControl(name, image or None, x, y, w, h, widget, 1, 2)`, `addLineGFC(canvas, line name, x1, y1, x2, y2, ColorTypes)` with canvas-relative coordinates | HzDeepTime.py 2996-3018 (round 13, in the game), CvInfoScreen.py 456-563 (player colours), CvUNVictoryScreen.py 75 (an image path) |
| `setText` / `setLabel` (11 arguments), `addMultilineText` (10), `addPanel(..., PANEL_STYLE_MAIN_BLACK50)`, `deleteWidget`; a registered tab's widgets go through `scr.add` so HzHistory's `clear()` removes them | HzHistory.py 2477-2578 |
| registry: `registerTab(code, name, label, draw(scr), input(scr, name) -> bool)`; the input hook gets ONLY the widget name; a click on a tab name is taken before the page's hook; the page redraws itself (`scr.drawPage()`) | HzHistory.py 2358-2401, 2637-2649 |
| `WIDGET_PEDIA_JUMP_TO_BUILDING, b, 1` on a text widget | HzHistory.py 2561-2562 (`addMultilineText`); on `setText` UNVERIFIED (hover help / click to the pedia: the bench looks) |
| `CyPopup(-1, NO_EVENTCONTEXT, True)`, `setBodyString(text, 1 << 0)`, `launch(True, POPUPSTATE_IMMEDIATE)` | RevolutionInit.py 123-128 |
| `eventManager.addShortcutHandler("Alt Ctrl V", fn)`; Alt Ctrl V is free (only Alt Ctrl H / F / O / R taken in Assets) | HzDeepTime.py 3191, HzHistory.py 698; grep of `Assets\Config` and `Assets\Python` |
| `CyGame.getActivePlayer` 153, `getGameTurn` 77, `getEstimateEndTurn` 92 | CyGameInterface.cpp |
| `getEstimateEndTurn` = the sum of the speed's turn increments (or start + max turns), saved with the game | CvGame.cpp 253-281, 8340, 8637 |
| `CyPlayer.getPlayerColor` | CvPythonPlayerLoader.cpp 374 |
| `GC.getPlayerColorInfo` 302, `getColorInfo` 291, `getInfoTypeForString` 295 (asked only for COLOR_GREY, DARK_GREY, YELLOW, RED - all in `Assets\XML\Interface\CIV4ColorVals.xml` 53-103) | CvPythonGlobalContextLoader.cpp |
| `CvPlayerColorInfo.getColorTypePrimary` 332; `CvColorInfo.getColor` 324 -> NiColorA `.r .g .b` | CyInfoInterface3.cpp; CyStructsInterface1.cpp 30 |
| `CyArtFileMgr().getInterfaceArtInfo(tag)`: an unknown tag answers the "ERROR" define (and an FErrorMsg) - so the define ships with the batch, and the plate is used only when its path differs from ERROR's | CyArtFileMgrInterface.cpp 14, CvArtFileMgr.cpp 45-64, CyInfoInterface3.cpp 236 |

## 4. Departures from the specification (spec section 9, plan A / D)

1. **Rows are labels, not a table control.** The registry's input hook receives only the widget NAME (HzHistory.py
   2396), not a table cell's data, so a click on a row could not tell the rows apart. Each row is a line of labels;
   the star cell is a clickable text `HzLORow<i>`, the star names on the chart `HzLOStar<i>`. Twelve rows fit; a
   thirteenth and later (impossible in a normal game: one ship per star) are counted in "and N more".
2. **What rivals see** (plan A): met owner (or team mate) - star, distance, owner in its colour, launch year,
   arrival (expected / confirmed), the last stage announced; the next word and what the colony gives are the
   owner's alone. Unknown power - star, distance, "an unknown power" in grey, launch, expected arrival, "under way"
   or "no word reaches us"; never a stage name or the owner's colour. Orphans (owner destroyed or slot reused): the
   adjective LV gives, "(gone)", grey; their stages stay visible to those who met them (LV sends their world news).
3. **The chart is a polar chart, not a projection**: angle = right ascension (0h at the top, counter-clockwise =
   seen from above the Earth's north pole), radius = TRUE distance, declination not drawn. A projection onto the
   equator would put Alpha Centauri (dec -61) at 2.1 ly and make the rings meaningless. The caption says so.
   TRAPPIST-1 sits on the rim (17.5 ly) with "TRAPPIST-1, 40.7 ly"; its ship's dot moves along that line in
   proportion.
4. **Years.** "Launched" and "Arrival" are the game calendar's years of those TURNS (`HzVoyages.turnYearText`). The
   late calendar runs 5-16 years a turn while the ledger counts 10, so "arrival year - launch year" is not the
   voyage's real years; the card states the real flight years ("a voyage of some 250 years"). Arrival is shown
   "AD 3125?" while expected, "AD 3125" once the word of landfall is in, and "after the game's end" when the
   arrival turn lies past `getEstimateEndTurn()` (the card then gives the year and "after the game's last turn").
5. **Card for every star**, not only own rows: a click on any star or row shows the star's facts and light time,
   then only what the viewer may know of its ship (own: voyage, share of the way, every stage text so far with its
   year - LV's own news texts `OWN_KEYS` - and the next word; met: owner, launch, arrival, last word; unknown:
   launch and arrival only; none: "No ship has left for this star"). A second click closes it.
6. **Extra file**: the art define (section 1). **Percent sign**: "under way 40%" is formatted in Python, never
   through `getText`, so no `%` is in any text key (gen_lo.py checks).
7. Session state only: the open card's star key and the keys of the rows drawn (`_state`); nothing is stored in the
   save, nothing is computed or cached before the page is drawn (test Z1: importing makes no engine call; E1:
   registering makes one text call for the tab label).

Not needed from LV beyond its section-4 API. Nice to have (not required): a row flag for a part moved to `"gone"`
(today that case is told by `orphan`, which LV sets for every ship of a reused slot).

## 5. Layout (pixels; `lh` = 18 + 3 x font scale)

Below 1400 px wide: chart top left (square, 354 px at 1024 x 768), the card / summary right of it, a two-line caption
under the chart across the page, the table (header + 12 rows) across the full width below. From 1400 px on: chart
left (up to 42 percent of the width), table right, card / summary under the table. Column shares: star + distance
20, owner 14, launched 10, arrival 13, stage 13, next word 13, colony gives 17 per cent. Cell text is cut to the
column by an estimated character width (6.5 + 1.2 x font scale px, HzHistory's caption estimate) and ends in ".".
Chart labels are placed by a greedy search (right, left, below, above, then shifted by whole lines) against the
boxes of the Sun, hour marks, ring labels, star marks and earlier labels.

## 6. Tests (python24.dll, `_work\py_check\test_lo.py` through `wrap_lo.py`) - 76 checks, 0 failed (P1-P9 in section 9)

The REAL staged LV module reads a crafted ledger (the fake SdToolKit) through a strict fake engine; a fake screen
records every widget and line and checks: unique names, everything through `scr.add`, inside the screen and the
page's bottom margin, lines inside their canvas with int coordinates and a colour, every table cell's estimated
width inside its column, no two chart label boxes overlapping. Real generated GameText of LV and LO (a missing key
or a wrong argument fails B14). Z import makes no engine call - A 0, 1 and 12 ships at 1024x768, 1366x768,
1600x900, 1920x1080, 2560x1440 (no forced label, no cell too wide) - B per row: unmet owner as "an unknown power"
(its adjective nowhere on the page, no stage, grey), its stage-4 colony unheard, orphan of a destroyed owner, orphan
of a reused slot (old adjective), own ship arriving after the game's last turn, own stage 4 / stage 2 with the marker
as a pedia link, met rival at stage 1, a black player colour lightened, chart line count, TRAPPIST-1 on the rim, own
stars gold - C clicks: row opens the card (facts, light time, both stage texts with years, next word), second
click closes, unknown power's card, after-the-end card, orphan card, [Close], foreign names left to HzHistory, a
stale row index, card at five resolutions, redraw removes all old widgets - D no ledger, damaged ledger (nothing
written), drawing never writes the record, ledger call raising (logged once), not a list, 14 rows ("and 2 more"),
HzVoyages absent (notice; popup too), player-colour call failing, a screen call failing (notice, logged once),
plate with / without its define - E registration with the registry (code 3, `HzHistTabVoyages`, "Voyages"), without
it and without HzHistory (Alt Ctrl V), the popup (one line per ship, no unknown adjective), popup without ledger - F
LV's real BUG class imports this module and registers the tab once - G star table = fetched table, keys = LV's,
directions on the chart - N negative controls: the page checker catches a duplicate, an off-screen widget, an
unregistered one, a too-wide cell and overlapping labels; 33 chart boxes were checked.

Last output (`out_py24.txt`, 2026-12-06, after the Atlas): `interpreter: Python 2.4.1` / `RESULT: 76 checks, 0 failed`.
`gen_lo.py --check`: `text keys 56; would change nothing; faults 0`.

## 7. What a person or the bench must look at (the tests only estimate pixels)

1. **1024 x 768**: the tab row - "Voyages" is the fourth tab, left of "World"; with a long book title it may run
   into the centred screen title (HzHistory places tabs from the right, 12 px per character + 40). Chart labels in
   the two clusters (Epsilon Eridani / GJ 1061 / Teegarden's Star near 3h; Lalande 21185 / Ross 128 near 11-12h),
   ring labels along 9h next to Luyten's Star, the hour marks, "TRAPPIST-1, 40.7 ly" on the rim near 0h.
2. **A wide screen (1920 x 1080 or more)**: the same labels at the larger font; the table right of the chart; the
   card under the table; nothing too small in the huge chart.
3. **Long texts**: "Teegarden's Star, 12.5 ly", "an unknown power", "after the game's end" (cut with "."), the
   marker names in "Colony gives" (cut; hover must show the building's help - `setText` with the pedia widget is
   UNVERIFIED), the stage column "under way 40%" (a `%` in a label).
4. **Twelve rows**: all fit above the bottom at 1024 x 768 (header + 12 x 18 px); the card of a stage-4 colony (four
   stage texts) - does `addMultilineText` scroll when the text is longer than the box?
5. **Colours**: player colours of the lines and dots on the dark plate (a very dark colour is lightened for TEXT
   only - its line may be hard to see); the red-dwarf marks (COLOR_RED) against the plate.
6. **Clicks**: a row's star name and a star on the chart open the card, a second click and [Close] close it; a
   click on the "Colony gives" cell opens the pedia (and is not swallowed by the page).
7. **The plate**, once painted (`art_LO.tsv`): under the lines, not hiding them; without it the canvas must look
   clean (round 13's canvas has no image either).
8. **Time to open the tab once** (spec 11): about 300 lines and 110 widgets.
9. Alt Ctrl V (only without round 13's registry) cannot be seen in the live game, where the registry exists.

## 8. Review (r15-rev-py, 2026-12-06)

`_work\review_LO.md`: 67 + 24 checks under python24 (`test_lo_review.py` through `wrap_lo_review.py`). Changed by the
review:
- row and star widgets carry a letter code instead of a number, because the exe cuts a widget name at its first digit
  and HzHistory hands a tab only that name;
- the pedia widget on `setText` (section 3, last line) is PROVEN from CvDLLWidgetData.cpp and live uses;
- card and summary survive a row without a key;
- an unmet power's orphan shows no orphan line, and an unknown `rel` fails closed;
- 1280 x 720 goes side by side (`MIN_CHART`);
- star labels are cut to the canvas;
- the Alt Ctrl V fallback can be registered twice.

Section 5's sizes hold, except that the game gives 2560 x 1440 font scale 3 (ScreenResolution.calibrate).

## 9. The Atlas of the Daughter Worlds (decision 16 a, 2026-12-06)

- **What:** when the VIEWER'S TEAM has completed `PROJECT_HZ_LV_ATLAS` (batch LW), every star's card lists that
  star's planets as known on Earth in 2026, one line each: name - kind - confirmed / candidate (candidates in grey).
  A star label on the chart adds "(N planets)", N = confirmed ones, only where the longer label finds a free place
  (P5: 7 of 11 at 1024 x 768, 11 at 1600 px and up); otherwise the plain label stays. Rivals' and unknown powers'
  stars get the list too (facts about the star; nothing of the owner is added). Without the project the card and the
  labels are exactly as before (P1). The popup (Alt Ctrl V fallback) is unchanged.
- **Engine:** one call per drawing, `GC.getTeam(GC.getPlayer(iViewer).getTeam()).getProjectCount(e)` with
  `e = GC.getInfoTypeForString("PROJECT_HZ_LV_ATLAS")` (-1 = the project is not loaded: no Atlas, no call):
  `CyTeamInterface.cpp` 146 -> `CyTeam.cpp` 607 -> `CvTeam::getProjectCount`, `CvTeam.cpp` 4367 (`c2cbuild16`). Made
  in `_page` only, never while the tab is closed (P8); a failure is logged once and the page is drawn without the
  Atlas (P9).
- **Data:** `PLANETS` in the module (12 stars, 35 entries: 30 confirmed, 5 candidates; TRAPPIST-1 i dropped by the coordinator 2026-12-06). Sources: the Orbitbox
  tables / text of the star pages in `_work\web` (fetched 2026-12-06; hypothetical rows = candidate), the truth
  table (`R14\research\INTERSTELLAR_OPTIONS.md` 4, `anchors_interstellar.tsv`) and LK's reviewed lines
  (`staging\LK\_work\gen_lk.py` KNOWN_OVERRIDE, `review_LK.md`). Counts per star are asserted by `gen_lo.py`
  (`planet_faults`) to match those lines: Alpha Centauri 2 + 2 (Proxima d, b; Proxima c "a disputed signal" and the
  JWST giant near A as candidates - Bb disproven, not listed), Barnard's Star 4 (the 2018 "b" refuted, not listed),
  Epsilon Eridani 1, Ross 128 1, Teegarden's Star 3, Lalande 21185 2 + 1, Gliese 1061 3, Luyten's Star 2 + 2 (b the
  outer one, as LK's corrected line), Wolf 1061 3 (b, c, d plain Orbitbox rows, d seen again in the 2017
  re-analysis; LK says "reported", which this does not contradict), Gliese 1002 2, TRAPPIST-1 7 (TRAPPIST-1 i, a
  tentative 2025 JWST signal, dropped). Tau Ceti: no named planet (truth table: "should not name a planet"); its card says only
  candidates were proposed and none held beyond doubt. A star with an empty list says "No planet of this star,
  confirmed or candidate, was known on Earth in 2026"; a star the table lacks, "The Atlas has no entry" (P4).
- **Kinds** come from the (minimum) masses: smaller than Earth (Barnard's four - LK's wording),
  less than Earth's mass (Proxima d, TRAPPIST-1 d, e, h), about Earth's mass (0.8-1.4), a super-Earth (1.5-8),
  nine Earth masses or more (Lalande c, Luyten d, e), a giant planet, a disputed signal (Proxima c).
- **Texts:** 15 new keys through `gen_lo.py` (71 keys, 0 faults). Widget names unchanged; the clickable ones stay
  free of digits (P7). A 40-character planet name at 1024 x 768 gives an 80-character line, estimated 560 px in the
  614 px card (P6).
- **Look at (bench):** (a) after completing the Atlas in the bench game, open a stage-4 own card (Alpha Centauri) and
  TRAPPIST-1 at 1024 x 768: the card is then longer than its box - HzHistory's own Book body uses
  `addMultilineText` for long chapters in a fixed box (HzHistory.py 2572), but that the card SCROLLS is UNVERIFIED;
  (b) the "(N planets)" labels on the chart, legible and not on one another; (c) grey candidate lines readable on
  the panel.

## Patch 15.1 (decision 24 F2, F3, F4, 2026-12-06)

- **F2** (picture V12): with the Atlas, "Alpha Centauri (2 planets)" and "Wolf 1061 (3 planets)" jumped far from their
  stars. A label WITH the count is now placed only in the four places touching its star (`_placeLabel(..., bNear)`);
  if none is free, that star keeps its plain label. `LAST["labels"]` holds (star, box, point, with count).
- **F3** (V13, V12): cells were cut although there was room. The old estimate was 6.5 + 1.2 x scale px per character
  for every character. It is replaced by `_tw`, a per-character estimate for the real font of each list entry
  (ScreenResolution's lists), measured on the frames: about 6.0 px per letter at font 0 and 8.2 at font 2. Narrow
  characters, digits, capitals and spaces are weighted, bold is +10 per cent, and there is an 8 per cent margin.
  - The columns are sized from their texts (`_columns`): free width is shared out in the old proportions; when the
    table is too narrow, the widest columns give way.
  - The wide layout's chart is 40 instead of 42 per cent of the width.
  - `_fit` never leaves "of ." (no space before the dot).
- **F4** (V15): Rome's purple (114, 0, 124) was not lightened, because the old rule acted only when r + g + b < 0.9
  (it is 0.93). Now:
  - The owner text is mixed with white until its contrast on the panel (23, 31, 51) reaches 4.5. The purple becomes
    177, 115, 183 (contrast 4.7, hue 295 -> 294).
  - The line and dot keep the player's colour when its contrast on the plate is at least 3.0. Otherwise they take the
    colour info nearest in hue that reaches 3.0 (Rome: a magenta-like colour; addLineGFC takes only a ColorTypes).
  - That colour is found by a scan of `CyGlobalContext.getColorInfo(i)`, which answers None past the end
    (CyGlobalContext.cpp 428-431). The scan runs once per colour per session, only while the tab is drawn.
- **Tests** (`test_lo.py`): 76 -> 84, 0 failed; review suite 24 / 0. New checks:
  - Q1, Q2 (F2): label distance to its star with and without the Atlas at five sizes, plus Alpha Centauri and Wolf
    1061 at 1024.
  - Q3, Q3b, Q4 (F3): no cut where the width allows, including V13's own texts at 1920 and at 1024.
  - Q5-Q7 (F4): contrast and hue of the purple, the line colour, the cache.
- **Tests changed** to the new estimate:
  - B9: a black colour is now judged by contrast, not 127/127/127.
  - P5: at least 4 count labels per size, because of the near-only rule.
  - P6: a mixed-case 40-character name.
  - The checkers of both suites (`pageFaults`, `extents`) now measure with `VS._tw` and `LAST["cols"]`.
- The mirror `HZ\staging\LO` is NOT synced (tools' `sync_staging_r15.py`).
- **Look at (bench)**: the purple line and dot, the lightened "Roman", 1920 x 1080 cells whole, and the Atlas labels
  beside their stars at 1024 x 768.
