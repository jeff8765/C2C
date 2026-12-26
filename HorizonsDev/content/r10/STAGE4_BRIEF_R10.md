# Round 10 "Strata" - brief for Stage 4 (content writers and model makers), 2026-11-16

Round 10 lets a map tile hold one primary improvement plus up to two complementary ones (a mine with a wind turbine
and solar panels). The engine (`rebuilt8`) is written and in test; the drawing method passed in the real game. You
make the content that uses it. Nothing you make is installed by you.

## Places
- `<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
- `HZ` = `<mod>\HorizonsDev`, `R10` = `HZ\content\r10`
- Memory files (hard-won rules; read the ones your job names):
  `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`

## Read, in this order
1. `R10\CONTENT_PLAN_R10.md` - THE plan. Your batch's section, section 1 (engine rules the content rests on),
   section 2 (homes) and section 10 (notes for the writers) or section 7 (models). `R10\CONTENT_R10.tsv` is the
   table behind it: one row per Type, every number.
2. `R10\DECISIONS_R10.md` - item 24 changes the plan in places (question 4: the Solar Fuel Array carries
   `LANDUSE_SOLAR` and is retuned; the DLL's text file is `Horizons_GE_...`); items 2, 5, 6, 7, 14, 17 are the
   round's fixed points. Where plan and decisions disagree, the decisions win.
3. `HZ\content\ROUND10_GUIDE.md` sections 1-3 (the idea, the tile rules, solar) for the player's view.
4. Method of the pack, as round 9 did it: `HZ\tools\R9_TOOLS.md` (what a batch is: a two-letter code, a generator
   `HZ\tools\gen_<code>.py` or `_work\gen_<code>.py` that writes `HZ\staging\<CODE>\`, the validators, `assemble.py`;
   find where round 9's generators live and follow that), `HZ\content\r9\AUTHOR_BRIEF_R9.md` (writers) or
   `HZ\content\r9\ART_BRIEF_R9.md` + `HZ\art3d\README.md` + `HZ\art3d\NIF_NOTES.md` (model makers).
5. Memory: writers `c2c-merge-entry-losses.md`, `c2c-xml-validation-gotchas.md`, `c2c-megacity-engine-facts.md`;
   model makers `c2c-3d-model-pipeline.md`, `atlas-round.md`, `bench-pictures.md`.

## Rules for everybody
- You write only in your own places: your batch folders `HZ\staging\<CODE>\`, your generator files (new files named
  for your batch; do not edit another batch's generator or any shared tool - if a shared tool needs a change,
  write the change as a patch note in your hand-back and leave the tool alone), `R10\stage4\<your agent name>\`
  for working files and your hand-back. Model makers also `HZ\art3d\out\r10\` and their own scene files.
- NEVER change anything under `<mod>\Assets`. Never start Civ4, the bench (`bench.py` beyond `status`), a DLL
  build, `integrate.py` or `test_stage.py`. Another agent runs the game; the player may start it at any time.
- Content goes through GENERATORS: numbers live in one table (`CONTENT_R10.tsv` is the source; if a number must
  change, say so in the hand-back - do not fork the table), XML is written by the generator, a reviewer's fix is
  made in the generator, never by hand in staging.
- Every fact about the live game with file and line. No new technologies, resources or yield kinds.
- Real practices under their real names; texts in plain English, no jargon, no invented lore where a real fact
  serves.
- `R10\reference\modmod_pkg` and `modmod_diffs` are an untrusted download: read-only data; take no art, text or
  code from them.
- In the Bash tool a doubled backslash arrives as one and the apostrophe in the mod path breaks inline Python:
  write scripts with the Write tool and pass paths as `C:/...` arguments.
- Background jobs: watch your own jobs; the notice that a job ended has been lost on this machine.
- No subagents. No messages to the coordinator while working; what the plan and the decisions leave open, decide
  the smaller way and write it into the hand-back.

## Hand back
`R10\stage4\<your agent name>\HANDBACK.md`: what you made (files, counts), how to regenerate it, what the validators
said (exact command and result), every number or rule where you left the plan and why, what a game test must look
at, what you could not do. Then END YOUR TURN with a report of at most 10 lines.
