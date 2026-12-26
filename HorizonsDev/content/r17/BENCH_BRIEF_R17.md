# Round 17 "Mosaic" - bench brief (coordinator, 2026-12-19)

For `r17-bench`, the ONLY agent of this round that starts the game. `<mod>` =
`C:\Users\jeffr\Downloads\Caveman2Cosmos`, `HZ` = `<mod>\HorizonsDev`, `R17` = `HZ\content\r17`. Results go into
`R17\BENCH_R17.md` (write as you go; a RUN STARTED / RESTORED line for every run). END YOUR TURN with a report of
at most twelve lines after stage T3 and again after T6. No messages.

## Read first

`R17\AGENT_RULES_R17.md` (rule 1 is lifted for you: the game, the bench and the test stage are yours - you are the
OWNER in `HZ\content\audit\BENCH_LOCK.txt`; everything else stays read-only), `R17\DECISIONS_R17.md` (all),
`R17\INSTALL_R17.md` (what Stage B proved; your stage commands), `HZ\content\r14\BENCH_BRIEF_R14.md` and
`BENCH_R14.md` (the bench of the round that is this round's model - reuse its scenarios and tools under
`HZ\content\r14\bench`), the harness rules in `HZ\content\r13\BENCH_BRIEF_R13.md` section "Harness rules" (ALL of
it binds you, with engine `rebuilt21`), and the newest harness notes: the memory notes
`turn-growth-survey-2026-12-14.md` and `engine-rebuilt21-performance.md` under
`C:\Users\jeffr\.claude\projects\C--Users-jeffr-Downloads-Caveman2Cosmos\memory\` (the player's save, which
player seats are dead, why autoplay own-phase time is NOT the player's wait, the traps that each cost a run;
tools `HZ\bench\perf14`, `HZ\bench\perf21`), and from the main memory folder named in the agent rules:
`civ4-launch-and-altroot.md`, `grandeur-bench-findings.md`, `worldwright-bench-findings.md`.

## Rules that are not negotiable

- The player may want to play at any time. Before every run: a `Civ4BeyondSword.exe` that is not yours -> wait
  and write it down. The test stage is ON only while you run; whenever you end your turn or stop for any reason:
  game closed, `bench.py finish` done, `python tools\test_stage.py remove` done, `test_stage.py status` = nothing
  installed, `tools\integrate.py check --dll rebuilt21` exit 0, `engine\dllswap.py status` = `rebuilt21`, the
  player's `CivilizationIV.ini` is theirs again (`autosaveinterval = 4`).
- Never touch the player's saves: COPY the newest one
  (`...\My Games\Beyond the Sword\Saves\single\jeffr October 19, BC-2932.CivBeyondSwordSave`, turn 2046, or a
  newer one if there is one) into `R17\bench\save_copy\` and work on the copy; never `/ALTROOT`; launch through
  Steam + the autorun ini; never edit `Assets\Python` while the game runs.
- Background runs only (window kept behind, `bgguard.py`). No foreground picture session: where a picture cannot
  be had the background way, mark it OWED.
- Long jobs: foreground wait loops of at most 9 minutes; never wait for a notice. C: below 12 GB free -> stop.
- You do NOT install round 17 into the live game and you fix no content: findings go into the paper with the
  exact log line, Type and batch.

## Stages

T1. **Load proof.** Stage on, start to the main menu and into a NEW small game: `Xml_MissingTypes.log` (delete the
    stale one first), XML / Python error logs, `resmgr.log` for missing art, the load time against a load without
    the stage measured back to back.
T2. **Content census in the game** by Python: the building count (today's + 326), each round-17 building
    resolvable by Type with a button file that exists; its `PrereqTech` = the plan row
    (`R17\research\thin_techs_r17.tsv` through the staged XML); every wonder's movie define resolves to a file;
    the game's own help text for all 326 dumped (`ctl:dump`) - keep the dump for the catalogue
    (`R17\bench\help_dump_r17.tsv`); ten items of different eras read against their XML (effects arrive as
    written: one National Wonder, one World Wonder, FI Tyre Works with and without Rubber, one FP building that
    goes obsolete, one space-only FS item on a space city and refused on Earth).
T3. **The player's save copy with round 17.** Load the copy with the stage on (the recalculation question = one
    guarded click): no error, no lost building, research and queue intact. Then the question the player will feel
    first: HOW MANY round-17 buildings are buildable at once in their cities at turn 2046 (per city: count, total
    hammers against the city's production - list the ten the engine's own advisor / AI value ranks highest and
    lowest in their capital), and which World Wonders are open to them. End-turn stepping as rounds 13 / 14 did:
    turn time against the same turns WITHOUT the stage, back to back, mirrored order (read the memory notes:
    judge the AI civs' and the new-turn phases, not the autoplay own-phase); process memory. Save nothing over
    anything. REPORT, end turn.
T4. **Early-game pacing and AI uptake.** The Prehistoric and Ancient items (FP, FQ, FH) are met in the first
    hours. Two NEW games from the same seeds (C2C_Sol or the map the round-14 soak used, the player's speed,
    Monarch or above - AIs barely move on low difficulties), AI autoplay for as many turns as fit in about 30
    minutes each: one WITHOUT the stage, one WITH. Compare at the same turns: technologies known, cities,
    population, units of the three leading AIs - is the early game faster, slower, the same? Which round-17
    buildings and wonders did the AIs build, which never (uptake by batch), any error.
T5. **Later eras.** One late-start soak with a scripted grant of technologies as round 14's bench did, so that
    FL ... FS content is reachable: about 30 minutes of AI autoplay; uptake by batch; anything never chosen; any
    building built where it must not be (space rules); any error.
T6. **Remove proof in the live game.** Stage off: fingerprint of `<mod>\Assets` = before T1; the save copy still
    loads without the stage. Then the verdict in `R17\BENCH_R17.md`: INSTALL / INSTALL AFTER THESE FIXES (list) /
    DO NOT INSTALL, with reasons, and the two numbers the player will be told: turn-time cost per turn at turn
    2046 and how many new buildings open at once in their game. REPORT, end turn.
