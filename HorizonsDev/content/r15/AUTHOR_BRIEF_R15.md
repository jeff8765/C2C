# Round 15 "The Long Voyages" - brief for a content author (XML and events)

`<mod>`, `HZ`, `R15`, `R14` as in `R15\AGENT_RULES_R15.md`. `<B>` = a batch code from your task, `<b>` = lower
case. You write your batches ONE AFTER THE OTHER: finish a batch (valid, notes written) before the next.

## Read, in this order

1. `R15\AGENT_RULES_R15.md` (hard rules) and `R15\DECISIONS_R15.md` (all; re-read it and
   `R15\INTERFACE_CHANGES_R15.md`, if it exists, before you hand back).
2. `R15\CONTENT_PLAN_R15.md` (the design; all of it once) and your rows: `R15\plan\techs_r15.tsv`,
   `items_r15.tsv`, `events_r15.tsv`, `ships_r15.tsv`, `R15\BATCHES_R15.tsv` (your batch's "model" column).
   `R15\PYTHON_SPEC_R15.md` sections 2, 5 and 8 where your items meet the Python (marker Types, what Python
   gives, the story rule and its arguments).
3. `R14\research\INTERSTELLAR_OPTIONS.md` section 4 and `R14\research\anchors_interstellar.tsv`: the truth
   table. It binds every sentence about a star or a planet.
4. `R15\R15_TOOLS.md` section A: the commands (names tool, validator, cost lookup). If the heading
   "## A. Author tools ready" is not there yet, do your lists, facts and texts first and check again.
5. `HZ\content\r11\PRIMER_R11.md`: sections 3 ("Costs", "What authors write"), 4.0 and the recipe of your kind
   in section 4 (technologies, buildings / wonders, projects, events), 5 (naming and text rules), 8. Where it
   points to a facts file or an older guide for a template, the template is BINDING for XML shape.
   `R14\AUTHOR_BRIEF_R14.md` is the method of the last round: its "Write" section applies here unless this page
   says otherwise.
6. The model batch your row names: read its generator and its staged XML before you write yours. Take SHAPE
   from the model, NUMBERS from the rules. Events: the memory note `c2c-event-authoring-gotchas.md` (city against
   empire scope, effects that replay, the percent-of-technology overflow, weights) binds you.

## Write

Batch `<B>` under `R15\staging\<B>\` (NOT `HZ\staging`), laid out as PRIMER section 1 lists. ONE table in
`_work\gen_<b>.py` holds every name, number and text; the XML is written from it - never hand-edit XML.

1. **The list** into `_work\notes_<B>.md` first (Type, name, kind, gate, one-line effect); claim every name.
   Types, cells, prerequisites and weave edges of the technologies are the plan's: never change them. Event
   trigger Types and the building Types the Python reads are the plan's too.
2. **Numbers** by the house rules (`HZ\content\ROUND14_GUIDE.md` "House numbers"; PRIMER 3): a World Wonder at
   its era's core median value and cost, not above about 1.6 times it; ordinary buildings no stronger than
   live neighbours on the same or the next column (print two neighbours and compare); no food or population
   gifts; no "+N from every X in your empire" tag. An event's gift is small against the column it fires in
   (compare the live worldship letters of batch AX), and every event has one choice that costs nothing.
3. **Texts.** Name, help where needed, strategy, Civilopedia; a technology also its quote (genuine wording
   with author, work and year, or an honest epigraph from a primary document). FETCH a page for every date,
   distance, name and number yourself and note the source; the plan marks what its designer did not fetch. A
   claim you cannot confirm is rewritten so the text does not depend on it. A story says what the colonists do
   and what was known on Earth in 2026; it invents no discovery, finds no life, and calls a candidate planet a
   candidate. No person living today is named. ASCII only, no percent sign, no ':' in a Description, no raw
   markup.
4. **Art requests** `_work\art_<B>.tsv` (`id kind subject brief`): a button for every item, a splash for every
   World Wonder, event pictures as `BATCHES_R15.tsv` allows; the `brief` says in one line what the thing LOOKS
   like (shape, material, setting); two items of one batch differ in silhouette.
5. **Checks**: names `--batch <B>`, the validator until `ERRORS: 0`, your own verifier (every plan row present
   or its absence explained).

Keep the generator runnable at every moment; if you run out of room say in the notes exactly what is missing.
Never run `assemble`, `integrate`, `test_stage`, the art build, or the game.

## Hand back

Final text, at most ten lines: per batch one line (files, validator's last line, counts), what you are unsure
of, what the coordinator must decide. Do not send messages. Then end your turn. A reviewer may correct your
batch through your generator afterwards.
