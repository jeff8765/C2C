# Round 15 "The Long Voyages" - brief for the Python author (batch LV)

You write the game-side Python of round 15: `HzVoyages.py` and `HzVoyagesData.py`, the one pulse trigger, and
the texts of the two fenced blocks the installer will write. `<mod>`, `HZ`, `R15`, `R14` as in
`R15\AGENT_RULES_R15.md`.

## Read first

1. `R15\AGENT_RULES_R15.md`, `R15\DECISIONS_R15.md` (all; decision 4 answers the plan's questions).
2. `R15\PYTHON_SPEC_R15.md` - ALL of it: it is your specification. `R15\CONTENT_PLAN_R15.md` sections A, B, E, F
   and J; `R15\plan\ships_r15.tsv`, `events_r15.tsv` (the `python_rule` column), `items_r15.tsv` (the `python`
   column), `R15\BATCHES_R15.tsv` row LV.
3. The models, in the LIVE game (read only): `<mod>\Assets\Python\Contrib\HzGrandeur.py` (pulse, saved record,
   wrappers), `HzCrescendo.py` + `HzCrescendoData.py` (`_RULES`, `_keep`, the Voyage stations), `HzDeepTime.py`
   (how a later round registers with `HzHistory`), `HzAtlas.py` (story pacing, `_departureYear`), the Depart
   outcome's embedded Python in `<mod>\Assets\Modules\Horizons\Horizons_AX_CIV4UnitInfos.xml`, and the staged
   sources of those batches under `HZ\staging` (LG for the pulse trigger XML).
4. Memory notes: `c2c-outcome-mission-python.md`, `c2c-megacity-engine-facts.md` (CyCity API traps),
   `grandeur-bench-findings.md`, `tapestry-bench-findings.md`, `worldwright-bench-findings.md` (CyUnit / getArea
   NULL traps), `firmament-bench-findings.md` (stale caches).
5. `HZ\content\r11\PRIMER_R11.md` section 4's Python recipe and section 8.

## Write

Under `R15\staging\LV\` (NOT `HZ\staging`): the two Python files laid out as they will sit under `Assets`,
the pulse trigger XML written by `_work\gen_lv.py`, `_work\notes_LV.md`, and `_work\blocks_LV.md` (the exact
text of the two fenced blocks for `CvRandomEventInterface.py` and `init.xml`, for the tools agent).

- The game's Python is 2.4. Every engine call you rely on is checked against the engine source
  (`C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources`, the `Cy*Interface*.cpp` files): the function
  exists, its arguments, what it returns for a NULL city or a dead player. Note file and line in the notes.
- Every constant (years per turn, stage years, the rivals' lag, gap, cap, reserve, prices, burst shares) lives
  in `HzVoyagesData.py` with one comment line; the bench will change them.
- Failure must be quiet and safe: a damaged or missing record is rebuilt from the Departure Halls; an exception
  in the pulse is caught, logged once, and never stops the turn; with `HzCrescendo` or `HzHistory` absent or
  changed the module still loads.
- The rivals' launch must do exactly what the human Depart does to the world state (read the outcome's Python
  line by line) and nothing a human could not do; it never touches a human player's city or unit.
- The tab (batch LO) is another author's work, after yours: give it a small read-only API (the functions of
  spec section 9 need from the ledger) and list it in the notes under "API for the tab". Do not write the tab.
- **Tests under python24 before you hand back** (spec section 12; the harness of `HZ\staging\OU\py_check` /
  `HZ\staging\QP\py_check`, copied into `_work\py_check`): the turn arithmetic at all nine speeds against
  `ships_r15.tsv`, seeding, catch-up, the keep step after a capital move, the reserve rule, the hook put in
  twice and with `_RULES` missing, a damaged record, a destroyed owner, removal (the module gone, the record
  left in the save). Write the test list and its last output into the notes. You never start the game.
- Where you must depart from the specification (it is wrong about the engine, or a simpler way is proven),
  do it, say why in the notes, and write one dated line into `R15\INTERFACE_CHANGES_R15.md` if a marker Type,
  a rule name or an argument that other batches use changes.

## Hand back

Final text, at most twelve lines: files, what the tests prove (count, last line), every departure from the
specification, what only the game can prove, what the coordinator must decide. Do not send messages. Then end
your turn. A reviewer will read your module as a stranger afterwards.
