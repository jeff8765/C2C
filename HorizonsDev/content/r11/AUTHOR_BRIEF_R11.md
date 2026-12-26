# Round 11 "Grandeur" - brief for a content author

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R11` = `HZ\content\r11`. `<B>` = your batch code (given in your task), `<b>` = the same
in lower case.

## Read, in this order

1. `R11\AGENT_RULES_R11.md` (hard rules) and `R11\DECISIONS_R11.md` (standing decisions; re-read it before you
   hand back - new decisions are appended while you work).
2. `R11\PRIMER_R11.md` - sections 1, 3 ("Costs", "What authors write", "Re-homes"), 4.0 and the recipe of every
   kind your batch holds, 5, 6 (what earlier rounds already cover) and 8. It is the short form of ten rounds of
   rules; where it points to a facts file or an older guide for a template, read that part too - the templates
   there are BINDING for XML shape.
3. `HZ\content\ROUND11_GUIDE.md` - sections 1 to 3 and the section of your batch kind. Binding.
4. Your inputs: for a thread your rows of `R11\TECH_DRAFT_R11.tsv` (and `R11\weave\plan_by_thread_r11.tsv` /
   `R11\TECH_PLAN_R11.tsv` as soon as they exist) and your scout page `R11\scout\<domain>.md`; for a planned
   batch your rows of its plan; for a wonder batch `R11\CENSUS_R11.md`.
5. A model batch to copy the generator pattern and the XML shape from - the newest batch of the same kind:
   threads `HZ\staging\CL` or `CW` (round 8: `_work\gen_cl.py`, `verify_cl.py`, `techs_CL.tsv`, `art_CL.tsv`,
   `notes_CL.md`), wonders `HZ\staging\FW` and `BX`, units `HZ\staging\MB` / `MC`, space buildings `HZ\staging\BH`,
   civics `HZ\staging\VA` / `VP`, promotions `HZ\staging\NV`, projects `HZ\staging\JA`, corporations
   `HZ\staging\FC`, stories `HZ\staging\ZD`, resources `HZ\staging\TR`, improvements `HZ\staging\GL`.
   Read the model's generator before you write yours; do not copy its balance edits (PRIMER 8.1: later tools
   changed staged XML, not generators - take SHAPE from the staged XML, NUMBERS from the rules).

## Write

Batch `<B>` under `HZ\staging\<B>\` exactly as PRIMER section 1 lists. ONE table in `_work\gen_<b>.py` holds every
name, number and text; the XML is written from it - never hand-edit XML. Look into the folder first: if it already
holds files (an interrupted attempt), keep what is sound and continue from it.

Work in this order, running the generator often:
1. **The list** - one line per item: Type, display name, kind, technology, gates, the one-line effect - with every
   name passed through `python HZ\tools\names_r11.py --mine <B> "<name>" ...`. Write the list into
   `notes_<B>.md` FIRST (a batch that stops half-way must show what was planned).
2. **Numbers** by the rules (prices from the plan's `cost_col` at generation time - guide 4.2).
3. **Texts**, with the source of every historical claim recorded in `notes_<B>.md`.
4. **Art requests** `art_<B>.tsv`.
5. **Checks** (guide 4.3): names, `python HZ\tools\validate_r11.py HZ\staging\<B>` until `ERRORS: 0`, your
   verifier, your fact check.

A batch that is half written and valid is worth more than one that is complete in your head: write the generator
table in sections and keep it runnable; if you run out of room, say in your notes exactly what is missing.

Tools you may run (all read-only towards the game): the two above, `python HZ\content\r3\showb.py <Type or name>`
(prints a live building), `python HZ\tools\rehome_check.py`, the role scan for unit edges, and your own scripts.
Never `assemble`, `integrate`, `test_stage`, the art build, or the game.

## Hand back

Your final text, at most ten lines: the files; the validator's and your verifier's last lines; counts by kind and
era; what you are unsure of; ideas for other batches; what the coordinator must decide. Then end your turn. A
reviewer may correct your batch through your generator afterwards.
