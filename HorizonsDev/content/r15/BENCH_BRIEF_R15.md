# Round 15 "The Long Voyages" - bench brief (coordinator, 2026-12-06)

For `r14-bench`, the ONLY agent that starts the game. `HZ` = `<mod>\HorizonsDev`, `R15` = `HZ\content\r15`,
`R14` = `HZ\content\r14`. Results go into `R15\BENCH_R15.md` (write as you go; a RUN STARTED / RESTORED line for
every run). END YOUR TURN with a report of at most twelve lines after stage U4 and again after U10. No messages.

## Read first

`R15\AGENT_RULES_R15.md` (rule 1 is lifted for you by decision 18: the game, the bench and the test stage are
yours; everything else stays read-only), `R15\DECISIONS_R15.md` (all), `R15\INSTALL_R15.md` (what Stage B did;
section "Test stage commands for the bench"), `HZ\content\ROUND15_GUIDE.md`, `R15\CONTENT_PLAN_R15.md` (sections
A, B, E, F, J), `R15\plan\ships_r15.tsv`, the reviewers' bench lists: `R15\staging\LV\_work\review_LV.md` (8
steps), `R15\staging\LO\_work\review_LO.md` (8 steps) and `notes_LO.md` sections 7 and 9, `notes_LV.md` ("only
the game can prove"). `R14\DECISIONS_R14.md` decisions 45 and 46: the installed engine is `rebuilt18`, and
round 13's patch 13.1 went in today without its check pictures.

## Rules that are not negotiable (as in `R14\BENCH_BRIEF_R14.md`, with these values)

- Engine `rebuilt18` everywhere: `integrate.py check --dll rebuilt18`, `dllswap.py status` = rebuilt18; the
  reference fingerprint is the one `R14\INSTALL_R14.md`'s Log names after patch 13.1.
- The player may want to play at any time: a `Civ4BeyondSword.exe` that is not yours -> wait and write it down.
  The test stage is ON only while you run; whenever you end your turn or stop: game closed,
  `python tools\test_stage.py remove` done, `test_stage.py status` = nothing installed, `integrate.py check`
  exit 0, fingerprint = the reference.
- Never touch the player's saves: copies only, into `R15\research\save_copy_r15\`; never `/ALTROOT`; launch
  through Steam + the autorun ini; never edit `Assets\Python` while the game runs.
- Background runs only. No foreground picture session: where a picture cannot be had the background way, mark
  it OWED.
- Foreground wait loops of at most 9 minutes; never wait for a notice. C: below 20 GB free -> stop.
- You do NOT install round 15 into the live game and you fix no content. Findings go into the paper with the
  exact log line, Type and batch. The constants of `HzVoyagesData.py` you MAY vary in the test stage's copy to
  find good values (say which values you tried); the staged source is changed by the coordinator's decision.

## Stages

U1. **Load proof.** Stage on, main menu, a NEW small game: `Xml_MissingTypes.log` (delete the stale one first),
    XML / Python error logs, `resmgr.log` for missing art; the three modules imported, the pulse trigger
    present, the Voyages tab registered once, the Landfall rule in `HzCrescendo._RULES` is round 15's.
U2. **Census by Python.** The nine technologies: cell = plan, prerequisites = plan, reachable; the eight older
    technologies carry their new prerequisite; 1,485 enabled technologies in 188 columns; every round-15
    building, wonder, marker (48), project, event trigger (54 + the pulse) resolvable by Type with a button
    that exists; the 5 movie defines resolve to files; nothing of round 15 before column 171.
U3. **The player's save copy** with the stage on, engine rebuilt18, patch 13.1: loads (the recalculation
    question = one guarded click), no error, nothing lost, research and queue intact, the World tab of the
    History screen opens without an error (13.1), the Voyages tab opens empty; 10 turns; turn time against the
    same 10 turns without the stage, back to back; memory.
U4. **Time lapse.** A new game scenario with the technologies granted: the player launches ships by the real
    Depart mission where the harness can, else by the module's own path (say which); several stars, both
    kinds, at a fast game speed, run to the last stage of the nearest colony: every news turn = `ships_r15.tsv`
    for that speed; exactly one marker per colony at a time, in the capital; values as plan section B; a forced
    recalculation changes nothing; the capital moved in between; the bursts arrive (and 1.5 times with the Long
    Watch Receiver); the stories fire once each with their gifts; Word of Landfall by the new rule; the Atlas
    project shows the planets. REPORT, end turn.
U5. **Seeding a running game.** A save made WITHOUT the stage that holds Departure Halls (and one team at The
    Fleet Is Away), loaded WITH the stage: entries seeded with the right launch turns, an overdue ship caught up
    in one pulse with one message, the team keeps round 8's flat timer.
U6. **Rivals.** An AI game from a grant through column 178 and beyond, as long as fits in about 45 minutes: do
    rivals launch at all (their city sizes and treasuries against the constants - recommend values), how many
    by the end, the reserve (a human can always still reach four), a human with a ship in production that a
    rival wants, a Departure Hall in a rival's Earth city, a rival at The Fleet Is Away, the world news lines;
    any error.
U7. **The tab.** Opens with 0, 1 and 12 ships; clicks on rows and stars reach their cards (the top item of
    `review_LO.md`); long cards at 1024 x 768 (does the box scroll); time to open. Pictures the background way
    where that works, else OWED.
U8. **Cost.** The pulse per turn with twelve ships in ledgers and eighteen players (target: below 20 ms for all
    players together), by the timer method of round 11's bench.
U9. **Removal and return** (plan J5): stage off with a save that has colonies - what happens (expected: the
    save does not load, as with every round; say exactly what the game does); stage on again - the save loads
    and the ledger is whole.
U10. **Remove proof.** Stage off: fingerprint = the reference; a save from before round 15 still loads. Then
    the verdict in `R15\BENCH_R15.md`: INSTALL / INSTALL AFTER THESE FIXES (list) / DO NOT INSTALL, with
    reasons, the constants you recommend, and the list of what is OWED to a person's eyes. REPORT, end turn.
