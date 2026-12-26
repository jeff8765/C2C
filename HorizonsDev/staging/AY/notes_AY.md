# Batch AY - The Great Survey and the story pacer (round 6 "Atlas"): notes

Written 2026-11-13 by author-AY; version 2 the same day after review A (`staging\review_parts\R6_review_A.md`, section
"AY") and the bench's first real run (r6a T6 21/21 with version 1). Nothing under `Assets` was written by me: the live
mod carries version 1 (applied by the coordinator; the test runner confirms it byte for byte); `apply_core_patch_ay.py
apply` upgrades it in place. Every apply / revert test ran on copies in the scratch folder.

## Files

| file | what |
|---|---|
| `Python\Contrib\HzAtlas.py` | the module (installed as `Assets\Python\Contrib\HzAtlas.py` by the patch tool) |
| `_work\apply_core_patch_ay.py` | `check` / `apply` / `revert` of the mod-Python changes + install of HzAtlas.py; knows version 1 and replaces it |
| `_work\patch_check_live.txt` | `check` on the live mod: the diff `apply` would make now (the upgrade v1 -> v2) |
| `_work\gen_ay.py` | generator: trigger, events, texts, art request (one table) |
| `Modules\Horizons\Horizons_AY_CIV4EventTriggerInfos.xml` | `EVENTTRIGGER_HZ_GREAT_SURVEY` |
| `Modules\Horizons\Horizons_AY_CIV4EventInfos.xml` | `EVENT_HZ_GREAT_SURVEY_1` "Commission the survey", `_2` "Leave the maps as they are" |
| `XML\GameText\Modules\Horizons\Horizons_AY_CIV4GameText.xml` | 7 keys (popup, 2 choices, help, 3 messages) |
| `art_AY.tsv` | one `event` picture, `hz_great_survey` |
| `_work\verify_ay.py` | batch checker (70 checks) |
| `_work\py_check\stub_test_ay.py`, `run_tests_ay.py`, `test_output_ay.txt` | offline tests (python24.dll + Python 3) and their result |
| `TESTPLAN.md` | the in-game test for the bench owner |

## Version 2 - what changed (review A)

| item | change |
|---|---|
| AY-1 | Map generation: the quota counts SUCCESSFUL placements. `HzAtlas.earthPlan()` gives the patched loop a visiting order and the quota; the Earth wonders are visited in a random order, each placed one is counted, the rest are skipped once the quota is reached. A wonder that finds no plot leaves its slot to the next. |
| AY-2 | `_noRoom` removed: a map with no Horizons wonder is scanned every time the human is asked. |
| AY-3 | No wonder on a plot where units stand (`getNumUnits() > 0`). |
| AY-4 | Popup ends "Whatever we decide holds for the whole world: no other nation will be asked." |
| new | The story pacer `hzAtlasStoryTurn` / `HzAtlas.storyTurn` (section below). |
| also | `placeMissing` places in feature index order (request of the AS author, earlier the same day). |

## Version 4 - choice 3, "reserves" on worked land (2026-11-13, after bench run D)

Why: on a copy of the player's save (Large, turn 3309, Earth almost wholly owned and improved) the survey placed 27 of
46 (all 18 space, 9 of the 24 Earth quota); 15 Earth wonders found no open plot.

**What it is.** `EVENT_HZ_GREAT_SURVEY_3` "Commission the Great Survey, and set worked land aside as reserves.",
between choices 1 and 2 (the trigger lists 1, 3, 2; the popup builds its buttons in that order -
`CvDLLButtonPopup.cpp` 2357-2366 - and `AI_chooseEvent` walks the same list). It uses the same three Python entry
points as choice 1 (`hzAtlasDoSurvey`, `hzAtlasSurveyHelp`, `hzAtlasCanCommission`); HzAtlas tells the choices apart by
the event id in `argsList[0]` (`EVENT_COMMISSION` / `EVENT_RESERVES`). **CvRandomEventInterface.py and its patch are
unchanged.** Per Earth wonder: first exactly the open-land rule (the same `_placeOne`); only if that finds no room, a
reserve. Space wonders never take reserves. The quota of the map size holds (a wonder placed on a reserve counts).

**Reserve rules** (`_reserveScan`, `_modelAccepts`, `_placeReserve`): one of the wonder's terrains; not within SPACING of
a natural wonder; no resource (`getBonusType(-1)`), no city, no units, not a peak; the plot's feature, if any, is one of
`RESERVE_VEGETATION` (forest, young / burnt forest, jungle, bamboo, cactus, savanna, very tall grass, swamp, peat bog -
replaced); its improvement, if any, may be removed unless it acts as a city (forts, bunkers, palisades ... 14 in the
XML) or is a goody hut (2); a route stays. "Permanent" has no Python binding in this DLL - `getattr` guard - and no
improvement of the live XML is bPermanent (272 read; verify_ay). Plots that are entirely open belong to the first pass.
Order: plots without an improvement first, improved plots last, random within each group (`getSorenRandNum`).

**Step 3 - what changing a plot does (read before writing any of it)**
* Removing an improvement, `CvPlot::setImprovementType(NO_IMPROVEMENT)` (`HZ\engine\c2c\Sources\CvPlot.cpp`
  7296-7485): area / player improvement counts (7328-7338), plot-group bonus update (7374-7384), revealed improvement for
  teams that see the plot (7386-7392), sight, irrigation, yields (7429-7430), feature health / happiness and AI build
  cache of nearby cities (7432-7449), `improvementDestroyed` Python event (7468-7471). Python receivers:
  `Contrib\autologEventManager.py` 992-1008 (a log line if the autolog option is on), `DancingHoskuld\
  BarbarianDiplomacy.py` 50-58 (a debug line, only for its indigenous-people improvement); `CvEventManager`'s handler is
  commented out (72, 1222-1225). The upgrade progress is lost. = what a pillage does.
* Re-adding an improvement is NOT traceless: `improvementBuilt` (7463-7466) -> `CvEventManager.onImprovementBuilt`
  (1160-1219) creates a militia unit and messages the owner for IMPROVEMENT_FARM under the Conscription civic; autolog
  writes a line; the DLL resets the upgrade progress (7358-7363; Python cannot read it - only `getUpgradeTimeLeft` is
  bound), pushes culture again for the 24 improvements with iCulture (7403-7406), can add a feature / bonus
  (FeatureChangeTypes: only the asteroid / galaxy placers; BonusChange: none), and makes a city with improvement free
  specialists reassign its citizens (7473-7481).
* Changing a feature, `CvPlot::setFeatureType` (6942-7087): sight, movement hash, base yield, symbols, city feature
  health / happiness; removing a feature drops an improvement that requires it (7065-7073 - avoided: the improvement
  goes first, comes back last). With GAMEOPTION_MAP_PERSONALIZED, ANY feature change on a forest / jungle landmark plot
  deletes the landmark and its signs (6980-6984), and removing the forest of an owned one sets landmark anger in nearby
  cities (6961-6979) - the same as when the player chops it; Python cannot read landmarks. `plotFeatureRemoved` is
  reported only for a worker's build (9884; `CvEventManager` handler commented out, 59).
* Consequence (reported to team-lead before building; approved with "no put-back path at all"): **nothing is ever
  tried and undone, and HzAtlas contains no branch that re-adds an improvement** (verify_ay checks that its only
  `setImprovementType` call is `(-1)`).
  - A second-pass plot with an improvement and / or vegetation: `_modelAccepts`, the exact Python copy of
    `CvPlot::canHaveFeature` (5355-5387) for the plot as it would be without its feature and improvement, decides
    before anything is touched (hills vs flatlands, coast, river, adjacency; peak, city, terrain and resource are
    candidate rules; no improvement lists a Horizons wonder in FeatureMakesValids - verify_ay). The flags the API
    cannot read come from constants checked by verify_ay against the staged AN AND AS XML for all 46 wonders:
    `HZ_NO_COAST` = Shangri-La, `HZ_COASTAL_ONLY` = Maelstrom, Twelve Apostles, Great Blue Hole, `HZ_NO_ADJACENT` = none,
    `HZ_BONUS_ALLOWED` = none (all 46 bNoBonus); bNoCity is bound. On a yes: the improvement is removed (a pillage),
    then the wonder is set OVER the vegetation in one `setFeatureType` call - clean by 6942-7087: the old feature's
    yields come off and the new one's go on, the improvement branch (7065-7073) runs only when the new feature is none,
    the anger branch only for none or a negative-health feature (no Horizons wonder has negative health), and the
    landmark branch is excluded by the personalised-map rule below. No bare in-between state.
  - A second-pass plot with neither feature nor improvement (route only): the engine's `canHaveFeature` decides, as in
    the first pass - asking touches nothing.
  - **Proof of the copy without touching anything:** `mism, nComparisons, nMismatches = HzAtlas.selfCheck()` compares
    `_modelFull` (the whole function: peak, bNoCity, terrain, bNoBonus + the above) with the engine's `canHaveFeature`
    for all 46 wonders (Earth and space) on every plot that has no feature and no improvement; `mism` lists at most
    `SELF_CHECK_MAX` = 50 as `(Type, x, y, copy says, engine says)`, the counts are complete; read-only. The bench runs
    it on the Sol map, a Continents map and the player's save copy; it must give `([], n, 0)`. Offline it does on every
    stub map (953,856 comparisons on 21,600 plots), reports exactly the one plot the stub engine refuses for a reason
    the copy cannot see, and counts 123 mismatches (lists 50) when the flag list is deliberately wrong (Grand Canyon
    listed as bNoCoast). The stub engine's canHaveFeature is itself a model, so only the bench run proves the copy
    against the real DLL.
* **Coast, exactly as canHaveFeature (third version, team-lead's review):** `CvPlot::canHaveFeature` calls
  `isCoastal()` with the default -1 (CvPlot.h 221): a water plot with any land neighbour, a land plot with any water
  neighbour, whatever the size of that water (CvPlot.cpp 1722-1741). The Python binding `CyPlot.isCoastal()` passes the
  world's OceanMinAreaSize (CyPlot.cpp) and differs next to small lakes and inside small seas; `isCoastalLand`,
  `isAdjacentToLand` and `isNone` are not bound. `_coastalAt` therefore computes it from the 8 neighbours' `isWater()`
  (`_neighbours`: the scan's plot list and wrap flags, plots off the map skipped, as `CvPlot::adjacent()`), only for
  wonders with bNoCoast / bCoastalOnly, cached per plot; the bNoAdjacent branch uses the same helper. Test: a stub map
  with a 2-plot sea and a 1-plot lake (stub `isCoastal()` = the binding with its size threshold, stub
  `canHaveFeature` = the default -1): the copy agrees in all 9,200 comparisons; the first rule (the binding) gives 14
  mismatches there (Maelstrom, Shangri-La, Twelve Apostles) - the test can fail.
* Help text of choice 3 now says the reserve can be "in our land or another nation's".
* **Personalised maps:** with GAMEOPTION_MAP_PERSONALIZED, no plot carrying any feature is used in the second pass
  (not as wooded, not under an improvement); bare plots with an improvement and / or a road remain. If the option
  cannot be read, the code assumes it is on. The choice-3 log line (PythonDbg.log) states the option.
* Space wonders: `RESERVE_SPACE = True` - a space wonder without an open plot may take a reserve too (the flag lists
  cover all 46). Team-lead's two crossing answers asked once for "cover all 46" and once accepted "no reserves for
  space" (all 18 found open land on the player's save); either is one line (`RESERVE_SPACE = False`: Earth only,
  tested). The help line and the summary make no promise about space either way. Later Horizons wonders outside the
  two tables never take reserves.
* (My first message to team-lead named HEAVEN_LAKE as bNoCoast: AN has since changed - the lists above are the staged
  state, enforced by verify_ay.)

**Gates and texts.** `canDoSurvey`: unchanged in the normal case (open land: no second pass - 150,333 engine calls on
21,600 plots, the same as before); with no open land at all it builds the reserve sets and is True if a reserve exists.
`canCommission`: choice 1 is possible only if open land can take a wonder (the popup then shows it greyed, with the
"unavailable" bullet - the DLL greys, it does not hide, 2366); choice 3 always (both False when a test forces choice
2; `TEST_FORCE_CHOICE = 3` makes choice 1 impossible, so the AI takes 3). Help of choice 3 (`TXT_KEY_EVENT_HZ_GREAT_
SURVEY_3_HELP`): "up to N" (open and reserves, an upper bound) and the price in one sentence; choice 1's label and
help unchanged (its count is the open-land count). Summary after choice 3: `TXT_KEY_HZ_ATLAS_SURVEY_DONE_RESERVES`
(placed, in known lands, worked plots, wooded plots). `HzAtlas.lastStats` keeps `reserves`, `worked` (an improvement was
removed), `wooded` (vegetation replaced, no improvement), `roads` (road only) and `personalised` for the bench.

**Cost** (stub engine calls, 180 x 120 = 21,600 plots, every open land plot farmed): the normal per-turn trigger
150,333 (unchanged); help line of choice 3: 290,909; choice-3 placement: 290,992 (39 reserves: 26 worked, 13 wooded);
`selfCheck()`: 3,909,814 (46 wonders x every bare plot - a bench tool, never called in play). Harness times with fake
Python objects (not the engine): 0.38 s / 0.74 s / 0.76 s / 12.3 s - the bench owner measures the real game. The
reserve pass costs a second read of every plot's feature plus a few calls per qualifying plot; flags are cached.

**Choice 1 unchanged - proven:** `_work\py_check\HzAtlas_v3_ref.py` is HzAtlas exactly as before this change; on three
maps (Standard, Duel with most land farmed, Huge) the reference and the new module give the same trigger answer, the
same placements and the same number of random draws (58, 34, 74).

## Version 3 - what changed (same day, team-lead items 5 and 6, author-AX's letter rule)

| item | change |
|---|---|
| AX letters | No longer the cyclic `% 96` slot: timed from the player's first departure (spec of author-AX, approved by team-lead). Letter r (rank = position in `AX_LETTERS`, the author's order, hard-coded) may fire once `game turn - T0 >= 12 * (r + 1)`, T0 = the latest turn whose year is <= t0, t0 = the earliest `getBuildingOriginalTime` of a `BUILDING_HZ_DEPARTURE_*` hall in the player's cities (`CvCity::changeHasBuilding` stores `getGameTurnYear()`). Constant time: Tr = turn - 12(r+1) + 1, allowed iff Tr >= 1 and `getTurnYear(Tr) > t0`. Lower bound only; no hall, an AX trigger not in the list, any error: True (noted / logged once). The departure year is computed once per player and turn (players without a hall leave after six `CyPlayer.hasBuilding` calls). AV / AW / AO keep their cyclic slots. |
| wrappers visible to hz_validate | The five wrappers are written out literally in `apply_core_patch_ay.py` (the validator looks for `def <hook>(`); the inserted text is byte-identical to before (checked). AO and AX validate with 0 errors now. |
| item 6a: defer switch | `HzAtlas.deferEarthWonders()` / `placeDeferredEarth()`. Set before `MGU.placeC2CBonuses()`: that generation's plan (`earthPlan`, and the first version's `earthQuotaSkips`) skips every Horizons Earth wonder - no random number - and marks the switch used; old and space wonders as usual. `placeDeferredEarth()` then runs the survey's placement (quota in successes, random choice, index order, spacing, no resource) on the final terrains. Self-clearing: the plan takes the switch only if set for a map of the same plot count within `DEFER_MAX_SECONDS` (600); a used switch is cleared by the next plan if the deferred call never came; `placeMissing()` and `placeDeferredEarth()` always clear it. |
| item 6b: C2C_Sol revision 3 | `HZ\mapfix\v3\` (script, `CHANGES.md` with a revision-3 section, proofs). `afterGeneration`: `HzAtlas.deferEarthWonders()` before `MGU.placeC2CBonuses()`, `HzAtlas.placeDeferredEarth()` after `fixEarthClimate()`, each in try / except. Diff against v2 = those two blocks + the revision number in the header comment (`proofs\diff_v2_v3.txt`). The v2 emulator (34 maps) on v3: byte-identical to v2's stored proof output with HzAtlas absent (Python 3 and python24.dll) and with HzAtlas importable (switch set and cleared, the emulator's natural-wonder pass being a stub) - `proofs\compare_v2_v3.txt`. |

## Map generation (patched `NaturalWonders.placeNaturalWonders`)

Quota of Horizons Earth wonders placed: Duel 8, Tiny 12, Small 16, Standard 20, Large 24; Huge, Giant, Gigantic all
28 (the real Types of `CIV4WorldInfo.xml`; verify_ay checks every WorldInfo Type is covered); a world size not in the
table (none today) = Standard. Space wonders and a later `FEATURE_PLATY_HZ_NW_*` outside both tables: no quota.

Visiting order (`HzAtlas._EarthOrder`): feature index order, except that the Horizons Earth wonders are visited as one
block, shuffled, at the position of the first of them. So the 22 old wonders come first (lowest indices, core file) as
before, the space wonders keep their file order after the block (AS's deliberate order: small moons first). Earth and
space wonders never compete for a terrain, so moving the Earth block cannot starve a space wonder. The shuffle is drawn
LAZILY, when the loop first reaches the block: the old wonders see exactly the original random sequence and land where
the original script puts them (stub section 10, proven by position comparison). Huge and larger: plain index order,
no quota, no random number at all (byte-identical to the original script, stub section 10).

Patch (4 fenced blocks, pure insertions):
1. after `GAME = GC.getGame()`: `hzOrder, hzEarth, hzQuota = HzAtlas.earthPlan()` in try / except; a failed import,
   an exception, or an order of the wrong length -> `range(n), {}, 0` = the original script; `hzPlaced = 0`.
2. first line of the loop body: `iFeature = hzOrder[iFeature]` (the loop line itself is untouched; `_EarthOrder`
   indexing never raises - a failed shuffle keeps index order and logs once).
3. after the `FEATURE_PLATY_` test: `if iFeature in hzEarth and hzPlaced >= hzQuota: continue`.
4. after the standard placement `pPlot.setFeatureType(iFeature, 0)`: `if iFeature in hzEarth: hzPlaced += 1`.

Proven offline (python24 run of the patched file): Duel without polar terrain (Erebus and Perito Moreno can never
stand), 6 maps: version 2 reaches 8 on every map, version 1 on the same maps [7, 8, 7, 8, 6, 6]; Earth all grassland
(only 7 of the 28 can stand): exactly those 7 = min(quota, placeable); Standard: exactly 20.
`earthQuotaSkips()` (version 1's interface) stays in HzAtlas so that a mod whose NaturalWonders.py still carries the
first patch keeps working until `apply` upgrades it.

## The survey (`placeMissing`, `doSurvey`)

One pass over `MAP.plots()` (one engine call; index = y * width + x, `CvMap.h:126, 175-178`, `CyMap.cpp:274-284`):
the feature of every plot read once; plots with a `_PLATY_` feature are collected; featureless plots are candidates.
For the missing wonders (Earth ones only while the remaining quota is > 0) a dict terrain -> wonders; a featureless
plot costs one `getTerrainType`, and only if a missing wonder lists its terrain: `getBonusType(-1)`, `getRouteType`,
`isCity`, `getNumUnits` (new, AY-3), then `canHaveFeature` per wonder of that terrain (refuses peaks, improvements,
hills for flatland wonders, coast / river rules, the city through `bNoCity`). Spacing: plot indices within 2 plots
(square, wrapping like `CyMap.plot`) of every natural wonder, updated after each placement.
Order: feature index order (the AS author's file order); random are only WHICH Earth wonders fill the quota (drawn
first; one without room is replaced by another random one, again placed in index order) and the plot of each.
Messages after choice 1: a summary to the chooser, a message with button and arrows for each new wonder on a plot the
chooser has revealed; unrevealed ones get the normal discovery popup (+50 gold) when found. No gold for the survey.

## The trigger (`canDoSurvey`) - multiplayer-safe (AY-2)

AI players: False after 2 engine calls. WorldBuilder: False. Then `_present` (the plot where a Horizons wonder was
seen; re-read each time: if it still holds the wonder the map has one, so False - the same answer a full scan would
give, on every machine, whatever was loaded before). Otherwise one scan, stopping at the first Horizons wonder; with
none on the map: True iff at least one wonder has a free candidate (Earth capped by the quota) - no random number.
`_noRoom` (version 1's 10-turn memory after a scan that found no room) is GONE: it was per-machine and could make two
machines answer differently. Chosen over "scan on turns divisible by 10": that delays the question by up to 9 turns
after install on every normal map, to save work only on maps where nothing at all can be placed. Cost of dropping it:
on a map with no Horizons wonder AND no free plot for any of them (none seen in any test map; every Earth coast has
tropical or temperate water), one full scan per human player per turn = 150,333 engine calls on a 21,600-plot map
(stub section 12). On every other map the question fires at the first scan and the trigger is never asked again.
What the module still keeps per machine is either XML-only (feature, terrain, story tables) or re-verified against the
map (`_present`), or display-only (`_lastCount` for the help line).

## The story pacer (`hzAtlasStoryTurn` -> `HzAtlas.storyTurn`)

For `iWeight -1` story triggers with `<PythonCanDo>hzAtlasStoryTurn</PythonCanDo>`: True only when
`game turn % period == slot`. `STORY_PACE` = (prefix, period, step), slot = (rank * step) % period, rank = the
trigger's position in trigger-index order (= XML file order) among the triggers of that prefix:

| prefix | triggers (staged) | period | slot | effect |
|---|---|---|---|---|
| `EVENTTRIGGER_HZ_AV_` | 28 AV + 18 AW = 46 | 12 | rank % 12 | 3-4 stories may fire on a turn, the next ones 1 turn later |
| `EVENTTRIGGER_HZ_AO_` | 15 | 30 | (rank*2) % 30 | reports two turns apart |
| `EVENTTRIGGER_HZ_AX_` (the 8 of `AX_LETTERS`) | 8 | - | - | version 3: timed from the first departure, letter r from 12 (r+1) turns after it (see "Version 3") |

Any other trigger: True. Any error (no `eTrigger`, table not buildable ...): True, logged once - an unpaced story is
better than one that never comes. HzAtlas not importable: the wrapper returns True. Stateless apart from the table,
which is built once per session from `getNumEventTriggerInfos()` / `getEventTriggerInfo(i).getType()` - XML only, so
every machine builds the same; nothing to save. Tested: slots as specified for all 69 (46 / 15 / 8), table built once,
`EVENTTRIGGER_HZ_AVALANCHE...`-style names (no underscore after AV) not paced, error paths True. verify_ay reports the
staged triggers using it (AV 28/28, AW 18/18, AO 15/15, AX 8/8, all with a paced prefix, `iWeight -1`, not recurring).
Authors AV, AW, AO, AX were told the final name and behaviour by message.

### DLL findings for the pacer (three batches depend on them) - `HZ\engine\c2c\Sources\CvPlayer.cpp`

* **The trigger is in `argsList[0].eTrigger`.** `EventTriggeredData` is bound with `.def_readwrite("eTrigger",
  &EventTriggeredData::m_eTrigger)` (`CyStructsInterface1.cpp:79-92`, in the build: `C2C (VS2019).vcxproj`);
  `initTriggeredData` fills `m_eTrigger` at `:21322` (with player, turn, city, plot ... `:21323-21334`) and calls the
  trigger's `PythonCanDo` at `:21337-21343` with `Cy::Args() << pTriggerData`. The live CvRandomEventInterface reads
  `data.eTrigger` 18 times (e.g. line 174).
* **No leak when the Python says False.** `addEventTriggered()` (`:21320`, = `m_eventsTriggered.add()`, `:15355-15358`)
  happens just before the call; on False `deleteEventTriggered(pTriggerData->getID())` (`:21341`, =
  `m_eventsTriggered.removeAt(iID)`, `:15360-15363`) and `return NULL` (`:21342`). Nothing else is allocated before.
* **The Python runs only after the cheap tests have passed.** Per player and turn: `doEvents` (`:22614`, not for NPC
  players `:3844-3847`, nothing at all with "No Events" `:22617-22620`) -> `getEventTriggerWeight` (`:23169-23180`) ->
  `isEventTriggerPossible` (`:23030-23167`: probability, difficulty, active in this game, ObsoleteTechs, non-recurring
  and fired, OrPreReqs / AndPreReqs techs, PrereqEvents, civic, treasury, properties, landmass) - a story that fails
  any of these costs no Python. Weight -1 -> `trigger(eTrigger)` (`:22646`, `:22847-22850`) -> `initTriggeredData`:
  game options (`:20934-20954`); with `bPickCity` the city is picked first (`:20956-20966`, none -> NULL); without it
  `BuildingsRequired` + `iNumBuildings` (sum of `getBuildingCount`, `:20980-20995`), religions, corporations,
  population, and for `iNumPlotsRequired` the plot scan (`:21082-21093`); no qualifying plot -> NULL (`:21113-21116`);
  units, religion / corporation / building picks, global counts, other player (`:21125-21318`). Only then
  `addEventTriggered` and the Python. So the Python runs only for the few players for whom the story could fire now.
* **Cost (not a Python cost) - resolved for the wonder stories.** With `iWeight -1` the DLL work above runs EVERY turn
  for every player passing `isEventTriggerPossible`, where a positive weight ran it only on event-eligible turns
  (`bNewEventEligible`, `:22632-22656`). My first warning assumed the wonder stories' first shape (`bOwnPlot` plot
  search, no `bPickCity`): a full-map `CvPlot::canTrigger` scan per story, player and turn. AV and AW have since changed
  to city triggers (checked in staging 2026-11-13: 28 + 18 triggers, all `bPickCity 1` + `BuildingsRequired` = the
  wonder's own Wonder of Nature building + the feature as plot condition, no `bOwnPlot`): `pickTriggerCity`
  (`:22971-22999`) tests the player's cities (`CvCity::isEventTriggerPossible`, building test `CvCity.cpp:18341-18355`)
  and a civilization without the building stops after that loop, before any plot search, allocation or Python; with a
  city, only its 37 plots are searched (`:20967-20976`). AO / AX are building-gated city triggers too. So the warning no
  longer applies; what remains per turn is a loop over each eligible player's own cities per story.
* Also before the Python: "Event pick plot" draws a synchronised random number (`:21104`) whenever qualifying plots
  exist - fine for multiplayer (every machine draws it), but it means a paced story still consumes one random number
  on its off-turns.

## ENGINE_FACTS section E checked: the survey is asked once per game, whichever choice

Both choices end in `applyEvent` (human popup / AI `AI_chooseEvent`, `:22852-22866`), which calls
`setTriggerFired(*pTriggeredData, true)` first (`:21743-21746`); `setTriggerFired` marks every other PC player for a
global trigger (`:20800-20811`); `isEventTriggerPossible` then refuses it (`:23066-23069`); saved per player by Type
name (`:20323-20329`, `:19231-19250`); newcomers inherit it from the others' occurred events (`:564-590`) - both events
are `bGlobal 1` so every civilization holds the answer (`:20714-20725`). Edges: fired at ANSWER time (two hotseat humans
may both see it in one turn - harmless; and the popup text now says the answer holds for the whole world); "No Events"
= no survey; a human on autoplay is not `isHuman()` (`CvPlayer.h:154`) - the question waits; NPCs never run
`doEvents`.

## The patch (`_work\patch_check_live.txt` has the exact diff from the installed version 1)

Pure insertions between `# horizons-atlas begin` / `# horizons-atlas end`, tabs, line endings kept (CRLF tested).
1. `NaturalWonders.py`: the 4 blocks above (21 lines).
2. `CvRandomEventInterface.py`: the volcano guard in `canDoNewVolcano` (unchanged from version 1, 8 lines) and the
   appended wrappers (31 lines): `hzAtlasCanDoSurvey`, `hzAtlasCanCommission`, `hzAtlasDoSurvey`,
   `hzAtlasSurveyHelp`, `hzAtlasStoryTurn` (import failure -> False / False / nothing / u"" / True).
3. `Contrib\HzAtlas.py` copied (new file); `revert` deletes it when identical to the staged copy.
Upgrade: `OLD_PATCHES` holds version 1's blocks exactly; `apply` and `revert` take out any known version first, so an
upgrade is byte-identical to a fresh install and a revert is byte-identical to the original whichever version is in
(tested on a copy of the live state). Backups `<file>.pre-horizons.bak` (the live ones are the originals: live file
minus every AY block == backup, tested) are never overwritten; `integrate.py uninstall` restores them.
Interface unchanged (`check | apply | revert [--root]`). apply / revert refuse while `Civ4BeyondSword.exe` runs when
`--root` is the mod (or inside it); on copies outside the mod the check is skipped.

## Test results (2026-11-13, version 4 - choice 3)

* `hz_validate.py staging\AY`: **0 errors, 0 warnings** (3 events, 10 text keys).
* `verify_ay.py`: **88 checks, all passed** (adds: events in the order 1, 3, 2 with choice 3's hooks; the HZ_* flag lists
  == the staged AN + AS flags for all 46; HZ_BONUS_ALLOWED; the 10 vegetation features exist live; no bPermanent
  improvement (272); no improvement lists a Horizons wonder in FeatureMakesValids; HzAtlas's only setImprovementType call
  is (-1); the new texts and their placeholders / argument counts; Python 2.4 screen).
* `run_tests_ay.py`: **all passed**; HzAtlas.py and both patched files compile in the game's python24.dll; python24 and
  Python 3 results identical (181 lines; `[time]` lines excluded). Stub section 15 (choice 3): farm removed and wonder
  placed; road kept; forest + lumbermill -> exactly two changes (improvement off, wonder over the forest), no re-add;
  a road-only plot the engine refuses -> asked, untouched; each of the 10 whitelisted vegetation features replaced in
  one call; 12 other features (ancient forest, flood plains, oasis, mangrove, kelp, ice, dormant volcano, cave,
  fallout, crater, an old wonder, the reef beacon) refused with the plot never touched; resource / city / unit / fort /
  goody hut / peak never used or touched; hills with forest and lumbermill for a flatland wonder refused WITHOUT
  touching the plot; unimproved reserves before improved ones; personalised maps: vegetation plots unused, a bare farm
  used; a space wonder (Tycho) on an improved lunar plot; three Duel maps with all open land farmed: selfCheck [] and
  exactly the quota of 8, no improvement ever re-added, spacing kept; choice 1 identical to the version before
  (placements and random draws, 3 maps); gates and help lines, `TEST_FORCE_CHOICE` 3 and 2; selfCheck read-only, [] on
  a 60 x 40 and a 21,600-plot map, catching a hidden refusal and a wrong flag list; section 12: costs above.

Version 3 results (still hold for everything else):

* `hz_validate.py`: AY **0 errors, 0 warnings**; with the literal wrappers the story batches now validate too: AV 0 / 0,
  AW 0 / 0, AO 0 / 0, AX 0 errors / 6 warnings (AX's own). The event picture `hz_great_survey.dds` is not painted yet
  (generated-art folder, accepted).
* `verify_ay.py`: **73 checks, all passed** (adds: AX_LETTERS == the staged AX triggers in file order, the six halls
  exist in staged AX, every paced trigger of AV / AW / AO / AX is iWeight -1 and not recurring).
* `run_tests_ay.py`: **all passed**, python24.dll and Python 3 identical (144 result lines). New in version 3: stub
  section 13 cases a-h of author-AX (departure in year 500: letters 0 / 3 / 7 from turns 512 / 548 / 596; two halls ->
  the earliest; turns 1000-1011 sharing year 2300 with the departure at 1003 -> letter 0 at 1023; long after -> all;
  no hall / failing calls -> True, logged once; a non-letter AX trigger -> True; sweep 0-400: never early, never
  withdrawn, strict order, first turns [112, 124, ..., 196]; one city scan per player and turn) and section 14 (defer
  switch: Earth skipped at generation with no random number, placed afterwards up to the quota, cleared in every path,
  stale / foreign / timed-out switches ignored; Sol-like run with all water tropical during generation: revision 2
  cannot place the Maelstrom or the Twelve Apostles and leaves Ha Long Bay / Great Blue Hole in the wrong climate zone,
  revision 3 places all 28 incl. both after the climate fix with every water wonder on water of a zone it lists,
  spacing kept; Standard with space: 17 space wonders at generation, 20 Earth afterwards).
* C2C_Sol revision 3: `HZ\mapfix\v3\proofs\compare_v2_v3.txt` (34 emulated maps byte-identical to revision 2 under
  Python 3 and python24.dll, HzAtlas absent and importable).

Version 2 results (unchanged parts still hold):
* `verify_ay.py` then: 70 checks, all passed.
* `apply_core_patch_ay.py check` on the live mod: exit 0 - NaturalWonders.py 4 blocks pending + "upgrade (v1 quota
  block 1, v1 quota block 2)"; CvRandomEventInterface.py volcano guard applied, wrappers pending + "upgrade (v1
  wrappers)"; HzAtlas.py CHANGE; backups exist; game not running.
* `python HZ\staging\AY\_work\py_check\run_tests_ay.py`: **all passed**; python24.dll (2.4.1, the game's own) and
  Python 3 give identical results (122 lines). Full output `_work\py_check\test_output_ay.txt`:

```
== A. apply_core_patch_ay.py on copies of the live files (scratch folder)
  ok    the running-game refusal covers the mod folder and nothing outside it (copies here: game state not running)
  ok    apply: exit 0
  ok    NaturalWonders.py: backup is the original, byte for byte
  ok    NaturalWonders.py: LF kept, fences balanced (4 blocks)
  ok    NaturalWonders.py: no added line is indented with spaces (21 lines added)
  ok    NaturalWonders.py: every original line still there, in order (pure insertion)
  ok    CvRandomEventInterface.py: backup is the original, byte for byte
  ok    CvRandomEventInterface.py: LF kept, fences balanced (2 blocks)
  ok    CvRandomEventInterface.py: no added line is indented with spaces (39 lines added)
  ok    CvRandomEventInterface.py: every original line still there, in order (pure insertion)
  ok    HzAtlas.py installed into Assets/Python/Contrib
  ok    apply a second time: "already applied", nothing changed
  ok    check on the patched copy: every block "applied"
  ok    revert: both files byte-identical to the originals
  ok    revert: backups removed (identical)
  ok    revert: HzAtlas.py removed
  ok    revert a second time: nothing to revert
  ok    live NaturalWonders.py: version 1; minus every AY block it is exactly its backup (the original)
  ok    live CvRandomEventInterface.py: version 1; minus every AY block it is exactly its backup (the original)
  ok    version 1 installed: check reports the upgrade for both files
  ok    apply over version 1: byte-identical to applying on the original
  ok    the version-1 backups (originals) are kept
  ok    revert of version 1: byte-identical originals, backups removed
  ok    CRLF copies: patched with CRLF throughout
  ok    CRLF copies: revert byte-identical
  ok    an existing backup is never overwritten
  ok    revert keeps a backup that differs from the reverted file
  ok    a hand-edited block: check reports it (exit 1)
  ok    a hand-edited block: apply refuses and changes nothing
  ok    a hand-edited block: revert refuses that file
  (stub test uses the staged terrain lists of 46 wonders)

== B. stub_test_ay.py
  ok    Python 3 run: RESULT: all checks passed
  host: embedded interpreter: Python 2.4.1 (#65, Mar 30 2005, 09:13:57) [MSC v.1310 32 bit (Intel)]
  (stderr: one "HzAtlas: <entry> failed - safe default used" line per deliberately broken call of sections 8, 9, 13)
  ok    python24.dll run: RESULT: all checks passed

---- python24 result ----
interpreter: Python 2.4.1
wonder terrains and flatland flags: the staged FeatureInfos of batches AN / AS (46 of 46)

== 1. compile under this interpreter
  ok    compiles: HzAtlas.py / NaturalWonders.py / CvRandomEventInterface.py (patched) / both originals

== 2. earthQuotaSkips (version 1 interface, kept): count per world size, never a space wonder
  ok    DUEL keeps 8, TINY 12, SMALL 16, STANDARD 20, LARGE 24, HUGE / GIANT / GIGANTIC 28 (0 random draws)
  ok    unknown world size (-1): treated as Standard (keeps 20)
  ok    Huge: no random number drawn (map generation sequence unchanged)
  ok    the choice is random (three seeds, not all equal)
  ok    only 10 Earth wonders loaded, Duel: skips 2
  ok    no Horizons wonders loaded at all: empty set
  ok    no exception logged in section 2

== 3. placeMissing on a 60 x 40 map (Earth + Sol bodies, 22 old wonders already placed)
  ok    one copy of each: 38 placed, 38 distinct
  ok    placed in feature index order (the FeatureInfos file order), only the plots are random
  ok    Standard map: exactly 20 Earth wonders placed (20)
  ok    all 18 space wonders placed (18)
  ok    every new wonder: on its own terrain, plot had no feature, resource, route, city, improvement, peak, unit (22 plots with units on this map)
  ok    no two natural wonders (old or new) within 2 plots of each other
  ok    the old wonders are untouched (same features on the same plots)
  ok    nothing else on the map changed (38 plots changed)
  ok    second call (quota reached, all space present): places nothing
  ok    no exception logged

== 4. quota with Earth wonders already present; Huge map; a later Horizons wonder outside the tables
  ok    5 Earth wonders present, Standard: 15 more placed, none of the 5 again (15, dup 0)
  ok    Huge: all 28 Earth wonders (28); an unlisted HZ wonder placed once, no quota
  ok    Huge, all present: second call places nothing
  ok    map without space terrain: no space wonder placed, no error
  ok    crowded map: spacing kept, no exception
  ok    Duel (quota 8), only grassland: the wonders without room give way until all 7 grassland wonders are placed
  ok    no exception logged

== 5. spacing across a wrapping map edge
  ok    old wonder at x=0: x=18 and x=19 (1-2 plots across the seam) refused, x=17 taken

== 5b. never on a plot where units stand (review AY-3)
  ok    the only candidate plot holds a unit: nothing placed
  ok    and the survey is not offered for it
  ok    the unit gone: placed there

== 6. canDoSurvey (trigger PythonCanDo)
  ok    AI player: False after 2 engine calls (getPlayer, isHuman)
  ok    human, no Horizons wonder on the map: True (one map scan)
  ok    it remembered how many could be placed (((2400, 100), 38))
  ok    human in WorldBuilder: False
  ok    human, Horizons wonders present: False (scan stopped after 115 plots)
  ok    five more turns: False each time, no further scan (9 engine calls per turn)
  ok    another game loaded in the same session (no Horizons wonders): the remembered answer is re-verified, True
  ok    and back to the first game: False again
  ok    test switch off: the active AI player is refused
  ok    test switch on: the active player (AI in the harness) passes
  ok    test switch on: another AI player is still refused
  ok    canCommission: True in play
  ok    canCommission: False when a test forces choice 2
  ok    all-ocean map (no room): False, scanned every time it is asked - no per-machine memory (review AY-2)
  ok    room appears (an improvement removed): True at once, the same with and without session memory
  ok    no Horizons wonders in the XML (module not loaded): False
  ok    no exception logged in section 6

== 7. doSurvey (choice 1 callback) and getSurveyHelp
  ok    help: TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP|(38,)
  ok    doSurvey placed 38 wonders (help said up to 38), returned None
  ok    the help number is an upper bound
  ok    messages: 1 summary + 20 for wonders on plots the player has seen
  ok    summary: TXT_KEY_HZ_ATLAS_SURVEY_DONE|(38, 20)
  ok    each wonder message: the wonder's button, its plot (arrows on), on a revealed plot
  ok    after the survey the trigger test is False (wonders present)
  ok    a second run places nothing and says so
  ok    chosen by an AI player (test runs): wonders placed, no messages
  ok    no exception logged in section 7

== 8. isNaturalWonderPlot (volcano guard)
  ok    old wonder: True / Horizons wonder: True / forest: False / reef beacon: False / no feature: False
  ok    None: False, logged

== 9. exception paths: safe default, each logged once
  ok    engine failure: set(), [], False, u"", None, False
  ok    called twice each, logged once each: ['earthQuotaSkips', 'placeMissing', 'canDoSurvey', 'getSurveyHelp', 'doSurvey', 'doSurvey report', 'isNaturalWonderPlot']
  ok    canDoSurvey(None) / (): False
  ok    setFeatureType fails at the 3rd wonder: returns the 2 placed
  ok    translator fails: wonders placed, report logged

== 10. patched NaturalWonders.placeNaturalWonders (python24 only)
  ok    Standard: exactly 20 Earth wonders placed (20)
  ok    space and old wonders still placed (15 / 23)
  ok    the 22 old wonders land exactly where the original script puts them (the shuffle is drawn after them)
  ok    Duel, no polar terrain (2 Earth wonders can never stand), 6 maps: quota 8 reached on every map [8, 8, 8, 8, 8, 8]; the first version on the same maps: [7, 8, 7, 8, 6, 6]
  ok    Duel, Earth all grassland: only 7 of the 28 can stand -> exactly those 7 = min(quota 8, placeable)
  ok    HzAtlas not importable: the patched script places exactly what the original places
  ok    earthPlan failing (None): exactly what the original places
  ok    Giant map (all Earth wonders): identical result to the original script, same random sequence
        engine calls on a 1,440-plot map: the mod's own placeNaturalWonders (68 wonders) 5025839, HzAtlas.placeMissing (46, after the old 22) 12594

== 10b. earthPlan: the visiting order
  ok    len = number of features; everything before the first Earth wonder (the 22 old) in index order, no random number drawn yet
  ok    a permutation: the Earth block shuffled (28 draws), the space wonders after it in index order
  ok    quota 20 (Standard), the quota set = the 28 Earth wonders
  ok    Huge: plain index order, no quota, no random number
  ok    no exception logged in section 10

== 11. patched CvRandomEventInterface: canDoNewVolcano guard and the wrappers (python24 only)
  ok    original: a new volcano MAY replace a Horizons wonder (the bug)
  ok    patched: refused on a Horizons wonder
  ok    patched: refused on an old wonder
  ok    forest, no resource: allowed as before
  ok    HzAtlas not importable: the guard steps aside (the original list decides)
  ok    HzAtlas not importable: wrappers return False, False, u"", None
  ok    HzAtlas not importable: hzAtlasStoryTurn returns True (stories unpaced)
  ok    hzAtlasCanDoSurvey: human True, AI False
  ok    hzAtlasCanCommission: True
  ok    hzAtlasSurveyHelp: unicode
  ok    hzAtlasDoSurvey: wonders placed, player told
  ok    hzAtlasStoryTurn: the first AV story on turn 24 True, on turn 25 False
  ok    no exception logged in section 11

== 13. storyTurn (the story pacer, hzAtlasStoryTurn)
  ok    AV + AW (46 stories, the AW ones after the AV ones in index order): True only on turn % 12 == rank % 12
  ok    at most four stories share a turn (3 to 4)
  ok    AO (15 reports): turn % 30 == (rank * 2) % 30 - two turns apart
  ok    AX (8 letters): twelve turns apart in file order [0, 12, 24, 36, 48, 60, 72, 84]
  ok    the table is built once per session (73 trigger types read once; 4644 calls answered)
  ok    a trigger of another prefix (also HZ_AV without the underscore): True on any turn
  ok    no exception logged so far
  ok    errors (no eTrigger, no argsList): True, logged once
  ok    table cannot be built: True, logged once

== 12. engine calls on a 180 x 120 map (21,600 plots: 120 columns of Earth, 60 of space; 22 old wonders)
        AI player, every turn: 2 calls
        human, no Horizons wonder (full scan): 150333 calls = 6.96 per plot (getFeatureType 21600, getTerrainType 21059, canHaveFeature 47810, getBonusType 15427, getRouteType 14922, isCity 14761, getNumUnits 14736, plots() 1, ~20 others)
  ok    one pass: plots() once, the feature of each plot read once, the terrain only of featureless plots
        placeMissing (scan + 38 placements): 150461 calls (+58 random draws, 38 setFeatureType)
        human, the next turn (wonders present): 9 calls
        once per session: feature and terrain tables: 2677 calls

RESULT: all checks passed
  ok    every result line of the Python 3 run (122) is identical in the python24 run
RUN RESULT: all passed
```

## Decisions kept from version 1 (details unchanged)

* Store for "wonders present": module-level `_present = (x, y, feature)`, re-verified by one plot read - never stale,
  no save data (BUG owns CyGame script data; SdToolKit at map generation could touch the previous game's table).
* Fourth wrapper `hzAtlasCanCommission` (choice 1's PythonCanDo) for the bench's forced choice 2; "wild, unimproved
  plots" in the choice text (no `isBeingWorked` binding); both events `bGlobal 1` (newcomer civilizations).
* Test switch `setTestMode(bActiveAsHuman, iForceChoice)`, off by default (TESTPLAN.md).

## Only the real game can settle

* The new map-script loop on real maps (bench Run B / Duel: Earth wonders == quota unless the map truly has no room).
* The popup with the new last sentence; message arrows; the discovery popup for unrevealed new wonders.
* The pacer in a real turn loop: a story fires on its slot turn (owner with the tech), not on others; the DLL cost of
  the `-1` story triggers (above) on the player's large map - measure a turn with and without the round-6 stories.
* Bench Run D (`atlas_save_probe.py`): the survey fires under autoplay only if the probe calls
  `HzAtlas.setTestMode(True, 0)`.
* `integrate.py uninstall` and HzAtlas.py: review A says integrate.py now knows the file (line 56); not re-checked by me.

## Sources (read, this build)

`CvPlayer.cpp` 564-590, 1512-1522, 3844-3847, 15355-15363, 19231-19250, 20323-20329, 20681-20737, 20784-20828,
20911-21413, 21722-21758, 22041-22044, 22614-22710, 22847-22867, 23030-23201; `CvPlot.cpp` 11996-12070;
`CvPlayerAI.cpp` 20669, 21157-21195; `CvPlayer.h` 153-154, 1218; `CyStructsInterface1.cpp` 79-92; `CyMap.cpp` 21-27,
274-289; `CvMap.h` 126, 175-198; `CvPythonPlotLoader.cpp` (plot API incl. `getNumUnits`);
`CvPythonGlobalContextLoader.cpp` 304-305 (`getNumEventTriggerInfos` / `getEventTriggerInfo`); `CyInfoInterface2.cpp`
240-263; `BUG\BugData.py` 73-98; `Contrib\SdToolKit.py` 70-91; `CvUtil.py` 216-227; `Platyping\NaturalWonders.py`,
`NaturalWonder_EM.py`; `EntryPoints\CvRandomEventInterface.py` 1-19, 174, 5979-6022; `XML\Events\
CIV4EventTriggerInfos.xml` 15163-15209; `tools\integrate.py` `uninstall()`; `review_parts\R6_review_A.md` AY section.
