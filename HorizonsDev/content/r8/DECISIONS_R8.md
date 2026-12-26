# Round 8 - standing decisions of the coordinator (read before you ask; follow without asking)

Since 2026-11-15 08:40. Usage is scarce: the account ran into its limit once already. These rules exist so that
nobody has to wait for an answer.

## How to report (changed)

* **Do NOT send a separate message to `main`.** End your turn with your report as your final text (at most 10
  lines): it reaches the coordinator by itself. Message another agent only when its work must change.
* Do not acknowledge messages ("understood", "noted"). If a message needs no work from you, do nothing.
* Read as little as you need. Do not re-read guides you already read; do not re-verify what a reviewer verified.

## Authors

1. **Re-homes** are proposals (`rehome_<B>.tsv`). They are judged later, all together, by a round-8 version of
   the re-home tool; judge yours by hand or with a live technology of the same cost column and say so in `why`.
   Never move a building to a technology that lies centuries before its subject. Wonders of earlier rounds of
   this pack may be re-homed but never edited in any other way. Projects and civics are not re-homed.
2. **Names.** No display name of a living organisation, company or private school: use the historical founding
   body or an older institution (done so far: "Olympic Congress" not the committee; "Lausanne Hotel School").
   Royal societies, academies and public bodies of long standing are fine. Accented letters as numeric entities.
3. **Quotas** are targets: one or two over is fine; never under "one ordinary building per technology".
4. **A quotation you cannot verify at a primary or solid secondary source is replaced** by one you can (a patent
   title, a statute, a first sentence of the founding paper are honest epigraphs). Do not ask.
5. **Overlaps between batches:** the guide's ownership lists (4.2, 4.6) decide. A subject another round-8 batch
   already staged is theirs (search `HZ\staging`). A story (batches ZD ZE ZF ZG, subjects in their notes) keeps its
   anecdote: a thread's pedia drops an anecdote a story tells.
6. **The technology plan may still move a technology of yours** (the architect is repairing arrows whose source
   came later in history than the technology itself; a few technologies change era or cost column). Your generator
   reads `TECH_PLAN_R8.tsv`, so costs follow by a re-run. Write pedia texts so that they do not depend on which
   technology the tree draws the arrow from. A final sync pass re-runs every generator; you need not wait for it.
7. **Switches** stay ON: `USE_PREPAREDNESS`, `USE_TRADITION`.
8. Space buildings: per-citizen effects are judged in cities of 300 to 450 citizens - keep them modest.
9. The session's web-search allowance is used up: fetch reference pages directly.

## Reviewers (changed)

10. **Fix it yourself.** For every BLOCKER or FIX whose remedy is a number, a tag or a sentence, apply it through
    the batch's own generator (edit the table in `_work\gen_<b>.py`, re-run the generator and the batch's
    checker and `validate_r8.py`), and record what you changed in `REVIEW_<B>.md`. Message the author only when
    the remedy is a redesign you cannot make. One pass per batch; no second review round unless you changed more
    than five things.
11. Fact-check quotations and the facts a reader would notice (dates of famous events, who did what); do not
    re-derive everything. Living faiths, living peoples and anything about the player's own game (Mastery,
    161 cities, megacities, automated workers) get the close look.
12. Verdict line first in `REVIEW_<B>.md`; your final text to the coordinator: one line per batch.

## Decisions already taken (do not re-open)

* Fleet of Sol keeps 26 units. Upgrade edges: every target later in the tree than its source; a target never
  lacks a role of its source (`ENGINE_FACTS_R8_UNITS.md` 5.3). Unit link pass is done.
* Traditions keep `TechPrereq TECH_DUMMY`; capstones carry the block before `<MapCategoryTypes>`.
* Preparedness: negative levels Earth only; Div form accepted; story threshold 100.
* WA's subdued animals are `UNIT_SUBDUED_HZ_<X>`. WC's names ("Culture Units (X)", "X Heritage") stand.
* The AI is not helped by Python on the Voyage or the Garden (human-led roads); no Python greening.
* Destinies: no `VictoryPrereq`, no `bVictory` vote, one popup on a finale turn (the Epilogue), culture
  condition of the Chronicle = the live Cultural victory's level, three cities.
* Great Filters: one stored value through `hzFilterRecord` (batch DA's notes, section 4).

## The technology plan is final (2026-11-15 08:50, `TECH_PLAN_R8.tsv`, 316 technologies)

Changes against the plan of 00:12 that batches must follow (generators read the plan: re-run and re-check):

* Era moves: Neurology, Modern Policing, Aerodynamics, Climatology -> Renaissance; Petrochemicals, Suburbia ->
  Industrial. Stories that require one of them carry the era number in their Types: regenerate.
* Cost column only: Public Baths 31->28, Historiography 37->36, Provincial Administration 36->38, Memory Arts
  36->40, Kites 48->42, Mineral Acids 48->49, Periodic Law 69->70, Theme Parks 85->83 (and the six moved ones).
* About 22 technologies keep an arrow from a neighbour that is historically younger (the eras' middles are full;
  list in `weave\REPAIR_REPORT_R8.md` (c): Oil Drilling, Home Appliances, Psychoanalysis, Comparative Religion,
  Spiritism, Electron Microscopy, Artificial Intelligence, Immersive Cinema, Airlines, Traffic Control, Civil
  Defense, Ethology, Gene Banks, Atmospheric Chemistry, Upper-Air Soundings, Generative Art, Adaptive Optics, Home
  Automation, Reusable Launchers, Language Models, Fortification, Science Fiction). Their true predecessors are
  still required (AND prerequisites). A pedia text must NOT say that the technology grew out of its arrow source
  in these cases - tell the true history and leave the tree alone.

## AFTER THE INSTALL (round 8 is in the real game since 2026-11-15 15:46, engine `rebuilt7g`)

* `python HZ\tools\validate_r8.py HZ\staging\<B>` is the judge of a staged batch: since 17:03 it compares against
  the game WITHOUT the pack's own installed module by default. The batches' own `_work\verify_*.py` may now show
  false errors ("is not a live Type", "collides with another batch or the mod", merge-entry rules), because they
  read the installed pack as live game content - a failure there counts only if the validator agrees or if it
  concerns the thing you just changed.
* Nobody writes under `<mod>\Assets`. A change to a staged batch reaches the game only through the integration
  engineer's assemble + install, on the coordinator's word, after the bench owner has seen it in the game.
* The bench owner tests the installed round; the game is busy. Do not ask for game runs yourself - say in your
  final text what must be seen.

## DISK (2026-11-15 10:20): drive C: has about 2 GB free of 953 GB

Not our doing, but our risk: a full disk can damage a save or a half-written game file. Everybody:

* Before a job that writes more than a few megabytes: `df -h /c` (or `Get-PSDrive C`). Below 1 GB free: stop,
  write nothing, say so in your final text.
* No second copy of the game folder or of the player's saves beyond the one a test needs; delete sandboxes, clones,
  assembled outputs and copied saves as soon as their result is recorded. Painters: only the final pictures and the
  final contact sheets stay in `art\out` - delete superseded sheets and scratch renders of your own.
* Never free space by deleting anything outside `HorizonsDev` and your own scratch files.

## Re-homes: the acceptance rule (2026-11-15 09:10; applied mechanically by the tools)

A proposal of a `rehome_<B>.tsv` is ACCEPTED when all of this holds (`d` = column of the new technology minus
column of the technology the building has today, both in the tree after the round-8 weave):

1. the re-home tool's verdict is SAFE (earlier, later or same; nothing stranded when all rows apply together);
2. `-15 <= d <= +9`; or `d >= +10` and the building is a World Wonder (a wonder that arrives later harms nobody;
   an ordinary or national building that arrives ten or more columns later is a loss for every new game);
3. it is not on the veto list: `BUILDING_GREENHOUSE` (its live numbers are far too high for the earlier era).

Everything else is REFUSED and simply stays where it is - at the time of writing: Traffic Signals (+23), Electric
Vehicle Recharging Station (+16), Deep Sea Mine, Anti-Missile Batteries, Bomb Shelters (+11 each), Rewilderness
(-35), Debris Sentinel (-28), Spaceguard (-38), and Periodic Table of Elements / UNESCO Heritage Site / Disneyland
unless they are World Wonders. Nobody needs to edit a batch for a refused row: texts must not say that the
building "moves". A building that round 7 already re-homed (Svalbard) may be re-homed again: the round-8 row
REPLACES round 7's. `tools_wip\rehome_all_r8.tsv` carries the columns `d_col`, `world_wonder`, `accepted` (owner:
`r8-tools-val`); the install tools apply exactly the rows with `accepted` = yes (owner: `r8-tools-int`).

## Small decisions of 09:10

* **Two "Office for Future Generations"**: batch DK keeps the name; batch DF changes its building.
* **VP's default civic stays "Endurance"**: the clash is with a unit-help label, not with an item (validator
  exception).
* **The Swarm's Epilogue** (batch DS) does NOT fire on the turn the Dyson Swarm Coordinator is completed: round
  1's three-choice event `EVENTTRIGGER_HZ_DYSON_SWARM_COORDINATOR` owns that turn and stays untouched. The
  Epilogue comes "years later": batch DA's Python fires it 5 turns x game speed after it first sees the
  Coordinator (`DA_STAGE2_NOTES.md` item 6).
* **Heritage** (batch WA): the engine reads only a file named exactly `HeritageInfos.xml`, one per folder
  (found by `r8-tools-val` in `CvXMLLoadUtilitySetMod.cpp` 288-321) - not `Horizons_WA_HeritageInfos.xml`.
* Mithraism's founding technology gets `FLAVOR_MILITARY` 3 (the guide's ceiling), not 8.
