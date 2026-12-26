# Round 11 "Grandeur" - brief for a reviewer

`<mod>` = the Caveman2Cosmos folder, `HZ` = `<mod>\HorizonsDev`, `R11` = `HZ\content\r11`. You review the batches named
in your task, one after the other, and you FIX what you find through each batch's generator
(`staging\<B>\_work\gen_<b>.py` - never hand-edit generated XML; never rename a Type or an art id, other tools derive
file names from them). Write `staging\<B>\_work\review_<B>.md` per batch as you go (what you checked, what you
changed and why, what stays open). Finish one batch completely before you start the next.

## Read first

`R11\AGENT_RULES_R11.md`; `R11\DECISIONS_R11.md` - ALL of it: decision 10 holds the coordinator's rulings batch by
batch (apply yours), decision 9 the working rules, decision 12 the ruling on eras; `R11\PRIMER_R11.md` sections 3
("Costs"), 4.0 and the recipes of the kinds in your batches, 5 and 8; `HZ\content\ROUND11_GUIDE.md` sections 3-5;
`R11\THREAD_NOTES_R11.md`; each batch's `notes_<B>.md` and `_work\factcheck_<B>.md`.

## Per batch, in this order

1. **Rebuild and re-check.** Run the generator, `python HZ\tools\names_r11.py --batch <B>`,
   `python HZ\tools\validate_r11.py HZ\staging\<B>` and the batch's own verifier. Note the last lines before and
   after your work. If `R11\TECH_PLAN_R11.final` exists, the plan is final: the generator must show no PROVISIONAL
   line; a technology the plan dropped is handled as the guide says (content moves to a thread neighbour, texts
   go); a placed spare of a thread gets its four texts and one building. If the marker does not exist yet, review
   everything that does not depend on cells and say in your review file what must be re-run after the plan.
2. **The rulings.** Apply every ruling of decision 10 that names your batch, and the general ones: a unit must be
   trainable for at least 8 columns of the new grid before all its upgrade targets are available (else re-time
   or drop it); a capstone is trimmed to the capstone rule EXACTLY (PRIMER 4.2; `HZ\tools\capstone_plan.py` holds
   the model) and gets `bForceNoPrereqScaling` as round 8's capstones have it (look at one - match them); a World
   Wonder is at least its era's core median value and not more than about 1.6 times it unless the notes give a
   reason a player would accept; a strong empire-wide effect needs a live precedent of the same era, named in
   the notes, or is made local; no re-home moves a live wonder more than 9 columns later; re-homes are judged
   with `python HZ\tools\rehome_check_r11.py` (SAFE verdicts only; provisional until the plan is final).
3. **Facts.** Every date, place, name and number in the texts, starting with what the author marked VERIFY,
   REVIEW or "memory". Sources: the page-fetch helpers' saved reports in `R11\research\factfetch\` (search the
   folder for the subject - many authors never saw the report they asked for), then pages you fetch yourself
   (a helper's report lands in that folder two or three minutes after it ends: read it there, never ask a helper
   to resend). A claim you cannot confirm is rewritten so that the text no longer depends on it, or removed.
   Where reference pages disagree, the text avoids the disputed figure.
4. **Quotations** (technology quotes, epigraphs). Each must be genuine: the wording as a source prints it, the
   author, the work and year in `techs_<B>.tsv`. One you cannot verify is replaced by an honest epigraph from a
   primary document (a statute, a patent, a title page, an inscription) and marked so in the notes. Never a
   repaired-from-memory wording.
5. **Text rules** (PRIMER 5): ASCII, no percent sign, no raw markup, word windows, museum-label tone for weapons,
   crime, disease; living faiths and peoples with respect; no living private persons; no brands or living
   organisations as item names (a historical name of a body that no longer exists under that name is allowed:
   say which you kept). No text ends on "leads to <technology>" or calls its own technology by an era name the
   plan contradicts (decision 12).
6. **Engine sense.** Read every item's XML once against a live neighbour of the same kind and era: tags the
   kind really reads, gates that can be met, effects that name things alive in that era, space buildings under
   the caps (the validator's R11-SPACE now checks them), no food or population gifts, prices by the rule.
   Units: the diff against the clone is justified line by line; upgrade edges pass the role scan and the gate
   check; no unit duplicates one in `R11\units\UNITS_PLAN_R11.tsv`.
7. **Art requests.** Every picture id has a `brief` that says what the thing LOOKS like in one line (shape,
   material, setting); two buildings of one thread differ in silhouette; fix thin briefs.

## Hand back

Your final text, at most twelve lines: per batch one line (validator before -> after, what you changed, what stays
open), then anything the coordinator must decide. Do not send messages. Then end your turn.
