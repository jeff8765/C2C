# Round 11 - notes for every thread author (what the first eight thread batches taught)

Read after `AUTHOR_BRIEF_R11.md`. `<B>` = your batch code, `<THREAD>` = your capstone / tradition name.

1. **Your technologies** are the rows with `batch` = `<B>` and `priority` = must in `TECH_DRAFT_R11.tsv` (a `spare`
   row is yours only if the plan places it). The plan is being built while you write (decision 9 says how the
   tools treat a half-built plan). Before you hand back, look whether `TECH_PLAN_R11.tsv` /
   `weave\plan_by_thread_r11.tsv` hold round-11 rows for `<B>`: if yes, regenerate from them (dropped technology:
   move its content to a thread neighbour and remove its texts; placed spare: give it texts and one building).
   Technologies not yet placed keep their PROVISIONAL price - say which. Do NOT wait for the plan.
2. **The new grid.** The plan uses the column grid AFTER the round-11 weave (`weave\grid_after.tsv`); columns of
   live technologies shift from 26 on. Compare columns only on the new grid. The cut-off (column 24) is the same
   in both grids.
3. **Texts that survive a moving plan.** Do not end a pedia or strategy text with "leads to <technology>" or
   name a neighbour's cell; several authors had to rewrite such sentences when the plan moved.
4. **Models.** Finished round-11 thread batches: `staging\RW RY RR RZ RD RC RL` - look at ONE generator,
   verifier, notes file and file set (prices read from the plan at generation time), write your own content.
5. **Traditions.** Batch NA has staged `PROMOTION_HZ_TRADITION_<THREAD>` (`staging\NA\traditions_NA.tsv` says
   what yours does); the validator sees it. Put the `FreePromoTypes` block on your capstone.
6. **Names.** All six wonder batches (PA PB PC PF PG PH), the promotion batches and every staged thread are seen
   by `names_r11.py`; a subject another batch holds is theirs. A wonder named exactly like a core CITY fails the
   validator - rename ("Palaces of Chan Chan"). No brands or living organisations as item names: use what the
   thing was, or a historical name of a body that no longer exists.
7. **Space buildings.** `ROUND9_GUIDE.md` section 5 caps (check by hand if the validator does not report them,
   and say in your notes which cap each building sits under): at most ONE percent modifier per space building,
   and a growth percent counts as that one; no food; per-citizen effects only under round 9's stated exceptions.
   Named-world map categories (LUNAR, MARTIAN, VENUSIAN, TITANIC ...) are allowed where the thing belongs to
   that world (decision 10, PH ruling).
8. **Units.** Check each unit's WINDOW on the new grid: a unit that is open for only a few columns before its
   upgrade target arrives is hidden at once (the Street's settler was dropped for a one-column window; the
   Crown's Yeomen have four). Keep the clone's upgrade links unless you have a reason; every new edge needs the
   gate check (decision 7.4) and the role scan. Do not write a unit that `units\UNITS_PLAN_R11.tsv` holds
   (batches UB UC UD UE UM UR). If no honest unit exists for your thread, take fewer and say so.
9. **Effects.** A strong empire-wide effect (a trade route in every city, a percent in all cities) needs a live
   precedent of the same era - name it in your notes. Nothing adds population or food outright.
10. **Re-homes.** Propose them in `rehome_<B>.tsv` with your manual verdict; `rehome_check.py` cannot yet judge
    round-11 targets - the coordinator re-checks all of them on the final plan.
11. **Fact check.** The session's web-search allowance is used up and gutenberg.org refuses requests today:
    fetch other reference pages directly (one page-fetch helper call with all your questions, not one per
    question). A technology quote you cannot verify becomes an honest epigraph from a primary document (a
    statute, a patent, a title page) or is marked VERIFY for the reviewer - never a guess. Where two reference
    pages disagree, write the text so that it does not depend on the disputed figure.
12. **Page-fetch helpers' reports do not come back to you.** A helper agent's final report is delivered to the
    coordinator, not to the author who asked. The coordinator saves every such report into
    `content\r11\research\factfetch\` (one file per report, `INDEX.md` with the first lines; re-saved every few
    minutes). After you have sent a helper its questions, do NOT ask it to resend or to write a file (it has no
    file tool): wait two or three minutes, then search that folder for one of your subjects (a place, a person)
    and read your report there. If you have a page-fetch tool of your own, use it directly instead.
