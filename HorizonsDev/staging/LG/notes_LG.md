# Batch LG - notes (round 11 "Grandeur": HzGrandeur.py - Ages of Glory, the story pacer, the prospectors, screens)

Author `r11-lg`, 2026-11-28. `SRC` = `HZ\engine\c2c\Sources` (the DLL the game runs), `PY` = `<mod>\Assets\Python` (read
only). Nothing under `<mod>\Assets` was changed; the game was not started.

## 1. Files

| file | what | state |
|---|---|---|
| `Python\Contrib\HzGrandeur.py` | the module (pack file `Assets\Python\Contrib\HzGrandeur.py`) | complete |
| `Python\Contrib\HzGrandeurData.py` | GENERATED tables: 69 capstones (19 + 20 + 30), the stories of EA EB EC (55 at the last run - see section 8), 14 prospect resources (WM, rule `human`) | re-run `gen_lg.py` after any change in EA / EB / EC / WM or a thread's capstone |
| `Python\wrappers_LG.py` | 7 wrappers `hzGrandeurPulse`, `hzGrandeurStoryTurn`, `hzGrandeurCanAsk` / `CanSend` / `DoSend` / `Decline` / `AskHelp`, fenced `# horizons-grandeur begin / end` | final |
| `Python\patch_hztapestry_LG.md` | payload: round 7's Prospectors leave WM's resources out of their set (coordinator's ruling 2) | final |
| `Python\patch_screens_LG.md` | payload: the Foreign Advisor fix (decision 6.6) and the civics-screen icon-display fix | final |
| `Modules\Horizons\Horizons_LG_CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml` | `EVENTTRIGGER_HZ_LG_PULSE` (+ inert `EVENT_HZ_LG_PULSE_1`), `EVENTTRIGGER_HZ_LG_SURVEYORS` (+ `EVENT_HZ_LG_SURVEYORS_1` / `_2`) | generated, final |
| `XML\GameText\Modules\Horizons\Horizons_LG_CIV4GameText.xml` | 83 keys: pulse, proclamation (3), prospectors (2), the question (7), 69 thread names | generated |
| `_work\gen_lg.py` | THE generator (data module + XML + texts; `--check`); report `_work\gen_lg.log` | |
| `_work\apply_core_patch_lg.py` | `check | apply | revert --root R [--payload D]` (BA's script, LG's fence and files) | |
| `_work\bindings_lg.py`, `proof_patch_lg.py`, `test_gen_lg.py`, `py_check\*` | the proofs (section 6) | |
| `art_LG.tsv` | one event picture `hz_lg_surveyors` (the question) | |

Run order: `python _work\gen_lg.py` -> `python tools\validate_r11.py staging\LG` -> the proofs of section 6.

## 2. Ages of Glory - the route and why

**Route: round 8's pulse, not an event with a callback.** One trigger `EVENTTRIGGER_HZ_LG_PULSE`, `iWeight -1`,
`PythonCanDo hzGrandeurPulse`, which does the work and ALWAYS answers False (exactly `HzCrescendo.pulse`, proven in
the game in round 8). Engine path (read): `CvPlayer::setTurnActive(true)` -> `doTurn()` (CvPlayer.cpp 12271-12275) ->
`if (!isNPC()) doEvents()` (3844-3847) -> every trigger of weight -1 -> `trigger(e)` -> `initTriggeredData(e, true)` ->
`PythonCanDo` (22641-22647, 21337-21343): once per game turn per player that is no NPC, humans and AI alike, at the
start of its turn. The brief's alternative (a trigger whose CanDo says yes and whose event callback starts the Age)
**cannot meet "no popup"**: a FIRED trigger opens `BUTTONPOPUP_EVENT` for a human (`CvPlayer::trigger`, 22852-22858;
`CvDLLButtonPopup::launchEventPopup` 2332-2372 shows it whenever one event is possible). A trigger that never fires is
never marked fired, so it stays possible without `bRecurring` (`isEventTriggerPossible` 23066). A per-player memo makes
a second call in the same turn (debug tools, `CyPlayer.initTriggeredData`) a no-op.

**The cut-off.** `R11-CUT` judges an event trigger by its technology: the pulse carries `OrPreReqs` = the ten enabled
technologies of live column 25 (`research\save_techs.tsv`; `isEventTriggerPossible` 23071-23087 needs one of them). So
nothing of LG runs for a player before it crosses the cut-off column - the player's game (column 24) is silent until
its first column-25 technology. No capstone or round-11 resource exists before that anyway.

**What an Age is.** `n = CyPlayer.getGoldenAgeLength() // 3`, at least 4 (`getGoldenAgeLength` = GOLDEN_AGE_LENGTH x
speed percent x (100 + the player's golden-age modifier), CvPlayer.cpp 9560-9563, CvGame.cpp 3167-3170; GOLDEN_AGE_LENGTH
= 4, `GlobalDefines.xml` 641; Snail 600). Snail: 24 -> **8 turns**; Normal 4 -> 4 (the minimum); Eternity 40 -> 13. I
used the PLAYER's length (it includes golden-age traits), as every engine golden age does (great people, CvUnit.cpp 11127;
a golden-age building, CvCity.cpp 14467); without such a trait it is "the normal length at the game's speed".
`changeGoldenAgeTurns(n)` (9495-9558): from 0 the engine starts the golden age itself (yields, anarchy ended, its own
"golden age has begun" message to everyone who met the player, a replay line, `onGoldenAge` which C2C leaves empty -
no popup); a running one is simply lengthened by n. The pulse runs AFTER doTurn's golden-age decrement (3666, 3823-3831),
so n turns are n full city turns.

**The proclamation (messages only).** `CyInterface.addMessage(..., MESSAGE_TYPE_MAJOR_EVENT, capstone button, ...)`
- on screen and in the turn log - to every living player whose team has met the builder's team ("The Age of the Kiln
has begun in America."), to the builder's own team with "A golden age of 8 turns begins." / "Our golden age is
lengthened by 8 turns." and an arrow to the capstone's city; plus `CyGame.addReplayMessage(REPLAY_MESSAGE_MAJOR_EVENT)`.
A builder nobody has met: only its own team hears it. Players that have not met it get no coordinates, ever.

**Text parameters - proven.** One parameterised key `TXT_KEY_HZ_LG_AGE_PROCLAIMED` "The Age of %s1 has begun in %s2."
filled with the thread's own key (`TXT_KEY_HZ_LG_THREAD_KILN` "the Kiln", 69 keys) and
`CyPlayer.getCivilizationShortDescription(0)`. The engine's text system takes string arguments through
`CyTranslator.getText(key, (a, b))`: the live core does exactly that with two strings in `PY\Contrib\
autologEventManager.py` 886 (`TXT_KEY_AUTOLOG_DECLARES_WAR` "%s1 declares war on %s2", `XML\GameText\
AutoLog_CIV4GameText.xml` 264-265), and round 8's `TXT_KEY_HZ_CRESCENDO_MARKER_OWN` (%s1) runs that way in the game.

**Memory.** ONE SdToolKit value `("Horizons", "grandeur")` = `{"p": {player: {"civ": Type, "ages": {capstone Type:
turn}}}, "pr": {...prospectors...}}` - BugData pickles it into the save (round 8's `crescendo` value, probe P16). Read
only when the player owns a capstone (a dictionary lookup), written only when something is proclaimed or placed. The
Age is recorded BEFORE it is proclaimed, so a failure can never repeat it. A slot taken over by another civilization
starts afresh. Without SdToolKit nothing is proclaimed (it could not be remembered: it would come again every turn).

**Cost.** Per player per turn: 5 calls + one `CyPlayer.getBuildingCount` per capstone of the game (69; a stored count,
independent of the number of cities). Measured on the fake: 75 calls for a player without capstones, 78 for one that
owns all 69 (all proclaimed) with 160 cities; a proclaiming turn with the capstone in the 160th city 289 calls (the city
search for the arrow). At round 8's measured 1-2.5 microseconds per engine call: about 0.1-0.2 ms per player per turn.

**A capstone built before round 11 was installed** (an older game: rounds 7 / 8 capstones): the first pulse finds it
owned and unproclaimed and proclaims it - ONE per player per game turn, in table order (round 7, round 8, round 11,
thread order inside a round), never a burst; a player with 20 old capstones gets 20 Ages on 20 turns (20 x 8 turns of
golden age at Snail, back to back). The AI gets exactly the same (same code path, same numbers). The player's current
game has none (Ancient era), so this matters for older saves only.

**Edges.** NPCs (barbarians, animals) never; a dead player never; minor civilizations yes (they are civilizations).
Two capstones built in one turn: one this turn, the next on the next turn. Lost capstone rebuilt: no second Age (once
per civilization). Under `GAMEOPTION_NO_EVENTS` doEvents returns at once (22617): no Ages, no prospectors.

## 3. The story pacer (decision 11)

`hzGrandeurStoryTurn`: stateless; a story of `HzGrandeurData.STORIES` (trigger Type -> (era, rank 0-5)) may fire only
when `game turn % 48 == (8 x rank + 2) % 48`; any other trigger True; any error True (as rounds 7 and 8). The era window
is the triggers' own XML (technology + ObsoleteTechs), as in rounds 7 and 8 - the pacer adds none.
**One deviation, said plainly:** decision 11 writes "turn % 48 == 8 x rank". Round 7's stories own the turns that are
multiples of 8 (`HzTapestry.storyTurn`: slot 8r), round 8's the turns 8r + 4 (`HzCrescendo`, STORY_SHIFT 4 for exactly
this reason). Slot 8r would put round-11 stories on round-7 turns, so I followed round 8's precedent: `STORY_SHIFT = 2`,
slots 2 10 18 26 34 42. Setting the constant to 0 gives the decision's literal reading.
Data: `gen_lg.py` reads `staging\EA|EB|EC\stories_<B>.tsv` (`trigger era rank thread tech`), works with 0-3 files and
reports which (proof: `_work\test_gen_lg.txt`); era = `01`-`10` (or `_E<nn>_` of the Type); ranks EA 0/1, EB 2/3, EC 4/5
(a batch that writes 0/1 is moved to its pair); each row is checked against the batch's staged trigger XML when it
exists (`PythonCanDo hzGrandeurStoryTurn`, `iWeight -1`). EA, EB and EC are still revising: an earlier run took 60
stories with 0 problems; the last run took 55 and reported 5 rows (EA E09 rank 2, EB E09 rank 99 twice, EC E06 / E09
rank -1) - left out of the table, so those triggers are NOT paced (storyTurn answers True for a trigger it does not
know, as rounds 7 and 8) until their batches fix the rank and `gen_lg.py` runs again. Test S5 runs the real table
through the pacer (each story once per 48 turns, no two of an era on one turn).

## 4. The prospectors and the surveyors' question (WM's 14 map resources on a running map)

Built on WM's staged spec: `staging\WM\prospect_WM.tsv` (14 Earth resources, every row `first_copy_guarantee` "yes,
where honest") and `notes_WM.md` "The running game" 1-7, with the coordinator's two rulings of 2026-11-28: (1) ASK FIRST
- the human player gets ONE question, once, in rounds 7 / 9's form, and only then is anything placed, paced; AIs get
theirs without a question; (2) round 7's Prospectors must not place WM's resources.

**The question** (`EVENTTRIGGER_HZ_LG_SURVEYORS`, round 9's `EVENTTRIGGER_HZ_LODES_SURVEY` form exactly: `bGlobal` 1,
`bRecurring` 0, `iWeight` -1, `iPercentGamesActive` 100, both events `bGlobal` 1; plus the column-25 `OrPreReqs` of the
cut-off). Choice 1 "Send the surveyors out." (`PythonCanDo hzGrandeurCanSend` - greyed when no missing resource has
ground; `PythonCallback hzGrandeurDoSend` - records yes, one message "The surveyors set out: N kinds ..."); choice 2
"Not now." (`PythonCallback hzGrandeurDecline` - records no; help: "The question will not come again, and these
resources will not be placed."). Decline is handled as rounds 7 and 9 proved it: the trigger has fired, so the
question never comes again, and nothing is placed - there is no "decide later" in those rounds' Prospectors / survey
(round 9's choice 2 "Not now" is final, its help says so), so there is none here. Gate (`canAsk`, WM 1): a human player
(or the bench's test switch, as rounds 7 / 9), not WorldBuilder, the prospectors have looked at the map (the record
exists, its work set is not empty), not answered yet, at least ONE of WM's resources has no copy (DECISIONS_R11 21; was two thirds), at least
one missing resource has ground - from the pulse's own reading (14 turns on the player's map, see below), so the
question costs no whole-map scan of its own - and no other round's question may come this turn (round 9's
`_roundSevenFirst` rule widened to round 7's AND round 9's gates: LG says no in the first turn it sees such a gate hold
and asks in a later one). Text: WM's recommended wording ("Surveyors and traders bring word of riches no one has marked
on our maps: groves, seeps, shoals and sands. Shall we send them out? ..."). Event picture `hz_lg_surveyors` requested in
`art_LG.tsv`.
**AIs.** An AI player is never asked. "AIs get theirs without a question" - read as: in a game without a living human
seat the resources are placed without a question (record `ask` = 2). In a game with a human, the human's answer holds
for the whole map (bGlobal, as round 9: "Whatever we decide holds for every nation"); WM's guarantee is for the human
player only (WM 5), so an AI never gets a guarantee copy. If the coordinator meant AIs to get guarantee copies of their
own, that is one switch in `_guarantee` (`_isAsked` -> any non-NPC player) - tell me.

**The placement** after "yes" (or in a game without a human), WM's rules:

| WM | asks | LG |
|---|---|---|
| 2 where | `canHaveBonus`; never a city plot, a plot with a resource, ANY improvement, a `bNoBonus` feature; a resource with no plot inside its latitude limits is read once more without them | the same, re-checked on the LIVE plot at every placement (`CvPlot::canHaveBonus` refuses an existing resource and a `bNoBonus` feature itself, CvPlot.cpp 2780-2790); the latitude retry is a second reading pass for those resources only, `canHaveBonus(i, True)` for them from then on |
| 3 how many | round 7's `_target` at the eligible count (improved plots included), minus the copies that stand | the same, rolled ONCE per game per resource after "yes" and kept in the record (a reload never re-rolls it); copies the engine's discovery adds count |
| 4 spacing, spread | own range, same area, no class / cluster; one copy first on each land mass / water body of 100+ plots with ground, most ground first, "until the target is used"; then uniform | `_spreadPick` while a resource is below its count (`CyArea.getNumTiles` >= `SPREAD_AREA` 100); then the resource furthest below its count, uniformly; spacing `_spacingOk` on the live map with round 7's `_ranges` |
| 5 guarantee | for the human, on the first turn his team knows `TechReveal`: if no copy stands on a plot he owns in his cities' work radius, ONE extra copy there - unworked plots first, then worked; featureless first; random among equals; own range NOT applied, but not touching another copy; no such ground: nothing; once per resource per game | `_guarantee` / `_guaranteePlot` exactly so; the work radius is round 9's `HzFirmament._cityPlots` (radius 1 under "larger cities" - ON in the player's game - unless the city works a farther ring; `getNumCityPlots` has no binding), "worked" = `CyCity.isWorkingPlot(CyPlot)`; one look (`GUARANTEE_TRIES` 1); remembered in the record (`g`) |
| 6 report | one line after choice 1; per find a line only if the human knows the reveal technology | the "surveyors set out" line; then one line per deposit to the plot's OWNER only if his team knows the reveal technology and has revealed the plot ("Surveyors report a new source of X near <city>" for a guarantee, "... in our lands" otherwise) |
| 7 interplay | exclude WM's Types from round 7's `_newMapBonuses()` | done - see below |
| when (copies) | "first human turn after install (one question)" | the question comes once the pulse's reading is done (the pulse runs from the first column-25 technology of any player: the cut-off); deposits from the next turn on, ONE per game turn in the whole game - never a burst |

The reading: `PROSPECT_CHUNK` = 2,000 plots per turn (Giant Sol 164 x 164 = 26,896 plots: 14 turns; the latitude
second pass, if any resource needs it, 14 more), session memory (a reload reads again; the record keeps everything
that matters). Estimated cost on the player's map (UNVERIFIED in the game): about 5,000-9,000 engine calls = 10-20 ms
on a reading turn, a few hundred calls on a placing turn, one dictionary lookup per turn once everything is settled.
Re-used vs copied: CALLED from the installed `HzTapestry.py` (round 7, proven in the game): `_bonusTerrains`,
`_target`, `_ranges`, and for the question's wait `_newMapBonuses` / `_missing` / `PROSPECT_SHARE`; from the installed
`HzFirmament.py` (round 9): `_cityPlots`, `_lodes`, `_missingLodes`, `SURVEY_SHARE`. COPIED: the spacing test (it must
read the live map turns after the reading; round 7's works on a snapshot inside one callback). Neither module can be
removed while round 11 is installed (rounds go back in order); each call is guarded anyway.

**Round 7's Prospectors leave WM's resources alone - the route and the proof.** Route: a PATCH_PAYLOAD description,
exactly as round 9 patched round 7 (`staging\BA\Python\patch_hztapestry_BA.md`): `Python\patch_hztapestry_LG.md`, two
fenced insertions into the pack file `HzTapestry.py`, applied by `_work\apply_core_patch_lg.py` (HzTapestry.py as a
PACK file: no backup; TX's script rewrites it at every install, then DA's, BA's and LG's patch it, BATCHES order) and
by its `gather_final()` for final/'s copy (the LG contract integrate.py already calls, round 9's BA rule). The
insertions make `_newMapBonuses()` drop every Type of `HzGrandeurData.PROSPECT` - the same generated list LG's own
prospectors place, so the exclusion follows WM's table automatically; without `HzGrandeurData` the set is exactly the
old one. `_newMapBonuses` is the ONE source of round 7's set: its gate (`_missing`), its placement (`_doProspect`), and
round 9's wait (`HzFirmament._roundSevenFirst`) all read it. How round 9 handled its BR resources (for comparison): it
did NOT exclude them - round 7 places BR's 14 too, and BA inserted its first-copy rule into round 7's `_doProspect`;
for WM the coordinator wants exclusion, so LG excludes. Proofs: test H1 (the payload applied as written to the
installed HzTapestry.py: round 7's set = the BONUS_HZ_ map resources that are not WM's), H2 (without HzGrandeurData:
the old set), H3 (two fenced blocks); proof (d): apply / check / revert byte-identical on a scratch copy, TX's / DA's /
BA's checks of HzTapestry.py still "applied" after LG's, and `gather_final` gives final/'s copy the same bytes as the
install (idempotent); compile check of the patched HzTapestry.py in python24.dll.

Interplay summary: in the player's game (begun with rounds 7 and 9) neither earlier question will ever come; WM's
resources come only through LG's question. In an OLDER game, round 7's question (if still pending) and round 9's come
first, each alone in its turn; they no longer touch WM's resources; LG asks afterwards.

## 5. Screens (decision 6.6) and the civic tables

* **Foreign Advisor** (`patch_screens_LG.md` 1, after `dx = iSize0 + 8` in `drawInfo`): `dx = min(dx, max(24, (xRes - 46)
  // (iCivicOptions + 5)))`, `iSize1 = min(iSize1, dx - 8)` - the civics notes' two lines (`//` for Python 2.4's integer
  division, a floor of 24 px, inside try/except). 21 categories, step / icon: 1920 72/56 (unchanged), 1680 62/48, 1600
  59/48 (icons unchanged), 1440 53/45, 1366 50/40 (icons unchanged), 1280 47/39, 1024 37/29; a row that fits is unchanged.
* **Civics screen, icon display** (`patch_screens_LG.md` 2, after `dx = iSize + 12` in `drawCivics0`; my addition, the
  civics notes call it optional): when the LONGEST category row would run off the panel, every row gets the step that
  fits (1440: 66/54, 1280: 58/46); 1366 and up unchanged with 21 civics. The list display (the player's) is untouched.
* **HzTapestry's tables need nothing.** `civicColumns` already titles every category beyond 15 from
  `TXT_KEY_CIVICOPTION_ABBR_<Type>` (IA / IB / IC stage "Fam.", "Urb.", "Doct." - checked), and `sortCivicLists` /
  `CivicDisplay` are generic; `KNOWN_CIVIC_OPTIONS = 15` stays (it is the number the advisor names by hand). Test C4 runs
  the installed `civicColumns` with 21 categories.

## 6. Proofs (last lines)

| | proof | file | last line |
|---|---|---|---|
| a | both modules, the wrappers and the four patched files (3 core + HzTapestry.py) compile in the game's `python24.dll` | `_work\py_check\compile_py24.txt` (`prepare_compile.py` + `compile_lg.py` via `run_py24.ps1`) | `RESULT: 7 files compiled, 0 failed` (Python 2.4.1) |
| b | every engine call -> its compiled binding (file:line, class, signature); exe classes by their live use; enums; struct fields; the pack functions called | `_work\bindings_lg.txt` | `RESULT: 86 method names, 3 enum values, 2 struct fields checked; 0 FAIL` |
| c | offline test, strict fake engine, the installed HzTapestry WITH LG's payload applied as written, the installed HzFirmament, the real GameText and generated tables | `_work\py_check\out_py24.txt`, `out_py3.txt` (identical but the interpreter line) | `RESULT: 128 checks, 0 failed` |
| c' | gen_lg with 0 / 1 / 2 / 3 story files and both prospect formats | `_work\test_gen_lg.txt` | `RESULT: 10 checks, 0 failed` |
| d | apply / check / apply again / revert on a scratch copy of the installed `Assets\Python` (4 files); AY TX DA BA checks unchanged; byte-identical after revert; `gather_final` = the install's bytes | `_work\proof_patch_lg.txt` | `RESULT: 23 checks, 0 failed` |
| e | `python tools\validate_r11.py staging\LG` | `_work\validate_lg.txt` | `ERRORS: 0  WARNINGS: 0` (no name clash) |

The offline test covers: first capstone; a second call in the same turn; two capstones in one turn (one now, one next
turn); a capstone during a running golden age (5 + 8); save / load between (no repeat, the new one proclaims); a turn
that runs backwards; four capstones from before the install (four turns, never two at once); AI builder; a builder
nobody met; NPC / dead / out-of-range players; a civilization change in the slot; six speeds and a +50 golden-age
modifier; 160 cities with all 69 real capstones (cost); SdToolKit missing; engine failures; every text key and its
parameter count against the generated GameText file; the pacer over a whole period for every era (slots, never on a
round-7 / round-8 turn) and the real story table; round 7's set with LG's payload applied as written (H1-H3); the
question (no question while reading - incl. the latitude second pass -, never to an AI, help lines, nothing placed
before the answer, yes -> paced deposits, "not now" -> nothing ever, no human seat -> no question and placement, the
bench test switch, the one-turn wait for round 7's gate, all of them already standing -> no question, WorldBuilder);
the prospectors (first look, the reading, one deposit per game turn, the human's guarantees first - on his own land
in his work radius, water for a sea resource, waiting for the reveal technology, unworked plot first, own range not
applied but no touching copy, radius 1 under "larger cities", no ground: one look then settled, AI none -, the spread
by area size "until the target is used" with areas under 100 plots left out, never on improved / resource / city plots,
class spacing incl. the guarantee copy, the count plus the guarantees exactly, the count rolled once after the answer,
messages only to owners who can see, reload in the same turn and later, a new map, a table extended later,
determinism, an empty table, the real 14-resource table); every text key asked and its parameters; the two screen
insertions executed as written for 1024-2560 pixels.

## 7. For the tools engineer (r11-tools-b; R11_TOOLS.md 147-150)

* **A second pack file:** `PACK_FILES['Python/Contrib/HzGrandeurData.py'] = 'LG'` (round 8's pattern for
  HzCrescendoData) - HzGrandeur imports it at module level; without it the module does not load (then the wrappers'
  safe defaults hold: no Age, unpaced round-11 stories). `rehome_model.PACK_PY` likewise if it lists pack Python.
* **Payload:** `PATCH_PAYLOAD['LG'] = ('wrappers_LG.py', 'patch_screens_LG.md', 'patch_hztapestry_LG.md')` (three
  files). If final/ lacks any, the script and `gather_final` fall back to `staging\LG\Python` (BA's rule), so a missing
  entry does not break an install - but final/patches/LG should hold all three.
* **Core files patched** (each kept as `.pre-horizons.bak` if no backup exists yet - all three already have one):
  `EntryPoints\CvRandomEventInterface.py`, `Screens\Advisors\CvForeignAdvisor.py`, `Screens\Advisors\CvCivicsScreen.py`.
* **A pack file patched:** `Contrib\HzTapestry.py` (TX's; no backup), after DA's and BA's patches; `gather_final(final_assets,
  payload_dir)` is defined and gives final/'s copy the same two insertions (integrate.py already calls it, line ~1185).
  `integrate check --deep` must therefore expect HzTapestry.py with TX + DA + BA + LG blocks once LG is gathered.
* **Hooks** (all through the staged script): `hzGrandeurPulse`, `hzGrandeurStoryTurn`, `hzGrandeurCanAsk`,
  `hzGrandeurCanSend`, `hzGrandeurDoSend`, `hzGrandeurDecline`, `hzGrandeurAskHelp`.
* **Block order** in CvRandomEventInterface.py: `original, DA (crescendo), BA (firmament), LG (grandeur), TX (tapestry),
  AY (atlas)` - LG's script inserts before the trailing run but after crescendo and firmament (`STAY_AFTER`); proof (d)
  shows AY / TX / DA / BA still "applied" after LG.
* **Re-homes:** LG is the round's re-home owner; `tools\rehome_apply_r11.py apply` will write
  `Modules\Horizons\zDepend_Horizons_LG_CIV4*Infos.xml` here - I wrote none and `gen_lg.py` never touches them.
* `tools\hz_validate`'s hook check already finds `hzGrandeurPulse` / `hzGrandeurStoryTurn` through my staged script
  (validate_r11: 0 errors), so EA / EB / EC can name `hzGrandeurStoryTurn` as soon as LG is staged.
* Removal of LG: `apply_core_patch_lg.py revert` (byte-identical, proof d) + its files. The record value
  `("Horizons", "grandeur")` stays harmless in old saves. Deposits LG placed are WM's Types and stay on the map while WM
  is installed (removing WM strips them: round 7's G8 rule, warnings, no crash). LG and WM do not depend on each other
  at load: without WM's resources the table entries are simply skipped.

## 8. Waiting for other batches

* **EA / EB / EC**: all three files staged but being revised: the last run left out 5 rows with a rank outside the
  batch's pair (EA E09 "A Hundred for Centuries" rank 2; EB E09 "Every Breath" and "Midwinter Greetings" rank 99; EC
  E06 "Meet Me in New York" and E09 "Submarine for Kraken Mare" rank -1) - 55 stories in the table, eras 7-9 short.
  Those triggers run unpaced until fixed. After their final run: `python staging\LG\_work\gen_lg.py` (0 PROBLEMS wanted).
* **WM**: `prospect_WM.tsv` and its BonusInfo XML staged; all 14 rows taken, every Type a map resource, 0 problems.
  WM's spec is followed (section 4); its "first human turn after install" is replaced by "once the reading is done"
  and the copies are paced (one a game turn).
* **Thread batches**: the 30 capstones are all staged and found; `gen_lg.py` reports a thread that drops or renames its
  `BUILDING_HZ_CAPSTONE_<WORD>` as a PROBLEM.
* Coordinator: STORY_SHIFT 2 vs decision 11's literal 8r (section 3). Also noted, not mine: round 8's "The Crafts
  Remembered" (`HzCrescendo._ruleCrafts`) counts only round 7 + 8 capstones; whether round 11's 30 should count is the
  coordinator's call (one tuple in `HzCrescendoData`, regenerated by DA's `gen_da_data.py`).

## 9. What only the game can show (the bench list; short request: BENCH_REQUEST_LG.md)

Log lines the module writes (stdout -> `PythonDbg.log`), exactly:
`HzGrandeur: the Age of TXT_KEY_HZ_LG_THREAD_<WORD> for player <p> (<capstone Type>): <n> turns of golden age[ added to a
running one] (turn <t>)`; `HzGrandeur: prospectors: <k> of <m> new map resources looked at have no copy on the map[ -
nothing to do for them]`; `HzGrandeur: prospectors: the question was answered yes|no by player <p> (turn <t>)` (or `... a game without a human
seat - no question, the resources are placed`); `HzGrandeur: prospectors: <Type> at (<x>, <y>), guarantee|area|more
copy, <n> on the map, <n> wanted (turn <t>)`; `HzGrandeur: prospectors: copies done - <Type> <have>/<want>, ...`. Failures go to `PythonErr.log` as `HzGrandeur: <where>
failed (<error>) - safe default used ...` - expected: NONE. Helpers for a scenario: `HzGrandeur.agesReport(p)`,
`HzGrandeur.prospectReport()`, `HzGrandeur.selfCheck()`, `HzGrandeur.ageLog`, `HzGrandeur.prospectLog`,
`SdToolKit.sdGetGlobal("Horizons", "grandeur")`.

| id | do | look at / expect |
|---|---|---|
| G1 | new Sol game (Duel) with LG + the thread batches + IA IB IC staged | no `HzGrandeur` line in PythonErr.log; `xml.log` 0 FAILED; `HzGrandeur.selfCheck()` == [] once EA EB EC WM are staged (before: their entries listed) |
| G2 | the same game before any column-25 technology, 5 turns | no `HzGrandeur:` line at all (the pulse is gated by OrPreReqs) |
| G3 | give the human team a column-25 technology (e.g. TECH_TRADE), end the turn | with WM's table: the "looked at" line once; on a new map "0 of <m> ... nothing to do" and never again |
| G4 | put a capstone into the human's capital by Python (`pCity.changeHasBuilding(i, True)`, as DA's bench did), end the turn | next turn, start: the engine's "golden age has begun" message AND ours in the message area and the turn log ("The Age of the Kiln has begun in America. A golden age of 8 turns begins." at Snail), golden-age turns shown 8, NO popup; the Age line in PythonDbg.log; `agesReport(0)` shows the turn |
| G5 | a second capstone while the golden age runs | "... Our golden age is lengthened by 8 turns."; turns = remaining + 8 |
| G6 | three capstones in one turn | three Ages on three consecutive turns, one log line per turn |
| G7 | save, reload, play 3 turns | no Age repeated; the record survives (`sdGetGlobal`) |
| G8 | a capstone for a met AI, and one for an AI the human has not met | the human reads "The Age of ... has begun in <civ>." (no arrow) for the first, nothing for the second; both AIs' golden-age turns grow |
| G9 | the player's save (COPY, Giant Sol, Snail, column 24), WM staged | loads clean; silent until a column-25 technology (give one, e.g. TECH_HZ_LIME_MORTAR = Bitumen's reveal); the reading: 14 turns (26,896 plots / 2,000; "prospectors: 14 of 14 new map resources looked at have no copy" first), then THE QUESTION once, to the human only: WM's text, choice 1 "Send the surveyors out." with "14 kinds ..." help (or fewer), choice 2 "Not now."; nothing placed before the answer; per-pulse time on reading turns (estimate 10-20 ms - measure) |
| G9b | choice 1 in a copy of G9 | "prospectors: the question was answered yes ..."; the "surveyors set out" message; from the next turn ONE deposit per game turn: first the human's guarantee for each resource whose reveal technology his team knows (Bitumen after Lime Mortar: a plot he owns in a city's work radius - radius 1 under "larger cities" -, unworked first; "Surveyors report Bitumen near <city>"), then one copy per land mass / water body of 100+ plots, then uniform; never on an improved / resource / city plot (WorldBuilder); a reload: the reading again, no second question, no double deposit; finally "prospectors: copies done - ..." |
| G9c | choice 2 in another copy | "answered no"; nothing placed for 50 turns; the question never again; round 7's Prospectors never place WM's resources (`HzTapestry._newMapBonuses()` holds none of them; in an OLDER test game whose round-7 question is pending, its help names no WM resource) |
| G10 | after EA EB EC: a game in one era, autoplay ~100 turns | round-11 story popups only on turns % 48 in {2, 10, 18, 26, 34, 42}; never on the turn of a round-7 / round-8 story |
| G11 | pictures: Foreign Advisor, Info tab, at 1920 / 1440 / 1366 with the 21 categories; civics screen in the ICON display at 1440 / 1280 | every civic icon of a row inside the panel, titles "Fam." "Urb." "Doct."; the favourite-civic column visible; icons smaller only where the row would not fit |
| G12 | an old save with many capstones (e.g. a COPY of the 161-city game, if it still loads) | first turn: at most one Age per player per turn; PythonDbg shows one Age line per player per turn; pulse time |
