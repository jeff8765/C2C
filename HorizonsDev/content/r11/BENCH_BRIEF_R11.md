# Round 11 - brief for the bench owner

Round 11 ("Grandeur") is written, reviewed, integrated and proved in a sandbox (install, removal, all byte for
byte). NOTHING of it has ever run in the game. You are the first to see it there: you put it on a TEST STAGE in
the real game, run the tests below, take the stage off again, and say whether the round can be installed.
`HZ` = `<mod>\HorizonsDev` (your working directory); `<mod>` = the Caveman2Cosmos folder above it.

## Read first

- `content\r11\AGENT_RULES_R11.md`; `content\r11\DECISIONS_R11.md` decisions 5, 16, 21, 27, 28, 29 (skim the
  rest); `content\ROUND11_GUIDE.md` (what the round is); `content\r11\review\INTEGRATION_R11.md` section 0.
- `tools\INSTALL_PLAN_R11.md` - sections P, S, 1, 2 and 5 are YOUR command sequence (the "right:" lines say what
  each command must print); `tools\R11_TOOLS.md` entry "tools-B Part 4".
- How the bench works: `bench\SHOTS.md`, `bench\FIRMAMENT_TESTS.md` and `bench\TAPESTRY_TESTS.md` (the two most
  similar earlier rounds: scenarios `bench\scenarios\firmament_*.py`, `tapestry_*.py`, tools `bench\r7tools`,
  `bench\r9tools`), `content\r9\BENCH_BRIEF_R9.md`, `content\r10\STAGE4_BRIEF_R10.md`.
- Hard-won facts - READ these files in
  `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`:
  `civ4-launch-and-altroot.md`, `bench-pictures.md`, `tapestry-bench-findings.md`, `firmament-bench-findings.md`,
  `strata-bench-findings.md`, `crescendo-bench-findings.md`, `turn-profile-new-game.md`, `sol-map-size-limit.md`,
  `c2c-upgrade-hiding-rule.md`, `mouse-input-allowed.md`.
- The Python batch's own list: `staging\LG\_work\review_LG.md` and `BENCH_REQUEST_LG.md` (find it under
  `staging\LG`): checklist G1-G12.

## Rules that are never broken

1. NEVER start Civ4 with `/ALTROOT`. Launch only through the bench (`bench\bench.py`), as earlier rounds did.
2. NEVER modify, move or overwrite a file under the player's Saves folders. Work on COPIES the bench makes. The
   player's game: the newest autosave named in `content\r11\research\SAVE_FRONTIER.md` (turn 1500, Snail, C2C_Sol
   Giant, America / Lincoln, 16 cities).
3. Before every launch and before every write under `<mod>\Assets`: `Get-Process Civ4BeyondSword` must find
   nothing that you did not start. If a game is running that is not yours, the player is playing: stop, write
   nothing, end your turn and say so.
4. Never edit `<mod>\Assets\Python` while a game runs. After any interrupted bench run: `python bench\bench.py
   finish` at once. After any stop of your own work: `python engine\dllswap.py status` must say `in use: rebuilt14`.
5. `HorizonsDev` stays a HIDDEN folder. No whole-screen captures; no clicks or typing in any window but the
   bench's game window. Foreground picture runs (they bring the game window to the front of the player's screen
   for some minutes) only in step B6, all together, as briefly as possible.
6. A test stage must never be left on: every path out of your work ends with `python tools\test_stage.py remove`,
   the fingerprint diff "added 0, removed 0, changed 0" and `python tools\integrate.py check --deep` exit 0.

## Phase A - now (an art finisher is still rendering pictures; do NOT assemble or stage yet)

A1. Read. Write `bench\GRANDEUR_TESTS.md`: the test list below made concrete (scenario file, what it asserts,
    how long it runs), re-using the earlier rounds' scenarios and libraries wherever they fit.
A2. Write the scenarios (`bench\scenarios\grandeur_*.py`) and prove offline whatever can be proved offline (the
    earlier rounds have an offline harness that runs Python in the game's python24.dll - LG's proofs use it).
A3. Baseline of the game AS INSTALLED TODAY (rounds 1-10, language ladder v1), on a copy of the player's save and
    on one new Giant C2C_Sol game: the process's virtual size after load (the 32-bit exe dies near 4 GB; the
    Giant Sol game is known to start near 3.0 GB) and the load time. No timings of turns now (the renderer loads
    the CPU). Then END YOUR TURN with a short text: what is ready, the baseline numbers, what you need.

## Phase B - on the coordinator's word (after the art fix pass and `art\build_art.py promote`)

B0. Steps P and S of the install plan (assemble on the final staging), then section 1: the test stage.
B1. **Loads clean.** Game start to the main menu with the stage on: no XML error popup, no Python exception,
    `Xml_MissingTypes.log` handled as the memory files say (it goes stale), `PythonErr.log` empty,
    `resmgr.log` names no missing model or picture of round 11. A new game on C2C_Sol Giant starts. The copy of
    the player's save loads (the "recalculate modifiers" question: Yes), ends ten turns, saves to a NEW name,
    reloads. Virtual size against A3's baseline: **if the Giant Sol game with round 11 comes within 250 MB of the
    limit, stop and report - that is a release blocker the coordinator must decide.**
B2. **Data probes, no pictures** (one scenario dumping from the game's own data, compared with staging):
    every round-11 technology exists with its plan column and era and no technology is unresearchable (walk the
    prerequisite graph from the player's known technologies to the last column - every one reachable); every
    round-11 building, unit, promotion, civic, project, corporation, resource, improvement, event trigger exists
    by Type; the three new civic categories exist with their defaults and the right display names ("Urbanism");
    every round-11 unit is trainable in a city that has its technology and none of its upgrade targets' (the
    upgrade-hiding rule), with special attention to the 19 merge edges into earlier-pack units listed in the
    unit batches' reviews; the UM formations get their free promotions; the thirty traditions are granted by
    their capstones to a unit they are valid for; the `AnyonePrereqProject` chains of batch JB complete in order;
    ruling 29 (b): can a city build the Crowdfunding Platform before Blockchain Financial Services replaces it?
B3. **The Python batch LG**, its checklist G1-G12: an Age of Glory starts when a capstone is built (a third of
    a golden age, a message, no popup) and not twice for one capstone; the surveyors' question comes ONCE to the
    human while at least one of the 14 WM resources has no copy on the map, never under AI autoplay, places
    copies only on Yes (count them by resource; none on a tile with another resource, none in a city), and the
    answer survives save and load; the story pacer fires the round's 60 stories in their eras, never two in one
    turn; the cost of the map-reading turns in milliseconds on the Giant map.
B4. **Stories and events:** each of the 60 story triggers fired by force once on a suitable test game: popup
    text present, the costless choice present, no Python exception, effects applied.
B5. **Moving games:** AI autoplay, 150 turns from a new game and 60 turns from a late-era test game (earlier
    rounds have recipes for advanced starts and granted technologies), with the stage on: no exception, no
    assert, no hang; in the late game the AIs research round-11 technologies, build its buildings and wonders,
    train its units, found its corporations, and ADOPT civics up the four ladders (Language, Family, Urbanism,
    Doctrine) - report how far each AI climbed; a table of what was never built or trained by anyone (the
    candidates for "too weak" or "unreachable").
B6. **Pictures** (foreground; all in one session, then give the screen back): the technology screen at 181
    columns - scroll positions across the whole width, with round-11 technologies' icons, arrows and the three
    longest arrows visible - is it usable, does anything overlap or draw off the panel; the civics screen with
    the three new categories (does the layout hold with three more columns at 1366 and 1920 width; the Foreign
    Advisor too); a city screen with a WM resource in the resource list and a tile's help text showing its glyph
    at the SMALL font size, the same resource in the Civilopedia, a JC corporation and its headquarters star;
    one WN improvement drawn on a tile (a wrong KFM kills the exe - if the game dies here, that is the finding);
    six wonder splashes and six unit buttons in the city build list. LOOK at every picture (Read tool) and say
    what you see.
B7. **The player's game:** on the copy of the save: the language civic's new numbers show in the civics screen
    (the stage does not carry ladder v2 - say what it shows); the first round-11 technologies the player will
    meet (columns 25 to 30) with their costs against their core neighbours; ten turns timed back to back with
    and without the stage (now the renderer is quiet).
B8. Section 2 of the install plan: the stage OFF, fingerprint clean, `check --deep` 0.

## Faults

You are expected to FIND faults. A fault in content: fix it through the batch's generator
(`staging\<B>\_work\gen_<b>.py`; never hand-edit generated XML; Types and art ids never change), re-validate
(`tools\validate_r11.py`), re-stage, re-test - and record it. A fault in a tool: fix it, keep a `.bak_r11c` copy,
run `content\r11\tools_wip\selftest_r11.py`. A fault you cannot fix, or one that needs a design decision (a
screen that does not hold 181 columns, memory, a mechanic that does not work in the engine): describe it exactly,
with the evidence, and go on with the other tests. No helper agents.

## Report

`content\r11\BENCH_R11.md`, written AS YOU GO (a stop must leave a true record): per test what ran, the proof
line or the picture path, PASS / FAIL / NOT RUN; every fault with its fix; the numbers (memory, load time, turn
time, map-reading cost); what a human should still look at (for the smoke-test list, steps N1-N8). Long runs:
foreground wait loops with commands of at most 9 minutes; never wait for a background notice. Do not send
messages. End your turn with a final text of at most fifteen lines: verdict (install / install after these
fixes / do not install), the numbers, faults found and fixed, faults open, pictures to look at.
