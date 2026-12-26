# UI_MAP_CHRONICLE - research for Act III "The Chronicle" (round 12 "Worldwright")

Author: research agent `r12-ui`, 2026-12-01. READ ONLY research: nothing under `Assets` was changed, the game was not
started. Paths: `<mod>` = the Caveman2Cosmos folder, `PY` = `<mod>\Assets\Python`, `SRC` =
`HorizonsDev\engine\c2c\Sources` (the source of the running DLL `rebuilt14`), `HZ` = `<mod>\HorizonsDev`.
Line numbers are those of the files on 2026-12-01. Scripts of this paper: `HZ\content\r12\research\_work_ui\`.

Status: complete (2026-12-01). Sections: 0 naming, A screens, B history the game holds, C storage and cost, D writing,
E testing, F what I would build, UNVERIFIED.

## 0. Naming - "Chronicle" and "Almanac" are both taken

- **"The Chronicle" is a round-8 destiny / victory**: `VICTORY_HZ_CHRONICLE` (`Assets\Modules\Horizons\Horizons_DA_CIV4VictoryInfo.xml`
  line 21, text "The Chronicle", `Horizons_DA_CIV4GameText.xml` line 28-29), concept `TXT_KEY_CONCEPT_HZ_DK_CHRONICLE` =
  "Destiny - The Chronicle", its road of four buildings (`Horizons_DK_CIV4BuildingInfos.xml`): Hall of the Ages
  (`BUILDING_HZ_CHRONICLE_HALL`), The Crafts Remembered (`..._CRAFTS`, twenty capstone National Wonders), The Wonders
  Kept (`..._WONDERS`, thirty World Wonders from nine eras), The Long Chronicle (`..._FINALE`, the World Wonder that
  ends the destiny). Victory text: "Keep the memory of humankind for deep time ... three cities at the culture level
  that the Cultural victory asks for". The stations are listed in `PY\Contrib\HzCrescendoData.py` line 19 and its
  victory-screen page (round 8 patch of `CvVictoryScreen.py`) already shows them. A screen called "The Chronicle"
  would be read as that destiny's screen.
- **"Almanac"**: round 8 batch `XA` is called "the Almanac" internally (`tools\integrate.py` line 190, `ROUND8_GUIDE.md`
  line 53: buildings and wonders for themes no thread owns) and the live game has the building "Almanac Office"
  (`BUILDING_HZ_ALMANAC_OFFICE`). Less serious (the batch name is never shown), but the word is in the pedia.
- "Annals" is taken too (`BUILDING_HZ_ANNALS_OFFICE`, round 8 batch CT, "Annals Office").

**Proposal** (the coordinator decides): the screen is called **"History"** on its button and in the hot-key hover, and
its title is written from the game: "A History of <civilization short description>" (e.g. "A History of America").
Its two parts are **the Book** (the history, one chapter per era) and **the Ledger** (where the player stands in the
pack's systems - the guide's "Almanac"). Internal: Python module `HzHistory.py`, screen id constant `HZ_HISTORY`.
If the coordinator prefers to keep "Chronicle", the round-8 destiny's texts would need rewording first (not
proposed). "Chronicle" is also used by batch EV ("the Sol Chronicle milestones", see B4).

## A. Screens in C2C - how to add ours with the least patching

### A1. How a screen exists and is opened

- A screen is a Python object with `interfaceScreen(...)` (draws), `handleInput(inputClass)`, `update(fDelta)`, and
  optionally `onClose()`, `back()`, `forward()`. It draws into `CyGInterfaceScreen("<name>", <int id>)`;
  `screen.showScreen(PopupStates.POPUPSTATE_IMMEDIATE, False)` opens it; ESC and a `WIDGET_CLOSE_SCREEN` widget close
  it (exe behaviour, seen in every screen of the mod, e.g. `PY\Screens\Forgetful.py` 75-79).
- The exe routes input by the screen id: `CvScreensInterface.handleInput` builds the `ScreenInput` and calls
  `screenMap[inputClass.ePythonFileEnum].handleInput` (`PY\EntryPoints\CvScreensInterface.py` 482-489); `update`
  (496-502) and `onClose` (504-508) go the same way. **`screenMap` is a plain dict that any module can extend at run
  time** - the mod itself does that: `CvEventManager.onKbdEvent` registers the event-trigger debug screen with
  `CvScreensInterface.screenMap[CvScreenEnums.EVENTTRIGGER_SCREEN] = EventTriggerScreen.EventTriggerScreen(...)`
  (`PY\CvEventManager.py` 473-474). So our screen needs NO edit of `CvScreensInterface.py`: `HzHistory` registers its
  own object under its own id when it is first shown.
- Ids (`PY\Screens\CvScreenEnums.py`): 0-40, 63-84, 99-102, 200, 1000 are taken. Proposal: `HZ_HISTORY = 120`, kept as a
  constant inside `HzHistory.py` (not added to CvScreenEnums - no core edit). UNVERIFIED that the exe accepts any int
  id: the mod uses ids up to 1000 (`DEBUG_SCREEN`), so 120 is inside the used range; the probe proves it.
- Simplest precedents: `PY\Screens\SimpleScreens\TimeKeeper.py` (a function that draws a full-screen table, no input
  handler at all, opened by Ctrl+F3 from `onKbdEvent` 414-417) and `PY\Screens\Forgetful.py` (an object in
  `screenMap`: dropdown + table, `back` / `forward` = mouse buttons 4 / 5 through `CvScreensInterface.handleBack`).
- Resolution: `import ScreenResolution as SR` -> `SR.x`, `SR.y` (filled from the ini or the profile at the first screen,
  `CvScreensInterface.toggleSetScreenOn` 22-40, `PY\DataStorage\ScreenResolution.py`); `SR.aFontList` / `SR.iFontScale`
  give the font sizes the mod uses per width (> 1700 px: `<font=4b>` ... `<font=1>`; 1401-1700: one step smaller;
  <= 1400: two steps smaller; `ScreenResolution.calibrate`).

### A2. Hot key and main-interface button in THIS mod

- **Hot keys** come from three places: the exe's controls (`Assets\XML\Units\CIV4ControlInfos.xml`: F1-F12, Ctrl+H =
  select healthy, Ctrl+Shift+H = Hall of Fame, ...), `CvEventManager.onKbdEvent` (Ctrl+F1 Forgetful, Ctrl+F2 game font,
  Ctrl+F3 TimeKeeper, Ctrl+F4-F7 only in debug mode; `PY\CvEventManager.py` 403-431), and BUG shortcuts
  (`<shortcut key="..." module=".." function=".."/>` in a config XML, `PY\BUG\InputUtil.py` 198-211 ->
  `BugEventManager.addShortcutHandler` 267-283, fired by `onShortcutHandler` on key down 383-393). Taken BUG shortcuts:
  Alt+Ctrl+O (BUG options), Ctrl+A (abandon city), Alt+Ctrl+R / Alt+M (reminder), Shift/Ctrl/Alt+X (strategy overlay).
  **Alt+Ctrl+H is free** in every XML hot key of the live mod (script check over `Assets\**\*.xml`: KB_H is used only
  without Alt+Ctrl - automate, builds, missions, Ctrl+H, Ctrl+Shift+H) and in the BUG and Python shortcuts.
  A module registers it from Python with `CvEventInterface.getEventManager().addShortcutHandler("Alt Ctrl H", fn)`.
- **Main-interface buttons**: the top-left row is built in `CvMainInterface.interfaceScreen` (`PY\Screens\
  CvMainInterface.py` 892-937: TurnLogBtn, VictoryAdvBtn, InfoAdvBtn, BuildListBtn0, OptionsBtnBUG0, ParallelMapsBtn,
  DebugBtn0, each `setImageButton` + `setStyle("Button_HUDSmall_Style")`, x += dx), shown / hidden only in
  `evalIFT` (1571-1800: show when `IFT == INTERFACE_SHOW` and not in the city screen, 1626-1655; hidden in the other
  three branches), hover text and click by widget name in `handleInput` (hover 5693-5711, click 6077-6088; the exe
  splits a trailing number off the name into `iItemID`, so "BuildListBtn0" arrives as NAME "BuildListBtn"). A click
  on a main-interface widget reaches only `CvMainInterface.handleInput`, so a button needs a patch of that file.
  Least patch: FOUR fenced blocks, exactly the city governor's kind (`HZ\governor\install_governor.py`: marked blocks
  `# CITYGOVERNOR-...-BEGIN/END`, anchor found exactly once or nothing is written, backup `<file>.pre-governor.bak`,
  `--undo` strips the blocks): (1) create the button after the DebugBtn0 lines (anchor `btn = "DebugBtn0"` block),
  (2) at the END of `evalIFT` (insert before `\tdef showParallelMapsScreenButton(self):`) one call
  `HzHistory.mainButton(screen, IFT, bCityScreen)` that shows it exactly when BuildListBtn0 is shown and hides it
  otherwise - one anchor instead of four hide lists, (3) hover (anchor `self.updateTooltip(screen, "Debug screen")`),
  (4) click (anchor `UP.showDebugScreen()`). Each block is `try: import HzHistory ... except: traceback`.
  The governor already owns four blocks in this file - the anchors are different lines.
- Alternative without any main-interface patch: hot key only, plus a line in the Civilopedia / guide pages telling the
  key. The coordinator decides; I recommend the button (players do not find hot keys).

### A3. How the pack owns Python today (the machinery to reuse)

- **Pack files** (`tools\integrate.py` 269-280 `PACK_FILES`): a module file installed by `install` without a backup and
  deleted by `uninstall` / `remove`, e.g. `Python/Contrib/HzGrandeur.py` and its generated table
  `HzGrandeurData.py` (batch LG). `HzHistory.py` + `HzHistoryData.py` are the same kind.
- **Core patches**: a batch delivers its changes to the mod's own Python as fenced insertions at unique anchors,
  applied by a script `check | apply | revert --root R` (`tools\apply_core_patch_da.py` 1-40: fences
  `# horizons-crescendo begin / end`, anchor must occur exactly once at the start of a line, backup
  `<file>.pre-horizons.bak` written once, revert removes exactly the inserted text, "all files or none", refuses while
  the game runs; round 11's payload `staging\LG\Python\patch_screens_LG.md` shows the `file` / `anchor` /
  `insert-after` format). Registered in `integrate.py` as `TOOL_PATCHES` / `PATCH_PAYLOAD` (285-296) or as a STAGED
  `_work\apply_core_patch_<b>.py` that runs in BATCHES order.
- **Precedents for screens**: round 8 inserted the "Destinies" rows into `CvVictoryScreen.py` before the anchor
  `# Score Totals` (`apply_core_patch_da.py` step 2); rounds 7 / 11 patched `Screens\Advisors\CvCivicsScreen.py` and
  `CvForeignAdvisor.py` (round 7: `CivicData = HzTapestry.CivicDisplay(CivicData)` and `civicColumns()`,
  `HzTapestry.py` 17-20; round 11: the column-step blocks, `patch_screens_LG.md` sections 1-2). The README's "Remove
  the pack" lists every patched file with its backup (`HZ\README.md` 13-33).
- **init.xml** (BUG's list of modules) already carries one pack line: `<init module="HorizonsBench"/>`
  (`Assets\Config\init.xml` 110-111, backup `init.xml.pre-horizons2.bak`, README 102). One more line,
  `<events module="HzHistory"/>`, makes BUG call `HzHistory.HzHistory(eventManager)` at start (`BugConfig.EventsHandler`
  479-491, the pattern of `WoodlandCycle.py` 10-16), where the module adds its event handlers and its shortcut - no
  edit of `CvEventManager.py` at all. (A fallback without init.xml: the round-8 / round-11 "pulse" trigger could
  register the handlers at its first call after a load, but then events between the load and the first pulse would be
  missed - not recommended.)

### A4. Widgets we can rely on (used by the live mod; counts over `PY\**\*.py`)

| need | call | live use |
|---|---|---|
| long text with its own scroll bar | `screen.addMultilineText(name, text, x, y, w, h, widget, d1, d2, 1<<0)` | 70 uses, e.g. `Pedia\PediaBuilding.py` 236 |
| scroll area for mixed content (text + pictures) | `addScrollPanel` + `attachMultilineText` / `attach...` | 59 / 5 |
| a picture (DDS) at any size | `addDDSGFC(name, path, x, y, w, h, widget, d1, d2)` | 68; the wonder splash draws the 720x480 paintings with it (`CvWonderMovieScreen.py` 104) |
| a wonder's painting | `GC.getBuildingInfo(b).getMovie()` = the path of its movie art define (`CvBuildingInfo.cpp` 918-922); `.dds` = a painting (the pack's), `.bik` / `.nif` = a movie (core wonders) - show the 64x64 button instead | `CvWonderMovieScreen.py` 20-52 |
| buttons / icons | `setImageButton` (230 uses), inline `<img=Art/...dds>` in any text (`CvMainInterface.py` 888) | |
| tables (sortable) | `addTableControlGFC` + `setTableText` | 101; `Forgetful.py` 96-109 |
| line chart | `addGraphWidget` / graph layers | 1 (`CvReplayScreen.py` 152) |
| tabs | no tab control is used; tabs are text widgets with their own names (the Info screen, Pedia) | |
| fonts / colours | `<font=0..4[b]>`, `<color=r,g,b,a>`, `TRNSLTR.getText("[COLOR_...]")`, `[ICON_BULLET]` | everywhere |

Widths: round 11's bench pictured screens at 1366x768, 1600x900, 1920x1080 (`content\r11\BENCH_R11.md` 280-305); the
visible width of a full-screen scroll panel is about `xRes - 29` (`patch_screens_LG.md` section 1, measured). A book
page laid out as two columns (picture + text) needs about 1,200 px: at 1366 the picture column must shrink (the
paintings scale - `addDDSGFC` takes any w / h; 360x240 = half size keeps the 3:2 ratio).

## B. What history a running game already holds

### B1. The replay record - kept from turn 0, in the save, readable from Python

- Storage: `CvGame::m_listReplayMessages`, a vector of `CvReplayMessage` (turn, type, player, plot x / y, wide text,
  colour; `SRC\CvReplayMessage.cpp` 4-12, 120-137). `CvGame::addReplayMessage` (`CvGame.cpp` 8086-8100) stamps the
  CURRENT game turn. Written with the game (`CvGame::write` 8650-8658: count + every message) and read back
  (`CvGame::read` 8413-8426); the list is cleared only by `reset` (787) and before reading (8414). Nothing trims it. So
  **a running game holds its replay record from turn 0**, as long as the game was never played with a DLL that did not
  save it (all C2C builds do).
- Python: `CyGame().getNumReplayMessages()`, `getReplayMessageTurn(i) / Type(i) / Player(i) / PlotX(i) / PlotY(i) /
  Color(i) / Text(i)` (`CyGameInterface.cpp` 243-250, `CyGame.cpp` 969-1006), and `addReplayMessage(type, player,
  wstring, x, y, color)` (258). Types (`CvEnums.h` 2779-2785): 0 `REPLAY_MESSAGE_MAJOR_EVENT`, 1
  `REPLAY_MESSAGE_CITY_FOUNDED`, 2 `REPLAY_MESSAGE_PLOT_OWNER_CHANGE`.
- The text is a FINISHED sentence in the language of the moment, with colour tags (e.g. `<leader name> has adopted the Language
  civic <color=102,229,255,255>Native Language</color>!`): we must parse it with patterns (fragile but workable, the
  texts are fixed `TXT_KEY_MISC_*`), or better re-derive the facts and use the text only as a fallback. There is no key
  and no info index in a message; the plot and the turn are exact.

**Every writer of the record** (all `addReplayMessage` calls; script `_work_ui\replay_scan.py`, list
`_work_ui\replay_calls_keys.txt`):

| source | what | player stamped | text key |
|---|---|---|---|
| `CvCity::doFoundMessage` (`CvCity.cpp` 13108-13115) | city founded (type 1) | owner | `TXT_KEY_MISC_CITY_IS_FOUNDED` |
| `CvCity::setupBuilding` (14522-14528) | a WORLD wonder completed (`isWorldWonder`: in C2C this includes the "Culture (Cree)" style culture wonders) | owner | `TXT_KEY_MISC_COMPLETES_WONDER` |
| `CvCity::liberate` (19197) | city liberated | | `TXT_KEY_MISC_CITY_LIBERATED` |
| `CvGame::setWinner` (4726), `showEndGameSequence` (8731) | victory, time spent | | `TXT_KEY_GAME_WON`, `..._TIME_SPENT` |
| `CvGame::setHolyCity` (5428) | religion founded (holy city) | | `TXT_KEY_MISC_REL_FOUNDED` |
| `CvGame::setHeadquarters` (5561) | corporation founded | HQ owner | `TXT_KEY_MISC_CORPORATION_FOUNDED` |
| `CvGame::read` (8490) | "Session N starts" at every load | active player | `TXT_KEY_MISC_RELOAD` |
| `CvPlayer::acquireCity` (2399) | city captured | | `TXT_KEY_MISC_CITY_CAPTURED_BY` |
| `CvPlayer::raze` (6007) | city razed | | `TXT_KEY_MISC_CITY_RAZED_BY` |
| `CvPlayer::changeGoldenAgeTurns` (9521) | golden age begins | | `TXT_KEY_MISC_PLAYER_GOLDEN_AGE_BEGINS` |
| `CvPlayer::setAlive` (11966) | civilization destroyed | | `TXT_KEY_MISC_CIV_DESTROYED` |
| `CvPlayer::setLastStateReligion` (12734) | state religion changed | | `TXT_KEY_MISC_PLAYER_CONVERT_RELIGION` |
| `CvPlayer::setCivics` (14539) | civic adopted (every change, every player) | | `TXT_KEY_MISC_PLAYER_ADOPTED_CIVIC` |
| `CvPlayer::createGreatPeople` (20639) | great person born (with his name and the city) | | `TXT_KEY_MISC_GP_BORN` |
| `CvPlayer::splitEmpire` (23439) | colony split off | | `TXT_KEY_MISC_EMPIRE_SPLIT` |
| `CvPlot::setOwner` (6284) | EVERY change of a plot's owner (type 2, no text) - the replay map | new owner | - |
| `CvPlot::setOwner` (6313) | city revolts and joins | | `TXT_KEY_MISC_CITY_REVOLTS_JOINS` |
| `CvTeam::addTeam` (547), `declareWar` (1520), `makePeace` (1750), `setDefensivePact` (3893), `setVassal` (4166, 4196) | permanent alliance, war, peace, pact, vassal / revolt | | `TXT_KEY_MISC_SOMEONE_DECLARES_WAR`, `..._MADE_PEACE`, ... |
| `CvTeam::changeProjectCount` (4488) | project completed | | `TXT_KEY_MISC_COMPLETES_PROJECT` |
| `CvTeam::resetVictoryProgress` (5035) | victory progress reset | | |
| `CvTeam::setHasTech` (5514-5518) | first to a technology - ONLY for techs with `iFirstFreeTechs > 0` (5482) | | `TXT_KEY_MISC_SOMEONE_FIRST_TO_TECH` |
| `CvTeam::testCircumnavigated` (5892) | circumnavigation | | |
| `CvUnit::init` (492) | a WORLD unit created (`isWorldUnit`) | | `TXT_KEY_MISC_SOMEONE_CREATED_UNIT` |
| `CvPlayer::applyEvent` (22107-22109) | random events - **commented out** by RevolutionDCM ("too crowded by late game") | - | - |
| Python: `HzGrandeur._announce` (`PY\Contrib\HzGrandeur.py` 342) | an Age of Glory proclaimed (round 11) | builder | `TXT_KEY_HZ_LG_AGE_PROCLAIMED` |
| Python: `Revolution\Gameready\BarbarianCiv.py` 229, 740; `Revolution.py` 5975 | barbarian civ / city state emerges, revolution | | |

**Not in the record**: random events and therefore every pack story, world race, saga, Great Filter trial and destiny
marker (they are events - the line is commented out); national wonders and ordinary buildings; technologies (except
the few "first to" ones); era changes; the HUMAN player's own cities - `CvPlayer::initCity` writes the founding
message only for AI players or in Advanced Start (`CvPlayer.cpp` 6500-6503); a human's message would come from
`CvCity::setName(..., bFound=true)` (13100-13103) after the naming popup, and in the player's game it never did (see
the measurement). Units other than world units; battles; anything of the pack's Python except the Ages of Glory.

**Measured in the player's NEWEST game** (a COPY of `Saves\single\<player> November 1, BC-8727.CivBeyondSwordSave`,
saved 2026-11-30 11:51, turn 1485, Snail, 16 civilizations + minors; read with `HZ\engine\savetools\c2csave.py`,
scripts `_work_ui\replay_in_save.py` and `replay_kinds.py`, output `_work_ui\replay_in_save.txt`):
1,183 messages for 1,485 turns: 883 plot-owner changes, 27 cities founded (all AI), 273 major events (civics 136,
wonders 36, peace 29, sessions 25, great people 20, revolts 6, religions 5, golden ages 4, city states 4, razed 2,
destroyed 2, new civilizations 2, first tech 1, captured 1). The player's own share: 259 plot changes, 32 wonders, 25
sessions, 18 civics, 5 great people, 5 religions, 2 golden ages, 1 first tech - **and no city founded**. The whole
record is 100 KB of tagged save elements, 17,209 characters of text. The game's script data (BugData) is 3,883 bytes.
- Extrapolation for a long game: the late game has more civilizations, wars and wonders; the round-8 Giant Sol game
  (turn 905, 51 teams) would be the worst case. A guess of 10,000-30,000 messages for a 1,500-turn late game, most of
  them plot-owner changes (UNVERIFIED - the old Giant save was not measured; the cheapest check is
  `replay_kinds.py` on a copy of it, 10 seconds).
- Reading cost: each call is one boost.python round trip into a vector index. Order of magnitude: about 1-2
  microseconds per call in C++, 5-20 microseconds per Python call with argument conversion (UNVERIFIED in this game;
  the bench can time it). Reading turn + type + player for 30,000 messages (90,000 calls) ~ 0.5-2 s, the text of the
  ~10 percent major events extra. So: read the record ONCE per session, lazily, at the first opening of the screen
  (or in slices), keep only the active player's lines and the world events in a Python list, and remember the index
  read up to; later openings read only the new tail. Never read it in a turn event.

### B2. Dates kept on the objects themselves (the best source for the player's OWN history)

- **Cities**: `CyCity.getGameTurnFounded()`, `getGameTurnAcquired()`, `getOriginalOwner()`, `getPreviousOwner()`,
  `getHighestPopulation()`, `isCapital()`, `isHolyCity()` (`SRC\CvPythonCityLoader.cpp` 77-221). `acquireCity` carries
  the founding turn and the original owner over to the new owner (`CvPlayer.cpp` 2567-2569). So every LIVING city
  tells when and by whom it was founded and when it became ours - this covers the human's own foundings that the
  replay lacks. Razed or lost cities are gone (only the replay line, if any, remains).
- **Every building in every city carries a date**: `CyCity.getBuildingOriginalTime(b)` and `getBuildingOriginalOwner(b)`
  (`CyCity.cpp` 1377-1385) read `BuiltBuildingData` of the building ledger (`CvCity.cpp` 24228-24281). The time is a
  **YEAR** (`getGameTurnYear()`, see `changeHasBuilding` 14254-14261 and the double-commerce test 12075-12076), not a
  turn; it is MIN_INT when the city lacks the building (24277-24280). Every route that adds a building stamps it - built,
  bought, granted by an event, free - and capture keeps the original builder and year (`CvPlayer.cpp` 2599). Turn from
  year: `CyGame.getTurnYear(iTurn)` is monotone, so a binary search over turns gives the first turn of that year (late
  game: several turns share a year - the year is what the book prints anyway).
  This makes national wonders, the pack's capstones, legacy sets, race trophies, saga crowns, Spirits of the Age,
  charters, destiny stations, Great Filter answers ... DATABLE as long as the building stands. No Python getter lists a
  city's buildings: the cheap path is `CyPlayer.getBuildingCount(b)` once per building type (a stored per-player
  count), then `hasBuilding` only in the player's cities for the few types it owns.
- **Era reconstruction** (no era-change turn is stored anywhere; `CvTeam.h` has no per-tech or per-era turn): the
  earliest year of any building whose prerequisite technology lies in era E, over all the player's cities, is a good
  lower bound for "the civilization had reached era E by year Y". With hundreds of buildings per city it is dense.
  Technology discovery turns are NOT stored (`CvTeam::setHasTech` keeps only a flag; the replay holds only the few
  "first to" techs with free techs) - the book cannot list "when did we learn X" for the past; it can from its own
  hook on.
- **Per-turn statistics of every player since turn 0**: `CyPlayer.getScoreHistory(t)`, `getEconomyHistory(t)`,
  `getIndustryHistory(t)`, `getAgricultureHistory(t)`, `getPowerHistory(t)`, `getCultureHistory(t)`,
  `getEspionageHistory(t)`, `getRevolutionStabilityHistory(t)` (`CvPythonPlayerLoader.cpp` 169-198), maps turn -> value
  filled each turn by `CvPlayer::recordHistory` (`CvPlayer.cpp` 3926-3935) and saved / loaded whole (19030-19069,
  20168-20182). Good for one line per era ("in this age the land fed four times as many") and for a small chart.
  Cost: one call per turn per series; 1,500 turns x 4 series = 6,000 calls - read once per session, sampled every N
  turns.
- **Golden ages**: only the replay line (start) and `getGoldenAgeTurns()` now. Great people: the replay line (name, kind,
  city) - complete since turn 0 for every player.
- **Wars**: the replay (declarations, peace, pacts, vassals); `CyTeam.AI_getAtWarCounter(t)` / `AI_getAtPeaceCounter(t)`
  only for the current state. No war score or battle is kept.
- **Religions / corporations**: `CyGame.getReligionGameTurnFounded(r)`, `getCorporationGameTurnFounded(c)`,
  `getHolyCity(r)` (`CyGameInterface.cpp` 191-212) - exact turns.
- **Autolog (BUG)**: writes a text log only when its "LoggingOn" option is on (`Assets\Config\Autolog.xml`, default
  False); the player's mod-root `Autolog` folder holds only `CityGovernor.log`. Not a source.

### B3. Events the player lived through - in the save, but Python sees only the last three turns

`CvPlayer::m_mapEventsOccured` maps each EventType to its latest `EventTriggeredData` (turn, trigger, city, plot,
other player, religion, building; `CyStructsInterface1.cpp` 79-93), written into the save (`CvPlayer.cpp` 20257-20266)
and set by `applyEvent` (21757) - stories, world races, saga chapters, Spirits of the Age, Great Filters, Old Books
... with their exact turn. BUT `CyPlayer.getEventOccured(e)` (`CyPlayer.cpp` 1510-1513) hides expired entries
(`CvPlayer::getEventOccured` 20667-20679, `bIncludeExpiredEvents` not passed), and a non-quest event expires two turns
after it fired (`checkExpireEvent` 22762-22767); the entry STAYS in the map with `m_bExpired` (expireEvent 22743), it is
only erased by a `ClearEventChance` or `resetEventOccured`. `isTriggerFired` has no Python binding at all (HzCrescendo.py
826 says the same). So: **the full event history of a running game exists in its save but is out of Python's reach -
a one-line engine binding brings it back** (section F6). Only the LATEST occurrence of each event type is kept (a
recurring event overwrites its entry). The count in the player's save could not be read (`_work_ui\events_in_save.py`:
the save reader loses the stream in the player section; UNVERIFIED).

### B4. What the pack's own Python records, and what can report "where the player stands"

Stored in the save (BugData / SdToolKit, mod id "Horizons"; nothing else of the pack writes into the save):
- `HzCrescendo` (round 8) `sdGetGlobal("Horizons", "crescendo")` = {player: {"civ": Type, "g": {granted marker Type:
  turn first seen}, "f": {filter k: [warning turn, trial turn]}, "swarm": turn}} (`HzCrescendo.py` 828-851): destiny
  markers and the Great Filters WITH TURNS.
- `HzGrandeur` (round 11) `sdGetGlobal("Horizons", "grandeur")` = {"p": {player: {"civ": Type, "ages": {capstone Type:
  turn proclaimed}}}, "pr": prospectors} (`HzGrandeur.py` 211-232): every Age of Glory with its turn (a capstone built
  before round 11 is "proclaimed" on the first pulse after the install, so its turn is the proclamation's, not the
  building's - the building's own year is in B2). Plus one replay line per Age (342).
- `HzAtlas` (129), `HzTapestry` (100), `HzFirmament` (115): session memory only, nothing in the save.

Standing (live state, cheap reads; the Type lists exist in the pack's generated tables or in the XML):

| system | how the game knows | read with |
|---|---|---|
| threads and capstones (rounds 7, 8, 11) | `BUILDING_HZ_CAPSTONE_<THREAD>` national wonders; list = `HzGrandeurData.CAPSTONES` (Type, thread name key, round) | `getBuildingCount`; year from B2; Age turn from "grandeur" |
| traditions | `PROMOTION_HZ_TRADITION_<THREAD>`, granted with the capstone (ROUND11_GUIDE 3.1) | follows the capstone |
| thread progress (techs owned of a thread) | no table in the game's Python; the thread membership is in the `content\r7`, `r8`, `r11` plans | a generated table (new) + `CyTeam.isHasTech` |
| destinies (round 8) | stations = buildings, `HzCrescendoData.DESTINIES` (key, victory, stations), `MARKERS` | `getBuildingCount`; turns from "crescendo" "g" |
| Great Filters | `HzCrescendoData` filter rows; record "f"; `BUILDING_HZ_FILTERS_ACCEPTED / DECLINED` | record + building |
| world races (round 5, SR) | 14 trophy buildings (`Horizons_SR_CIV4BuildingInfos.xml`), 42 global quest events | `getBuildingCount` (won); a trophy owned by anyone = race closed; the running race via `getEventOccured` (quests do not expire by time) |
| sagas (SA, SB) | chapter quests (18 quest events in SA) + crown / chapter buildings (12 in SA) | buildings; the running chapter via `getEventOccured` |
| Spirit of the Age (AA) | 30 buildings, one of three per era | `getBuildingCount` |
| legacy sets (round 1, HL) | 12 national wonders crowning three member wonders | buildings (members: the XML prerequisites) |
| charters (round 9, BG) | 8 habitat charter lines of buildings | buildings |
| ladder civics (language ladder, round 11) | civic rungs | `CyPlayer.isCivic` / `getCivics(option)` |
| victories (round 8) | `VICTORY_HZ_*` | `CvVictoryScreen` already draws them (round 8 page) |
| Earthworks (round 12, Act I) | whatever Act I adds (improvements / features on plots) | Act I must keep a count or a list - see section C |

Also note: "Chronicle" is used once more - batch EV's 35 space-age events are "the Sol Chronicle milestones"
(`PRIMER_R11.md` 407). One more reason not to call the screen "The Chronicle".

## C. Storage and cost

### C1. What must be stored at all

Most of the book is DERIVED at opening time and never stored: the replay record (B1), city founding / acquisition
turns (B2), building years (B2), statistics (B2), religion / corporation turns, the pack's own two records (B4). The
record of our own only has to keep what the game forgets:
- technologies with their turn and "first in the world" (`CyGame.countKnownTechNumTeams(t) == 1` at the moment the
  `techAcquired` event arrives; `CyGameInterface.cpp` 53) - the game keeps no discovery turn;
- era changes of the player (turn of each new `getCurrentEra()`);
- the human's own city foundings with the city's name (the replay lacks them, B1; a city later lost or razed takes
  its founding turn with it) and the player's lost / razed cities;
- wonders and national wonders the player built (a building later lost, obsoleted or replaced loses its year);
- events the player chose (stories, races, sagas, spirits, filters) - only until an engine build exposes expired
  events (B3, F6); and the round-12 Earthworks (Act I must report each finished work: a call
  `HzHistory.note(kind, player, turn, x, y, Type)` from its own Python, or the book scans the map - Act I decides);
- golden-age END turns (the replay has only the start; the `endGoldenAge` event exists, `CvDllPythonEvents.cpp`).
One entry = a small tuple `(turn, kind, a, b, c)` with ints and at most one short Type string; no texts (texts are
written at reading time). A 1,500-turn game of one civilization: a few hundred techs, ~12 eras, 35-160 cities, a few
hundred wonders and national wonders, some hundred events -> about 1,000-3,000 entries.

### C2. Where it lives and what it costs at save time

- BugData (the game's script data, `CyGame.setScriptData`) through its own child table, e.g.
  `BugData.getTable("HzHistory")` (not inside `sdGetGlobal("Horizons", ...)`: that shared "Global" table would be
  re-pickled with the round-8 / round-11 records at every change). BugData pickles a dirty child table with protocol 0
  and then the whole root dict again (`PY\BUG\BugData.py` 223, 242; `_handleOnPreSaveEvent` -> `BugData.save()`,
  `BugEventManager.py` 325-330); only dirty tables are re-pickled, but the root string is rebuilt at every save that
  follows any change. The engine stores the result as one std::string in the game section (`CvGame::write`
  `WRAPPER_WRITE_STRING(... m_szScriptData)`, `CvGame.cpp` 8583; read 8291) - not inside rebuilt10's packed player /
  team / map parts, so it goes through the exe's zlib like the rest of the game section.
- **Measured under the game's own python24.dll** (`_work_ui\pickle_cost_py24.py`, run with
  `staging\BA\_work\py_check\run_py24.ps1`; output `_work_ui\pickle_cost_py24.txt`; tuples as above, BugData's two
  protocol-0 layers):

  | entries | child pickle | root string | dumps (both layers) | loads |
  |---|---|---|---|---|
  | 500 | 27 KB | 33 KB | 1.0 ms | 1.1 ms |
  | 2,000 | 111 KB | 126 KB | 3.8 ms | 5.0 ms |
  | 5,000 | 281 KB | 314 KB | 11.3 ms | 10.8 ms |
  | 20,000 | 1.15 MB | 1.27 MB | 49.8 ms | 43.5 ms |

  (A protocol-2 child wrapped in protocol 0 is NOT smaller - the binary string gets escaped - so protocol 0 stays.)
  So 3,000 entries add about 0.2 MB of script data (text pickle, compresses well) and well under 10 ms to a save that
  takes about 1.3 s (rebuilt10, `save-compaction` notes). The player's current script data is 3.9 KB (B1 measurement).
  Rule for the build: no texts, no per-turn rows, Type strings interned through a small index table, a hard cap
  (e.g. 20,000 entries, oldest minor kinds dropped first) so that a 5,000-turn game cannot grow without bound.
- In memory: the session cache of the book (parsed replay lines, the derived chapters) is a few MB at most; it is
  built lazily when the screen opens and can be dropped on close (memory is tight in the Giant Sol game).

### C3. Hooks and what they cost per turn

Hooks through BUG (`<events module="HzHistory"/>` -> `eventManager.addEventHandler(...)`), each with an early exit
`if iPlayer != the record's player: return` (the active human; hot seat: every human):

| event (args) | what is noted | calls per turn |
|---|---|---|
| `techAcquired` (tech, team, player, bAnnounce) | tech + first-in-world | every tech of every team; early exit on team |
| `buildingBuilt` (city, building) | world / national wonders, pack buildings of interest (set lookup) | every building of every player |
| `cityBuilt`, `cityAcquired`, `cityRazed`, `cityLost` | our cities | few |
| `greatPersonBorn`, `goldenAge`, `endGoldenAge`, `religionFounded`, `corporationFounded`, `projectBuilt`, `changeWar`, `vassalState`, `victory` | our moments | few |
| `BeginPlayerTurn` (turn, player) | era change (`getCurrentEra`), and - only without the engine binding - a scan of the events chosen in the last two turns | one per player |

Measured context (bench `HZ\bench\out\r11t_a2_l\bench.log`, 30 turns, 14 civilizations, an early game; the hook
`PY\Contrib\HorizonsBench.py` 110-148 times every handler): `buildingBuilt` 124 calls in 30 turns cost
`CvEventManager.onBuildingBuilt` 5 ms in total; `cityBuilt` 21 calls; `greatPersonBorn` 11; the costliest Python
handler of all was `EventSigns.onPlotRevealed` (23,533 calls, 0.79 s). A handler with an early exit costs a few
microseconds; even 3,000 building completions per turn in a 160-city, 50-player late game would cost about 5-10 ms
per turn (an estimate, UNVERIFIED - the bench's PY lines will show it). The scan of the events chosen (2,369
`EventInfo`s, counted in `Assets\**\*EventInfos.xml`) would cost about 10-20 ms every second turn for the human only
(UNVERIFIED) - the engine binding removes it. Nothing heavy runs in a turn: the replay and the cities are read when
the book opens.

## D. Writing - records into prose (Python 2.4)

- Language rules: Python 2.4 (no conditional expressions, no `with`, no `any()` / `all()`, no `str.format`; as the
  pack's headers say, e.g. `HzCrescendo.py` 36). Texts: ASCII only; translations are not needed, so templates can be
  Python strings (unicode where a name comes from the game: `CyTranslator().getText(key, ())` returns unicode, a
  building's `getDescription()` too). Text keys are only worth it for the fixed screen labels; for the prose a
  template table in `HzHistoryData.py` is easier to review and to test offline.
- Dates: `CyGameTextMgr().getTimeStr(iTurn, False)` (`CyGameTextMgrInterface.cpp` 14) is the game's own date of a
  turn (calendar and speed applied); `getDateStr(turn, False, calendar, startYear, speed)` (15) for other settings;
  a building's year (B2) is printed with the game's BC / AD keys (`TXT_KEY_TIME_BC` / `TXT_KEY_TIME_AD`,
  `CvGameTextMgr.cpp` 23230-23240). `CyGame.getTurnYear(t)` maps a turn to its year for grouping.
- Not a log: (1) group by ERA (the chapters; era turns from C1 or, for the past, the reconstruction in B2), inside an
  era by REIGN of N turns (N = era length / 4, at least 10 turns: "In the first years of the Classical age ..."),
  (2) one sentence per KIND per reign that aggregates ("Four cities were founded on the eastern coast: A, B, C and D."
  - "Between 820 BC and 610 BC the scholars of the realm mastered Iron Working, Mathematics and Philosophy, the last
  of them before any other people."), (3) templates per kind with 3-4 variants chosen by a hash of (turn, kind) so
  the same game always reads the same, (4) a short era summary from the statistics ("The realm grew from 6 to 19
  cities; its harvests tripled."), (5) a highlight box per chapter for the one or two biggest moments (a World Wonder
  with its painting, a capstone, a race won, a destiny station), (6) the leader is named by the civilization
  ("the Americans", `getCivilizationAdjective` / `getCivilizationShortDescription`) - never by the player's handle that
  the replay texts carry.
- Replay lines: the facts are re-derived where possible (the wonder from the plot's city and `TXT_KEY_MISC_COMPLETES_
  WONDER` pattern, war / peace by the two names), and only the remainder is quoted as written, with its colour tags
  stripped (`<color=...>` / `</color>`).
- Long text: `addMultilineText` scrolls by itself (70 uses in the live screens); a chapter of a 1,500-turn game may
  run to 5-15 KB of text. One chapter per page keeps each widget small; whether a single 50-KB multiline widget stays
  fast is UNVERIFIED (the probe tests a long one).

## E. Testing

- Opening and photographing: the bench's scenario API (`HZ\bench\SHOTS.md` 152-175, `bench\shotlib.py`) queues
  `do(fn, args)`, `wait(s)`, `shot(name)`; round 11's picture run opened the tech chooser, civics screen and Foreign
  Advisor exactly so (`HZ\bench\scenarios\grandeur_pictures.py` 236-272: `call(..., CvScreensInterface.
  showForeignAdvisorScreen, [-1])`, close with `getScreen().hideScreen()`), at 1366x768, 1600x900 and 1920x1080
  (`content\r11\BENCH_R11.md` 280-305; `screenwidth=` / `screenheight=` of `bench.py run`). Our scenario calls
  `HzHistory.show()`, then `HzHistory.screen().showPage(k)` for each page, `shot()` per page, and closes it. Pictures
  need a declared picture session (rules: game window behind the player's, foreground only for the shots).
- A loaded COPY of the player's newest save is the real test of "filled from turn 0" (the scenario loads it with
  `ctl:loadfile`, memory `strata-bench-findings`), plus a new game run 50 turns under autoplay for the hooks.
- Offline (no game): the module's pure parts (replay-line parsing, grouping into eras / reigns, the templates, the
  record's compaction and its pickle round trip) run under the game's own python24.dll with the governor's harness
  (`HZ\governor\test_governor.py` header: fake engine classes that have ONLY the methods the module may call;
  runner `HZ\staging\BA\_work\py_check\run_py24.ps1` in the 32-bit PowerShell; the game's standard library must be
  put on `sys.path` - `...\Civilization IV Beyond the Sword\Assets\Python\System`, else `cPickle` fails to import, as
  this paper's own measurement found). Test data: the real replay lines of the player's save, exported by
  `_work_ui\replay_in_save.py`, as fixtures.

## F. What I would build

### F1. Files

| file | kind | content | lines (estimate) |
|---|---|---|---|
| `Assets\Python\Contrib\HzHistory.py` | pack file (`PACK_FILES`, a new Python batch of round 12, e.g. code `HY`) | class `HzHistory(eventManager)` (BUG `<events>` entry: handlers + shortcut), the record (C1), the derivation (replay, cities, buildings, statistics, pack records), the prose, the screen object | 1,300-1,700 |
| `Assets\Python\Contrib\HzHistoryData.py` | pack file, GENERATED (`staging\HY\_work\gen_hy.py`, like `HzGrandeurData.py`) | prose templates per kind, replay-line patterns, the Ledger's tables: capstones per thread with the thread's tech list (from the round 7 / 8 / 11 plans), destinies + stations, races (trigger, trophy), sagas (chapters, crown), spirits per era, legacy sets with members, charters, ladder civics, Earthworks Types | 400-800 (generated) |
| `staging\HY\_work\gen_hy.py` | tools side | writes HzHistoryData.py from the live XML + plans | 300-400 |
| `staging\HY\_work\apply_core_patch_hy.py` + payload `patch_hy.md` | tools side, the `apply_core_patch_da.py` pattern | `Assets\Config\init.xml`: one fenced line `<events module="HzHistory"/>`; `Screens\CvMainInterface.py`: four fenced blocks (A2) | 250 (copying the DA / LG script) |
| `staging\HY\_work\py_check\test_hy.py` | offline test under python24.dll | fake engine, real replay fixtures, record round trip, prose snapshots | 500-700 |
| bench scenario `bench\scenarios\history_pictures.py` | test | opens every page at three widths on a copy of the player's save and on a new game | 150 |

No new XML, no new art beyond one 64x64 button (a book; the pack's button pipeline) - unless the coordinator wants
chapter vignettes (era pictures exist in the core: `GC.getEraInfo(e)` has no picture of its own in C2C - UNVERIFIED;
the wonder paintings are enough).

### F2. Pages (wireframe at 1600x900; 1366 shrinks the picture column, 1920 widens the text)

```
+--------------------------------------------------------------------------------------------------+
| A HISTORY OF AMERICA                                             [Book] [Ledger]           [Exit] |
+-------------------+------------------------------------------------------------------------------+
| CHAPTERS          |  III. THE CLASSICAL AGE   (1200 BC - AD 400, turns 312-498)                  |
|  I   Prehistory   |  +--------------------------+  In the first years of the age the realm grew    |
|  II  Ancient      |  |  painting of the age's   |  from six to nine cities: Boston, Salem and ...  |
| >III Classical    |  |  greatest wonder 360x240 |  The scholars mastered Iron Working and        |
|  IV  Medieval     |  |  (addDDSGFC)             |  Philosophy - the last before any other people. |
|  ...              |  +--------------------------+  ...                                            |
|  (only eras       |  The Parthenon, raised in Athens, 640 BC                                       |
|   reached)        |  ---------------------------------------------------------------------------  |
|                   |  (scrolling multiline text: reigns of N turns, one paragraph each, then the   |
| THE WORLD         |   world's events seen by us: wars declared on us, peace, the races won by      |
|  wars, peace,     |   others, religions founded)                                                   |
|  rivals' wonders  |  ---------------------------------------------------------------------------  |
|                   |  The age in numbers: cities 6 -> 19, harvest x3, culture x5 (sparkline)        |
+-------------------+------------------------------------------------------------------------------+
| < previous chapter                                                        next chapter >        |
+--------------------------------------------------------------------------------------------------+

LEDGER (one scroll panel of sections, each a table: icon | name | state | when)
  Threads and capstones   69 capstones of rounds 7, 8, 11 (HzGrandeurData.CAPSTONES): built (year) /
                          techs of the thread owned x of y / tradition
  Ages of Glory           proclaimed (turn)
  Destinies               five roads: stations reached (turn), next station's condition
  Great Filters           warnings and trials met, answers
  World races             14: won by us (year) / won by <civ> / open / not yet opened
  Sagas                   chapters done, the running chapter (quest), crowns
  Spirit of the Age       one row per era: the spirit chosen
  Legacy sets             12: members owned x / 3, crown built
  Charters                8 habitat charters: rung reached
  Ladders                 language ladder rung (current civic), other ladders
  Earthworks (round 12)   works dug / built, by kind
```

Click targets: a wonder name or picture opens its Pedia page (`CvScreensInterface.pediaJumpToBuilding([b])`); a
city name centres the map on the city after the screen closes (`CyInterface().lookAtCityOffset(id)`); a Ledger row
opens the Pedia of its Type.

### F3. Data model (BugData child table "HzHistory", see C2)

```
{"v": 1,
 "p": {player: {"civ": civilization Type,             # a slot taken over by another civ starts afresh (as HzGrandeur)
                "from": turn the record began,         # the install turn in a running game: before it, derived only
                "ev": [(turn, kind, a, b, c), ...],     # kinds: TECH, TECH_FIRST, ERA, CITY_FOUNDED, CITY_LOST,
                                                       #  CITY_RAZED, WONDER, NATIONAL, PACK, EVENT, GOLDEN_END,
                                                       #  EARTHWORK ...; a/b/c = info index (remapped by Type on
                                                       #  load through "types"), city id, x*10000+y
                "types": [Type, ...]}}}                 # index -> Type, so that XML changes between installs are safe
```
Session cache (not saved): the parsed replay up to index n, the derived chapters, the Ledger state; rebuilt when the
screen opens if the game turn or the replay length changed.

### F4. Hooks

BUG handlers only (no `CvEventManager.py` edit): `techAcquired`, `buildingBuilt`, `cityBuilt`, `cityAcquired`,
`cityRazed`, `cityLost`, `goldenAge`, `endGoldenAge`, `greatPersonBorn` (only to tag our own; the replay has the
name), `BeginPlayerTurn` (era change; event scan only without the engine binding), `OnLoad` / `GameStart` (drop the
session cache), plus `addShortcutHandler("Alt Ctrl H", show)`. Every handler: early exit for other players, its own
try / except with a first-failure log line, as the pack's modules do (`HzCrescendo.py` 32-34, 112-136).

### F5. What must be proven first (the cheapest game probe)

ONE bench scenario on a COPY of the player's newest save (no install, nothing under `Assets` changes - a scenario
file runs inside the game, `SHOTS.md` 142-175), about 150 lines:
1. read the whole replay (count; turn / type / player of every line; texts of the type-0 / type-1 lines) and time it;
2. `getBuildingCount` over every building type, then `hasBuilding` + `getBuildingOriginalTime` for the owned ones in
   every city of the player; time it; print the reconstructed era years;
3. register a screen object in `CvScreensInterface.screenMap[120]`, open it, draw a 50-KB `addMultilineText` and one
   pack painting with `addDDSGFC` at 360x240, a 64x64 button; picture it at 1366 / 1600 / 1920; close it with ESC
   (does `onClose` arrive for a screenMap entry added at run time?);
4. write 3,000 synthetic entries into a BugData child table and save to a FRESH file name; time the save against
   one without the table;
5. (if `addShortcutHandler` can be exercised by the harness) the hot key; else it is checked by hand later.
Pass = the replay and the building pass each under ~1 s on the player's save, the screen draws and closes cleanly at
all three widths, the save grows by < 0.5 s.

### F6. What an engine build (rebuilt15, Act I) could add cheaply

| binding | why | size |
|---|---|---|
| `CyPlayer.getEventOccuredTurn(iEvent)` -> the turn of the player's latest occurrence INCLUDING expired ones, or -1 (`m_mapEventsOccured` already holds it, `CvPlayer.cpp` 20667-20679) | **the whole story / race / saga / spirit / filter history of the running game from turn 0** - the biggest gap Python has | ~10 lines + 1 `.def` |
| `CyPlayer.isTriggerFired(iTrigger)` (`CvPlayer::isTriggerFired` 20681-20684 exists, no binding) | which stories a player has had at all | 1 `.def` + wrapper |
| `CyCity.getBuildingYears()` -> python list of (building, year) from `m_buildingLedger` | one call per city instead of thousands of `hasBuilding` calls | ~15 lines |
| `CyGame.getReplayMessagesFrom(i, iPlayer)` -> list of (turn, type, player, x, y, text) | one call instead of 7 per message | ~20 lines |
| (optional, save format) per-team tech discovery turn | not recoverable for the past anyway; the Python hook covers the future | skip |

None of them changes the save format; all are read-only.

### F7. Size and risk

About 2,000 lines of game Python + 1,000 lines of tools / tests; 4 small fenced blocks in `CvMainInterface.py` and
one line in `init.xml`; no XML except the button's art define and three or four screen texts. Risks: (1) the human's
own early history is THIN where only the replay speaks (no founding lines, no techs) - cities still standing and
their buildings fill most of it; (2) the replay texts are parsed by pattern (language: English only); (3) a large
multiline text may be slow (probe step 3); (4) the main-interface patch shares the file with the governor (different
anchors; both scripts must strip only their own fences).

## UNVERIFIED

- The exe accepts a screen id of 120 and routes its input / `onClose` to a `screenMap` entry added at run time (the
  mod does the registration for the event-trigger screen, but that screen's close path was not read).
- Alt+Ctrl+H reaches Python (the exe might use the combination itself; no XML assigns it).
- Reading cost of the replay and of the building ledger in the real game (only estimated: microseconds per call).
- Replay size of a long late game (the old Giant Sol save, turn 905, was not measured; the current game: 1,183
  messages at turn 1,485).
- How many events the player's save holds in `m_mapEventsOccured` (the save reader lost sync in the player section).
- Whether a 50-KB `addMultilineText` stays responsive; how paintings scaled to 360x240 look.
- Hook cost in a 160-city late game (estimated 5-10 ms per turn at most).
- That `CvEraInfo` has no picture usable as a chapter vignette in C2C.
- The human's founding replay line: `initCity` writes it only for AI players (`CvPlayer.cpp` 6500-6503), and the
  measured save holds none for the human, but why `setName(..., bFound=true)` never wrote it (the naming popup path
  in C2C's Python) was not traced.
