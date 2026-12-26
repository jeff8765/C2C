# Round 17 "Mosaic" - brief for a content author

`<mod>` = `C:\Users\jeffr\Downloads\Caveman2Cosmos`, `HZ` = `<mod>\HorizonsDev`, `R17` = `HZ\content\r17`.
`<B>` = a batch code from your task, `<b>` = lower case. If you have two batches, write them ONE AFTER THE OTHER:
finish a batch (valid, notes written) before you start the next.

## Read, in this order

1. `R17\AGENT_RULES_R17.md` (hard rules) and `R17\DECISIONS_R17.md` (all of it; re-read before you hand back).
2. Your plan rows: `R17\research\thin_techs_r17.tsv`, the rows whose `batch` is yours. `need` = how many items
   the technology gets; `has` / `weak` / `special` / `units` = what it unlocks today. The plan says WHERE and HOW
   MANY; you decide WHAT (decision 4.2, 4.3), the numbers by the rules, and you write the texts.
3. `R17\R17_TOOLS.md` section A: the commands (names + claims, validator, cost, value), the model batches. If the
   heading "## A. Author tools ready" is not there yet, do your lists, facts and texts first and check again -
   until then search names with round 16's tool READ ONLY
   (`python -B HZ\content\r16\tools\names_r16.py "Some Name"`, no `--mine`).
4. `HZ\content\r11\PRIMER_R11.md`: sections 3 ("Costs", "What authors write"), 4.0 and recipe 4.2 (buildings /
   wonders), 5 (naming and text rules), 8. Where it points to a facts file or an older guide for a template,
   the template is BINDING for XML shape.
5. The memory note `c2c-xml-validation-gotchas.md` (path in the agent rules): which tags are empire-wide, which
   requirements are continuous, what a bonus does before its `TechCityTrade`.
6. The model batch: a round-14 infill batch of your era, e.g. `HZ\staging\ZL\_work\gen_zl.py` + its XML (ordinary
   buildings), and for wonders `HZ\staging\ZP\_work\gen_zp.py`. Take SHAPE from staged XML, NUMBERS from the
   rules. For a Prehistoric / Ancient batch also print three live core buildings of the same column and take
   their scale (those eras are cheap and small).

## Write

Batch `<B>` under `R17\staging\<B>\` (NOT `HZ\staging`), laid out as PRIMER section 1 lists. ONE table in
`_work\gen_<b>.py` holds every name, number and text; the XML is written from it - never hand-edit XML.

Order of work, running the generator often:
1. **The list** into `_work\notes_<B>.md` first - one line per item: plan technology (column), Type, display
   name, kind (ordinary / NW / WW), gates, one-line effect, the real anchor. Read each technology's Civilopedia
   text and its neighbours before you choose. Every name claimed with the names tool.
2. **Numbers** by decision 4 (4.4 worth through the value tool, 4.5 production, 4.6 general, 4.7 life, 4.8
   price through the cost tool). Print a live neighbour of the same kind and column next to each item.
3. **Texts** (name, help where needed, strategy, Civilopedia - two or three honest paragraphs). FETCH a page for
   every date, place, name and number yourself and record the source in the notes; a claim you cannot confirm is
   rewritten so the text does not depend on it. ASCII only, no percent sign, no ':' in a Description, no raw
   markup.
4. **Art requests** `_work\art_<B>.tsv`: one row per picture (a button for every item; a splash for every World
   Wonder) with a `brief` that says what the thing LOOKS like in one line - shape, material, setting; two items
   of one batch differ in silhouette. Form as in the model batch.
5. **Checks**: names `--batch <B>`, the validator until `ERRORS: 0`, the value tool until no item carries a flag
   of decision 4.4, the cost check, and your own verifier `_work\verify_<b>.py`: every plan row has at least
   `need` items homed on it; every item's `PrereqTech` is a plan technology of your batch.

A batch that is half written and valid is worth more than one that is complete in your head: keep the generator
runnable, write the table in sections, and if you run out of room say in the notes exactly what is missing.
Never run `assemble`, `integrate`, `test_stage`, the art build, or the game.

## Hand back

Final text, at most ten lines: per batch one line (files, validator's last line, value tool's summary, counts by
kind), what you are unsure of, what the coordinator must decide. Do not send messages. Then end your turn. A
reviewer may correct your batch through your generator afterwards.
