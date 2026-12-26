# Validation tools - decisions and additions from the coordinator (2026-11-14, after your stage-1 message)

Decisions on your three points:
1. The great-people unit Types in ROUND7_GUIDE.md are corrected; your validator message stays as the safety net.
2. "Foreign Policy" as a category title next to the live tech of that name: WARN is right, keep it.
3. Keep both as WARN (a thread building whose PrereqTech is not one of the thread's own techs; a tech that unlocks
   nothing in its batch). I look at those at review.

Additions since your brief:
a. Three event batches ZA, ZB, ZC will arrive (57 story triggers; spec in ROUND7_GUIDE.md, section "Stories"):
   Types `EVENTTRIGGER_HZ_Z?_E<nn>_<NAME>` / `EVENT_HZ_Z?_E<nn>_<NAME>_1..3`; `PythonCanDo` = `hzTapestryStoryTurn`;
   `iWeight` -1; not recurring; exactly one `TECH_HZ_*` prerequisite whose era number equals `<nn>` (00 Prehistoric
   ... 10 Stellar); `ObsoleteTechs` = the gateway two eras later (none for the last two eras); one choice that costs
   nothing; no `iTechPercent`. Register the batches and check these rules on top of the existing event checks.
b. Python hook names come from `staging\TX\_work\apply_core_patch_tx.py` (author r7-python): `hzTapestryCanOldBooks`,
   `hzTapestryCanDefer`, `hzTapestryDoOldBooks`, `hzTapestryOldBooksHelp`, `hzTapestryStoryTurn`, and later the hooks
   of a global event `EVENTTRIGGER_HZ_PROSPECTORS`. Make your hook check understand that script the way it
   understands AY's.
c. The architect's contract: `python content\r7\weave\techweave.py emit` writes into `content\r7\weave\out\`:
   `Horizons_TX_CIV4TechInfos.xml`, `apply_core_patch_techs.py check | apply | revert [--root]`, and
   `Horizons_TX_placeholder_CIV4GameText.xml` (tech texts that no staged batch defines yet); `techweave.py verify`
   checks the emitted result.

Then go on with the map-resource rules (ENGINE_FACTS_R7_BONUS.md exists), `rehome_apply.py` with the DLL merge
research, and `tools\R7_TOOLS.md`.
