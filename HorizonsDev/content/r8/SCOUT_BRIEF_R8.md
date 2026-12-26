# Round 8 - brief for a technology scout

Read `RESEARCH_RULES_R8.md` in this folder first (paths, hard rules: read-only except `HZ\content\r8\`, do not
start the game, do not run the pack's tools, evidence for every claim). Your output folder is
`HZ\content\r8\scout\`.

## What round 8 will do with your work

Round 7 ("Tapestry") wove 141 new technologies into C2C's technology tree in 19 threads - each thread a craft or a
line of thought that runs through the ages (the Loom, the Hearth, the Tally, the Chart, the Hour, the Keel, the
Remedy, the Song, the Scales, the Purse, the Arch, the Furrow, the Forge, the Word, the Lamp, the Naturalist, the
Engine, the Orbit, the Deep; see `HZ\content\ROUND7_GUIDE.md`, the table under "The idea"). The player wants new
technologies WOVEN into the tree: every new technology has existing technologies before it AND existing technologies
that from now on require it.

Round 8 ("Crescendo") adds a second set of threads for the parts of human life round 7 left out. Each new thread
again begins early in history and runs to the late game, where it feeds one of several new endgame finales. The
coordinator designs the threads; you scout the candidates for the domains in your task.

## Your job, per domain

1. **What exists.** List every live technology that belongs to the domain (core tree as patched by round 7, plus the
   141 `TECH_HZ_*` of round 7), with era and column. Sources: the live tech files (`MOD\Assets\XML\Technologies\
   CIV4TechInfos.xml` and the pack's module tech file under `MOD\Assets\Modules\Horizons`), `HZ\content\r7\
   TECH_PLAN_R7.tsv`, `HZ\content\r7\weave\grid_after.tsv` (the whole grid after the weave), and for display names
   `HZ\content\r7\names_existing_r7.tsv` (kind tech; round 7's own names are in the plan). Remember: 119 late
   technologies are disabled (`bDisable`), ignore them. C2C's tree is very fine-grained (1,085 technologies) - most
   "obvious" technologies exist under some name, sometimes an unexpected one. Search by synonyms, not by one word.
2. **Candidates.** Propose 10 to 14 NEW technologies for the domain that the tree lacks: real, historically
   significant steps (future ones: real proposals from the scientific literature, told soberly - no faster-than-light
   travel, no aliens, nothing from novels, films or games), spread over the ages: at least one in each of five or
   more different eras, the earliest as early as the truth allows, the latest in the Nanotech, Transhuman or Stellar
   era. A candidate must be clearly distinct from every existing technology (an existing BUILDING, unit or wonder of
   the same subject is fine and even welcome - name it, it can later move onto the new technology).
3. **Weave data for every candidate** - one row in your TSV, tab-separated, header exactly
   `domain  type  name  era  from  also  to  note  dup_check  unlocks  rank`:
   - `type`: `TECH_HZ_<NAME>` (upper-case ASCII, underscores; must not exist), `name`: display name (must not equal
     any existing display name of any kind in `names_existing_r7.tsv` or the round-7 plan);
   - `era`: PREHISTORIC, ANCIENT, CLASSICAL, MEDIEVAL, RENAISSANCE, INDUSTRIAL, ATOMIC, INFORMATION, NANOTECH,
     TRANSHUMAN or STELLAR - the era in which the real thing belongs, judged by the technologies around it in the
     tree, not by the calendar alone;
   - `from`: ONE existing technology (display name) that is its main prerequisite - it must lie in an earlier column;
   - `also`: zero to two further existing technologies it also needs (semicolon-separated);
   - `to`: one to three EXISTING technologies (display names, semicolon-separated) that should from now on require
     the new one - each must lie in a LATER column than `from` with room between them (the weave may insert a
     column), and the dependence must be historically defensible in one sentence;
   - `note`: that sentence - what the thing is, when and where, and why the `to` technologies need it;
   - `dup_check`: the nearest existing technology names you found and why yours is different;
   - `unlocks`: three to five examples of content the technology could carry that the game lacks (buildings, real
     World Wonders with place and date, a unit) - names only;
   - `rank`: A (the thread would be poor without it), B (good), C (spare).
   Read how round 7 did it before you write rows: `HZ\content\r7\TECH_PLAN_R7_draft.tsv` (same from / also / to
   idea), `HZ\content\r7\weave\TECH_WEAVE_REPORT.md` (why each technology sits where it does, and the rules the
   weave tool enforces), `HZ\content\r7\ENGINE_FACTS_R7_TECH.md` (what the engine requires of prerequisites).
4. **A page per domain** `scout\<domain>.md`: the existing technologies; your candidates in historical order with
   two lines each; which 6 to 8 you would pick as the thread and why; how the thread's last technology could lead
   into the late-game finale named for it in your task; doubts.

## Quality bar

- True history. Dates, places and names must be right; where a thing arose in several places, say so. If you are
  not sure, leave it out or mark it.
- No duplicates. Before you propose "Microscopy", find out whether the tree has a microscope technology under
  another name. Report what you searched for.
- Significance. A technology is a step that changed what people could do, with content behind it (buildings,
  wonders, units) - not a single invention of narrow use.
- Woven. A candidate without a convincing `to` is not a candidate.

Files: `scout\<domain>.md` for each domain and ONE table `scout\candidates_<your agent name>.tsv` with all your
rows. Write each domain's files as soon as that domain is done. When all are done, send the coordinator (`main`) one
message: the file paths and, per domain, one line (how many candidates, how many rank A, the one doubt that matters).
Then end your turn.
