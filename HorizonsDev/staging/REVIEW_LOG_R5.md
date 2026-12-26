# Horizons round 5 "Epics" - review log

Append, never overwrite.

## How the round was checked (2026-11-12)

* Every batch has a generator with self-checks and an independent checker (`SR\_work\verify_sr.py`,
  `SA\_work\verify_sa.py`, `SB\_work\verify_sb.py`); SR and SA also have mutation tests that plant defects in copies
  and prove the checker refuses them (`test_verify_sr.py` 21/21, `test_verify_sa.py` 19/19).
* Whole tree `hz_validate.py staging`: ERRORS 0, WARNINGS 44 (42 "no PrereqTech" on event-only buildings by design,
  2 known LD notes). Batch-only runs of SR / SA report unknown Horizons units / round-1 wonders because
  `hz_refs.json` predates the install - validate with the whole tree.
* Three web fact checks (`review_parts\R5_facts_SR.md`, `R5_facts_SA.md` incl. a re-check of two rewritten popups,
  `R5_facts_SB.md` incl. batch SG): 5 MAJOR (false facts), about 70 MINOR - all applied in the generators (each
  batch's notes has a "Fact check applied" table).
* Independent review `review_parts\R5_review.md`: 0 BLOCKER, 3 MAJOR, 6 MINOR, all resolved:

| # | finding | done |
|---|---|---|
| 1 | the player's game is at the Transhuman front, not Ancient ("Ancient" = game average incl. NPC slots) | premise corrected in the guide, notes and memory; the user is told about the burst of popups in their game |
| 2 | the summit race could never be won on the player's map (no cold peaks) | Taiga and Jagged peaks count too |
| 3 | "Sol map only" was false (the player's space map has all three goals) | "Space maps only: ... when a civilization owns a Space Colony ..."; Oort text fixed; guide page counts 11 real + 3 future |
| 4 | three SB relics had player-wide effects that stack when captured | made city-local |
| 5 | Longitude and Flight 2 combined a picked city with a plot search (one random city per turn) | plot conditions dropped |
| 6 | global race quests (no live precedent; quest-log line IDs collide across players) | race shape changed to the base game's: per-civilization opener -> OPEN -> quest, global done trigger and choices |
| 7 | two SA chapters retold round-1 wonder texts | retold from another angle; the wonders count as extra goal entries |
| 8 | crown capture rules told three ways | hint 4 and SA's crown strategies now say crowns are lost with their city |
| 9 | "Nain Singh Rawat" duplicated the live great person "Nain Singh" | replaced by his cousin Kishen Singh |

* Real game (`bench\scenarios\epics_check.py`, runs `r5a`, `r5b` on a test install, `r5c` on the final install): all 20
  chains complete (14 races incl. a race won by another civilization, 6 sagas with 36 chapters and their crowns),
  PythonErr empty. Help dump of all 372 Horizons buildings: 0 errors.
* The player's save (copy, turn 3309; runs `r5save2`-`r5save5`): loads; the AI civilizations join races and finish
  early chapters at once; the player's turn processing 2.4-3.2 s; no Python errors. The player's own events open as
  popups (the player is human there), so the burst could not be watched unattended (see README, testing section).
