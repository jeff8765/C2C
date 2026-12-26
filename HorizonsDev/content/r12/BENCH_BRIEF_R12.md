# Round 12 - bench brief, stages B to E (coordinator, 2026-12-01 22:30 local)

For `r12-bench`. Stage A (probes, the picture session, History re-tests, the 18 model pictures) is done; the real
install of Act III is under way. Everything below follows it, in this order. Harness rules as before (restore
after every run, RUN STARTED / RESTORED lines in your paper, never assemble while another assembly / proof runs,
stop at a restored state on anything unexpected). Picture sessions are approved by the player for this round.
Write results into `content\r12\BENCH_R12.md` (a new paper; `BENCH_PROBES_R12.md` stays as the probe record) and
installs into `content\r12\INSTALL_R12.md`. END YOUR TURN with a report after each stage B, C, D, E.

## Stage B - Act II (Skylines) to the game

1. Re-picture the six rebuilt models on the stage (`test_stage.py install VK VL`): Nabta Playa, Newgrange,
   Botanical Garden of Thutmose (VK), Kilns of Dolni Vestonice, Pillars of Ashoka, Lalibela (VL) - flat and hill
   city, four corners, default and close zoom; and the player's own cities Chicago, New York, Boston on the save
   copy. Also Catalhoyuk's downhill side (its dark base was changed). Two models use a self-lit material for the
   first time (Newgrange's quartz, the kiln mouths): say whether it shows, and whether it looks wrong at night /
   in fog if the game has such states. Verdict per model.
2. The real install of Act II with every model that has PASSED (the 12 of your section 7 plus those of the six
   that pass now). A model that still fails is held back: move its row from `models_VK.tsv` / `models_VL.tsv`
   into `models_<B>_held.tsv` beside it (you are authorised for exactly that edit) and list it in your report.
   Install by `tools\INSTALL_PLAN_R12.md` (Act II; Act III stays installed): fingerprints, `check --deep`, then
   the load proof - a copy of the newest save: pictures of Washington D.C., New York, Boston, Chicago from the
   INSTALLED game (this is what the player sees), memory, PythonErr / xml / resmgr logs clean; a new small game.
   Remove / re-install proof for Act II alone (Act III must stay untouched by it), governor markers intact.

## Stage C - turn time with `rebuilt15-perf2` (no content change)

`content\r12\engine\dll\rebuilt15-perf2` = rebuilt14 + the performance script only (`ENGINE_BUILD_R15.md` section
5, tests 1-3). On a copy of the newest save, nothing else heavy running (check for compiles: `link.exe`,
`FBuild.exe`, `cl.exe`; wait if the engineer is building):
- loads, 5 turns, no error; asset checksum unchanged (no recalculation question);
- A / B / B / A against rebuilt14 with the recipe of your profile run: mean turn and the phase split (predator
  animals, AI civilizations, barbarians + new turn); one sampling profile of the predator phase on perf2: the
  route lookup (`CvPlayer` best-route under the path heuristic) must be gone from the top; the AI research choice
  share before / after;
- the exactness checks the engine paper asks for (property digest of every city and 1,000 plots over 5 turns,
  spawned units per NPC player, can-construct sets) - judge as set equality over two runs per engine (the games
  depend on memory addresses: every build has two fixed games);
- report the number the player will care about: seconds per turn before and after, on this save.
The DLL goes back to rebuilt14 after every run.

## Stage D - Act I on a test stage with the release candidate

Use the NEWEST release candidate in `content\r12\engine\dll\` (`rebuilt15-rc2` if it exists, else `-rc1`; say
which). `tools\R12_TOOLS.md` has the command (`test_stage.py install KA KB KT KS KE KP KX [VK VL JK] --dll
<rc>`), the schema lines and the defines switch. Test list = `ENGINE_BUILD_R15.md` section 5 tests 6a-14, the
scenario `staging\KP\_work\worldwright_probe.py`, the lists in `staging\KA\_work\models_KA.md` and
`staging\KS\_work\models_KS.md`, plus:
1. Load: no XML error; the tech screen shows the 22 new technologies in their cells (pictures of the columns
   34-42, 52-60, 77-86, 117-122, 159-171); every Type of the round exists; the newest save copy loads (the
   recalculation question is expected: answer YES by the guarded click) and plays 10 turns; a new Giant C2C_Sol
   game starts (memory against round 11's 2,921 MB) and a new small game plays 60 turns under AI.
2. The works by real units, each on camera: Dig Channel (edge chosen, river drawn, the city becomes a river
   city, the cap from the define refuses the 13th edge - try the define in the module file AND through the
   `DEFINES_IN_CORE` switch and say which works), Flood Reservoir (beside a city that keeps another river edge:
   legal under rc2's exact rule; the lake is fresh; coastal buildings open; the 3-plot cap), Empolder by a work
   boat (the boat is moved, not killed; marsh; the re-homed Polder is buildable on it at its new technology),
   Hydraulic Fill, Cut and Fill, Green the Desert, Barge Canal and Ship Canal (a chain of 4 with a bend: ships of
   the owner pass, a ship without open borders is refused, the straight / cross looks swap as tiles are added,
   pillaged and upgraded; a watchtower layer survives a swap). `mapWorkCompleted` fires once per work; counters
   and markers follow; a wonder becomes buildable exactly at its threshold and shows "Requires <marker name>"
   before.
3. Automation: the player's automated workers leave the new works alone by default; with one switched on they do
   only works of positive value. Under AI autoplay of the player's seat NOTHING digs, floods or reclaims on the
   player's land (rc2).
4. AI: one or two AI civilizations with the technologies, 60 turns: map works only where the potential rises, no
   plot changed back, no canal, no hill levelled, PythonErr empty; turn time with the stage against Stage C.
5. New worlds: with the technologies and projects granted on a Sol map, run the process for 40 turns: stage
   features appear on Mars / Moon / Venus in the documented order and pace, with three varieties (pictures at
   default zoom and close: do the scatter models read, do large fields repeat, does anything look like a slab),
   improvements and cities untouched, the last stage switches to green terrain and skips rille / mare / ice cap
   / city / resource plots; one message per stage; cost per turn.
6. The one-time repair on the save copy (time it; irrigation / river trade / fresh-water health before and
   after around the rivers added on 2026-11-18), the automation default once, the story pacer (a KE story
   fires with its picture; never two rounds' stories on one turn).
7. History with the engine's bindings (events back to turn 0 in the Book; the Ledger's "works of the land").
8. Save round trip with every kind of map work in it; that save in a second run; and (expected to fail cleanly,
   just record what happens) that save under rebuilt14.
Verdict: "install" / "install after fixes: ..." / "do not install: ...".

## Stage E - the real install of Act I (only on the coordinator's word after Stage D)

By `tools\INSTALL_PLAN_R12.md`: engine `rebuilt15` (the accepted release candidate under its final name), Act I
batches, the tech unit of generation r12, re-homes, Python blocks; fingerprints; `check --deep`; load proof on the
save copy and a new game; removal proof of Act I alone (engine back to rebuilt14, tech unit back to r11) and
re-install; the frontier is read again from the player's newest save right before (decision 6).
