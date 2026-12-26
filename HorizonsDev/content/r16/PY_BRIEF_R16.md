# Round 16 "Sunward" - brief for the Python author (`r16-py`: batch SW, then SU)

You write the game-side Python of round 16: `HzSunward.py` and `HzSunwardData.py`, the one pulse trigger, the
texts of the fenced blocks the installer will write - and, in a SECOND turn after your first report, the Swarm
tab `HzSunwardScreen.py` (batch SU). `<mod>`, `HZ`, `R16` as in `R16\AGENT_RULES_R16.md`.

## Read first

1. `R16\AGENT_RULES_R16.md`, `R16\DECISIONS_R16.md` (all; decision 9 rules on the plan's questions).
2. `R16\PYTHON_SPEC_R16.md` - ALL of it: it is your specification. `R16\CONTENT_PLAN_R16.md` (all once);
   `R16\plan\constants_r16.tsv`, `items_r16.tsv`, `events_r16.tsv`, `road_r16.tsv`, `R16\BATCHES_R16.tsv`.
   `R16\research\ENGINE_SWARM.md` where the spec cites it.
3. The models, in the LIVE game (read only): `<mod>\Assets\Python\Contrib\HzVoyages.py` + `HzVoyagesData.py` +
   `HzVoyagesScreen.py` (round 15: record, pulse, keep step, rivals, the tab and its patches 15.1 / 15.2),
   `HzWorldwright.py` (`_solConvert`: the feature budget; the build-finished handler; the Sol stage table your
   mirror hook appends to), `HzHistory.py` (`registerTab`, the drawing kit), `HzCrescendo.py` (destinies, the
   Epilogue), and the staged sources of those batches (`HZ\content\r15\staging\LV`, `LO`).
4. Memory notes: `c2c-megacity-engine-facts.md` (CyCity API traps), `grandeur-bench-findings.md`,
   `worldwright-bench-findings.md` (CyUnit / getArea NULL traps), `firmament-bench-findings.md` (stale caches),
   `long-voyages-round.md` (what the bench and the picture sessions found wrong in round 15's module and tab -
   do not repeat those), `c2c-event-authoring-gotchas.md`.

## Write

Under `R16\staging\SW\` (and later `R16\staging\SU\`): the Python files laid out as they will sit under
`Assets`, the pulse trigger XML written by `_work\gen_sw.py`, `_work\notes_SW.md`, and `_work\blocks_SW.md` (the
exact text of the fenced blocks, for the tools agent).

- The game's Python is 2.4. Every engine call you rely on is checked against the engine source of `rebuilt18`
  (`C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`, the `Cy*Interface*.cpp` files): the function exists,
  its arguments, what it returns for a NULL city or a dead player. Note file and line in the notes.
- Every constant lives in `HzSunwardData.py` with one comment line, named as in `constants_r16.tsv`.
- Failure must be quiet and safe: a damaged or missing record is rebuilt from the map (the features are the
  ledger's picture); an exception in the pulse is caught, logged once, and never stops the turn; with rounds 12
  or 15 absent or changed the module still loads and the two hooks are simply off.
- Rule 11 in the plan's exact words (section A, "Cities, owners"): the script never sets, replaces or removes
  a feature on a city plot or on any of the eight plots around a city. Make this ONE function that every map
  write passes through, and test it.
- The rivals' step does nothing a human could not do and never touches a human player's city, unit or field.
- Turn cost is a requirement, not a hope: the `unitBuildImprovement` handler returns after one integer test
  for every build that is not ours; keep STATS (calls, seconds, worst call) the bench can read.
- Feature Types, marker Types and model varieties are the plan's (`items_r16.tsv`, `models_r16.tsv`). Give the
  tab a small read-only API and list it in the notes under "API for the tab".
- **Tests under python24 before you hand back** (the harness of `HZ\content\r15\staging\LV\_work\py_check`,
  copied into your `_work\py_check`): finding the Sun and the places on a fake map (incl. a map with no Sun and
  one with fewer than 8 places), rule 11, the ledger and its audit (lost feature, stray feature, city founded on
  a berth), stages never going back, mass and the feedstock gate at all nine speeds, the dial's eighths and the
  marker swap, both hooks present / absent / put in twice, rivals' caps (15 / 45 percent, never the Keystone),
  the Keystone rule, a destroyed owner, a damaged record, removal (module gone, record left). Write the test
  list and its last output into the notes. You never start the game.
- Where you must depart from the specification (it is wrong about the engine, or a simpler way is proven), do
  it, say why in the notes, and write one dated line into `R16\INTERFACE_CHANGES_R16.md` if a Type, a rule
  name or an argument that other batches use changes. Re-read that file before you hand back.

## Hand back

After SW: final text, at most twelve lines - files, what the tests prove (count, last line), every departure
from the specification, what only the game can prove, what the coordinator must decide. Then end your turn.
You will be woken for SU (the tab: five tabs must fit at 1024 wide; no cut cells at 1280 / 1366; nothing
costs while the screen is closed; tests with the fake screen of round 15's `LO\_work`). No messages.
