# Round 15 "The Long Voyages" - brief for a reviewer

`<mod>`, `HZ`, `R15`, `R14` as in `R15\AGENT_RULES_R15.md`. You review the batches named in your task, one after
the other, and you FIX what you find through each batch's generator (`R15\staging\<B>\_work\gen_<b>.py` - never
hand-edit generated XML; never rename a Type, a trigger or an art id) or, for Python, in the module itself.
Write `R15\staging\<B>\_work\review_<B>.md` per batch as you go (what you checked, what you changed and why,
what stays open). You did not write these batches: read them as a stranger would.

## Read first

`R15\AGENT_RULES_R15.md`; `R15\DECISIONS_R15.md` - ALL of it; `R15\INTERFACE_CHANGES_R15.md`;
`R15\CONTENT_PLAN_R15.md`; `R15\PYTHON_SPEC_R15.md` (the parts your batches touch); the author's brief
(`AUTHOR_BRIEF_R15.md` or `PY_BRIEF_R15.md`); `R15\R15_TOOLS.md` section A (commands); each batch's
`_work\notes_<B>.md`; `R14\REVIEW_BRIEF_R14.md` (the method of the last round: its steps apply here unless this
page says otherwise); `HZ\content\r11\PRIMER_R11.md` sections 3, 4 (your kinds), 5 and 8; the truth table
`R14\research\INTERSTELLAR_OPTIONS.md` section 4 + `anchors_interstellar.tsv`.

## XML batches (technologies, buildings, wonders, the project, the markers)

1. Rebuild and re-check (generator, names, validator, the batch's verifier); note the last lines before and after.
2. Against the plan: every row there or its absence explained; technology Types, cells, prerequisites and
   weave edges exactly the plan's; marker Types exactly `BUILDING_HZ_LV_<STAR>_S1..S4`.
3. Facts: fetch a page yourself for each batch's claims, starting with what the author marked unsure. Stars
   and planets by the truth table (candidate stays candidate, nothing refuted is used, no discovery invented,
   no life found). Quotations genuine with author, work and year. No person living today named ("2I", decision
   4.3).
4. Text rules (PRIMER 5; ASCII, no percent sign, no ':' in a Description).
5. Engine sense and balance: print each item's XML beside a live neighbour of the same kind on the same or the
   next column; tags the kind really reads; gates that can be met; prices by the rule; a World Wonder at its
   era's core median and not above about 1.6 times it; no food or population gifts; no "+N from every X" tag.
   The markers: values as plan section B, cumulative per stage, exactly one stage standing at a time by the
   mechanism the notes describe - prove that mechanism against the engine source (file, line) and say what a
   recalculation does to it. The two National Wonders and the project: the XML effect stands by itself and the
   Python reads what the spec says.
6. Art requests: every picture id has a one-line brief of what the thing LOOKS like; no text, flags, logos or
   faces of real persons; fix thin briefs.

## Event batches (LS, LP)

Steps 1-4 as above, then:
5. Every trigger against the memory note `c2c-event-authoring-gotchas.md` and the live worldship letters (batch
   AX), line by line: scope (city against empire), the gate building and `bPickCity`, weights and recurrence
   (a story fires once per player), the Python rule name and arguments as `HzVoyages.py` really defines them
   (read the module), no effect that replays or stomps a value, no percent-of-technology gift.
6. Gifts in numbers (decision 6): list per star what its three stories can give together and compare it with
   that colony's stage-4 marker and with the live letters; cut what is above. Prefer gifts a recalculation does
   not lose. Every event keeps one choice that costs nothing.
7. Tone: sober, concrete, each star's three stories on different subjects, no two stories of the batch telling
   the same thing with a different star's name.

## Python batches (LV, LO)

1. Run the author's tests under python24 yourself; then try to BREAK the module: write at least fifteen new
   checks of your own into the harness (wrong and missing records, two teams sharing a star's news, a player
   slot reused, a capital lost with no other city, a team with a vassal, a human on a team with an AI, the
   reserve rule with two humans, game speed percent 10 and 1000, a save from before the module, the module
   loaded twice, `HzCrescendo` / `HzHistory` absent, every marker already present, turn 0).
2. Every engine call against the engine source (`C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources`,
   `Cy*Interface*.cpp` and the function behind it): exists, arguments, NULL behaviour, what it does on an AI's
   turn. The rivals' launch against the human Depart outcome line by line: same world state, nothing more.
3. The specification against the code: every rule of spec sections 2-8 and decision 4 is implemented or its
   departure is argued in the notes and sound. The Landfall hook: removable, backward compatible, never slower
   than the old rule for a team that already had The Fleet Is Away.
4. Cost: count engine calls per turn in the worst case (twelve ships, eighteen players) and say where a cache
   is needed. Failure: no exception may leave the pulse; nothing may be written into a human player's city or
   unit by the rivals' rule.
5. Fix what is wrong in the module, keep the author's tests green, and list what only the game can prove as a
   test list for the bench (exact steps).

## Hand back

Final text, at most twelve lines: per batch one line (checks before -> after, what you changed, what stays
open), then anything the coordinator must decide. Do not send messages. Then end your turn.
