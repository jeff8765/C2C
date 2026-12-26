# Round 7 "Tapestry" - brief for the author of a story (event) batch

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`. `<B>` = your batch code (ZA, ZB or ZC), `<b>` = the same in lower case.

Read, in this order:

1. `HZ\content\r7\AGENT_RULES_R7.md` (hard rules);
2. `HZ\content\ROUND7_GUIDE.md`: The idea, the thread table, Tone, Naming, **Stories** (your section: the Type
   pattern with the era number, the pacer `hzTapestryStoryTurn`, obsolescence, the free choice), Art requests;
3. `HZ\content\r7\TECH_PLAN_R7.tsv` (the technologies of your threads: Type, era, what they follow and lead to) and
   `HZ\content\r7\THREADS_R7.tsv` (what each thread is about);
4. `HZ\content\ROUND4_GUIDE.md` (the event tools table and the rules for true stories), `HZ\content\ROUND5_GUIDE.md`
   (how the engine runs events: what fires when, what stays, traps) and the event sections of
   `HZ\content\r6\ENGINE_FACTS_R6.md` (section C: plot and city picking, Python hooks);
5. one earlier story batch as your pattern, complete with generator and checker: `HZ\staging\QA\` (round 4 happy
   accidents) and `HZ\staging\AV\` (round 6: paced by a Python hook - the same mechanism you use, with the round-7
   wrapper name);
6. `HZ\content\r7\names_existing_r7.tsv` (kinds `eventtrigger-title` and `event`): the pack already tells about 300
   stories (accidents, hoaxes, famous animals, races, sagas, wonder stories) - never tell one of them again.

Your batch: THREE stories for each of your threads (ZA: TL TH TN TC TK TQ TM = 21; ZB: TS TJ TP TA TF TG = 18; ZC: TW
TU TB TE TO TD = 18), each tied to ONE technology of that thread, spread over the thread's eras (early, middle,
late), each a true episode told as happening now to the player's people (for the space threads: sober hard science
fiction in the manner of round 3's and round 6's events - what settlers and crews would really face). Three
choices per story; one costs nothing at all; effects modest and local to the picked city, sized as rounds 4-6
sized theirs for the era (read their generators' tables); no choice takes or gives a share of research
(`iTechPercent` is forbidden); nothing depends on a building of another round-7 batch.

Write only under `HZ\staging\<B>\`:

```
Modules\Horizons\Horizons_<B>_CIV4EventTriggerInfos.xml
Modules\Horizons\Horizons_<B>_CIV4EventInfos.xml
XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml
_work\gen_<b>.py      (ONE table holds every name, number and text)
_work\verify_<b>.py   (your checker: every rule of the Stories section and of rounds 4-5 that applies)
art_<B>.tsv           (one `event` picture per trigger: id `hz_<b>_<name>` in lower case, subject, a brief a painter can work from)
notes_<B>.md          (the SOURCE of every story - check each with a web search: names, dates, what really happened -
                       decisions, doubts)
```

Validate with `python HZ\tools\hz_validate.py HZ\staging\<B>` (0 errors; a tools engineer is adding the round-7
story checks today - if an error looks like the tool not yet knowing your batch code or the hook name
`hzTapestryStoryTurn` rather than a fault of yours, note it and go on) and with your own checker.

A first attempt at your batch may have been interrupted just after it began: if `HZ\staging\<B>` already holds
files, look at them, keep what is sound and continue from there.

Do not start the game. Final message: the files; the last lines of the validator and of your checker; one table of
your stories (thread, technology, era, title, the three choices in a few words each, the free one marked); the
sources; what you are unsure of. Keep it compact.

Helpers: if you start a helper agent (for fact checks or anything else), tell it to WRITE its full report to a
file under `HZ\staging\<B>\_work\` and to answer with the file's path and a five-line summary only; then read the
file. Reports returned only as a message can get lost on the way back to you.
