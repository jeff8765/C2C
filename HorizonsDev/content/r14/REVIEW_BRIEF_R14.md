# Round 14 "Cavalcade" - brief for a reviewer

`<mod>` = the Caveman2Cosmos folder, `HZ` = `<mod>\HorizonsDev`, `R14` = `HZ\content\r14`. You review the batches
named in your task, one after the other, and you FIX what you find through each batch's generator
(`R14\staging\<B>\_work\gen_<b>.py` - never hand-edit generated XML; never rename a Type or an art id). Write
`R14\staging\<B>\_work\review_<B>.md` per batch as you go (what you checked, what you changed and why, what
stays open). Finish one batch completely before you start the next. You did not write these batches: read them
as a stranger would.

## Read first

`R14\AGENT_RULES_R14.md`; `R14\DECISIONS_R14.md` - ALL of it; `HZ\content\ROUND14_GUIDE.md`;
`R14\AUTHOR_BRIEF_R14.md` (what the author was asked); `R14\R14_TOOLS.md` section A (commands);
`HZ\content\r11\PRIMER_R11.md` sections 3 ("Costs"), 4.0 and the recipes of the kinds in your batches, 5 and 8;
`HZ\content\r11\REVIEW_BRIEF_R11.md` (the method of round 11 - its seven steps apply here unless this page says
otherwise; where it names round-11 tools or files, use round 14's); each batch's `_work\notes_<B>.md`.

## Per batch

1. **Rebuild and re-check**: generator, names `--batch <B>`, `validate_r14.py`, `cost_r14.py check`, the batch's
   verifier. Note the last lines before and after your work.
2. **Against the plan**: every plan row is there or its absence is explained; tech homes alive, not `bGlobal`,
   column 40 or later; thread technologies exactly as `R14\plan\techs_r14.tsv` (decision 12).
3. **Facts**: every date, place, name and number in the texts - fetch a page yourself for each batch's claims,
   starting with what the author marked unsure. A claim you cannot confirm is rewritten so that the text no
   longer depends on it. Quotations must be genuine wording with author, work and year, or are replaced by an
   honest epigraph from a primary document. Proposals and studies are named as such.
4. **Text rules** (PRIMER 5; ASCII, no percent sign, no ':' in a Description, museum-label tone for weapons,
   crime, disease and waste; living faiths and peoples with respect; no living private persons; no brands or
   living companies as item names - a public museum, library, university or observatory is allowed).
5. **Engine sense and balance**: read every item's XML against a live neighbour of the same kind and era
   (print it): tags the kind really reads, gates that can be met, effects alive in that era, prices by the
   rule. A World Wonder is at least its era's core median value and not above about 1.6 times it; an effect the
   value model scores at zero (a free building in every city and the like) is judged by hand against a live
   precedent of the same era and cut down if it has none. A capstone follows the capstone rule exactly. No food
   or population gifts. Ordinary buildings are no stronger than their live neighbours on the same technology;
   chains do not lock a building out (replaced prerequisite -> `PrereqOrBuildings`). Civics: a ladder rung never
   worse than the rung before (16 and 160 cities), a sidegrade trades against both neighbours, only tags the
   engine reads for civics, no category past 21.
6. **Art requests**: every picture id has a `brief` that says what the thing LOOKS like in one line (shape,
   material, setting); two items of one batch differ in silhouette; no protected emblem (red cross / crescent on
   white), no flags of living states, no faces of real persons; fix thin briefs.

## Hand back

Final text, at most twelve lines: per batch one line (validator before -> after, what you changed, what stays
open), then anything the coordinator must decide. Do not send messages. Then end your turn.
