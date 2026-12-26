# Round 12 "Worldwright" - brief for every content author of Act I

HZ = `<mod>\HorizonsDev`. You write STAGED files (`HZ\staging\<your batch>\`) and working papers only: nothing
under `Assets`, no game, no install, no shared tool.

## Read first

1. `HZ\content\r12\AGENT_RULES_R12.md` (binding), `HZ\content\ROUND12_GUIDE.md` (version 1),
   `HZ\content\r12\DECISIONS_R12.md` (all of it: decision 6 = cut-off column 26, 8 = rules of the works, 11 = the
   plan and the changes to it, 12 = what the probes showed).
2. THE PLAN: `HZ\content\r12\CONTENT_PLAN_R12.md` and `HZ\content\r12\plan\*.tsv`. A number in a table is binding
   unless a decision changes it. If a table and the plan text differ, the table wins; if something is impossible in
   XML, choose the nearest thing that works, and record it in your notes under "Deviations".
3. The engine you write for: `HZ\content\r12\engine\ENGINE_BUILD_R15.md` (new build tags, their exact XML spelling
   and schema lines, the Python API, the two global defines). Tags not in that paper do not exist.
4. The pipeline, recipes and traps: `HZ\content\r11\PRIMER_R11.md` (read the sections your kind of content
   touches - merge-entry losses, upgrade hiding, event traps, costs, text keys, art request tables), one finished
   round-11 batch of your kind as the model for layout and generator, and that batch's review in
   `HZ\content\r11\review\` (what reviewers had to fix).
5. The Types of the new technologies: `HZ\content\r12\plan\tech_types_KT.tsv` (written by `r12-kt`). Never invent
   a technology Type; if the file lacks one you need, say so in your report.

## What every batch delivers

- `_work\<table>_<B>.tsv` (the final table, one row per item), `_work\gen_<b>.py` (a generator that writes ALL of
  the batch's XML and text from the table - staged XML is never hand-edited), the generated files in the pack's
  module layout (file names `Horizons_<B>_CIV4...xml`, texts `Horizons_<B>_...GameText...xml`; copy the layout of
  your model batch exactly), `_work\art_<B>.tsv` (the picture requests in round 11's format: buttons 64x64,
  wonder splashes 720x480, event pictures 256x256; one clear subject per picture, a one-line brief a painter can
  follow, no portraits of real persons, no text in pictures), `_work\notes_<B>.md` (what you built, Deviations,
  what other batches or the Python batch KP must provide, UNVERIFIED), and for anything historical
  `_work\factcheck_<B>.md` (every name, date, figure and quotation against a source you fetched yourself).
- A self-check in the generator (`gen_<b>.py --check`): every Type it names exists in the live game, in the plan
  or in your own batch; every text key is unique against the live game (`HZ\tools\names_r11.py`); ASCII only.
- Validator: `python HZ\tools\validate_r11.py HZ\staging\<B>` until `HZ\tools\validate_r12.py` exists (the tools
  agent is writing it) - then that one. List in your notes every complaint you could not clear and why.

## House rules of this round

- No new ordinary per-city building. Hidden marker buildings and wonders are fine.
- Nothing at column 26 or earlier. The builds are merged onto units the player already owns, but each asks for a
  technology at column 27 or later.
- Merge entries onto live units / improvements must restate the tags that a sparse merge loses (PRIMER).
- Real history under real names; texts are museum labels; proposals of the future under their authors' names.
- Texts: every item gets its name, a help or strategy line where round 11 gives one, and a pedia text of 60-120
  words. ASCII only, no percent sign, no raw markup characters.
- Write files as you go. End with a report of at most ten lines and END YOUR TURN; no messages to anyone.
