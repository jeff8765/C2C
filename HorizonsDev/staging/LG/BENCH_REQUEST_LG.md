# Bench request - batch LG (round 11: HzGrandeur.py, screens)

For the bench owner only. Full list with expected log lines: `notes_LG.md` section 9 (G1-G12).

* **Stage with:** LG + the 30 thread batches (capstones) + IA IB IC (civic categories, screens) - later EA EB EC
  (stories) and WM (prospectors). Re-run `python staging\LG\_work\gen_lg.py` after EA / EB / EC / WM deliver, then
  `python tools\validate_r11.py staging\LG`.
* **Core patches:** `staging\LG\_work\apply_core_patch_lg.py` (CvRandomEventInterface.py, CvForeignAdvisor.py,
  CvCivicsScreen.py) - test_stage / install run it; revert is byte-identical (proof `_work\proof_patch_lg.txt`).
* **Order:** G1-G3 (load, gate), G4-G8 (Ages: Python grants a capstone; human, AI, save / load), G11 (pictures), then
  G9 / G9b / G9c on COPIES of the player's save (the surveyors' question: yes in one copy, "not now" in another; the
  unattended harness needs `HzGrandeur.setTestMode(True, 0)` to be asked, `setTestMode(True, 2)` to take choice 2),
  G10 for the stories, G12 if an old big save still loads.
* **Pass:** no `HzGrandeur` line in PythonErr.log; no popup from an Age; one Age per player per turn; ONE surveyors'
  question, never before the reading is done, nothing placed before "yes", nothing ever after "not now"; deposits
  only on empty, unimproved, non-city plots, one per game turn; round 7's set holds no WM resource; screens fit at
  1366-1920.
* **Never:** on the player's own save files (copies only); NO_EVENTS games do nothing by design.
