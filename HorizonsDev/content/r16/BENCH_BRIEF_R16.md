# Round 16 "Sunward" - bench brief (coordinator, 2026-12-08)

For the bench agent, the ONLY agent that starts the game from the moment `R16\DECISIONS_R16.md` names it.
`HZ` = `<mod>\HorizonsDev`, `R16` = `HZ\content\r16`. Results go into `R16\BENCH_R16.md` (write as you go; a RUN
STARTED / RESTORED line for every run). END YOUR TURN with a report of at most twelve lines after stage W5 and
again after W11. No messages.

## Read first

`R16\AGENT_RULES_R16.md` (rule 1 is lifted for you: the game, the bench and the test stage are yours;
everything else stays read-only), `R16\DECISIONS_R16.md` (all), `R16\INSTALL_R16.md` (what Stage B did; "Test
stage commands for the bench"), `HZ\content\ROUND16_GUIDE.md`, `R16\CONTENT_PLAN_R16.md` (sections A-G and M),
`R16\plan\constants_r16.tsv`, `road_r16.tsv`, `R16\FIXLIST_R16.md` section "For the bench" (the reviewers'
lists: every line there is a step of yours - this page only orders them), the review papers'
"only the game can prove" parts (`staging\SW\_work\review_SW.md`, `staging\SU\_work\review_SU.md`,
`staging\MF\_work\review_MF.md`, `staging\DY\_work\review_DY.md`), `R16\look\PICTURES_MODELS_R16.md` (how the
picture runs were done yesterday and tonight: map, resolution, scenario commands - reuse its scripts under
`R16\look\bench`), `HZ\content\r15\BENCH_R15.md` (the form of the paper, the restore protocol, how round 15's
time lapse and rivals stages were driven), `HZ\bench\SHOTS.md`. Memory notes: `bench-pictures.md`,
`foreground-sessions-standing-ok.md`, `mouse-input-allowed.md`, `civ4-launch-and-altroot.md`,
`grandeur-bench-findings.md`, `tapestry-bench-findings.md`, `worldwright-bench-findings.md`,
`strata-bench-findings.md`, `firmament-bench-findings.md`, `crescendo-bench-findings.md`,
`long-voyages-round.md` (its bench lessons at the end), `bash-tool-backslash-and-path-traps.md`.

## Rules that are not negotiable

- Engine `rebuilt18` everywhere: `integrate.py check --dll rebuilt18`, `dllswap.py status` = rebuilt18; the
  reference fingerprint is `HZ\content\r15\tools\_stageb\fp\after_p152.json` unless `INSTALL_R16.md` names a
  newer one.
- The player may want to play at any time: a `Civ4BeyondSword.exe` that is not yours -> wait and write it down;
  never close it. The test stage is ON only while you run; whenever you end your turn or stop: game closed,
  `python tools\test_stage.py remove` done, `test_stage.py status` = nothing installed, `integrate.py check`
  exit 0, fingerprint = the reference, `bench.py finish` if a run was interrupted.
- Never touch the player's saves: copies only, into `R16\research\save_copy_r16\`; never `/ALTROOT`; launch
  through Steam + the autorun ini; never edit `Assets\Python` while the game runs.
- Background runs for everything that needs no picture; FOREGROUND sessions are allowed without asking for the
  picture steps (one line RUN STARTED in the paper; only the bench's own window, no clicks elsewhere, no
  whole-screen captures). Other sessions run compute jobs on this PC: compare timings only back to back.
- Foreground wait loops of at most 9 minutes; never wait for a notice. C: below 20 GB free -> stop.
- You do NOT install round 16 into the live game and you fix no content. Findings go into the paper with the
  exact log line, Type and batch. The constants of `HzSunwardData.py` you MAY vary in the test stage's copy to
  find good values (say which values you tried); the staged source changes only by the coordinator's decision.

## Stages

W1. **Load proof.** Stage on, main menu, a NEW small C2C_Sol game: `Xml_MissingTypes.log` (delete the stale one
    first), XML / Python error logs, `resmgr.log` for missing art (all 38 models and every button by name); the
    modules imported, the pulse trigger present, the Swarm tab registered once (five tabs).
W2. **Census by Python.** Every round-16 Type resolvable with a button that exists; the two cost entries read
    back from the running game: `TECH_KARDASHEV_ASCENSION` 650,000 and the Coordinator 80,000 with EVERY other
    tag of both as before (compare with a dump taken without the stage); the three live work units keep every
    build they had and gain the quarry; the Cohort's Capture is none; nothing of round 16 is reachable before
    column 171.
W3. **The carriers** (FIXLIST "MF" lines): the field build legal on a berth and nowhere else, refused in a
    rival's borders, the Cohort consumed and read in the event, a second Cohort on the same berth, movement
    over the ring, the veiled Sun closed to ground units and open to a Sun Scoop build, a city on a berth, no
    city on a field, a quarry on an improved Mercury plot. Rule 11: a city beside the ring before and after
    seeding - none of its nine plots is ever written.
W4. **Mass gate.** The Cohort greyed at mass 0 with the right hover text, appearing at once when the marker
    comes, two Cohorts in one turn, the stock's cap, quarries deepening in their three stages with their looks.
W5. **Time lapse from the first field to the win** on the Large C2C_Sol map (104 places), technologies granted:
    fields by real Cohorts where the harness can, else by the module's own path (say which); every stage
    reached at its threshold with its news, its look queued and drawn within the budget, its story once (and
    only while current); beam points by stage; the dial's four uses each shown in real yields (research in the
    capital and the percentage, industry in a space city, a round-15 flight shortened and still landing, a
    round-12 Sol stage running faster); a forced recalculation changes nothing; the capital moved in between;
    the Keystone to the leader with at least a quarter; Coordinator alone / Keystone alone / both -> the
    victory only with both; in a Mastery game the Epilogue waits for both. Pictures (foreground) of each stage
    at zoom 0.45 and close, with the real module driving the looks. REPORT, end turn.
W6. **The tab** (FIXLIST "SU" lines): pictures at 1024 x 768, 1366 x 768 and 1920 x 1080 with 0 fields, a
    half-filled ring and the swarm entire; real clicks on every [+] / [-]; the chart against the map; time to
    open.
W7. **A running game.** A save made WITHOUT the stage that is past Swarm Orchestration and holds live Mirror
    Swarms on the ring and one team with the Coordinator, loaded WITH the stage: berths appear around the old
    improvements within the budgeted turns, nothing of theirs changes, the team keeps its win and receives the
    Keystone. Then the PLAYER's save copy (column 32): loads, nothing happens, zero calls beyond the gate test,
    10 turns back to back with and without the stage (turn time, memory).
W8. **Rivals.** A forced-technology AI game: lag, period, what they pay, the caps (15 and 46 of 104), never
    the Keystone, the reserve for the human, the news lines; recommend constants. Then a game in which no AI
    ever knows the technology: zero calls.
W9. **Cost.** `HzSunward.report()` STATS: the Sun-search turns, a veil turn, an audit turn, a steady turn with
    all players past the gate - against 2 ms a player, 20 ms a turn, 60 ms in a veil turn; lower
    `SCAN_PER_TURN` in the stage's copy if needed and say what value holds.
W10. **Edge games.** `GAMEOPTION_NO_EVENTS`: the Coordinator carries the Keystone, the message, the tab's
    notice, the victory. A map without a Sun: dormant, no error, the same Keystone rule. AI autoplay of the
    player's seat with a Rigger near Mercury, 20 turns: quarries opened (the known limit - count them).
W11. **Removal and the verdict.** Stage off with a save that holds fields, quarries and markers: the save loads
    (features and buildings missing without harm - say exactly what the game does), round 8's victory works as
    before; stage on again: the record rebuilds. Stage off: fingerprint = the reference; a save from before
    round 16 still loads. Then the verdict in `R16\BENCH_R16.md`: INSTALL / INSTALL AFTER THESE FIXES (list) /
    DO NOT INSTALL, with reasons, the constants you recommend, and the list of what is OWED to a person's eyes.
    REPORT, end turn.

If a stage cannot be done as written, write exactly what happened and what you did instead; do not stall on
one item for more than about twenty minutes.
