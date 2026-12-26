# Round 8 "Crescendo" - brief for a content author

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`. `<B>` = your batch code (given in your task), `<b>` = the same in lower case.

## Read, in this order

1. `HZ\content\r8\AGENT_RULES_R8.md` (hard rules).
2. `HZ\content\ROUND8_GUIDE.md`: sections 1, 2, 3 and the section of your batch, then 14 and 15. It is binding.
3. The reading list of your batch family below (facts file with its templates, older guides, a finished batch to
   copy the generator pattern from).
4. `HZ\content\r8\names_existing_r8.tsv` - search it before you name anything (column 3 = display name; all
   kinds; dead rows count too).

## Write

Batch `<B>` under `HZ\staging\<B>\` exactly as the guide's section 1.4 lists: the module XML file(s), the GameText
file, `_work\gen_<b>.py` (ONE table holds every name, number and text; the XML is written from it),
`_work\verify_<b>.py` (your own checker for the rules of your batch), `art_<B>.tsv`, `notes_<B>.md`, and the extra
files your section names. Look into the folder first: if it already holds files (an interrupted attempt), keep
what is sound and continue from it.

Facts: every date, name, number and quotation in a text must be checked and its source recorded in
`notes_<B>.md`. You have web tools; if a search is refused or returns nothing, fetch a reference page directly
(an encyclopedia article, the institution's own page) instead of giving up - and if a fact cannot be verified,
use another one. Engine facts: only what the facts files say or what you read yourself in
`HZ\engine\c2c\Sources`.

Tools you may run (all read-only): `python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\<B>` until it
reports 0 errors - it runs the pack's validator AND knows the round-8 kinds, fixed Types and planned technologies
(rules: `HZ\content\r8\tools_wip\VALIDATOR_R8.md`; if an error looks like the tool being wrong, say so in your
notes and to `main`); `python HZ\content\r8\research\coordinator\names_r8.py "<name>"` for every name; `python HZ\tools\rehome_check.py <existing Type>
<technology Type>` for re-home proposals. Nothing else of `HZ\tools`, never the game, nothing outside
`HZ\staging\<B>`.

Size your work: write the generator table in pieces and run the generator often; a batch that is half written and
valid is worth more than one that is complete in your head. If you run out of room, say in your notes exactly
what is missing.

Final message to the coordinator (`main`), at most 15 lines, as the guide's section 15 says. Then end your turn.
A reviewer (`r8-rev-units`, `r8-rev-society`, `r8-rev-world`, `r8-rev-stories`, `r8-rev-civics`,
`r8-rev-threads-<n>`, `r8-rev-destiny`) will message you with corrections; they are binding. Apply them through
your generator, re-run your checks, then send the REVIEWER a short report (what changed, the checkers' last lines)
and send `main` one line; end your turn again. If you think a correction is wrong, say why in one line to both.

## Reading lists by family

**Threads (C?).** Your scout page `HZ\content\r8\scout\<domain>.md` and your rows in
`HZ\content\r8\scout\candidates_*.tsv` (what each technology is, the existing buildings that could move onto it,
example content) - domains: CA arena, CB brush, CS stage, CT tale, CI inn, CL lens, CF flask, CM mine, CW wheel,
CV wing, CD seal, CH shadow, CR wall, CU bell, CP altar, CZ beast, CG garden, CC cloud, CO home, CN mind; your rows
in `HZ\content\r8\TECH_PLAN_R8.tsv` (thread = `<B>`; cells, costs, `cost_col`, final prerequisites) and the
pictures in `HZ\content\r8\weave\pics\`; `HZ\content\ROUND7_GUIDE.md` from "Tone" to "Hand back" (binding where
the round-8 guide does not differ); `HZ\content\r7\ENGINE_FACTS_R7_TECH.md` sections 8 and 9;
`HZ\content\AUTHOR_GUIDE.md`, `HZ\content\ROUND3_GUIDE.md` (tag table, house rules, generator pattern),
`HZ\content\BONUS_NOTES.md`; your themes in `HZ\content\r8\pack_topics_r8.md` Part 2; a finished round-7 thread as
the model: `HZ\staging\TK` (`_work\gen_tk.py`, `_work\verify_tk.py`, `techs_TK.tsv`, `notes_TK.md`). If your thread
uses the new specialists, Preparedness or units: guide sections 3, 6, 9.1 and
`HZ\staging\YP\preparedness_block.md` (once it exists).

**Destinies (D?).** `HZ\content\r8\ENGINE_FACTS_R8_ENDGAME.md` (verdict, sections 1, 3, 4, 5 and the templates in
8), `HZ\content\r8\ENGINE_FACTS_R8_WORLD.md` (verdict and the sections on the maps and on changing plots), your
late-technology page `HZ\content\r8\scout\<swarm|voyage|garden|concord|chronicle|filters>_late.md`, your rows of
the plan; everything a thread author reads; and the live work you build on: round 6's outbound batches
`HZ\staging\AO`, `HZ\staging\AX` and `HZ\content\ROUND6_GUIDE.md` (DV), round 1's milestone events `HZ\staging\EV`,
projects `HZ\staging\PJ`, concept pages `HZ\staging\PD`, the event rules of `HZ\content\ROUND4_GUIDE.md` and
`ROUND5_GUIDE.md` (DF above all), `HZ\content\r8\PYTHON_SPEC_R8.md` (what the round's Python does with your
markers and events).

**Civics (V?).** `HZ\content\ROUND7_GUIDE.md` "Civics", `HZ\content\r7\ENGINE_FACTS_R7_CIVIC.md` (all of it),
`HZ\content\r8\CIVICS_PLAN_R8.tsv`, `python HZ\content\r7\civic_census.py out.txt` (dumps every live civic), the
round-7 civic batches as models (`HZ\staging\TV`, `HZ\staging\TI`), `HZ\bench\TAPESTRY_TESTS.md` (what the game
tests said about new civics and the AI).

**Stories (Z?).** `HZ\content\ROUND7_GUIDE.md` "Stories", `HZ\content\ROUND4_GUIDE.md`, `ROUND5_GUIDE.md`, the
round-7 story batches as models (`HZ\staging\ZA`), the scout pages of your threads, the draft or plan rows of
their technologies.

**Units (M?).** `HZ\content\r8\ENGINE_FACTS_R8_UNITS.md` (all of sections 1-3, 10, 11.1; for MU section 7),
its tables in `HZ\content\r8\research\r8-res-units\` (`units_r8.tsv`, `chains_r8.txt`), `HZ\content\ROUND2_GUIDE.md`,
`HZ\staging\UA` (model batch), `HZ\staging\UN` and `HZ\staging\OU` (space units), `HZ\content\r8\cost_levels_r8.tsv`.

**Promotions (N?).** `HZ\content\r8\ENGINE_FACTS_R8_UNITS.md` sections 5, 6, 11.2 and the scripts and tables in
`HZ\content\r8\research\r8-res-units\` (`promos_r8.tsv`, `promo_reach.py`).

**Faith and firms (F?).** `HZ\content\r8\ENGINE_FACTS_R8_FAITH.md` (all of it), the footprint files in
`HZ\content\r8\research\r8-res-faith\`.

**Society (Y?).** `HZ\content\r8\ENGINE_FACTS_R8_SOCIETY.md` (verdict, the section of your class, section 9).

**World, projects, Almanac (W?, JA, XA).** `HZ\content\r8\ENGINE_FACTS_R8_WORLD.md` (verdict, the section of your
class, the checklists); for improvements `HZ\staging\OT` and `HZ\staging\TR`; for features and models
`HZ\content\ROUND6_GUIDE.md` and `HZ\art3d\*.md`; for projects `HZ\staging\PJ` and ENGINE_FACTS_R8_ENDGAME section
4; for the Almanac `HZ\content\AUTHOR_GUIDE.md`, `ROUND3_GUIDE.md` and a round-1 history batch (`HZ\staging\HR`).
