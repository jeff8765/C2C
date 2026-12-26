# Round 15 "The Long Voyages" - brief for the designer (`r15-design`)

You write the DESIGN and the PLAN of round 15. You write no game content and no code that ships; authors do that
from your plan. `<mod>`, `HZ`, `R15`, `R14` as in `R15\AGENT_RULES_R15.md`.

## Read first

1. `R15\AGENT_RULES_R15.md`, `R15\DECISIONS_R15.md` (all; they bind you).
2. `R14\research\INTERSTELLAR_OPTIONS.md` - ALL of it - and its tables `live_interstellar.tsv`,
   `anchors_interstellar.tsv` (same folder). This is the research the round stands on: what is live today, what
   the engine offers for "a place the player cannot walk to" (section 2), Option A in section 3.
3. The live Voyage, in the source: `<mod>\Assets\Python\Contrib\HzCrescendo.py` and `HzCrescendoData.py` (the
   five stations, `_ruleLandfall`, `FLEET_NEEDED`, `LANDFALL_TURNS`), `HzAtlas.py` (the worldship letters'
   pacing, `_departureYear`), `<mod>\Assets\Modules\Horizons\Horizons_AX_CIV4UnitInfos.xml` (the ships and the
   Depart outcome with its embedded Python), the DV seedships, `HZ\content\ROUND8_GUIDE.md` (the destinies).
4. How a round's Python is hooked WITHOUT editing an older round's file: read how `HzGrandeur.py` (round 11),
   `HzWorldwright.py` / `HzHistory.py` (round 12) and `HzDeepTime.py` (round 13) are registered and installed
   (`HZ\tools\integrate.py`, `R14\INSTALL_R14.md`, `HZ\content\r12\INSTALL_R12.md`, `HZ\content\r13\INSTALL_R13.md`;
   memory note `flu-event-gate.md`: the pack installer owns the Python callback file). How does the History
   screen take its tabs - can a later round add one from its own file?
5. The tree as it is NOW: `HZ\final\weave` (generation r14, 188 columns; `R14\INSTALL_R14.md` says where the
   weave tools and the plan checker are: `R14\tools\make_weave_r14.py`, `R14\plan\_work\`), `R14\plan\techs_r14.tsv`
   as the FORM of a tech plan, `HZ\content\ROUND14_GUIDE.md` rule 2 (the weave rule), memory note
   `tech-weave-preference.md`.
6. Memory notes for the traps: `c2c-outcome-mission-python.md` (the AI never uses outcome missions; per-city
   ceilings; the python24 test harness), `c2c-event-authoring-gotchas.md`, `c2c-merge-entry-losses.md`,
   `c2c-ai-civic-value-rules.md`, `grandeur-round.md` + `grandeur-bench-findings.md` (the ledger pattern and its
   measured cost), `worldwright-round.md` (the History screen), `crescendo-round.md` + `crescendo-bench-findings.md`
   (the destinies in play), `c2c-megacity-engine-facts.md`.

## What you decide (say WHY in one or two sentences each; prefer what is proven in an earlier round)

A. **The ledger's rules.** The record per ship; the 12 live ships with star, distance, the real study behind
   each ship and its cruise speed, real travel years; the mapping of years to turns (decision 2.6: pace) with a
   table of arrival turns per ship at each game speed; the colony's stages and their timers; the light-speed
   delay of every message; what happens to a ship whose owner is destroyed; one ship per star world-wide
   (`iMaxGlobalInstances 1`) - so who owns a daughter world, and what do rivals see of it?
B. **What comes back** per stage, in numbers that fit the columns they arrive in (compare the live Departure
   Hall: +1 happy, +2 percent research empire-wide; the Voyage finale; round 14's house rules): information only.
   No food, population, gold shipments or units. Say how each effect is delivered (a marker building with XML
   effects is the proven way; Python-written city values are lost on a recalculation - `R14\BENCH_R14.md`).
C. **The stories.** A list of every event: per ship letters under way, arrival, each stage, the first message
   from a daughter world, plus the programme-level stories; count them (aim at 40-60 new events; the eight live
   letters stay). Each row: trigger rule, what it gives, the real fact it rests on.
D. **The screen.** A tab in the History screen or a screen of its own (find out which is possible under rule
   10); what it shows; drawn how (the History screen's drawing kit); no cost while closed.
E. **Rivals.** The mechanism by which an AI launches, PROVEN in the engine source (file, function, line): for
   example Python on the AI's turn that performs the Depart outcome when the AI owns a yard city and a ship; or
   a project the AI builds. Does the AI build the Worldship Yard and the ships at all (UNITAI_MERCHANT,
   `AI_unitValue` 0; the yard's population gate)? If not, what makes it. Then the consequence: an AI can reach
   "The Fleet Is Away" and so the Voyage destiny. Is that right for the game, and what stops a runaway? Give
   the recommendation and the alternative.
F. **The Landfall rule** (decision 2.5): replace the flat timer by the first real arrival from round 15's own
   files, removably and backward compatibly - or leave it. Show the mechanism.
G. **Technologies: 8-15.** Subjects of real science that the live tree does not cover (list the 36 live
   interstellar technologies first, with their columns, and show each new subject is not among them): each row
   as in `techs_r14.tsv` - Type, name, era, grid cell, AND / OR prerequisites, the EXISTING technologies that
   gain it as a prerequisite (the weave edge), cost by the column's rule, the one-line subject, the real
   anchor. Columns 157-188 only. Run the plan checker / a dry-run weave on a COPY inside `R15\plan\_work`
   (never write to `HZ\final`): no dead end, no cycle, no cell clash, no frozen older round's own prerequisites
   changed beyond the added edge. If the late columns have no clean cells, say what the tools must add (round 14
   added seven columns at the end).
H. **Buildings, wonders, projects: 10-20 + the markers.** Each row: Type, name, kind, technology, gate, the
   one-line effect, the real anchor. Wonders in the pack's sense (a real proposal or study under its real
   name, drawn as itself); a capstone only if the programme has a real set of buildings to count. Check every
   name against the live game and rounds 1-14 (`R14\tools\names_r14.py` shows how names are claimed) - many
   obvious ones are taken (Daedalus, Longshot, Starwisp, Medusa, the lens telescope, Sailbeam, Oort Relay).
I. **Batches.** Batch codes (two letters, free in `R14\BATCHES_R14.tsv` and in every earlier round's registry;
   NC is reserved), kind, what each holds, which earlier batch is the model for its XML or Python shape, how
   many authors, reviewers and painters (decision 2.8), the pictures needed (icons, splashes, screen art).
J. **Risks and tests.** What the bench must prove (the running game with existing Departure Halls; an AI game
   in which rivals launch; arrival and stages by a time-lapse scenario; removal), what cannot be proven without
   a person's eyes.

## Outputs

- `HZ\content\ROUND15_GUIDE.md` - version 0, for the player: what the round adds and how it plays, in plain
  sentences, one or two pages. Mark it "DESIGN - not installed".
- `R15\CONTENT_PLAN_R15.md` - the plan A-J with the reasons.
- `R15\plan\ships_r15.tsv`, `techs_r15.tsv`, `items_r15.tsv`, `events_r15.tsv`, `R15\BATCHES_R15.tsv`.
- `R15\PYTHON_SPEC_R15.md` - the module(s), the data model, the hooks, seeding, the AI launch, the Landfall
  rule, the screen, save tolerance, the turn cost and how it will be measured; with the engine and Python facts
  (file, line) each point rests on.
- At the end of `CONTENT_PLAN_R15.md`: "Questions for the coordinator" - only real forks, each with your
  recommendation. Do not stop for them: plan on your recommendation.

Write the papers as you go. End your turn with a report of at most twelve lines.
