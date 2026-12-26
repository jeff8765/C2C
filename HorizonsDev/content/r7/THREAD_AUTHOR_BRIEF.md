# Round 7 "Tapestry" - brief for the author of a thread batch

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`. `<B>` = your batch code (given in your task), `<b>` = the same in lower case.

Read, in this order:

1. `HZ\content\r7\AGENT_RULES_R7.md` (hard rules);
2. `HZ\content\ROUND7_GUIDE.md` - all of it; it is binding (your parts: The idea, Tone, Naming, Files per thread
   batch, Your technologies, Buildings and wonders, Re-homes, Units, Small things, Art requests, Who owns what, Hand
   back);
3. your row in `HZ\content\r7\THREADS_R7.tsv` (batch `<B>`: quotas of ordinary buildings / World Wonders / National
   Wonders / units, starting points for re-homes, notes and wonder ideas for this thread);
4. `HZ\content\r7\TECH_PLAN_R7.tsv` - the rows whose thread is `<B>` are YOUR technologies (final Types, display
   names, eras, `cost_col`, prerequisites, and the technologies that now require them). Look at the pictures of the
   woven tree for the eras they sit in (`HZ\content\r7\weave\pics\after_*.png`) and at
   `HZ\content\r7\weave\TECH_WEAVE_REPORT.md` section (iii) for why each sits where it does: a technology's
   neighbours are part of its story;
5. `HZ\content\r7\ENGINE_FACTS_R7_TECH.md` sections 8 and 9 (what a technology can carry; what the tree and the
   pedia show);
6. `HZ\content\AUTHOR_GUIDE.md`, `HZ\content\ROUND3_GUIDE.md` (tag table, house rules, the generator pattern),
   `HZ\content\BONUS_NOTES.md`; the space threads TO and TD also the Orbitals parts of `ROUND3_GUIDE.md` and the
   "Outbound" part of `HZ\content\ROUND6_GUIDE.md`;
7. `HZ\content\r7\names_existing_r7.tsv` (every Type and display name in the game today) - search it before you
   name anything.

Then write batch `<B>` under `HZ\staging\<B>\` exactly as the guide's "Files per thread batch" lists:
`techs_<B>.tsv` and the four texts of each of your technologies; the buildings, World Wonders and the capstone
National Wonder your quotas ask for (every technology unlocks at least one ordinary building); the generator
`_work\gen_<b>.py` (ONE table holds every name, number and text) and your checker `_work\verify_<b>.py`;
`art_<B>.tsv`; `rehome_<B>.tsv`; `gp_names_<B>.tsv`; `hints_<B>.json`; `notes_<B>.md`.

Facts: every quotation (wording, author, work, year) and every date or number you put into a text must be checked -
use web searches (you have a web search tool) and record the source in `notes_<B>.md`; if a quotation cannot be
verified, use another. Real places, people and machines only where history is claimed.

Tools: `python HZ\tools\rehome_check.py <existing Type> <your technology Type>` for every re-home proposal;
`python HZ\tools\hz_validate.py HZ\staging\<B>` until it reports 0 errors (a tools engineer is finishing the round-7
checks today: if an error looks like the tool not yet knowing a round-7 file kind rather than a fault of yours,
note it in your notes and go on). Costs: the mod's table (`HZ\survey\house_cost_rule.txt`) at the technology's
`cost_col`.

A first attempt at your batch was interrupted a few minutes after it began. If `HZ\staging\<B>` already holds
files, look at them, keep what is sound and continue from there instead of starting over.

Do not start the game; write nothing outside `HZ\staging\<B>`. Final message as the guide's "Hand back" says; keep
it compact.

Helpers: if you start a helper agent (for fact checks or anything else), tell it to WRITE its full report to a
file under `HZ\staging\<B>\_work\` and to answer with the file's path and a five-line summary only; then read the
file. Reports returned only as a message can get lost on the way back to you.
