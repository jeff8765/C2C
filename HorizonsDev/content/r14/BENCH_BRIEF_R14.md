# Round 14 "Cavalcade" - bench brief (coordinator, 2026-12-06)

For `r14-bench`, the ONLY agent of this round that starts the game. `HZ` = `<mod>\HorizonsDev`,
`R14` = `HZ\content\r14`. Results go into `R14\BENCH_R14.md` (write as you go; a RUN STARTED / RESTORED line for
every run). END YOUR TURN with a report of at most twelve lines after stage T4 and again after T8. No messages.

## Read first

`R14\AGENT_RULES_R14.md` (rule 1 is lifted for you by decision 35: the game, the bench and the test stage are
yours; everything else stays read-only), `R14\DECISIONS_R14.md` (all; 30, 35, 36 matter most),
`R14\INSTALL_R14.md` (what Stage B proved; section 5D = your stage commands), `R14\FIXLIST_R14.md` (the BENCH
line), `HZ\content\ROUND14_GUIDE.md`. Harness: `HZ\content\r13\BENCH_BRIEF_R13.md` section "Harness rules" - ALL
of it binds you, with these values for round 14: engine `rebuilt16`, the papers it names, and the newest
harness notes in `HZ\content\r13\BENCH_R13.md` and `HZ\content\r13\bench\`. The coordinator's memory notes it
lists may be read (folder in that brief).

## Rules that are not negotiable

- The player may want to play at any time. Before every run: a `Civ4BeyondSword.exe` that is not yours -> wait
  and write it down. The test stage is ON only while you run; whenever you end your turn or stop for any
  reason: game closed, `python tools\test_stage.py remove` done, `tools\test_stage.py status` = nothing
  installed, `tools\integrate.py check` exit 0, `engine\dllswap.py status` = `rebuilt16`.
- Never touch the player's saves: COPY the newest one (and only copy) into `R14\research\save_copy_r14\`;
  never `/ALTROOT`; launch through Steam + the autorun ini; never edit `Assets\Python` while the game runs.
- Background runs only (window kept behind, `bgguard.py`). No foreground picture session: where a picture
  cannot be had the background way, mark it OWED.
- Long jobs: foreground wait loops of at most 9 minutes; never wait for a notice. C: below 20 GB free -> stop.
- You do NOT install round 14 into the live game and you fix no content: findings go into the paper with the
  exact log line, Type and batch.

## Stages

T1. **Frontier re-read.** Copy the player's newest save; read its tech frontier the way
    `R14\research\SAVE_FRONTIER_R14.md` did (same tool): the highest column any technology the player KNOWS or is
    researching sits in, in round 12's grid AND in round 14's grid (`final\weave`). Round 14's cut-off is live
    column 40: confirm no round-14 item unlocks at or before the player's frontier, and list the 73 installed
    technologies that gain a prerequisite with their column (decision 36.1): does any of them sit at or below the
    frontier (a known tech with a new unknown prerequisite, or a tech being researched)?
T2. **Load proof.** Stage on (`test_stage.py install --r14-unit`), start to the main menu and into a NEW small
    game: `Xml_MissingTypes.log` (delete the stale one first), XML / Python error logs, `resmgr.log` for missing
    art, the load time against a round-13 load measured back to back.
T3. **Content census in the game** by Python: counts of technologies (1,476 expected), buildings, civics per
    category (none above 21), each round-14 building / wonder / civic resolvable by Type, each with a button
    path that exists; every round-14 technology has grid cell = plan, prerequisites = plan, and is reachable;
    `PrereqOrTerrain` of the Pass thread (JP) loaded as the XML says; the Film Archive -> Television Archive
    edge (ZK-ZL); the capstone gates (`PrereqNumOfBuildingClass`) as written.
T4. **The player's save copy with round 14.** Load the copy with the stage on (the recalculation question = one
    guarded click): no error, no lost building / civic / research, current research still valid, research
    queue intact, the 73 re-linked technologies' state sane (T1); play 10 turns by autoplay=0 end-turn stepping
    as round 13's bench did; turn time against the same 10 turns WITHOUT the stage, back to back (expected cost
    about +0.8 s per turn - measure it); memory of the process. Save nothing over anything. REPORT, end turn.
T5. **Tech screen.** 188 columns: the screen opens, scrolls to the end, arrows of the new technologies draw,
    no overlap in the seven new columns (pictures the background way where that works, else OWED).
T6. **AI soak.** A new game from a late start (or an advanced-start / WorldBuilder-free scripted grant of
    technologies as earlier rounds did) so that round-14 content is reachable: 18 civilizations under AI
    autoplay, as many turns as fit in about 45 minutes: which round-14 buildings, wonders and capstones the AI
    builds, which round-14 civics it adopts and whether it flip-flops (decision 30's questions, one by one),
    anything never chosen, any error, any building that can be built where it must not (space rules).
T7. **Spot checks by hand (Python console):** three capstones (their per-building bonuses arrive, nothing is
    doubled), Library of Congress (no free Library, local research), Index Medicus with a Healthcare
    Megacomplex, one ladder civic rung at 16 and at 160 cities against the rung before, one World Wonder's
    splash movie define resolves to a file.
T8. **Remove proof in the live game.** Stage off: fingerprint of `<mod>\Assets` = before T2; a round-13 game
    still loads. Then the verdict in `R14\BENCH_R14.md`: INSTALL / INSTALL AFTER THESE FIXES (list) / DO NOT
    INSTALL, with reasons. REPORT, end turn.
