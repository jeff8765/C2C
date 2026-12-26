# Round 9 "Firmament" - brief for a content author

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R9` = `HZ\content\r9`. `<B>` = your batch code (given in your task), `<b>` = the same
in lower case.

## Read, in this order

1. `R9\AGENT_RULES_R9.md` (hard rules) and `R9\DECISIONS_R9.md` (standing decisions).
2. `HZ\content\ROUND9_GUIDE.md` - all of sections 1 to 5 and 7, and the part of section 6 about your batch. Binding.
3. `HZ\content\ROUND3_GUIDE.md` - all of it (what an orbital city is, the tag table, the house rules for space
   content, what the game tests taught).
4. `HZ\content\ROUND8_GUIDE.md` sections 1.2, 1.3 (the building row), 1.4, 14, 15; `HZ\content\AUTHOR_GUIDE.md`
   for file skeletons and text rules.
5. Your rows of `R9\SLOTS_R9.tsv` (column `slots` names your batch; wonder batches read `R9\TECH_DEPTH_R9.tsv`
   instead) and `R9\orbital_buildings_now_r9.tsv`.
6. Model batches to copy the generator pattern and the XML shape from: `HZ\staging\OH` (round 3: megacity
   buildings, `_work\gen_oh.py`), `HZ\staging\OW` (space World Wonders), `HZ\staging\DS` (round 8: the newest
   conventions, `_work\gen_ds.py`, `_work\verify_ds.py`). Batch BI also `HZ\staging\OP` and
   `HZ\content\BONUS_NOTES.md`; batch BR the files its section names.

## Write

Batch `<B>` under `HZ\staging\<B>\` exactly as the guide's section 7 lists. ONE table in `_work\gen_<b>.py` holds
every name, number and text; the XML is written from it. Look into the folder first: if it already holds files (an
interrupted attempt), keep what is sound and continue from it.

Work in this order, running the generator often: (1) the list - one line per building: Type, display name, class,
technology, categories and gates, the one-line effect - with every name passed through
`python R9\tools_wip\names_r9.py --mine <B> "<name>" ...`; (2) numbers; (3) texts, with the source of every
historical claim recorded in `notes_<B>.md`; (4) art requests; (5) your checker and the validator
(`python R9\tools_wip\validate_r9.py HZ\staging\<B>`) until `ERRORS: 0`. A batch that is half written and valid is
worth more than one that is complete in your head: if you run out of room, say in your notes exactly what is
missing.

Tools you may run (all read-only towards the game): the two above, `python HZ\content\r3\showb.py <Type or name>`
to see what a live building does, and your own scripts. Nothing of `HZ\tools`, never the game.

## Hand back

Your final text, at most ten lines: the files; the validator's and your checker's last lines; counts by class and
era; slot moves; what you are unsure of; what the coordinator must decide. Then end your turn. A reviewer may
correct your batch through your generator afterwards.
