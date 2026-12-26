# Round 16 "Sunward" - brief for a content author (XML and events)

`<mod>`, `HZ`, `R16` as in `R16\AGENT_RULES_R16.md`. `<B>` = a batch code from your task, `<b>` = lower case.
You write your batches ONE AFTER THE OTHER: finish a batch (valid, notes written) before the next.

## Read, in this order

1. `R16\AGENT_RULES_R16.md` (hard rules) and `R16\DECISIONS_R16.md` (all; decision 9 rules on the plan's
   questions; re-read it and `R16\INTERFACE_CHANGES_R16.md`, if it exists, before you hand back).
2. `R16\CONTENT_PLAN_R16.md` (the design; all of it once) and your rows: `R16\plan\items_r16.tsv`,
   `events_r16.tsv`, `models_r16.tsv`, `constants_r16.tsv`, `R16\BATCHES_R16.tsv` (your batch's "model"
   column). `R16\PYTHON_SPEC_R16.md` where your items meet the Python (feature and marker Types, what Python
   sets, the story rules and their arguments). `R16\research\ENGINE_SWARM.md` for the tags the plan cites.
3. `R16\research\CENSUS_SWARM.md` sections C1 (the live swarm road: your texts must agree with what is live)
   and C6 (the real anchors: they bind every sentence about a real proposal).
4. `R16\R16_TOOLS.md` section A: the commands (names tool, validator). If the heading "## A. Author tools
   ready" is not there yet, do your lists, facts and texts first and check again.
5. `HZ\content\r11\PRIMER_R11.md`: sections 3, 4.0 and the recipe of your kind in section 4, 5 (naming and text
   rules), 8. `HZ\content\r15\AUTHOR_BRIEF_R15.md` is the method of the last round: its "Write" section
   applies here unless this page says otherwise.
6. The model batch your row names: read its generator and its staged XML before you write yours (MF: round
   12's `HZ\staging\KS` - FeatureChange builds, placeholder improvements, Python-set features with models,
   `zDepend` unit merge entries; SF: round 15's `HZ\content\r15\staging\LS` / `LP`). Take SHAPE from the model,
   NUMBERS from the plan. Memory notes that bind you: `c2c-merge-entry-losses.md` (a sparse merge entry loses
   tags unless restated - every unit merge entry and both cost entries of batch DY must be checked against
   it and against `HZ\tools\rehome_model.py`), `c2c-event-authoring-gotchas.md`, `c2c-xml-validation-gotchas.md`.

## Write

Batch `<B>` under `R16\staging\<B>\` (NOT `HZ\staging`), laid out as PRIMER section 1 lists. ONE table in
`_work\gen_<b>.py` holds every name, number and text; the XML is written from it - never hand-edit XML.

1. **The list** into `_work\notes_<B>.md` first (Type, name, kind, gate, one-line effect); claim every name.
   Types are the plan's: never change them (the Python and the models are written against them at the same
   time by other agents). A departure you cannot avoid = one dated line in `R16\INTERFACE_CHANGES_R16.md`.
2. **Numbers** are the plan's (`constants_r16.tsv`, `items_r16.tsv`). Where the plan leaves a tag open, take
   the live neighbour's value (print it) and say so in the notes. An event's gift is small against the column
   it fires in, and every event has one choice that costs nothing.
3. **Texts.** Name, help where needed, strategy, Civilopedia. FETCH a page for every date, name and number
   yourself and note the source. A claim you cannot confirm is rewritten so the text does not depend on it. A
   story says what people do and what was known in 2026; it invents no discovery. No person living today is
   named. ASCII only, no percent sign, no ':' in a Description, no raw markup. The player must be able to learn
   the system from the texts alone: the unit's help says why it is greyed (no mass), the build's help says
   where it is legal, the berth's says what it is.
4. **Art requests** `_work\art_<B>.tsv` (`id kind subject brief`): buttons and event pictures as
   `BATCHES_R16.tsv` allows (shared buttons are shared: do not ask for more); the `brief` says in one line
   what the thing LOOKS like. Model files are NOT yours: `r16-look` builds them under
   `R16\staging\MF\Assets\art\...` with the names of `models_r16.tsv`; your art defines point at those names.
5. **Checks**: names `--batch <B>`, the validator until `ERRORS: 0`, your own verifier (every plan row present
   or its absence explained).

Keep the generator runnable at every moment; if you run out of room say in the notes exactly what is missing.
Never run `assemble`, `integrate`, `test_stage`, the art build, or the game.

## Hand back

Final text, at most ten lines: per batch one line (files, validator's last line, counts), what you are unsure
of, what the coordinator must decide. Do not send messages. Then end your turn. A reviewer may correct your
batch through your generator afterwards.
