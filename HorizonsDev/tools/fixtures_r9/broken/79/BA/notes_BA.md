# Batch BA (round 9 "Firmament") - the Lodes survey: round 9's resources of open space in a running game

The round's only Python. It implements `staging\BR\prospectors_BR.md` (binding; decisions 11, 17, 20 of
`content\r9\DECISIONS_R9.md`): a one-time question that places batch BR's 14 map resources of open space in a game
begun before round 9, the first copy of each near an existing orbital city, and the same first-copy guarantee inside
round 7's Prospectors (`HzTapestry._doProspect`) when THEIR question places the resources. Written 2026-11-16.

## 1. Files

| file | what |
|---|---|
| `Python\Contrib\HzFirmament.py` | the module (pack file, installed as `Assets\Python\Contrib\HzFirmament.py`); its `LODES` block is written by the generator |
| `Python\wrappers_BA.py` | payload: 4 wrappers for `EntryPoints\CvRandomEventInterface.py` (`hzFirmamentCanSurvey / CanSend / DoSurvey / SurveyHelp`), one fenced block `# horizons-firmament begin / end` |
| `Python\patch_hztapestry_BA.md` | payload: 2 insertions into round 7's `Contrib\HzTapestry.py` (anchor / insert-before / insert-after blocks in round 8's DA format) |
| `_work\apply_core_patch_ba.py` | the core-patch script (check / apply / revert `--root R` `--payload DIR`), round 8's `tools\apply_core_patch_da.py` with BA's payload, fence and one ordering rule (2.3); also `patch_text()` for gather |
| `Modules\Horizons\Horizons_BA_CIV4EventTriggerInfos.xml` | `EVENTTRIGGER_HZ_LODES_SURVEY` (bGlobal 1, bRecurring 0, iWeight -1, iPercentGamesActive 100, PythonCanDo - exactly round 7's Prospectors flags), `EventArt` |
| `Modules\Horizons\Horizons_BA_CIV4EventInfos.xml` | `EVENT_HZ_LODES_SURVEY_1` (callback, canDo, help), `_2` (help only; no condition, no effect) |
| `XML\GameText\Modules\Horizons\Horizons_BA_CIV4GameText.xml` | 10 keys (prospectors_BR.md 3.4) |
| `art_BA.tsv` | one `event` picture: `hz_ba_lodes_survey` |
| `_work\gen_ba.py` | generator: reads BR's bonus XML (file order) -> `LODES`, the XML, texts, art row, `py_check\fixture_ba.py` |
| `_work\verify_ba.py` | checker (8 sections, below) |
| `_work\py_check\test_ba.py`, `run_py24.ps1`, `fixture_ba.py`, `out_py24.txt`, `out_py3.txt` | offline test and its two runs |

Commands: `python _work\gen_ba.py`; `python -B _work\verify_ba.py`; the test:
`C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File _work\py_check\run_py24.ps1 -Script <abs>\test_ba.py -Dir <HZ> -Out <abs>\out_py24.txt`
and `python -B _work\py_check\test_ba.py <HZ> <abs>\out_py3.txt`.

## 2. For the install (r9-tools-int) - what `tools\integrate.py` / `assemble.py` must do with BA

1. `integrate.BATCHES` += `'BA'`, **after `'TX'` and `'DA'`** (core-patch scripts run in BATCHES order; BA patches
   HzTapestry.py after TX's script has rewritten it and DA's has patched it). Any place among the round-9 codes is fine.
2. `PACK_FILES['Python/Contrib/HzFirmament.py'] = 'BA'` (gather copies it; install copies it without a backup;
   uninstall / `remove BA` delete it).
3. `PATCH_PAYLOAD['BA'] = ('wrappers_BA.py', 'patch_hztapestry_BA.md')` (gather copies them to `final\patches\BA`;
   without this entry gather stops: "staging/BA/Python/wrappers_BA.py is not registered in PACK_FILES").
4. The core-patch script is STAGED (`staging\BA\_work\apply_core_patch_ba.py`, takes `--root`): `patch_scripts()` finds
   it generically - check before the install, apply after the files, revert on `remove BA`. **Do not also register it
   in `TOOL_PATCHES`** (it would run twice; harmless but noisy). If you prefer it in `tools\` like DA's, move it and
   register it there instead (it computes `HZ` from its own folder: adjust `HZ = ...` to `os.path.dirname(HERE)`).
5. gather, right after the DA block that patches `final\Assets\Python\Contrib\HzTapestry.py` (integrate.py
   725-737), the same for BA:
   ```python
   if 'BA' in gathered and os.path.isfile(tap):
       sys.dont_write_bytecode = True
       sys.path.insert(0, os.path.join(S, 'staging', 'BA', '_work'))
       import apply_core_patch_ba as BAP
       data = BAP.patch_text(BAP.TAPESTRY, open(tap, 'rb').read(), os.path.join(pdir, 'BA'))   # ValueError = stop
       open(tap, 'wb').write(data)
   ```
   (BA's anchors occur once in TX's staged copy too, so this also works when DA is not gathered.) Then the install's
   byte-for-byte check of HzTapestry.py holds: verify_ba section 7 proves "install result = TX staged + DA patch_text
   + BA patch_text".
6. Wrapper order in `CvRandomEventInterface.py`: BA's script inserts its block **after DA's block** (before the rest
   of the trailing run), so the file ends "original, DA, BA, TX, AY". DA's own script inserts before the whole
   trailing run (BA's block included) and therefore finds its block exactly where it is: both stay "applied" on every
   later install, in either order (proved: two passes AY TX DA BA on the originals change no byte the second time; BA
   then DA then BA again stays "applied").
7. `remove BA`: the script's revert takes both HzTapestry insertions and the wrappers out (byte-exact: verify_ba
   section 7 compares with the state before BA); HzFirmament.py goes as a pack file. Saves: BA adds no Type that a
   save stores except the trigger / events (event Types are remapped by name; a removed trigger is dropped -
   UNVERIFIED for this mod's save code, the same situation as round 7's TX triggers). Resources placed stay as BR's.
8. Dependencies: BA needs TX (it places with round 7's functions; without `HzTapestry.py` the question is never asked
   and nothing is logged) and BR (without BR's bonuses `LODES` matches nothing: never asked). `remove TX` while BA stays
   leaves the survey inert - refusing that combination is your choice. BR without BA: a running game gets BR's
   resources only through round 7's pending question (without the guarantee) or the engine's trickle.
9. Validator: `content\r9\tools_wip\validate_r9.py staging\BA` accepts the batch although BA is not in
   `hz_r9.BATCHES`: "files: 3 (EventInfo x1, EventTriggerInfo x1, TEXT x1) ... ERRORS: 0 WARNINGS: 0". It also said
   "the installed Horizons module is newer than hz_refs_r9_installed.json: run python build_refs_r9.py" - not mine to
   run. It does not check Python hooks; verify_ba section 3 / 7 does (the four hooks are exactly what BA's script adds,
   none exists in the live file). Add BA to the validator's list (kind "python") if you want it named there.
10. Art: one event picture `Art/Event_Images/Horizons/hz_ba_lodes_survey.dds` (256x256); unpainted -> the stand-in of
   `pack --standins`.

## 3. What the code does (and where it departs from the letter of the spec)

* **Gate** (`canSurvey`): human (or `setTestMode(True)`), not WorldBuilder; the 14 found in the engine's map-resource
  list; at least two thirds have no copy (one stored count each); round 7's module importable; **round 7 first**:
  while round 7's gate holds (`HzTapestry._missing()` at least two thirds of `_newMapBonuses()`), the first turn in
  which round 9 sees it is a wait turn (remembered in the session); a later turn asks. Network game: True without a
  scan. Else one scan (round 7's `_scanFor` with the missing list), kept for the turn; "no ground" kept for the session.
* **Callback** (`doSurvey`): one scan for the 14; per resource in LODES order: `_target` (the engine's count - drawn
  FIRST, see below), the first copy (`firstCopy`) if the resource has no copy, `iCount -= getNumBonuses` (the first
  copy and any trickle copy count), `_placeBonus` for the rest (round 7's rules, spacing kept from the first copy because
  `_placeBonus` closes the range around every copy in `bonusAt`); then the report.
* **First copy** (`firstCopy`): orbital city = a living player's city (barbarians / NPCs included) whose plot terrain
  is cislunar, inner, outer, transneptunian space or the orbit ring. Eligible = its radius holds a scan candidate that
  is still free. City drawn with `getSorenRandNum("HzFirmament city")`; plot drawn ("HzFirmament plot") from the first
  non-empty of 8 tiers: unimproved owned (featureless, then feature), unimproved other (same), improved owned, improved
  other. City plots never (the scan leaves them out). No eligible city -> None, uniform placement only.
* **Departures, each deliberate:**
  1. *Work radius.* `CvCity::getNumCityPlots` (CvCity.cpp 19539-19575) has **no Python binding** (no `.def` in
     `CvPythonCityLoader.cpp`). Python cannot read the O'Neill override either (`m_iWorkableRadiusOverride`, set by
     `iWorkableRadius` - all 69 live uses are 3 - CvCity.cpp 4972-4975). Rule used: 21 plots (radius 2); 9 when the
     city has no culture level or `GAMEOPTION_EXP_LARGER_CITIES` is on (radius then unknown); widened to 37 (or 21) when
     the city WORKS a plot of that ring (`city.isWorkingPlot(city.getCityIndexPlot(i))` - the binding takes a CyPlot,
     see section 7; `CvCity::canWork` refuses index >= getNumCityPlots, 1741-1752). So the chosen plot is always inside
     the radius `hasRawVicinityBonus` reads. A megacity works every plot, so the O'Neill radius is seen. If that test
     raises anyway, the city keeps the smaller, certain radius and still counts (logged once as "work radius"). Corner:
     `verifyWorkingPlots` (1817-1824) only walks i < getNumCityPlots, so a city that LOST its radius-3 building may keep
     stale ring-3 flags (UNVERIFIED whether anything clears them).
  2. *Order of the count.* The engine count (`_target`, map RNG) is drawn before the first copy in both paths (round
     7's insertion point is after `wanted[iBonus] = iCount`); the first copy is placed before the uniform copies, as
     3.5 says. Drawing it first keeps the first copy's plot in the eligible count (the engine counts before placing).
  3. *Report lines.* One line per resource: "<resource> found near <city>" (pointing at the first copy) when the team
     has revealed the first copy's plot AND the city's plot; otherwise "<resource>: <n> found" (pointing at a revealed
     copy, else no pointer) - so no foreign city's name leaks from unrevealed space. Resources whose reveal technology
     the team lacks get no line (round 7's rule).
  4. *Choice 2's help*: "The question will not come again. Worked plots of open space can still turn up such finds
     over the years." (true: `CvPlot::doBonusDiscovery`, decision 20).
  5. *Robustness*: a city whose engine calls fail is left out (logged once), the others count; round 7's module missing
     -> no question, nothing logged; `firstCopy` returns None on any failure and round 7 goes on.
* **Network games**: the wait turn is session memory. Every machine evaluates the trigger in the same order from the
  same load, so the memory should evolve identically - UNVERIFIED (no network test; the player plays alone).

## 4. What is proven offline

`_work\verify_ba.py` -> `BA CHECK: 0 problem(s), 8 checks passed`:
XML flags = round 7's; names new (live XML + every staged batch, 1371 files) and texts clean; hooks = the 4 wrappers,
none live; `LODES` = BR's 14 in file order (MISC, no latitude / cluster); Python 2.4 screen + every called method bound
in the engine source (63 names); anchors once in TX staged / installed / TX+DA, no BA block inside a DA block, DA still
"applied"; **install sandbox** (scratch copy of the mod's Python from the `.pre-horizons.bak` originals, pack files
copied, AY TX DA BA applied twice): second pass changes no byte, checks "applied", wrappers end DA BA TX AY, BA adds
exactly the 4 hooks, HzTapestry.py = TX + DA + BA (gather chain), revert BA = state before BA byte for byte, a scratch
without HzTapestry.py is "absent" and fine; both test runs clean.

`_work\py_check\test_ba.py` - **run in the game's own python24.dll (Python 2.4.1) AND in Python 3.11: "RESULT: 0
checks failed" in both** (`out_py24.txt`, `out_py3.txt`). Fake engine with only bound methods (any other attribute
fails the run), the INSTALLED HzTapestry.py with and without the BA patch, BR's real 14 resources (fixture), 17 fake
round-7 resources, live-like space resources, a 60x40 Sol-like map (orbit ring, cislunar, inner, outer, TNO bands;
asteroid / Oort / ring features; a Halley-like no-bonus feature; Luna and Mars bodies), cities of a human, an AI, a dead
player and the barbarians (5 orbital, one on Luna, one on Mars, one on Earth). Covered:
* the gate: AI never (2 engine calls), WorldBuilder, test switches, network without scan, the two-thirds line (10 of
  14 present: no; 4 present: yes), help texts, no random number outside callbacks;
* **every row of the case table**: A (round 7's resources stand: round 7 silent, round 9 asks once, places, never
  again over 12 turns and a reload); B (round 7 pending: round 9 waits, round 7's choice 1 places all 31 and every BR
  resource reachable by a habitat gets a copy inside a habitat's radius; round 9 never asks); B2 (round 7 declined: round
  9 asks the next turn, places only its 14); B3 (reload after declining: one more wait turn; an earlier game loaded in
  the same session waits too); C (declined long ago: waits one turn, asks once); D (HzTapestry or HzFirmament missing:
  no question, wrappers return defaults);
* **the guarantee**: tier order proved for all 8 tiers; never a city plot; the copy is the first list entry and counts
  against the engine count (every resource ends with exactly its count); a resource with a trickle copy gets no first
  copy and the spacing holds from it; radius 20 / 36 / 8 / 20 / 8 by the rules of 3.1; ring-3 ground used only with
  the O'Neill radius; Luna / Mars / Earth cities never count; barbarian habitats count; dead players' cities do not;
  over 40 seeds the first Lagrange Point went to each of the two eligible habitats and nowhere else; spacing (own range
  + world size) between all copies, the first included; only the four named random draws, all inside callbacks;
* round 7 patched but without HzFirmament.py = unpatched round 7, plot for plot; without the guarantee 12 of the
  reachable resources would have landed outside every habitat's radius on this map (the test discriminates);
* **exception-free** with no orbital city, with no eligible plot (Earth-only map: no question, "no ground" remembered,
  choice 1 greyed, a forced callback places nothing and reports "found nothing"), with an engine failure in every city
  (round 7 still places all 31; logged once; each habitat tried once) or in one city (the others still get copies);
* the report: summary first, one line per visible resource, pointers only to revealed plots, nothing to an AI chooser;
* **cost** on a 180x120 map (21,600 plots, 200 orbital cities): the question's turn 125,840 engine calls (one scan),
  the callback 129,344 - at 2.5 microseconds per real call about 0.32 s each (round 8 measured the 17-resource scan of
  the player's 21,600 plots at 0.31 s); every later turn 19 calls for the human, 2 for an AI.

Not provable offline: real engine behaviour of `canHaveBonus` on the player's map, the popup itself, the building
appearing the next turn, saves - the game tests below.

## 5. Game tests for the bench (prospectors_BR.md P1-P7, plus three) - each with its pass line

Tools: `import HzFirmament as F; F.setTestMode(True)` makes the active player count as human under the unattended
harness (the AI then takes choice 1; `F.setTestMode(True, 2)` forces choice 2). `F.surveyReport()` lists per resource
(Type, copies, eligible plots, unimproved / improved candidates, orbital cities that reach one) without changing
anything; `F.surveyLog[-1]` = (turn, player, finds, kinds, {Type: copies}, seconds, {Type: wanted}, {Type: (x, y) of
the first copy}); the callback prints one `HzFirmament: the Lodes survey - ...` line. Remember (memory note
tapestry-bench-findings): after the install C2C's "recalculate modifiers?" popup comes first and blocks later popups.

| id | test | pass |
|---|---|---|
| P1 | the player's save, first turn after the install | `EVENTTRIGGER_HZ_LODES_SURVEY` comes once, to the human (with the switch: the active player); `F.canSurvey` is False for every AI and in WorldBuilder; it does not come again in the next 10 turns |
| P2 | choice 1 in the player's save | every resource with eligible plots placed; 24-38 finds in all (prospectors_BR.md 2); `surveyLog[-1][7]` names a first copy for every resource whose `surveyReport()` row showed an orbital city (last column > 0), each inside that city's radius, unimproved and owned where the radius had such a plot; no copy on a city plot; PythonErr.log has no `HzFirmament` line |
| P3 | timing | the callback's printed seconds under 1.5; the question's turn (one scan) not longer than 0.6 s above a turn without it |
| P4 | a game where round 7's question is pending (a save from before round 7) | round 7's question comes alone (round 9's not in that turn); its choice 1 places TR's 17 and BR's 14, every BR resource with an orbital city in reach has one copy inside such a city's radius; round 9's question never comes (10 turns). Same save, choice 2: round 9's question comes the next turn |
| P5 | save and reload after P2 | the same resources on the same plots (`surveyLog` positions re-read with `CyMap().plot(x, y).getBonusType(-1)`) |
| P6 | the turn after P2 | each city that received a first copy on an OWNED plot offers that resource's building (`canConstruct`), not necessarily in the placement turn |
| P7 | autoplay 50 turns after P2 | `CyMap().getNumBonuses` per BR resource logged every 10 turns; trickle within the estimate of prospectors_BR.md 4; no habitat improvement replaced outside resource plots |
| P8 | the install itself | `apply_core_patch_ba.py check` on the game: both files "applied"; `CvRandomEventInterface.py` holds the 4 `hzFirmament*` functions, its blocks end crescendo, firmament, tapestry, atlas |
| P9 | a new Sol map (Duel) with round 9 | the question never comes (BR placed by the engine); one canSurvey per human turn costs only stored counts |
| P10 | `remove BA` on a test stage | hooks and HzTapestry insertions gone (check: nothing to revert), HzFirmament.py gone, the game loads |

## 7. Fix of 2026-11-16 (bench Stage 4: "39 finds ... 0 of them near a habitat")

**The fault.** `_cityPlots` called `city.isWorkingPlot(i)` with a city-plot INDEX. The Python binding is
`CyCity::isWorkingPlot(const CyPlot& kPlot)` (`CyCity.h` 391, `CyCity.cpp` 1512-1515 -> `CvCity::isWorkingPlot(const
CvPlot*)`, CvCity.cpp 14135-14140: False for a plot outside the city's 37-plot cross); only the loader's help string
(`CvPythonCityLoader.cpp` 336, "bool (iIndex)") says index. In the game every orbital city raised boost's
ArgumentError, `_orbitalCities` left every city out, and the guarantee did nothing (in both paths: round 9's survey and
round 7's patched Prospectors).

**Why the offline test passed.** The fake `City.isWorkingPlot` accepted anything and looked it up in a set of indices,
so the wrong argument kind was invisible; the fakes checked method NAMES against the bindings, never argument KINDS.

**Changed.**
* `HzFirmament.py`: new `_worksRing(city, first, last)` = `pPlot = city.getCityIndexPlot(i)` (`CyCity.cpp` 100-107:
  a new CyPlot, None where `plotCity` falls off the map; indices used are 9-36, inside the engine's 0-36 bounds), then
  `pPlot is not None and city.isWorkingPlot(pPlot)`. The radius test is in its own try: on failure the city keeps the
  smaller certain radius and still counts (logged "work radius"); a failure before it still leaves only that city out
  ("orbital city"). `_log` now writes the exception: `HzFirmament: <where> failed (<type>: <text>) - safe default
  used; ...`.
* `test_ba.py`: every fake engine method checks its argument kinds against the real wrapper declaration and raises
  TypeError (recorded in SIGERR) like boost.python; `City.isWorkingPlot` takes only a fake CyPlot and answers by the
  plot's offset from the city; new `City.getCityIndexPlot`; `GameOptionTypes` values are enum objects (not ints), as
  `CyGame.isOption(GameOptionTypes)` requires. New checks: the fake refuses an index (the game's fault reproduced), a
  failing radius test keeps the habitats in (first copies still placed), a city failing earlier is left out, every
  habitat failing -> no first copy but all 31 placed, the log line carries the exception text, SIGERR empty.
* `verify_ba.py` section 5: every call `.name(...)` in HzFirmament.py, the wrappers and the patch insertions is matched
  to its C++ member through the loaders' `.def("name", &CyClass::member)` and that member's declaration in `CyClass.h`:
  the argument count must fit, and no index-like argument (`i`, `iX...`, a number, `len(...)`) may go where a CyPlot /
  CyCity / CyUnit is declared. Self-test: with the old line put back it reports "HzFirmament.py: .isWorkingPlot(i)
  passes an index where CyCity::isWorkingPlot (const CyPlot& kPlot) wants an object".

**Calls checked against the engine's wrapper declarations** (`engine\c2c\Sources`; all now argument-checked in the
fakes): CyGlobalContext `getGame()`, `getMap()`, `getPlayer(int)`, `getTeam(int)`, `getMAX_PLAYERS()`,
`getNumMapBonuses()`, `getMapBonus(int)`, `getBonusInfo(int)`, `getBonusClassInfo(int)` (NULL for class 0),
`getNumTerrainInfos()`, `getTerrainInfo(int)`, `getNumEventInfos()`, `getEventInfo(int)`, `getDefineINT(const char*)`,
`getInfoTypeForString(const char*)`; CyGame `getActivePlayer()`, `getGameTurn()`, `GetWorldBuilderMode()`,
`isNetworkMultiPlayer()`, `isOption(GameOptionTypes)`, `getSorenRandNum(int, const char*)`, `countCivPlayersAlive()`;
CyMap `plots()`, `numPlots()`, `getGridWidth()`, `getGridHeight()`, `isWrapX()`, `isWrapY()`, `getWorldSize()`,
`getNumBonuses(int)`, `getNumBonusesOnLand(int)`, `plot(int, int)`; CyPlayer `isHuman()`, `isAlive()`, `getTeam()`,
`cities()`; CyTeam `isHasTech(int)`; CyCity `getX()`, `getY()`, `getCultureLevel()`, `getName()`,
`getCityIndexPlot(int)`, **`isWorkingPlot(const CyPlot&)`**; CyPlot `getTerrainType()`, `getFeatureType()`,
`getImprovementType()`, `getOwner()`, `isCity()`, `isWater()`, `getArea()`, `getBonusType(int team)`,
`setBonusType(int)`, `canHaveBonus(int, bool)`, `isRevealed(int, bool)`; CvBonusInfo `isTerrain(int)`,
`isFeatureTerrain(int)` and the argument-less getters; CyTranslator `getText(key, tuple)`; `CvUtil.sendMessage` (Python,
signature as in `Assets\Python\CvUtil.py` 216). No other call of BA was wrong (verify_ba: 81 calls fit their
declarations). The HzTapestry patch itself makes no engine call (it calls `HzFirmament.firstCopy`).

**Bench, to re-run** (`bench\FIRMAMENT_TESTS.md` Stage 4): **S4R72S** (round 9's survey in the player's save - P1 / P2:
pass = "the Lodes survey - N finds of 14 resources placed, K of them near a habitat" with K = the number of
`surveyReport()` rows whose last column is > 0, every first copy inside that habitat's radius; no `HzFirmament` line in
PythonErr.log), **S4P5** (save / reload after S4R72S: same plots), **S4R71** (round 7's pending question places both sets:
every BR resource with a habitat in reach has a copy in a habitat's radius; PythonErr.log clean). The bench also
counted 39 BR copies on the player's map against the spec's 24-38 (Scattered-Disc Object 6): that is the engine's own
count formula (`_target`, unchanged round-7 code) on the save's real eligible plot numbers, not the guarantee (the
first copy counts inside the engine count) - for BR / the coordinator, not changed here.

## 6. Open / for the coordinator

1. Network games: the one-turn wait uses session memory (3, last point) - UNVERIFIED for multiplayer sync.
2. The O'Neill radius is recognised only from a worked ring-3 plot (3.1); fine for megacities, conservative otherwise.
3. If a human leaves round 7's popup unanswered across a turn, round 9's can come as well; whichever is answered first
   places, the other adds at most the difference to its own (re-rolled) engine count - no double placement of the
   guarantee, possibly one extra copy of a resource.
4. The help line reads "%d1 kinds of resource ..." (spec wording) - "1 kinds" when only one resource has ground.
5. Tools follow-ups (not mine): register BA (section 2), `build_refs_r9.py` is stale per the validator.
