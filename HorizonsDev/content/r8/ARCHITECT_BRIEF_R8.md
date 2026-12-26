# Round 8 "Crescendo" - brief for the technology-tree architect

Read first: `AGENT_RULES_R8.md` (this folder), then `SURVEY_R8.md` sections 2.3 and 2.4 (the tree as it is now;
what the round-7 weave tools can and cannot do), `HZ\content\r7\weave\TECH_WEAVE_REPORT.md` (how round 7 was woven
and the rules the tool enforces), `HZ\content\r7\ENGINE_FACTS_R7_TECH.md` (what the engine demands), and the weave
part of `HZ\tools\R7_TOOLS.md` ("tech unit", core patch, frozen cost columns).

## The job

Round 7 wove 141 technologies into C2C's tree with `HZ\content\r7\weave\techweave.py` (authoring source
`weave_src.py`; plan `HZ\content\r7\TECH_PLAN_R7.tsv`; emitted module tech file + core patch in `weave\out`). Round 8
adds about 170 more. The engine and the tools allow only ONE weave: round 8 must EXTEND the round-7 source so that
one plan, one module tech file and one core patch hold round 7 + round 8 together. You own that plan.

Your folder: `HZ\content\r8\weave\` (yours alone). You write nothing else, except the plan files named below in
`HZ\content\r8\`. NEVER change `HZ\content\r7\**`, `HZ\tools\**`, anything under `<mod>\Assets`; never run
`integrate.py`, `assemble.py`, `test_stage.py`, `core_units.py` or the game (the round-7 session is still using
them). Everything you do is offline.

## Stage 1 - set up and prove the copy (start now)

1. Copy `HZ\content\r7\weave\` to `HZ\content\r8\weave\` (scripts, `tech_graph.tsv` or whatever snapshot the tool
   reads, the draft and plan inputs it needs; not `__pycache__`). Make the copy self-contained: every path it reads
   or writes must resolve inside `content\r8\weave\` (outputs `content\r8\weave\out`, pictures
   `content\r8\weave\pics`) except the read-only inputs that live elsewhere (the pristine core tech file backup
   `CIV4TechInfos.xml.pre-horizons.bak`, cost table). List every constant you had to generalise (expected tech
   count, thread table, plan file name, batch code of the weave ...) in `content\r8\weave\CHANGES_R8.md`, so that
   the tools engineer can make the matching edits in `HZ\tools` later.
2. Regression proof: with NO round-8 entries, `build` + `emit` in the copy must reproduce round 7 exactly - the
   plan rows, the module tech file, `core_patch_techs.json` (compare sha256 with `HZ\content\r7\weave\out` and
   `HZ\content\r7\TECH_PLAN_R7.tsv`; explain any difference down to the byte). `verify` must pass as it did.
3. Decide and document how round-8 entries are kept apart from round 7's in the source (a second block, a `round`
   column in the plan) so that the 141 round-7 rows can never change by accident: all 141 `TECH_HZ_*` Types, their
   prerequisites and their `required_by` stay exactly as they are (saves remap technologies by Type; round 7 is
   installed and tested). Their grid x may shift when columns are inserted.
Report (at most 15 lines) and END YOUR TURN. The coordinator then gives you the draft.

## Stage 2 - place the round-8 technologies (after the coordinator's go)

Input: `HZ\content\r8\TECH_DRAFT_R8.tsv` (columns `thread type name era from also to note`: the coordinator's
picks from the scouts' tables in `content\r8\scout\`; `from` = the main prerequisite, `also` = further
prerequisites, `to` = existing technologies that shall from now on require the new one; names are display names;
`(R8)` marks another round-8 technology). The scouts' pages (`content\r8\scout\<domain>.md`) explain each one.

Place every draft technology: slot, row, OR / AND prerequisites, `required_by` forms, as round 7 did. Rules of
judgement on top of the tool's own checks:
* The player's standing wish: new technologies are WOVEN in - each has existing technologies before it and at
  least one existing (or round-7 / round-8) technology that requires it. A draft `to` that the tool cannot honour
  (arrow too long, cycle, icon limit) is replaced by the nearest honest dependant, never dropped silently.
* Prefer free cells of existing columns (the 12 columns round 7 inserted have 75 free cells that are already
  priced). Insert new columns where an era is tight (Industrial, Nanotech and Ancient are nearly full) - at the
  loose edges the survey lists, never inside the tightly coupled blocks (Transhuman 123-129, Nanotech 111-117),
  at least three technologies per new column.
* Cost: by the frozen cost column, as round 7 (`cost_col`); never invent a cost.
* The Stellar era gets about 25 new technologies (the finales); it has the room. `TECH_KARDASHEV_ASCENSION` stays
  alone in the last column and keeps its prerequisites, except where the draft names it as a `to` (at most two).
* Exception to the weave rule, decided by the coordinator: technologies of thread `FR` (new religions) are LEAVES
  like all 29 live religion technologies (`bGlobal`-style founding techs that nothing requires). If the draft has
  such rows, place them as leaves next to the live religion technologies of their era and say how the live ones are
  written (which tags), so the emit can write the same tags.
* Keep one OR prerequisite per technology; no technology with a building prerequisite; iCost >= 1; every enabled
  technology reachable (the tool's reachability check must cover the whole tree, old and new).
Deliver `HZ\content\r8\TECH_PLAN_R8.tsv` (ALL planned technologies: the 141 round-7 rows unchanged in content + the
round-8 rows, with a `round` column), `HZ\content\r8\weave\TECH_WEAVE_REPORT_R8.md` (columns inserted and why;
per-era counts before / after; EVERY deviation from the draft with the reason; arrows of existing technologies that
got longer; open doubts), pictures of the woven tree per era in `content\r8\weave\pics\`, and the tool's `check`
output with 0 errors. Report and END YOUR TURN; the coordinator may send corrections.

## Stage 3 - emit and verify (after the coordinator's go)

`emit` into `content\r8\weave\out` (module tech file with all planned technologies, core patch data + script,
placeholder texts for technologies whose batches are not written yet) and `verify` on a scratch copy as round 7
did. State exactly what the tools engineer must change in `HZ\tools` so that `integrate.py` installs this output
as the new tech unit (file names, expected counts, thread table). Report and END YOUR TURN.
