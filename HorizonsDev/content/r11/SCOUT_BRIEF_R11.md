# Round 11 - brief for a technology scout

Read `AGENT_RULES_R11.md` and `DECISIONS_R11.md` in this folder first. You are READ-ONLY except for
`HZ\content\r11\scout\` (your output folder). Do not start the game, do not run the pack's tools.

## What round 11 will do with your work

Round 7 ("Tapestry") wove 141 new technologies into C2C's technology tree in 19 threads, round 8 ("Crescendo") 175
more in 20 threads and 6 "roads" - each thread a craft or a line of thought that runs through the ages. The threads
that exist (do not duplicate them): the Loom (cloth), the Hearth (food and drink), the Tally (number, computation),
the Chart (maps, travel), the Hour (clocks), the Keel (ships), the Remedy (medicine), the Song (music), the Scales
(law), the Purse (money and trade), the Arch (building, water engineering), the Furrow (farming), the Forge (metal,
materials), the Word (signals, books, press, networks), the Lamp (learning), the Naturalist, the Engine (power), the
Orbit, the Deep; the Arena (sport), the Brush (visual arts), the Stage (theatre), the Tale (literature), the Inn
(hospitality), the Lens (optics), the Flask (chemistry), the Mine, the Wheel (land transport), the Wing (flight),
the Seal (administration), the Shadow (intelligence, policing), the Wall (fortification), the Bell (public safety),
the Altar (religion and philosophy), the Beast (people and animals), the Grove (horticulture), the Cloud (weather),
the Home (domestic life), the Mind. Their technologies: `HZ\content\ROUND7_GUIDE.md` (table under "The idea"),
`HZ\content\ROUND8_GUIDE.md` section 2, and exactly in `HZ\content\r8\TECH_PLAN_R8.tsv` (all 316 pack technologies).

The player wants new technologies WOVEN into the tree: every new technology has existing technologies before it AND
existing technologies that from now on require it. Round 11 ("Grandeur") adds a THIRD set of threads, the largest
so far, for what is still missing. The coordinator designs the threads; you scout the candidates for the domains in
your task.

**The cut-off (the player's order "nothing before the current save").** The player is in a running game in early
history. No new technology may sit at or before the column in decision 3 of `DECISIONS_R11.md`. If decision 3 is not
written yet when you start, work with "nothing before column 30" (the Ancient era is columns 19-33, Classical
34-44, Medieval 45-55, Renaissance 56-69, Industrial 70-84, Atomic 85-104, Information 105-122, Nanotech 123-136,
Transhuman 137-149, Stellar 150-164) and re-read the decisions before you finish: move or drop what the final
cut-off forbids. A thread therefore begins in the late Ancient or the Classical era at the earliest. The `from`
technology may lie before the cut-off; the new technology itself may not.

## Your job, per domain

1. **What exists.** List every live technology that belongs to the domain (the core tree as patched by rounds 7 and
   8, plus the 316 `TECH_HZ_*`), with era and column. Sources: the live tech files
   (`<mod>\Assets\XML\Technologies\CIV4TechInfos.xml` and the pack's module tech file
   `<mod>\Assets\Modules\Horizons\Horizons_TX_CIV4TechInfos.xml`), `HZ\content\r8\TECH_PLAN_R8.tsv`,
   `HZ\content\r8\tech_tree_r8.tsv` / the files under `HZ\content\r8\weave\` (the whole grid after the second
   weave), and for display names the newest names registry (`HZ\content\r9\names_existing_r9.tsv`: every Type and
   display name of every kind up to round 8; rounds 9 and 10 added buildings and improvements only). Remember: 119
   late technologies are disabled (`bDisable`), ignore them. C2C's tree is very fine-grained (1,140 enabled
   technologies) - most "obvious" technologies exist under some name, sometimes an unexpected one. Search by
   synonyms, not by one word.
2. **Candidates.** Propose 10 to 13 NEW technologies for the domain that the tree lacks: real, historically
   significant steps (future ones: real proposals from the scientific literature, told soberly), spread over the
   ages: at least one in each of five or more different eras, the earliest as early as the truth and the cut-off
   allow, the latest in the Nanotech, Transhuman or Stellar era - and say what the thread gives a city in SPACE
   late in the game (the player's late game is orbital megacities of 300+ citizens on a Solar System map). A
   candidate must be clearly distinct from every existing technology (an existing BUILDING, unit or wonder of the
   same subject is fine and even welcome - name it, it can later move onto the new technology).
3. **Weave data for every candidate** - one row in your TSV, tab-separated, header exactly
   `domain  type  name  era  from  also  to  note  dup_check  unlocks  rank`:
   - `type`: `TECH_HZ_<NAME>` (upper-case ASCII, underscores; must not exist), `name`: display name (must not equal
     any existing display name of any kind in the names registry or the round-8 plan);
   - `era`: ANCIENT, CLASSICAL, MEDIEVAL, RENAISSANCE, INDUSTRIAL, ATOMIC, INFORMATION, NANOTECH, TRANSHUMAN or
     STELLAR - the era in which the real thing belongs, judged by the technologies around it in the tree, not by
     the calendar alone;
   - `from`: ONE existing technology (display name AND Type) that is its main prerequisite - it must lie in an
     earlier column;
   - `also`: zero to two further existing technologies it also needs (semicolon-separated);
   - `to`: one to three EXISTING technologies (display name and Type, semicolon-separated) that should from now on
     require the new one - each must lie in a LATER column than `from` with room between them (the weave may insert
     a column), and the dependence must be historically defensible in one sentence;
   - `note`: that sentence - what the thing is, when and where, and why the `to` technologies need it;
   - `dup_check`: the nearest existing technology names you found and why yours is different;
   - `unlocks`: four to six examples of content the technology could carry that the game lacks - at least one
     building, one real World Wonder with place and date, and where it fits a UNIT (the pack is short of units) -
     names only;
   - `rank`: A (the thread would be poor without it), B (good), C (spare).
   Read how rounds 7 and 8 did it before you write rows: `HZ\content\r8\scout\*.md` and
   `candidates_r8-scout-*.tsv` (the same job one round ago - copy the working method),
   `HZ\content\r7\weave\TECH_WEAVE_REPORT.md` and the round-8 weave report under `HZ\content\r8\weave\` (why each
   technology sits where it does, and the rules the weave tool enforces), `HZ\content\r7\ENGINE_FACTS_R7_TECH.md`
   (what the engine requires of prerequisites).
4. **A page per domain** `scout\<domain>.md` (at most 80 lines): the existing technologies; your candidates in
   historical order with two lines each; which 7 or 8 you would pick as the thread and why; three ideas for what
   ELSE the thread could carry besides buildings - units and unit lines, civics (name the civic category),
   promotions, map resources, improvements, a corporation or a religion, a project, a quest; doubts.

## Quality bar

- True history. Dates, places and names must be right; where a thing arose in several places, say so. If you are
  not sure, leave it out or mark it.
- No duplicates. Before you propose "Microscopy", find out whether the tree has a microscope technology under
  another name. Report what you searched for.
- Significance. A technology is a step that changed what people could do, with content behind it (buildings,
  wonders, units) - not a single invention of narrow use.
- Woven. A candidate without a convincing `to` is not a candidate.

Files: `scout\<domain>.md` for each domain and ONE table `scout\candidates_<your agent name>.tsv` with all your
rows. Write each domain's files as soon as that domain is done. When all are done, end your turn with a final text
of at most twelve lines: the file paths and, per domain, one line (how many candidates, how many rank A, the one
doubt that matters).
