# Round 16 "Sunward" - brief for a reviewer

`<mod>`, `HZ`, `R16` as in `R16\AGENT_RULES_R16.md`. You review the batches named in your task, one after the
other, and you FIX what you find through each batch's generator (`R16\staging\<B>\_work\gen_<b>.py` - never
hand-edit generated XML; never rename a Type, a trigger or an art id) or, for Python, in the module itself.
Write `R16\staging\<B>\_work\review_<B>.md` per batch as you go (what you checked, what you changed and why,
what stays open). You did not write these batches: read them as a stranger would.

## Read first

`R16\AGENT_RULES_R16.md`; `R16\DECISIONS_R16.md` - ALL of it; `R16\INTERFACE_CHANGES_R16.md`;
`R16\FIXLIST_R16.md` (items for you are marked; write DONE + date + where when you close one, and ADD to its
"For the bench" list everything only the game can prove); `R16\CONTENT_PLAN_R16.md`; `R16\PYTHON_SPEC_R16.md`
(the parts your batches touch); the author's brief (`AUTHOR_BRIEF_R16.md` or `PY_BRIEF_R16.md`);
`R16\R16_TOOLS.md` section A (commands) and C; each batch's `_work\notes_<B>.md`;
`HZ\content\r15\REVIEW_BRIEF_R15.md` - the METHOD of the last round: its steps for XML batches, event batches
and Python batches apply here, with round 16's papers in place of round 15's and the engine source of
`rebuilt18` (`C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`). The truth table is
`R16\research\CENSUS_SWARM.md` section C6 plus rule 7.

## What is special in round 16

- **The carriers must be proven against the source, tag by tag** (plan section A's table): the Lay-a-Field
  build is legal on a berth and nowhere else; refused in a rival's borders; one field per plot; no city on a
  field; nothing in the live game can remove a field, a berth, a veil or a quarry stage (search every live
  build's feature removals and every live event that changes features); a veil keeps the Sun impassable and
  keeps the live Sun Scoop legal; feature movement costs do not slow a unit crossing the ring (FIXLIST R3).
- **The mass gate** (FIXLIST R1): does a building that Python gives with `changeHasBuilding` satisfy the
  Cohort's required-building test in `canTrain`, in every path (human, AI, the build-list cache of
  `c2c-megacity-engine-facts.md`)? If not, say what does.
- **Rule 11**: the player chooses the plots. Can worker AUTOMATION of a human's units open quarries or lay
  fields the player did not choose (FIXLIST R2)? If yes, close it (round 12 had the same question for map
  works: see how it answered).
- **Merge entries** (MF's three unit entries, DY's two cost entries): against `R16_TOOLS.md` section C and the
  memory note `c2c-merge-entry-losses.md`, tag by tag.
- **Python (SW, SU)**: the method's "try to BREAK the module" with at least fifteen new checks of your own, plus:
  the one function every map write passes through (rule 11) cannot be bypassed; the `unitBuildImprovement`
  handler's cost for a build that is not ours; the hooks into rounds 12 and 15 leave those modules exactly as
  found when round 16 is removed or reloaded; rivals never exceed 15 / 45 percent and never get the Keystone;
  nothing runs before the gate technologies are known by anyone; a game under `GAMEOPTION_NO_EVENTS` (say what
  the player loses and whether the texts tell him).
- **Stories (SF)**: wire `stage_1`..`stage_5` into the five stage triggers (FIXLIST X3); the gifts against the
  column they fire in; no story tells again what a live text already tells (the author names three overlaps).
- **Player's understanding**: could a player who never read the guide learn the system from the hover texts,
  the page and the hints alone? Fix texts that leave a step unexplained.

## Hand back

Final text, at most ten lines: per batch one line (validator or test line before and after, what you changed),
what stays open, what the bench must prove, what the coordinator must decide. No messages. Then end your turn.
