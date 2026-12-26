# Batch DA - notes (round 8 "Crescendo": victories, HzCrescendo.py, Old Books 2)

Author `r8-python`, 2026-11-14. Stage 1 of `content\r8\PYTHON_SPEC_R8.md` section 7 is done; stage 2 waits for the
destiny batches (DV DG DC DK), DF and the final tech plan. `SRC` = `HZ\engine\c2c\Sources`.

## 1. Files

| file | what | state |
|---|---|---|
| `Modules\Horizons\Horizons_DA_CIV4VictoryInfo.xml` | VOYAGE, GARDEN, CONCORD, CHRONICLE in this fixed order; CHRONICLE + 3 cities at `CULTURELEVEL_MONUMENTAL` (the live Cultural victory's level) | final |
| `Modules\Horizons\Horizons_DA_CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml` | `EVENTTRIGGER_HZ_DA_PULSE` (+ inert `EVENT_HZ_DA_PULSE_1`), `EVENTTRIGGER_HZ_DA_OLD_BOOKS_2` (+ `EVENT_HZ_DA_OLD_BOOKS_2_1` / `_2`) | final |
| `XML\GameText\...\Horizons_DA_CIV4GameText.xml` | 20 keys: victories + pedia, pulse messages, Old Books 2 | final for stage 1 |
| `Python\Contrib\HzCrescendo.py` | the module | stage 1 complete, all parts coded and tested |
| `Python\Contrib\HzCrescendoData.py` | GENERATED tables (`_work\gen_da_data.py`) | DV / DC / DF tables stubbed |
| `Python\wrappers_DA.py` | 13 wrappers for `CvRandomEventInterface.py`, fenced `# horizons-crescendo begin/end` | final |
| `Python\patch_victory_screen_DA.md` | install checklist 15: a 23-line block for `CvVictoryScreen.py` (Mastery table): "Destinies" with each destiny (+ Dyson Swarm) "Fulfilled" / "n of m stations" and its stations, own team and the known best rival (`HzCrescendo.destinyRows`) | final |
| `Python\patch_hztapestry_DA.md` | install checklist 14: three fenced insertions into `HzTapestry.py`: round 7's Old Books offers only round 7's 141 technologies (`HzCrescendoData.R7_TECHS`), its pacer only ZA-ZC stories; unchanged behaviour if `HzCrescendoData` is missing | final |
| `_work\gen_da_data.py`, `gen_da.py`, `verify_da.py`, `py_check\test_da.py` (+ `run_py24.ps1` copy, `out_py24.txt`, `out_py3.txt`) | generators, checker, harness | |
| `art_DA.tsv` | header only: DA has no building, unit or visible event of its own (the pulse never shows; Old Books 2 is a plain popup like round 7's) | |

Not yet (stage 2): `Horizons_DA_CIV4NewConceptInfos.xml` ("The Five Destinies", two pages + hints) - it describes the
finished roads, so it is written once the destiny batches are staged.

Run order: `python _work\gen_da_data.py` (tables) -> `python _work\gen_da.py` (XML) -> `python _work\verify_da.py` ->
harness (`py_check\run_py24.ps1 -Script test_da.py -Dir <HZ> -Out out_py24.txt` from the 32-bit PowerShell, and
`python test_da.py <HZ> out_py3.txt`).

## 2. Engine facts behind the design (read in SRC)

* **The pulse hook is sound.** `CvPlayer::setTurnActive(true)` -> `doTurn()` (CvPlayer.cpp 12259-12277, alive players,
  elapsed turns > 0) -> `if (!isNPC()) doEvents()` (3844-3847) -> every trigger with weight -1 -> `trigger(e)` ->
  `initTriggeredData(e, true)` -> `PythonCanDo` (22641-22647, 21337-21343). So: once per game turn per player that is
  no NPC (barbarians and animals are NPCs; minor civilizations are NOT - the pulse skips them itself), at the START of
  the player's turn, for humans and AI alike; a marker granted then is counted by `CvGame::testVictory` at the end
  of the same game turn. Other callers of `initTriggeredData`: unit outcomes with their own trigger (CvOutcome.cpp
  1297-1367) and `CyPlayer.initTriggeredData` (debug / WorldBuilder) - the per-player "done this turn" memo makes a
  second call a no-op. A trigger whose PythonCanDo answers False never fires (21339-21343), so it is never marked
  fired and stays possible without `bRecurring` (`isEventTriggerPossible` 23066).
  **Limit:** `doEvents` returns at once under `GAMEOPTION_NO_EVENTS` (22617): in such a game no marker is granted.
  BUG event registration (ENDGAME 6, pattern 2) would avoid that but needs a core patch of `Config\init.xml`; I kept
  the pack's pattern because the Filters, the stories and the Old Books are events anyway. Coordinator: say if
  you want the BUG route instead.
* Granting: `CvCity::changeHasBuilding` -> `setHasBuilding(..., getGameTurnYear())` (CvCity.cpp 14251-14258) ->
  `setupBuilding` -> team / player counts (14361-14391). The build time is a game YEAR. `CyPlayer.getCapitalCity`
  returns None without a capital (CyPlayer.cpp 1537-1541). `CyPlayer.hasBuilding` loops every city (CvPlayer.cpp
  4833-4836) - I use `getBuildingCount` instead.
* Votes: `getSecretaryGeneral` answers with the building owner when the source has NO secretary vote (CvGame.cpp
  2871-2894) - the Speaker rule therefore also requires `canHaveSecretaryGeneral` (bound, CyGameInterface.cpp 43);
  `isVotePassed` = outcome YES for yes/no votes (5103-5112). The compiled CyGame bindings are in
  `CyGameInterface.cpp` (`CvPythonMiscLoader::CyGamePythonInterface` is not called, CvDLLPython.cpp 114).
* World Wonders as the engine counts them: world limit and not `bNoLimit` (CvCity.cpp 14391, CvGameCoreUtils.cpp
  339-342); `CyCity.getNumWorldWonders` keeps that count per city - used as a cheap pre-filter.
* AI event choice: the possible choice of highest value (CvPlayerAI.cpp 21157-21195): a choice the AI must never
  take gets a human-only `PythonCanDo` (as round 7's Old Books).

## 3. Where the specification and the source disagree - for the coordinator

1. **Great Filters: event history cannot be read later.** Python sees a chosen event only until it expires - three
   game turns after its trigger for a non-quest event (CvPlayer.cpp 22762-22767; `CyPlayer.getEventOccured` passes no
   "include expired", CyPlayer.cpp 1510-1513) - and `isTriggerFired` has no binding. Spec 3 ("state is read from the
   events themselves") is therefore impossible. Done instead (spec 0.2 allows it): every warning event and every
   trial choice calls `hzFilterRecord` (PythonCallback), which writes the game turn into ONE SdToolKit value
   `("Horizons", "crescendo")` (structure: section 8b); the offer is read from the ACCEPTED
   marker's build year (no storage). If SdToolKit is unusable the Filters simply do not advance (logged).
2. **ENDGAME 8b template**: `pCity.isNone()` does not exist on CyCity in this build (only `is None` works) - the
   template would raise. HzCrescendo never calls it; `verify_da.py` forbids it.
3. **Terraformed World Wonders: 17 live, not 16** (Callisto, Ceres, Europa, Ganymede, Jupiter, Luna, Mars, Mercury,
   Neptune, Oberon, Pluto, Saturn, Titan, Titania, Triton, Uranus, Venus). All 17 count; the rule "own 3" is unchanged.
4. **HzTapestry's prefix `TECH_HZ_` also catches round-8 technologies**, and its story pattern the ZD-ZG stories.
   Fixed by `Python\patch_hztapestry_DA.md` (install checklist 14; tested on the live file in python24.dll). Known
   consequence there: a round-7 technology needed only through a round-8 gap is offered by neither popup.
8. **Mastery games** (ENDGAME 10): `destinyReport` now reports the four destinies and the Dyson Swarm with
   "fulfilled" = `CyTeam.getVictoryCountdown(v) >= 0` (bound, CyTeamInterface.cpp 176), and the victory-screen block
   (`patch_victory_screen_DA.md`) shows them in the Mastery table. The marker grants are unaffected by Mastery.
5. Guide 5.2 says "legendary culture"; spec 1 says "the level the live Cultural victory uses" = `CULTURELEVEL_MONUMENTAL`
   (live CIV4VictoryInfo.xml). I followed the spec.
6. `hzCrescendoPrepared` is already used by batch ZF (3 events). The property IS readable (`CyCity.getProperties()` ->
   `CvProperties.getValueByProperty`, both bound, CvPythonCityLoader.cpp 411, CyPropertiesInterface.cpp 24), so the
   wrapper is provided with ZF's contract (2026-11-14): EventInfo PythonCanDo, `(eEvent, kTriggeredData)`, True iff
   the city `iCityId` of `ePlayer` has Preparedness >= 100 = the lower bound of YP's first good level "Watchful"
   (YP section 4: ">= 100 = any good level"; ZF asked for 100 because two of its stories are Medieval / Atomic),
   read from YP's level table by the generator; False without a city, without the property (YP left out), or on
   any error. The Filters' `prep>=n` alternative is live too (n from DF's table; mean of the five most populous
   cities; ignored without the property). Neither is verified in the game yet (probe P7).
7. `hz_validate.py` reports 6 errors "function not in CvRandomEventInterface.py nor added by a staged core-patch
   script": the wrappers are delivered as `Python\wrappers_DA.py` (my brief), and no `apply_core_patch_da.py` exists.
   The tools must append that block (round-7 style, after the TX block, before / after AY as `integrate` arranges).

## 4. What the other batches must do (please pass on)

* **DV**: the six seedship halls must be named `BUILDING_HZ_DEPARTURE_<STAR>` (the generator takes every staged
  `BUILDING_HZ_DEPARTURE_*`; it expects six).
* **DC**: exactly ONE `bSecretaryGeneral` vote of `DIPLOVOTE_HZ_SOL_ASSEMBLY` (First Speaker); every other vote of that
  source is taken as a Charter resolution (expected six; no `bVictory`). Without a secretary vote no Speaker is ever
  granted (the builder would otherwise be "head" by default).
* **DV DG DC DK**: each marker `iCost -1`, `bNeverCapture 1`, no `PrereqTech`, `VictoryThresholds` 1 for its victory, no
  `VictoryPrereq` on any building (verify_da checks all of it); at least one carrier per victory, else the tools must
  refuse to assemble DA (verify_da: BLOCKER).
* **DF**: `HZ\staging\DF\filters_DF.tsv`, tab-separated, header
  `k era warn_trigger trial_trigger warn_events ready_event price_event endure_event prepared`
  (era = `C2C_ERA_ATOMIC` ... `C2C_ERA_GALACTIC`, rows in era order; warn_events comma-separated; prepared =
  alternatives separated by `;`: `tech:<Type>`, `capstone:<THREAD>`, `building:<Type>>=<n>`, `prep>=<n>`).
  XML hooks: offer trigger `PythonCanDo hzFilterOffer`; its decline choice `PythonCanDo hzFilterCanDecline` (humans
  only - this is what makes every AI accept); its accept choice grants `BUILDING_HZ_FILTERS_ACCEPTED` in the capital
  (`bPickCity` + BuildingsRequired PALACE), decline grants `_DECLINED`; warnings `PythonCanDo hzFilterWarn`, trials
  `hzFilterTrial` (both `iWeight -1`, not recurring); EVERY warning event and EVERY trial choice
  `PythonCallback hzFilterRecord` (an event has one callback: if DF needs its own, tell me); "we were ready"
  `PythonCanDo hzFilterCanReady`; the price choice uses the engine's own `iGold` (greyed when unaffordable); endure
  has no condition.
* **ZD-ZG**: stories `PythonCanDo hzCrescendoStoryTurn`; Type `EVENTTRIGGER_HZ_Z[DEFG]_E<nn>_<NAME>`.
* **Tech plan**: destiny rows (threads DS DV DG DC DK DF, era STELLAR) are not in the plan yet; the generator flags
  them for the Stellar-era rule as soon as they appear. FA / FB rows are excluded from Old Books 2.

## 5. Tables (HzCrescendoData.py) and their sources

Stations and markers from guide 5.2 (19 stations, 9 markers); 20 round-8 capstones (guide 1.3) + 19 round-7
capstones derived from the live XML (the one NW per thread batch with PrereqAmountBuildings on its own buildings:
Textile Institute, Les Halles, Mathematical Laboratory, Royal Geographical Society, Clockmakers' Company, Trinity
House, Royal College of Surgeons, Musikverein, Inns of Court, Royal Exchange, Ecole des Ponts, Royal Agricultural
College, Freiberg Mining Academy, Stationers' Hall, Institut de France, Linnean Society, Institution of Electrical
Engineers, Lunar and Planetary Institute, British Interplanetary Society); 6 live halls (+6 DV: stub); 17 terraformed
WWs; 8 Martian terrains (map category MARTIAN, Green Mars included); Assembly votes (DC: stub); FILTERS (DF: stub);
R8_TECHS from the plan's round-8 rows (141 at the last run, FA / FB left out); `PREPARED_LEVEL` 300 (YP).
Every Type is resolved at run time through name tables built from the infos (never `getInfoTypeForString` for a
Type, so nothing reaches `Xml_MissingTypes.log`); a missing Type is skipped.

Marker rules exactly as spec 2.1, with these readings (mine): halls count once per different ship; Green Mars
needs ceil(Martian land / 4), at least 12, counted over plots the team owns (`CyPlot.getTeam`); Open Skies counts
living, non-NPC, non-minor teams; a lost marker (capital taken: `bNeverCapture`) is granted again while its condition
holds - Word of Landfall then counts from the new Fleet marker.

## 6. Tests (offline, `_work\py_check\test_da.py`)

135 checks, 0 failed, identical results in the game's python24.dll (Python 2.4.1) and Python 3.11. Sections 17
and 18 take the two patch files' blocks verbatim: the screen block runs against a fake table (rows, rival column,
nothing at all when HzCrescendo is missing); the HzTapestry patch is applied to the LIVE file's text, which then
offers only round 7's technologies and paces only ZA-ZC stories (and behaves as before without HzCrescendoData).
`verify_da.py` checks that every anchor occurs once in the live files and every block is fenced. Strict fakes
expose only the bound API (verify_da.py: every method name HzCrescendo calls is bound in the compiled sources).
Covered: pulse answer and memo; NPC / minor / dead skipped; every rule's thresholds and gates; grant once, in the
capital, messages to the team and news only to teams that met it; Landfall at 1 year a turn, 12 turns a year and
Snail (never early, at most 11 turns late); Green Mars incl. another map of the same size (cache rebuilt) and a map
without Mars; Speaker without a secretary vote; Charter to the head of the day; Wonders incl. a bNoLimit wonder;
eight missing Types; team without capital; an engine exception; story slots (8r+4, unique, malformed Types); Old Books
2 (gaps, Stellar rule, prerequisites held, humans first, silent grant in order); Filters (offer, gaps of 25, trial
after 10, record, left-behind eras, prepared alternatives incl. Preparedness, SdToolKit missing); selfCheck; the
wrappers' safe defaults.

**Cost** (worst case: 25 players, every gate open for every team, no condition met; 161 cities for player 0, 4,700
buildings with 1,300 World Wonders, 21,600 plots with 446 Martian): 116 engine calls per player per turn on average,
3,868 on the heaviest turn (scan turn), 35,329 on the first turn of a session (name tables + one map pass). At the
measured 1-2.5 microseconds per real engine call (WORLD Q8): **0.29 ms per player per turn, 9.7 ms heaviest turn,
about 90 ms once per session** - inside the budget (1 ms / 30 ms). In the player's real game (no destiny gate open
yet) the pulse costs about 25 calls per player per turn (nine marker counts, their gates, the player tests).

## 7. Probes wanted in the game (bench; ENDGAME section 9 as the base)

| id | do | look at |
|---|---|---|
| P1 (V1) | new game with DA + destiny batches | `GC.getNumVictoryInfos()` 15, the four at indices 11-14, `HzCrescendo.selfCheck()` == 0, PythonErr.log clean |
| P2 (V0+E1) | the player's save (copy), after the engine fix E1 | `isVictoryValid` of indices 10-14 True; first-turn pulse time, then a 10-turn autoplay: time per `hzCrescendoPulse` call (target < 1 ms), no grant expected |
| P3 (V2) | WorldBuilder / Python: give a team the Precursors + 4 halls | The Fleet Is Away appears in the capital next turn, message + news; Landfall after 40 x speed% turns; `destinyReport(p)` |
| P4 | Python: grant all stations but the finale, build the finale | victory at the end of that turn (and NOT before: no station alone wins) |
| P5 (D1/D3) | Sol Assembly built, elections | `getSecretaryGeneral(source)` = winner; Speaker / Charter granted; nothing granted before the first election |
| P6 | Green Mars: setTerrainType on Martian plots of a team | marker on the next turn % 5 == 0 once ceil(land/4) (min 12) are green and owned |
| P7 | a city with a Preparedness source, ZF prepared story | `pCity.getProperties().getValueByProperty(prop)` grows; the prepared choice shows from 100 |
| P8 | Filters chain under autoplay (an AI and the human seat) | AI accepts; warnings 25 turns apart, trials 10 after; `SdToolKit.sdGetGlobal("Horizons","crescendo")` survives save / load |
| P9 | Old Books 2 in the player's save (copy) | `booksReport()`; popup count; grant time with 161 cities |
| P10 | round-8 stories | no two stories on one turn (round 7 on multiples of 8, round 8 on 8r+4) |
| P11 (M1) | the player's save (copy, Mastery on), screen patch applied | victory screen, Mastery tab: "Destinies" block below the spaceship rows; a destiny met by Python grants shows "Fulfilled"; no PythonErr.log line |
| P12 | HzTapestry patch applied, a pre-round-7 test save | round 7's Old Books lists no round-8 technology; round 8's lists only round-8 ones |

## 8b. Stage 2 (2026-11-15)

**Data** (`_work\gen_da_data.py`, re-runnable by the assemble step; 0 problems at the last run): stations / markers
from the guide, checked against the staged DV DG DC DK buildings (every marker iCost -1, bNeverCapture, threshold 1);
12 Departure Halls (6 live AX + 6 DV); Assembly `VOTE_HZ_FIRST_SPEAKER` + six `VOTE_HZ_CHARTER_*` (DC); 12 Filters
from `staging\DF\filters_DF.tsv`; R8_TECHS = the plan's 175 round-8 technologies minus the six FA / FB founders =
169 (19 destiny Stellar ones only for a player in the Stellar era); R7_TECHS 141 (for the HzTapestry patch);
TRACKED = the 28 granted buildings of DS DV DG DC DK DF (9 markers, the Filters' two answers, 12 lessons, 5 Epilogue
rewards; not the halls); the Swarm: `BUILDING_DYSON_SWARM_COORDINATOR`, `EVENTTRIGGER_HZ_DS_EPILOGUE`, 5 turns.

**Rule a (grants follow the capital).** The record (`SdToolKit` "Horizons" / "crescendo", one value) holds per player
{civ Type, "g" granted Type -> turn first seen, "f" Filters turns, "swarm" turn}. Every pulse records what the player
owns of TRACKED and gives every recorded one it lost back to its current capital (silently; next turn if it has no
capital). A trial's lesson is recorded by `hzFilterRecord` at once (the event grants it before the callback). The
offer is asked again only if the record holds no answer; warnings count from the recorded answer turn. A slot taken
over by another civilization (other civilization Type) starts with an empty record.
**Rule b (teams).** A reached marker goes into the capital of every living team member that lacks it; a member that
joins later (or had no capital then) gets its copy on its next pulse. One announcement per team.
**The Swarm's Epilogue.** `hzSwarmEpilogue` (PythonCanDo for DS's Epilogue trigger): possible from 5 x speed / 100
turns after the pulse first saw the player own the Coordinator (Snail: 30); without the record, from its build year.
**PENDING (not mine to do yet):** `REVIEW_DS.md` does not exist; after it does, `staging\DS\_work\gen_ds.py` needs
`<PythonCanDo>hzSwarmEpilogue</PythonCanDo>` on `EVENTTRIGGER_HZ_DS_EPILOGUE` (the `key='EPILOGUE'` entry, line ~744),
and its texts that say the Epilogue comes "on the turn the Coordinator is completed" (lines ~471-477, 783-787, 833,
1060) must say "some years after". Until then the Epilogue shares the completion turn with round 1's event.
**Concept pages** `CONCEPT_HZ_DA_DESTINIES` "The Five Destinies" (links to the five destinies' own pages) and
`CONCEPT_HZ_DA_DESTINIES_2` "Destinies in Practice" (teams, lost capital, Mastery, the Great Filters, old games, No
Events); `hints_DA.json` (3 hints). Texts say "General Assembly of Sol" and "articles of the Charter" (DC).

**Tests:** 156 checks, 0 failed, identical in python24.dll and Python 3 (new: 2b rule a, 2c rule b, 19 offer record,
20 Epilogue timing at Normal / Snail / without SdToolKit). Worst-case cost now 0.41 ms per player per turn, 12.7 ms
heaviest turn (the tracked-building check adds 28 calls per player). verify_da: 0 ERROR, 0 BLOCKER;
validate_r8: 0 errors, 2 warnings (Chronicle culture level = decided; the screen-only key `..._DESTINIES`).

**Install** (for `r8-tools-int`):
* copy `Modules\Horizons\Horizons_DA_CIV4VictoryInfo.xml`, `..._CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml`,
  `..._CIV4NewConceptInfos.xml` -> `Assets\Modules\Horizons\`; `XML\GameText\Modules\Horizons\Horizons_DA_CIV4GameText.xml`
  -> same path under `Assets`; `Python\Contrib\HzCrescendo.py` + `HzCrescendoData.py` -> `Assets\Python\Contrib\`
  (re-run `_work\gen_da_data.py` and `_work\gen_da.py` first, after every destiny batch is final);
* append `Python\wrappers_DA.py` to `Assets\Python\EntryPoints\CvRandomEventInterface.py` (backup);
* patch `Assets\Python\Screens\CvVictoryScreen.py` per `Python\patch_victory_screen_DA.md` and
  `Assets\Python\Contrib\HzTapestry.py` per `Python\patch_hztapestry_DA.md` (backups; anchors checked by verify_da);
* `hints_DA.json` to the hint tool as the other batches' hints; never copy `_work\` or a `__pycache__`.

**Probes (add to section 7):** P13 rule a - WorldBuilder: remove a marker / a lesson from the capital, or move the
Palace and destroy the old capital: back in the new capital next turn; P14 rule b - a team game: both members own the
marker, the second can build the finale; P15 the Epilogue of the Swarm comes 5 x speed turns after round 1's
Coordinator event, never on the same turn; P16 `SdToolKit.sdGetGlobal("Horizons","crescendo")` survives save / load.

**Stage 2b (DA_STAGE2_NOTES 8-12, 2026-11-15).** Rule 8: a team gets at most ONE new marker per game turn (every
marker has its own chronicle popup); team copies count as that turn's grant; a given-back marker does not (its popup
fired already). A marker that is due but held back is tested again on the team's NEXT turn whatever its cadence
(session memory `_deferred`; after a reload it waits for its own cadence), so a delay is one turn, never five.
Rule 9: the pulse sends no world news (the text `..._MARKER_NEWS` is gone); the team's own players get one short
message. Rule 10 (finales `iConquestProb 0`): nothing to change - `destinyReport` counts what the team owns.
Rule 11: my screen patch adds rows only to the Mastery table and leaves the generic Diplomatic list alone, so the
General Assembly of Sol still appears there in a non-Mastery game (cosmetic, untouched). Rule 12: no DA text names
DK's renamed building. The DS Epilogue hook is taken over by the reviewer (`gen_da_data.py` prints a NOTE until
`EVENTTRIGGER_HZ_DS_EPILOGUE` names `hzSwarmEpilogue`). Tests: 158 checks (new: Speaker + Charter on one turn ->
Charter next turn; Crafts + Wonders due on one fifth turn -> turns 105 and 106).
**For the bench (rule 8):** in the player's save (copy), give the capital the Hall of the Ages (WorldBuilder): the
civilization already owns 20+ capstones and 30+ World Wonders, so on its next fifth turn the chronicle popup of The
Crafts Remembered comes ALONE, and The Wonders Kept follows on the very next turn (PythonDbg.log: "HzCrescendo:
BUILDING_HZ_CHRONICLE_CRAFTS granted ..." then "..._WONDERS granted ..." one turn apart); no second news line.

## 8. Revert

Delete the batch's files from `Assets\Modules\Horizons` (`Horizons_DA_*`), `Assets\XML\GameText\Modules\Horizons\
Horizons_DA_CIV4GameText.xml`, `Assets\Python\Contrib\HzCrescendo*.py`, and the fenced wrapper block. Caution: the
four victories are kept in saves by POSITION (spec 1); a save made with them loads afterwards with the switches of
later victories (none today) shifted - and the one stored value (`crescendo`) stays harmless in BugData.
