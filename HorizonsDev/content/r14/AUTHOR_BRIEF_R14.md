# Round 14 "Cavalcade" - brief for a content author

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R14` = `HZ\content\r14`. `<B>` = a batch code from your task, `<b>` = lower case.
You write several batches, ONE AFTER THE OTHER: finish a batch (valid, notes written) before you start the next.

## Read, in this order

1. `R14\AGENT_RULES_R14.md` (hard rules) and `R14\DECISIONS_R14.md` (all of it; re-read before you hand back).
2. `HZ\content\ROUND14_GUIDE.md` (the design; sections 2 and 4 bind you).
3. `R14\R14_TOOLS.md` section A: the commands, the claims file, the cost lookup, the model batches. If the
   heading "## A. Author tools ready" is not there yet, do your lists, facts and texts first and check again.
4. `HZ\content\r11\PRIMER_R11.md`: sections 3 ("Costs", "What authors write"), 4.0 and the recipe of your kind
   (4.2 buildings / wonders / capstones, 4.6 civics), 5 (naming and text rules), 8. Where it points to a facts
   file or an older guide for a template, the template is BINDING for XML shape.
5. Your plan rows: threads - your sections of `R14\CONTENT_PLAN_R14.md` and your rows of `R14\plan\techs_r14.tsv`
   / `threads_r14.tsv`; infill - `R14\plan\infill_r14.tsv`; wonders - `R14\plan\wonders_r14.tsv`; civics -
   `R14\plan\civics_r14.tsv` (+ `R14\plan\PLAN_B_NOTES.md`). The plan says WHAT; you decide the numbers by the
   house rules and write the texts. You may improve a row for cause (a better name, a truer anchor, a better
   live tech home at the same or a later column) - say so in your notes.
6. The model batch `R14_TOOLS.md` names for your kind: read its generator before you write yours. Take SHAPE from
   staged XML, NUMBERS from the rules.

## Write

Batch `<B>` under `R14\staging\<B>\` (NOT `HZ\staging`), laid out as PRIMER section 1 lists. ONE table in
`_work\gen_<b>.py` holds every name, number and text; the XML is written from it - never hand-edit XML.

Order of work, running the generator often:
1. **The list** into `_work\notes_<B>.md` first: Type, display name, kind, technology, gates, one-line effect -
   every name claimed with the round-14 names tool.
2. **Numbers** by the rules (cost lookup of `R14_TOOLS.md`; a World Wonder at its era's core median value and
   not above about 1.6 times it; a capstone by the capstone rule exactly, with `bForceNoPrereqScaling`; a strong
   empire-wide effect needs a live precedent of the same era named in the notes, else it is local; no food or
   population gifts). An ordinary building says what it upgrades from / obsoletes into; a replaced building
   yields nothing and locks out what requires it, so chains are listed in `PrereqOrBuildings`.
3. **Texts** (name, help where needed, strategy, Civilopedia; a technology also its quote - genuine wording,
   author, work and year, or an honest epigraph from a primary document). FETCH a page for every date, place,
   name and number yourself and record the source in the notes; a claim you cannot confirm is rewritten so the
   text does not depend on it. ASCII only, no percent sign, no ':' in a Description, no raw markup.
4. **Art requests** `_work\art_<B>.tsv`: one row per picture (button for every item; splash for every World
   Wonder) with a `brief` that says what the thing LOOKS like in one line - shape, material, setting; two items
   of one batch differ in silhouette. Form as in the model batch.
5. **Checks**: names `--batch <B>`, the round-14 validator until `ERRORS: 0`, your own verifier (every plan row
   present or its absence explained; every tech home alive, not `bGlobal`, column 40 or later).

Round 14 holds ONLY technologies (thread batches), buildings, wonders and civics. No units, promotions, events,
projects, resources, improvements, Python. A thread's technologies are written by its thread author from the
plan rows exactly (Type, cell, prerequisites and weave edge are the plan's - never change them; if a row looks
wrong, write it in your notes for the coordinator).

A batch that is half written and valid is worth more than one that is complete in your head: keep the generator
runnable, write the table in sections, and if you run out of room say in the notes exactly what is missing.
Never run `assemble`, `integrate`, `test_stage`, the art build, or the game.

## Hand back

Final text, at most ten lines: per batch one line (files, validator's last line, counts), what you are unsure
of, what the coordinator must decide. Do not send messages. Then end your turn. A reviewer may correct your
batch through your generator afterwards.
