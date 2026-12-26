# Round 16 "Sunward" - brief for the designer (`r16-design`)

You write the DESIGN and the PLAN of round 16. You write no game content and no code that ships; authors do that
from your plan. `<mod>`, `HZ`, `R16` as in `R16\AGENT_RULES_R16.md`.

## Read first

1. `R16\AGENT_RULES_R16.md`, `R16\DECISIONS_R16.md` (all; they bind you - decisions 5-8 hold the rulings made
   on the three Stage 1 papers).
2. The three Stage 1 papers, ALL of each: `R16\research\ENGINE_SWARM.md` (mechanisms; its "so for round 16"
   lines), `R16\research\CENSUS_SWARM.md` (what is live, the ring's numbers, pace, free codes, real anchors),
   `R16\LOOK_R16.md` + `R16\look\SHEET_LOOK_R16.png` (what the game draws).
3. The models to copy from: round 15's `HZ\content\r15\CONTENT_PLAN_R15.md`, `PYTHON_SPEC_R15.md`,
   `BATCHES_R15.tsv`, `plan\*.tsv` (the FORM of a plan, the ledger + pulse + rivals + tab pattern, the turn-cost
   budget); round 12's `HZ\content\r12\CONTENT_PLAN_R12.md` (work-unit builds, Sol stage features set by
   Python); `HZ\content\ROUND15_GUIDE.md` (the FORM of a player's guide).
4. The live swarm in the source where a number or a hook matters to you (the census table names every file).
5. Memory notes for the traps: `long-voyages-round.md`, `worldwright-round.md`, `strata-round.md` (drawing of
   layered improvements), `c2c-megacity-engine-facts.md`, `c2c-merge-entry-losses.md`,
   `c2c-event-authoring-gotchas.md`, `crescendo-round.md` (destinies, Mastery, Epilogues),
   `map-changes-never-strand-cities.md`, `tech-weave-preference.md`, `sol-endgame-redesign.md`.

## What you decide (say WHY in one or two sentences each; prefer what an earlier round proved in the game)

A. **Fields.** The places (which ring plots count; the number is read from the real map at run time); the rule
   carrier (decision 8.1) with every XML tag that matters; the field unit (consumed; cost, technology, where
   trained, its gate marker); how a field is made impossible to pillage or build over (check the source,
   decision 6.2); the ledger (plot -> player) and its audit; what happens when a city is founded on or beside a
   field, when a field's owner is destroyed, when a plot's owner changes. What the live `IMPROVEMENT_HZ_MIRROR_SWARM`,
   `IMPROVEMENT_SOLAR_CONCENTRATOR`, `IMPROVEMENT_SUN_SCOOP` and `UNIT_HZ_SWARM_RIGGER` are in the new order
   (reused, counted, seeded in a running game, left alone) - without editing an older round's file.
B. **The swarm's stages.** Thresholds as shares of the places; the look of each stage (decision 8.2-8.4); what
   each stage means in play; the forecast and the news; the cost of a stage turn against decision 2.6.
C. **Mass.** The quarry on Mercury and on asteroid rocks (the build, who lays it, its stages by Python, the
   look, rule 11 in exact words: which plots are never changed); mass per turn, mass per field; the ledger.
D. **The beam.** Budget as a function of a player's fields and the world's stage; the uses (research, space
   industry, laser sails for round 15's flights, mirrors for round 12's Mars / Venus stages; the Earth sunshade
   only as a named, empty hook); the steps of the dial; the marker buildings that carry each use (how many,
   where they sit, how swapped); numbers that fit the columns they arrive in, next to the live numbers (the
   live Solar Dyson Sphere, Collectors, Relays, Matrioshka stay as they are - the beam ADDS); what an AI does
   with its dial.
E. **Victory and pace.** The gate building with its own victory threshold (decision 6.1: world's last stage +
   the builder's leading share and a floor); what a Mastery game gets instead of an ending (round 8's Epilogue
   pattern); the capstone's new cost with the arithmetic and the mechanism of the change (decision 7.1); the
   Coordinator's hammers (decision 7.2); a table "the road in turns" at Normal and at Snail for a strong late
   empire, from the first field to the capstone, with the assumptions named.
F. **Rivals.** The pulse; what an AI pays; the constants to start the bench with and the ranges to try; the
   reserve that keeps a human in the race; proof that nothing breaks when no rival ever reaches the Sun (the
   usual case in the player's games).
G. **The screen.** A Swarm tab in the History screen: the chart of the Sun with the places, each empire's share,
   the stage and the forecast, mass, the dials (how a click is taken and stored: the paper's E8 / E9); the
   History screen will then carry five tabs - round 15's patch 15.1 had to fix a title overlap with four, so
   say how five fit at 1024 wide.
H. **Stories.** 12-20 events: each row with its trigger rule, what it gives, the real fact it rests on.
I. **Technologies: 0-6.** Which live technologies gate each piece. New ones only where the tree lacks the
   subject, woven (existing technologies gain them as prerequisites), checked with the weave checker on a COPY
   inside `R16\plan\_work` (never write to `HZ\final`). Zero is a fine answer.
J. **The item list.** Units, builds, improvements, features, buildings (markers, the gate, wonders only where
   a real proposal under its real name earns one), with Type, name, kind, technology, gate, one-line effect,
   real anchor; names checked against the live game and rounds 1-15.
K. **Models and pictures.** The list of 3D pieces (films per orientation and density, veils per opacity, quarry
   stages, an optional big piece) with triangle budgets, and of 2D pictures (buttons, story pictures, tab art).
L. **Batches.** Codes from the census's free list; kind; what each holds; the earlier batch that is the model
   for its shape; how many authors, reviewers, modellers, painters - about ten agents after you (decision 2.9).
M. **Risks and tests.** What the bench must prove (a time-lapse scenario from the first field to the win; a
   running game seeded with live mirror swarms; rivals; removal; turn cost), what only a person's eyes can judge.

## Outputs

- `HZ\content\ROUND16_GUIDE.md` - version 0, for the player: what the round adds and how it plays, in plain
  sentences, one or two pages. Mark it "DESIGN - not installed".
- `R16\CONTENT_PLAN_R16.md` - the plan A-M with the reasons.
- `R16\plan\items_r16.tsv`, `events_r16.tsv`, `models_r16.tsv`, `techs_r16.tsv` (if any), `R16\BATCHES_R16.tsv`.
- `R16\PYTHON_SPEC_R16.md` - the module(s), the data model, the hooks, seeding, the pulse, rivals, the beam's
  markers, the two hooks into rounds 12 and 15, the tab, save tolerance and removal, the turn cost and how it
  will be measured; with the engine and Python facts (file, line) each point rests on.
- At the end of `CONTENT_PLAN_R16.md`: "Questions for the coordinator" - only real forks, each with your
  recommendation. Do not stop for them: plan on your recommendation.

Write the papers as you go. End your turn with a report of at most twelve lines.
