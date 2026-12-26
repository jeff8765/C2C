# Review of batch LO (the Voyages tab) - r15-rev-py, 2026-12-06

Scope: `Python\Contrib\HzVoyagesScreen.py`, its tests, `gen_lo.py`; method REVIEW_BRIEF_R15 "Python batches" plus
the coordinator's four points. Engine facts from `C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources` (read
only) and the live Python under `Assets\Python`. LV was not changed by this review.

## Results

| run | before | after |
|---|---|---|
| author `test_lo.py` (python24, against LV as fixed by the LV review) | 67 / 0 failed | 67 / 0 failed (names of clickable widgets updated in C1-C8, B13) |
| review `test_lo_review.py` (new, 24 checks) | - | 24 / 0 failed |
| `gen_lo.py --check` | 56 keys, 0 faults | 56 keys, 0 faults |

Point 1 (LO written against LV before its fixes): nothing broke. The `"seen"` key is never read by the tab; the
moved part of a reused slot shows with its old civilization's adjective (author B4); `"o"` stays a turn >= 1 in LV
(`max(1, iTurn)`), and the tab reads only the ledger's 0 / 1 `orphan` field.

Run: `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <LO>\_work\py_check\run_py24.ps1 -Script
<LO>\_work\py_check\wrap_lo_review.py -Dir <LO> -Out <LO>\_work\py_check\out_review_py24.txt`.

## Faults found and fixed (all in `HzVoyagesScreen.py`)

1. **Clicks on rows and star names were lost in the game (the tab's only interaction).** The exe cuts a widget
   name at its first digit (`szFunctionName` = the text before it, `iItemID` = the number: HzHistory.py 62,
   CvInfoScreen.py 1520-1523 `NAME + str(ID)`, city governor finding 2026-11-30), and HzHistory hands a registered
   tab only the name (`_hzExtraInput(self, name)`, HzHistory.py 2647). `HzLORow3` arrived as `HzLORow` and
   `voyagesInput` answered False. The fakes passed whole names, so the 67 tests could not see it. Fix: row and
   star widgets are now `HzLORow` / `HzLOStar` plus a letter code (`_code` / `_index`: A = 0 ... Z = 25, BA = 26).
   Checks R1-R4: every row and star clicked by its exe-cut name opens its card; no clickable widget has a digit.
2. **A ledger row without one of its keys broke the whole page.** For example, an own row without `star` (summary)
   or without `news` / `years` (card) brought up the "could not be drawn" notice. Fix: the card text and the
   summary are guarded (the chart and the table stay), the summary uses `.get`, and a card that cannot be built
   shows the star's name and the "cannot be read" line. R14: 16 keys, each removed from an own, a met and an
   unknown row, drawn with each card and with the summary, plus the popup.
3. **A leak.** The card of an unmet power's orphan ship said "Those who sent this ship are gone", which tells the
   end of a civilization the viewer never met. Now that line shows only for known owners (R8).
4. **Fail-open relation.** A row whose `rel` was missing or unexpected was treated as known: it showed `adj`, the
   stage name and the colour. Now only `own` / `team` / `met` are known (`KNOWN`); anything else shows as an
   unknown power with owner "?" (R15).
5. **1280 x 720.** The chart under the table was 306 px, and the star labels landed on one another (12 overlaps).
   A screen of 1200 px or more whose chart would be under `MIN_CHART` = 340 px now uses the side-by-side layout
   (537 px chart). The game gives 1024 x 768 and 1366 x 768 a 354 px chart, which stays (R10).
6. **A star label wider than the canvas** could leave the canvas through `_placeLabel`'s fallback. Labels are now
   cut to the canvas (R11, 40-character names).
7. **The Alt Ctrl V fallback** (used only without HzHistory's registry) had two problems. A second `register` with
   the same manager got BUG's "shortcut already assigned" error, and the old module's handler stayed bound.
   `_rebind` now replaces an older copy of `onHotKey` and leaves another module's handler alone (R20, R21;
   BugEventManager.py 267-283).
8. **A raw text key on a card.** A star from a later data file without a `TXT_KEY_HZ_LO_FACT_<STAR>` text showed
   the raw key; that line is now left out (R18).

## The points asked, proven

- **Pedia widget on a text label (the unverified point): PROVEN, kept.** `CvDLLWidgetData::parseHelp`
  (CvDLLWidgetData.cpp 508), `executeAction` (836) and `isLink` (1059) take only the widget data (type, data1,
  data2); the control kind never enters. `doPediaBuildingJump` calls `pediaJumpToBuilding(m_iData1)`. `setText`
  with a non-general widget is live practice: hover help in CvMainInterface.py 2399, 2872, 2982 and 3001
  (`WIDGET_HELP_*`), and a click action through the DLL in Pedia.py 410-411 (`WIDGET_PEDIA_BACK` / `FORWARD`).
  HzHistory uses `WIDGET_PEDIA_JUMP_TO_BUILDING, b, 1` on its own screen (2557-2562, 2619). A click on the cell
  also reaches `handleInput` as `HzLOGive`; `voyagesInput` answers False, so nothing is swallowed.
- **Screen calls**, each with a live use and the same number of arguments: `setText` / `setLabel` (11),
  `addMultilineText` (10), `addPanel` (11), `addDrawControl` with an image or `None` (HzDeepTime.py 2996,
  CvInfoScreen.py 456), `addLineGFC` (HzDeepTime.py 3016, CvForeignAdvisor.py 309). The widget types used are
  `WIDGET_GENERAL` and `WIDGET_PEDIA_JUMP_TO_BUILDING` only (R23, a scan of the source). The fake screen raises on
  a wrong argument count.
- **Reload / twice:** `registerTab` replaces by code (HzHistory.py 2361-2366). Across LV's BUG class built twice
  and a reload, there is one Voyages tab beside the World tab, holding the NEW module's functions, and one Book
  source (R19).
- **Nothing at import, nothing while closed:** importing makes no engine call. `GC = CyGlobalContext()` only
  builds the wrapper, as every C2C module does. The module has no event handler, and `register` makes one call
  (the tab label's text) (R22). A drawing costs about 610-700 fake calls and 293 chart lines with 12 ships; a click
  with its card about 735 (R24). That cost is paid only when the tab is opened or clicked.
- **What rivals see (plan A)** (R5-R9, 12 ships of 7 owners: the viewer, 2 met, a team mate, 3 never met, one
  of those with an orphan ship):
  - Met owners and the team mate show the star, the adjective in its colour, launch, arrival and the last stage
    announced. They never show the next word or what the colony gives (no pedia widget), even when that word is
    due.
  - Unmet owners show "an unknown power", grey, "under way N%" or "no word reaches us", and the arrival with "?".
    No adjective and no player colour of the three appear on the page, on any card, or in the popup.
  - The cards of rivals carry no stage timer ("turns from now") and no own-stage text.
  - Position on the chart: the dot sits at the share of the way covered. Launch and arrival are shown anyway, so
    the dot tells nothing more.
- **Break it:**
  - 10 screen sizes at the font scale the game really gives them. `ScreenResolution.calibrate`: width up to 1400
    → 0, to 1700 → 1, to 2500 → 2, above → 3. So 2560 x 1440 is scale **3**, which the author's tests never used
    (they draw it at 2).
  - Each size was drawn with the summary and with each of the 12 cards: 130 drawings. None had a negative or
    off-screen position, an estimated right or bottom edge past the screen, a chart label outside the canvas, or a
    negative layout box (R10).
  - Names of 40 characters (R11). Turn 0, with and without a ledger, and with no end turn known (R12, R13).
  - Missing keys (R14, R15). Unknown star Types (R16: a stored entry that LV leaves out; R17: a row in neither the
    data file nor the chart; R18: a 13th ship in the data file but not in the chart).

## Open points (not changed)

- A damaged stored record shows "No ship has left yet" until the next pulse sets it aside. LV's `_peek` answers
  None for it; the author accepted this in D2. Showing "cannot be read" instead would need an LV API change, which
  is not worth it for one turn.
- With star names of 40 characters, up to 9 labels are forced onto others at 1024 x 768. The twelve live names
  never are (A12, R10).
- A row whose star the data file does not know opens no card; the click redraws the page. This cannot happen with
  LV's ledger, which leaves such entries out (R16).
- The width estimate `_cw` (HzHistory's formula) is the only thing between a cell and its neighbour. The real fonts
  are the bench's to judge (list item 3).

## Bench list (what a person or the bench must look at)

1. In the real History screen, click a row and then a star label: the card opens; click again or use [Close] and it
   closes. This tests fault 1, which no fake can prove.
2. Hover a "Colony gives" cell: the building help appears. Click it: the Civilopedia opens on that marker. Back in
   the History screen, the Voyages tab is still there.
3. The look at 1024 x 768, 1280 x 720 (now side by side), 1366 x 768, 1920 x 1080 and 2560 x 1440 (font scale 3):
   - labels legible and not on one another;
   - cells cut where the real text is too wide, not before;
   - the caption and the card inside their panels.
4. In the bench game with an AI launch: a met rival's row and card, and an unmet one's, against the "What rivals
   see" rules above.
5. Python reload (or loading a second save) with the History screen open, then closed: one Voyages tab, and clicks
   still work.
6. Opening the tab with 12 ships causes no visible hitch, and nothing appears in a turn profile while the tab is
   closed.
7. The chart plate: drawn when batch LI's art define is installed, a plain canvas without it.
8. `PythonErr.log` has no `HzVoyagesScreen` line after opening the tab, clicking every row and star, and closing.
