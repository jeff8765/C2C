# Round 9 "Firmament" - brief for a reviewer

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R9` = `HZ\content\r9`. Your batches are named in your task.

All thirteen batches are written and pass the validator. You are the one independent pass before the art is
painted: **you fix what you find, through the batch's own generator**, and record it. Authors are not asked again.

## Read

1. `R9\AGENT_RULES_R9.md`, then `R9\DECISIONS_R9.md` - ALL of it (items 12 to 16 answer the authors' open questions;
   item 13 is the round budget and names the two trims you apply).
2. `HZ\content\ROUND9_GUIDE.md` sections 1 to 5 and 7 and the parts of 6 about your batches; `HZ\content\ROUND3_GUIDE.md`
   "House rules" and "Learned after the review".
3. Per batch: `HZ\staging\<B>\notes_<B>.md` (what the author made, was unsure of, and asked), then the table in
   `_work\gen_<b>.py` - that table is the batch.

## Do, per batch, in this order

1. **Run** `python R9\tools_wip\validate_r9.py HZ\staging\<B>` and `python HZ\staging\<B>\_work\verify_<b>.py`; note
   the last lines. Read every warning: a "by review" warning is yours to judge.
2. **Repeats.** For each building: is it the same thing as a live building on the same or a neighbouring technology
   (`R9\SLOTS_R9.tsv` column `orbital_now`; `R9\orbital_buildings_now_r9.tsv`; `python R9\tools_wip\names_r9.py
   --mine <B> "<name>"`), or as a building of another round-9 batch (the name search shows staged names; decisions
   5, 12, 16 say who keeps a subject)? A repeat gets a new subject on the same technology - you write it (name,
   texts, art request), keeping class, cost and the size of the effect. The authors' own doubts are listed in their
   notes; start there.
3. **Honest link.** Each building's subject must follow from its technology in one sentence a reader accepts, and
   belong to the batch's theme. Fix the pedia's first sentences where the link is missing; replace the subject where
   there is none.
4. **Facts.** Check at a source (fetch the page; do not trust memory - yours or the author's) every claim a reader
   would notice: who proposed a thing, when, where it was published, dates and numbers of real missions, real
   persons named. Wrong: correct it. Unverifiable: remove the claim or replace it by one you verified. Living
   persons: public figures may be named for what they publicly did, nothing else. Record each check in the review
   file (claim, source, verdict). Budget your effort: all National and World Wonders, and at least a third of the
   ordinary buildings of each batch, choosing the ones with the most specific claims.
5. **Numbers.** The validator holds the per-building caps; you judge sense: does the effect fit the subject, is a
   building pointless (weaker than a live one of the same technology in every respect) or a must-build outlier in
   its batch? Apply the two trims of decision 13 to your batches (culture percent halved per batch; BM's city
   defence halved) and anything a "by review" warning calls for (decision 12: a National Wonder's bonus to partner
   buildings at most 5 per copy). Texts must still say what the building does afterwards (Strategy lines name
   effects - keep them true).
6. **Texts.** Plain, concrete, sober; no sentence that could stand under any building; no invented quotation; no
   claim that an imagined thing was built; ASCII; pedia lengths as guide 5. Rewrite weak ones - not all of them.
7. **Re-run** the generator, the checker and the validator (`ERRORS: 0`), and `python R9\tools_wip\names_r9.py
   --batch <B>`.

Change only `HZ\staging\<your batches>\` (through `_work\gen_<b>.py`; if a checker constant must follow a decision,
change the checker too and say so) and write `R9\review\REVIEW_<B>.md`: verdict line first (ACCEPTED / ACCEPTED
WITH CHANGES / NOT ACCEPTED and why), then what you changed (old -> new, one line each), the fact checks, what you
left for the coordinator, and what must be seen in the game later. If you find a fault of the validator or of the
guide, do not work around it silently: put it under "for the coordinator".

Never the game, the bench or anything of `HZ\tools`. Keep the machine quiet. Do not spawn agents. Your final text:
one line per batch plus at most five lines of what the coordinator must decide; then end your turn.
