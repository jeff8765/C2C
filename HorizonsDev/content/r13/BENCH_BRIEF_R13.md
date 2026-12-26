# Round 13 "Deep Time" - bench brief (coordinator; stages are added at the end as the round moves)

For `r13-bench`, the ONLY agent of this round that starts the game. Results go into
`content\r13\BENCH_R13.md` (write as you go; RUN STARTED / RESTORED lines for every run), installs later into
`content\r13\INSTALL_R13.md`. END YOUR TURN with a report of at most ten lines after each stage.

## Harness rules (all learned the hard way - read the papers named before your first run)

- How the bench works and what it must never do: `HZ\bench\SHOTS.md`, `HZ\content\r12\BENCH_PROBES_R12.md`
  (sections 0-1), `HZ\content\r12\BENCH_R12.md` (its harness notes), `HZ\tools\R12_TOOLS.md` (test stage), and the
  coordinator's memory notes, which you may read: folder
  `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`,
  files `civ4-launch-and-altroot.md` (NEVER `/ALTROOT`; launch through Steam + the autorun ini; never edit
  Assets\Python while the game runs; after an interrupted run `bench.py finish`), `worldwright-bench-findings.md`,
  `grandeur-bench-findings.md` (own-pid watcher, the game window kept behind the player's with `bgguard.py`, the
  recalculation question = one guarded click), `strata-bench-findings.md`, `firmament-bench-findings.md`,
  `bench-pictures.md`, `mouse-input-allowed.md`, `c2c-address-order-parity.md`, `civ4-startup-scans-mod-folder.md`
  (HorizonsDev must stay hidden).
- The player may want to play at any time. Before every run: is `Civ4BeyondSword.exe` running that is not yours?
  Then wait (check every few minutes; say so in the paper). Never touch the player's saves: work on copies
  (newest copy: `content\r13\research\save_copy_r13\newest.CivBeyondSwordSave`). After every run the game is
  closed, the test stage is off unless the next run needs it, `tools\integrate.py check` is exit 0 and
  `engine\dllswap.py status` says `rebuilt15b`. On anything unexpected: stop at a restored state and report.
- Runs in the background (window kept behind) are allowed at any time. **Foreground picture sessions** (the game
  window in front, mouse input) only when `content\r13\DECISIONS_R13.md` holds a decision saying the player has
  agreed; until then take the pictures the background way where that works and mark the rest OWED.
- Long jobs: never wait for a completion notice; stay in a foreground wait loop (commands of at most 9 minutes).
- Free disk space below 20 GB on C: -> stop (bench output is large; old runs live in `C:\Users\jeffr\HorizonsStore`).

## Stage A - probes that need no round-13 content (start now)

Read first: `content\r13\AGENT_RULES_R13.md`, `content\r13\DECISIONS_R13.md`, `content\r13\research\ENGINE_MAP_CLIMATE.md`
(the recipe and probes Q1-Q9 at its end), `content\r13\research\RIVALS_ONE_CITY.md` if it exists.

A1. **Rivals baseline** (the player's AIs sit at one city each after 1,887 turns): a NEW Giant C2C_Sol game at
    Snail speed with the player's options (frontier paper section 2) and 18 civilizations under full AI autoplay,
    as many turns as fit in about 40 minutes of running; every 50 turns record per AI: cities, population,
    technologies, units of the settler kind built / alive, and what each capital is building. If
    `RIVALS_ONE_CITY.md` names a confirming test, run that one instead of (or folded into) this.
A2. **Q1 + Q5 + Q9 on a save copy** (no pictures needed): time one "stage" as the engine paper's recipe writes it:
    300 `setTerrainType` land-to-land changes on Earth plots near the cold margin, then 100 outside-in
    `reshape(PLOT_OCEAN, -1)` drownings of coastal flat land with 0, 5 and 20 units standing on them, then 3
    area-cutting plots through the collected path with ONE `recalculateAreas()`: seconds for each part, units
    lost (must be 0 except by design), every player's maintenance sum before and after the recalculation, the
    AI playing 5 turns afterwards without error, turn time of the next turn. Then Q2 (`reshape(-1,-1)` refreshes
    a city's build list at once) and Q3 (`setXY` of a loaded transport and a stack).
A3. **Q6**: in a new small game, the order of the Python GameStart event against `doPreTurn0`, and whether plot
    script data written during map generation is readable at GameStart and after save + reload (write a marker
    string from a COPY of the map script used through the test stage, not from the live script).

A4. (added 09:40 local, after `research/RIVALS_ONE_CITY.md` arrived) **Rivals test A** of that paper's section 5
    (5 autoplay turns on the save copy with the AI logs on: each AI's build reasons, city sites, the escort and
    financial messages) - run it; it replaces nothing of A1. In A1 use the paper's test B baseline settings so
    that a later remedy run can be compared with it. Do NOT apply any remedy yet.

## Stage B - the shelf terrain picture (when `content\r13\INTERFACE_DT_DM.md` says DT's STEP 1 is staged and
`tools\R13_TOOLS.md` has "## Ready for the test stage", or with a hand-made stage of just the terrain files if the
tools are not ready - say which)

Does `TERRAIN_HZ_SHELF` load without XML error, draw cleanly against grassland, plains, coast and tundra (seams,
colour), show its name in the hover, and what can a worker do on it? Pictures the background way if possible.
Verdict: keep the terrain / change its textures / fall back (decision 7).

Later stages (the Ice Age world on a stage; a thaw with units and cities; AI growth glacial against Holocene;
turn cost; the install) are added below when their content exists.

## Stage C - the Ice Age and the epochs on a test stage (added 10:50 local; start when the coordinator says so)

Everything is staged: DT (`staging\DT`, notes and probe scripts in `_work\`: `PROBES_DT.md`, `probes_dt.py`), DM
(`mapfix\v4\C2C_Sol.py`, `CHANGES.md`), and the tools are ready (`tools\R13_TOOLS.md` "Ready for the test
stage": `python tools\test_stage.py install DT DM`, `status`, `remove`). Read `DECISIONS_R13.md` 17-21 first -
decision 21 is the PLAYER's own concern and its three guarantees must be shown in the game. Stage B (the shelf
terrain's look) is folded into C1. Run DT's probes from `PROBES_DT.md` where they fit below instead of writing
new ones. End your turn after C3 with a report (the coordinator decides on that whether the content goes on),
then again after C7.

C1. **A new Ice Age world.** Stage on, new Giant C2C_Sol game, Snail, the player's options, 18 civilizations,
    map option "World age" at its default: XML / Python logs clean; counts of Earth land, ice, permafrost,
    tundra, Shelf Plain, sea ice against DM's SUMMARY; every capital: not on shelf / ice, its permanent land in
    rings 1-2, found value > 0; the HzDT1 plot strings were moved into the record at GameStart (Q6) and survive
    save + reload; memory against round 12's 2,944 MB. The same with the option on Holocene: no round-13 plot
    change at all. Pictures the background way if it works (ice margin, shelf coast against grassland / coast /
    tundra, sea ice, a capital, the hover text "Shelf Plain"): seams, colours, rivers across ice. Verdict on the
    terrain's look (decision 7).
C2. **Decision 21 in the game.** (a) a settler of the human and an AI found value on a Shelf Plain plot: refused
    / zero; (b) a city founded beside shelf, units and a work boat on shelf plots, then a forced drowning pulse:
    the city's eight neighbours stay land, units are moved not lost, the forecast message names the player's
    plot count, the message when it begins; (c) forced through to T5: the held shelf plots end as Plains, no
    `TERRAIN_HZ_SHELF` left on the map, the areas are sane (every player's maintenance sum before / after the
    recalculation), the AI plays 10 turns afterwards.
C3. **The whole thaw, measured.** A game driven from T0 to T5 (grant the key-column technologies or use DT's
    forcing hook - say which): per state the plots changed, turns played out, milliseconds per turn during a
    pulse against a quiet turn, each `recalculateAreas`, errors; at the end the map against the stored Holocene
    baseline (DT's own comparison: differences only on held plots and plots someone else changed).
C4. **AI growth and fauna, glacial against Holocene** (Q7): two AI-only games of the same settings, 300 turns
    each (or A1's Holocene run if its settings match): per 50 turns cities, population, technologies per AI, NPC
    units alive, seconds per turn. Does the Ice Age starve the AIs or flood the map with animals?
C5. **The player's running game.** The save copy with DT on the stage (its map is v3, no Ice Age): loads; the
    question appears once - answer Living; nothing changes on the map at activation; the first forecast comes
    at the right key (the copy's leader is at column 32: L3 at column 33 - grant one column-33 technology);
    L3 and then L4 forced: plots changed, NO improved plot and NO city plot among them, the eight plots around
    cities untouched by water, messages; 10 turns; seconds per turn against the same save without the stage.
    Then the same save answered Still: nothing ever changes.
C6. **Seeing it.** The World page of the History screen and the forecast overlay (Alt+Ctrl+F: is the key free?)
    - pictures need the foreground: only if decision "pictures" exists by then, else OWED.
C7. Stage off; fingerprint 0 / 0 / 0 against the state before; `integrate.py check` exit 0.

## Stage R - the rivals patch `rebuilt16-rc1` (added 12:05 local; run it when the coordinator says so)

`content\r13\engine\dll\rebuilt16-rc1` (sha1 f77dcc507c44) = rebuilt15b + three AI items (decision 24; paper
`content\r13\engine\ENGINE_BUILD_R16.md` - read its test section and use ITS log lines: "(Horizons r16
R1/R2/R3)", "reason: Horizons r16 early settler", "<Dido>work request N satisfied"). The DLL is swapped only for
a run and goes back to `rebuilt15b` after every run (`engine\dllswap.py`; `verify_dll` first). No stage content
is needed (run it on the installed game, no round-13 files).
R1. The save copy, every seat on AI autoplay, 150 turns, unit log level 3: rebuilt15b against rc1 (same
    settings, judge as the two-fixed-games rule allows): per AI the cities founded, settler-kind units trained /
    alive, the turn each new city came, Carthage's Tribe (does it get its escort and found?), turn time, errors.
    The human seat's cities and build queues under autoplay are NOT to be judged (autoplay plays the human seat
    with the AI) - but confirm from the log that no "Horizons r16" line ever names seat 0 when seat 0 is human
    and NOT on autoplay: 10 turns with the human seat left alone (end turn only) and the r16 lines counted.
R2. Sanity: a new small game, 60 turns under AI, rc1: no error, no "r16" line before any AI can train a settler
    kind, turn time against rebuilt15b.
R3. Asset checksum / the recalculation question at load (must not appear for an engine-only change), a save made
    under rc1 loads under rebuilt15b and the reverse.
Verdict: does rc1 make the AIs expand, is it safe to install as `rebuilt16`. Engine back to rebuilt15b at the end.

## Stage C, additions for C4-C7 (added 13:45 local; they override the older C lines where they differ)

Stage: `python tools\test_stage.py install DT DM FD YA DX` - only when `staging\DT\_work\notes_DT.md` has the
headings "Review fixes and decision 30" AND "Second look fixes" (the second is being written; wait for it) AND `mapfix\v4\CHANGES.md` mentions the "non-cold" capital
rule (the map agent's last change; if it is missing when you get here, ask nothing - run C5 (the save copy, no map
script needed) first and look again). Read decisions 25-30 first.
C0. **Fresh worlds with the final files** (as C1, short): THREE new Ice Age games with different seeds, Giant,
    Snail, the player's options (their ini has `SeaLevel = SEALEVEL_VERY_LOW`), 18 civilizations, 3 turns each:
    Earth land, ice % and cold % of land (decision 29 raised `shift10` to 180: the offline maps say 28-43 % ice
    at this sea level, the one real map said 23 % - which is true?), Shelf Plain count, NO Shelf Plain without a
    water neighbour beside capitals (decision 27), per capital the non-cold land plots in rings 1-2 (new rule: at
    least 12 of 24, fall-backs counted), any HOOKERROR. Keep one save per world (bench folder) - the map agent
    renders pictures from them. One of them: press the script's regenerate path at turn 0 (review M1): DT must
    drop the old record and activate on the new map (PythonDbg lines), and the thaw must still run (force T1).
C2+. **Decision 30 in the game** (the player's concern, fourth guarantee): on one of the C0 worlds find a small
    Holocene island joined by shelf (DT's rules can tell you: final land area < 40, live area larger; if the map
    has none, make one with `reshape` before DT activates and say so), found a city there for the human seat,
    drive the thaw to T5: the "A land road to <city> is kept" message once, the held plots (overlay colour is
    OWED with the other pictures), the city's land area at the end >= 40, no plot next to any city drowned, no
    Shelf Plain left. And review M2: a human worker and a barbarian unit on neighbouring drowning plots, an
    enemy stack beside them, a unit on a one-plot shelf spit with no land in reach: nobody captured, no hostile
    units sharing a plot, the spit plot HELD rather than the unit deleted.
C3+. Review notes 4 and 6: the time of the first turn after a load in the middle of a pulse (DT's own "rules
    prepared in" line) on the Giant game and on the player's save copy; the save-size delta of DT's record at
    T0, mid-thaw and after T5. The same game played with and without a save + load in the middle of a pulse ends
    on the same map (review S2; judge as the two-fixed-games rule allows).
C4. as written (300 turns glacial against Holocene; the A5 game IS the Holocene baseline if the settings match -
    do not re-run it): also say whether any run ended by itself.
C5-C7 as written; in C5 also time the first turn after loading the player's save copy with DT (activation walks
the map once) against the same save without the stage.

## Stage R2 - `rebuilt16-rc2` re-test (added 16:10 local; run it after C7, no stage content needed)

`content\r13\engine\dll\rebuilt16-rc2` (sha1 b270c1f0f49e; copy it to `HZ\engine\dll\rebuilt16-rc2\` first) = rc1
+ a lending rule (R3 never lends a defender its city needs, "not lent" lines in ContractBroker.log), R1 only for
a REACHABLE site, settlers without a site retreat, one log line per unit and state. Paper:
`content\r13\engine\ENGINE_BUILD_R16.md` section 9 (9.4 = the lines to look for). If a code review section
"Review" exists in that paper with must-fix items still open, do not run this stage - say so.
R2a. The R1 run again with rc2 (save copy, 150 turns, all seats on autoplay, same logging): cities founded per AI
     against rc1's 24 and rebuilt15b's 6; the Inca capital (Qosqo) - defenders in it turn by turn 1900-2010, "not
     lent" lines, does it stand; the Maya settler (1 line, not 94; where does it go); any AI capital or city lost
     to barbarians in either run (list them for 15b, rc1 and rc2); turn time; errors.
R2b. The new small game of R2 for 60 turns: identical to rebuilt15b turn for turn again?
R2c. Cross-loads both ways as R3. Verdict: install rc2 as `rebuilt16` - yes or no. Engine back to rebuilt15b.

**Stage R2, correction (16:30 local):** the review of rc2 found a must-fix (two loans over two turns can still
empty a city), so the build to test is **`rebuilt16-rc3`** (`content\r13\engine\dll\rebuilt16-rc3`, paper section
"rc3"), NOT rc2. Run Stage R2 with rc3 once the paper's "Review" section shows every must-fix closed; if rc3 does
not exist when you get here, end your turn after C7 and say so. Extra check from the review: the lending city on
the two turns after each loan (garrison-type units staying in it), and "(Horizons r16 R4)" lines (a city builds
the escort a waiting settler needs).

## Stage C8 - decision 34 re-test (added 19:40 local; run it after Stage R2, engine rebuilt15b, stage DT DM FD YA DX)

Wait for: heading "Decision 34 fixes" in `staging\DT\_work\notes_DT.md` (there, line 357), the DX titles with a
dash (r13-census's report in `tools\R13_TOOLS.md` or gen_dx.py), and no open must-fix under "8. Decision 34" in
`review\review_DT.md` if that section exists. Fingerprint before and after as in C7.
C8a. Units, main path (r13_M2d again, one Python call, copy of C0_w3): a player's unit on a plot DT drowns by its
     MAIN path (through DT's own pulse code, not a bare CyPlot.reshape - call the function the pulse calls). It
     must go to the nearest legal plot, not to its city; a unit with no legal plot within 6 plots gets the
     "moved" message once (read it from the message log / CyInterface), a hostile pair never shares a plot, the
     spit unit too. If you can make the last ladder step (player's unit, no legal plot anywhere near, goes to the
     owner's city; NPC unit with neither is removed), do it; if not, say so.
C8b. Stories: a fresh Ice Age game or C0_w1, 1-pop cities, autoplay 60 turns: how many lane turns fired a story
     against how many lane turns came (before the fix most were lost). No story fired that the engine refused.
C8c. Idle cost: the save copy, Living, 10 turns, same way as r13_C5 / r13_C5b: first 10 turns against 5.65 s
     (no DT) and 6.33 s (before the fix). If it is still +0.3 s or more, try once with FD and YA out of the stage
     (DT DM DX only) to see whether the 54 every-turn story triggers are the cost.
C8d. Both guide pages' titles as the game returns them (the concept's description text), no ':' cut.
C8e. Stage off, fingerprint, `integrate.py check`, dllswap status. Pictures stay OWED. Short report.
**Stage C8, addition (20:05 local):** C8d also covers the colon fix everywhere: the three climate answers as the
game returns them (the event infos' getDescription: "Living - ...", "Gentle - ...", "Still - ..." in full), the
marker building names ("Epoch - <state>", "Remembered - <state>"), and the FD option
TXT_KEY_EVENT_HZ_FD_T0_FOOTPRINTS_BY_LAKE_OTERO_2. C8a: the far-move message now counts from where the unit
stood at the start of the turn and is sent once per group after the whole pulse (review S-D34-1).
**Stage C8, addition 2 (20:15 local, decision 35):** C8d also reads three INSTALLED names from rounds 1-12 as the
game returns them, to confirm the cut on the live module before the repair: one era-choice event option (list
`tools\r13proof\colon_r1_12.txt`, e.g. "Trust the field and the granary: +1 health in every city."), one DC
vote ("Charter of Sol, Article 1: Freedom of Navigation") and the concept "Destiny: the Voyage". Write what the
game returns for each. If r13-census's repair is in the stage by then (its report names the stage code), read
them again with it.
**Stage C8, addition 3 (21:50 local):** install the stage as `python tools\test_stage.py install DT DM FD YA DX CF`
(CF = decision 35's text repair of rounds 1-12, r13-census). C8d reads, before the stage and with it, the concept
titles of DV ("Destiny - the Voyage"), KX ("Worldwright 8 - New worlds (Mars, the Moon, Venus)") and OG
("Orbital 3 - Districts (People Are the Resource)"), one era-choice event option and one DC vote name.

## Stage D - smoke on the INSTALLED game (added 2026-12-06 01:15 local; run only after INSTALL_R13.md's Log shows the install and engine `rebuilt16` done)

No test stage: the module as installed (Acts I + II: DT DM FD YA DX + CF text repair, map v4) and engine
`rebuilt16` (= rc3, sha1 dfdc436ff5e3). Check first: `test_stage.py status` = none, `integrate.py check` 0,
dllswap in use rebuilt16. Background runs only; pictures stay OWED.
D1. Load: the XML load is clean (no error popup, Xml_MissingTypes fresh and empty for our types), PythonErr 0.
D2. New game, the player's setup (Giant C2C_Sol, Snail, 18 civs, Chieftain, their ini incl. very low sea), 40
    turns on autoplay: Ice Age map made (stored plots line), question asked once, capitals' warm-ring figures, 0
    Shelf Plain beside a capital that the normaliser put there, T0 story fired, turn time, "(Horizons r16" lines
    0 for the human seat. Save, load the save, 5 more turns: same state, DT record intact.
D3. A fresh copy of the player's newest save: loads without the recalculation question (or says which), the
    climate question once (answer Living), nothing changes at activation, 10 turns, PythonErr 0, first-turn and
    mean turn time; the names of D C8d read once more from the installed module.
D4. A save written by rebuilt16 + round 13 is NOT needed to load in older setups; do not test that.
D5. Restore: no game, bench not dirty, saves check 0 new, fingerprint against the one census took after the
    install (content\r13\INSTALL_R13.md Log names it): 0 / 0 / 0. Engine stays rebuilt16. Short report.

## Stage P - the owed pictures (added 2026-12-06; the player said "Sure, pictures are okay"; installed game, engine rebuilt16, no test stage)

Foreground session allowed for this stage (bench\SHOTS.md, bgguard / mouseserver rules as in rounds 11-12: game
window only, never a whole-screen capture, no clicks in the player's windows, display awake). Never the player's
saves themselves - copies and the bench's own saves (C0_w1-3, C2p_mid, C2p_end, D\D2_T40, R3\D3b_installed).
Pictures into `content\r13\pictures\game\` with a one-line caption each in `pictures\game\INDEX.md` (what it
shows, save, turn, what looks wrong if anything). Judge each picture yourself and say plainly what looks bad.
P1. Setup: the "World age" option on the custom game screen (if the bench can picture that screen; else say so).
P2. Ice Age world (new game or C0 saves), play zoom and far zoom: ice sheet on land, sea ice, Shelf Plain with
    its seams to grass / tundra / coast, a capital and its ring; the globe view; Shelf Plain hover text; the
    Woolly Rhinoceros and Irish Elk on the map if any are near.
P3. The climate question popup with its painting; a T0 story popup with its picture; the Ohalo II wonder button
    in a city's build list and its splash when built (WB / Python grant is fine).
P4. History screen World tab (Alt+Ctrl+H) at T0 and during a pulse ("Changing now: N of M"); the forecast
    overlay (Alt+Ctrl+F): colours for drowning, rising, terrain change, and the cyan held plots around a city.
P5. Mid-thaw (C2p_mid) and after the thaw (C2p_end): the same region as P2 before / during / after; fish and
    coast where the shelf was; any odd plot.
P6. The land road (decision 30, never seen): try a NEW game at the default (medium) and at high sea level, where
    islands exist (Britain, Japan, Sri Lanka ...): read DT's record / log for "a land road to <city> is kept";
    if no AI founds such a city, plant a city for the human seat on a small final island joined by shelf at T0
    (before the first state begins) and run to the next state's begin. Picture the overlay with the road in cyan,
    the message, and the island after that state. If it still does not occur, say exactly why.
P7. The player's game (copy of newest): the question popup there, World tab "Now: <epoch>", a YA story popup, a
    volcanic winter if you can bring one on a copy (grant the column), the guide's two pages and the Shelf Plain
    page in the Civilopedia (human turn, autoplay off - the pedia crashes under autoplay).
P8. Restore as in D5 (fingerprint 0/0/0, engine rebuilt16, no game, saves untouched). Report: the INDEX path, the
    5-8 best pictures for the player, and a list of what looks wrong, worst first.

## Stage P2 - check pictures for patch 13.1 (added 2026-12-06; run only on my go, in the window the round-14 session opens, about 20 minutes)

Before: the five live files carry patch 13.1 (sha1 of Assets\Python\Contrib\HzDeepTime.py starts 1862100b, of
HzDeepTimeRules.py f629e620); own fingerprint before / after; whatever engine the round-14 session has installed
by then (rebuilt16, 17 or 18 - write down which; do not swap). Pictures into `pictures\game\` with prefix `P13_1_`,
lines added to INDEX.md. Foreground allowed (the player's "pictures are okay" covers this check run).
1. A NEW Ice Age game (not D2_T40 - old games keep the old ice field): play zoom at an ice coast - a band of open
   water between sea ice and land; far zoom / globe - the sea-ice edge ragged, not one straight row.
2. The climate question: all three answers visible without scrolling; hover on "Living" shows the explanation.
3. Forecast overlay during a pulse with freezes (C2p_mid): freezes in magenta, readable at far zoom; the legend
   line as worded now (cyan = would drown but is kept for a city).
4. Land road: the medium-sea game of r13_P6m6 again (real settler on the 12-plot island): the message "A land
   road to <city> is kept" on screen at the start of the next turn.
5. World tab in a copy of the player's newest save: past epochs without a date, dates labelled as the game's
   calendar, "Real history:" line. Shelf Plain pedia page; Ohalo II pedia page (the renamed requirement line).
6. One drowning with a unit on it during a pulse turn (as C8a): it lands on a plot the pulse does not change later.
Restore, fingerprint 0/0/0, no game. Report: pass / fail per item, pictures, anything that looks wrong.
