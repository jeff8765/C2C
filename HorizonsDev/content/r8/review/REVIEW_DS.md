ACCEPTED (after fixes, 2026-11-15) - reviewer r8-rev-destiny

Batch DS, the Swarm's road (author r8-ds). One pass under DECISIONS_R8 10: the changes below were made by the
reviewer through `_work\gen_ds.py`; then `gen_ds.py`, `verify_ds.py` (0 errors), `break_ds.py` (13 of 13 planted faults
caught) and `validate_r8.py` (ERRORS 0, WARNINGS 0) were re-run.

## Hunt list (the player's 3,300-turn Mastery game)

* The Dyson Swarm victory and its Coordinator (P2K) are untouched: no DS building or project carries a
  `VictoryThreshold` or `VictoryPrereq`; the three projects are ordinary team projects.
* The helper `BUILDING_HZ_SWARM_FOUNDRY` is a National Wonder needing CAPSTONE_FLASK and CAPSTONE_MINE (count 1, no
  scaling) - guide 5.2; its +25 percent production toward the seven live swarm-ladder buildings and the three DS
  wonders is player-wide (`GlobalBuildingProductionModifiers`, CvCity.cpp 3936-3962) and cannot be bought with gold
  (hurry 10000 everywhere in the batch).
* Units: the Swarm Rigger (a Nanoworker clone, five solar builds, UNITAI_WORKER) and the Collector Kit Freighter
  (MERCHANT / ENGINEER, human-only by design, `Buildings` = Swarm Collector Station, consumed) have no upgrade edges in
  or out, so the hiding rule cannot bite; both carry space map categories.
* Per-citizen effects stay within decision 8 (notes_DS 6).

## Findings

1. FIX (applied; coordinator decision, DA_STAGE2_NOTES 6) - `EVENTTRIGGER_HZ_DS_EPILOGUE` now carries
   `<PythonCanDo>hzSwarmEpilogue</PythonCanDo>` (after `bShowPlot`, as DA's own triggers), so it no longer shares the
   Coordinator's turn with round 1's EV event: it becomes possible 5 turns x game speed after DA's pulse first sees the
   Coordinator. Every text that said "on the turn the Coordinator is completed" now says "some years after": The Kept
   Sun's strategy, the concept page's ending (rewritten so that the non-Mastery win "at the end of that turn" stays
   correct), the hint, the file comment; the Epilogue's first sentence no longer says the Coordinator "answered today".
   Consequence to know: without batch DA (or with HzCrescendo failing) the wrapper answers False and the Epilogue never
   fires - DS must never be installed without DA.
2. FIX (applied) - `BUILDING_HZ_KEPT_SUN`, the Epilogue's reward, had `iConquestProb 100` and only the two orbital
   map categories. Batch DA (rule a, notes_DA 8b) records the five rewards and gives a lost one back to its owner's
   current capital; a capturable reward would then exist twice (conqueror and owner). Now `bNeverCapture 1` like the
   other four rewards, and every Sol map category (the current capital may be on Earth).
3. NOTE - Quotations checked: Drexler's solar-sail patent US 4,614,319, Hajimiri in Caltech's release of 1 June 2023,
   Dyson's 1960 reply in Science, Bernal (1929, ch. II) - genuine and correctly attributed. Spot-checked facts (Echo 1
   12 August 1960, IKAROS 2010, MAPLE 3 March 2023, Iridium 33 - Kosmos 2251 10 February 2009, SOHO 1995, SDO 2010,
   Solar Max repair 1984): no error found.
4. NOTE - Without the engine fix E1 the Coordinator is unbuildable in the player's 2024 save (the Dyson Swarm victory
   reads OFF there), so the Epilogue cannot come in that save until E1 is installed (notes_DS; INSTALL_CHECKLIST 6).
