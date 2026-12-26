# Round 14 - small fixes still to apply (through the batch's generator; tick when done)

- [x] ZR Library of Congress: replace the free Library in every city by local research of about the same value
      (decision 18); keep the wonder inside the wonder rule; re-run generator, validator, cost check.
- [x] (not needed: reviewer judged the substitutes fine) NR (the Reef), NL: decision 22 - where the author converted a food effect and food was the thing's whole
      point (oyster reef, fishery buildings on Earth), restore flat food as live neighbours have it (optional;
      reviewer `r14-rev-t1` may already have done it - check `review_NR.md`).
- [x] (DONE 2026-12-06: r14-th7 eight threads 1.02-1.10; r14-th1 twelve threads 1.06-1.10, re-checked by the coordinator with cost_r14 + validate_r14, all ERRORS 0; NH lacks its 'Capstone pass' review section - cosmetic) CAPSTONE PASS (decision 23): all 26 thread capstones to 1.00-1.15 of the inclusive bar, through each
      batch's generator; needs `cost_r14.py` to report the inclusive bar first (asked of `r14-tools`).
- [x] (DONE 2026-12-06 r14-tools: all 26 capstone-ok, 1.02-1.14; `STAGE_B_PREP.md` 1) Tools Stage B: switch the CAPSTONE-LOW / -HIGH flags of cost_r14.py to the "counting copies" ratio (decision 25).
- [ ] (PREPARED 2026-12-06 r14-tools: exact patches + proofs in `STAGE_B_PREP.md` 5a / 5b; apply in Stage B runbook
      steps 4 and 9) Tools Stage B: Watch House (ZJ) folds into core Sheriff's Office via the replacement-chain step;
      Language ladder table row for Language Revitalization 56 / 57 at column 137 (decision 21).
- [x] JO: display name of the Munsell wonder -> "Munsell's Atlas of Color" (1915; fetch and check the title and
      year), Type unchanged, text adjusted (decision 32).
- [x] (DONE 2026-12-06 01:55: ten painters, lists in the coordinator's messages; coordinator viewed ZT, ZP, ZX, JY sheets; WEAK.md files hold what stays weak) ART FIX PASS at the end: every `HZ\art\out\r14_*\WEAK.md`.
- [ ] BENCH (Stage B) soak list: decision 30's civic questions; `PrereqOrTerrain` in JP loads; ZK-ZL edge.
- [x] (done, seen by the coordinator) ART (ZT) `hz_live_aid` splash: the board at the right with rows of dots reads as text - make it a plain
      light rig or screen (coordinator, seen on r14_zt_splash_1.png).
- [x] (done) ART (JT): the splash sheet / splash masters were not re-rendered after the second pass - re-render JT.
- [x] (done: diamond crossed by a bar) ART (JF): `hz_tech_wool_staple` and `hz_staple_hall`: the merchant's mark can read as the Venus sign -
      change the mark's shape.
- [x] (done: a woven textile lifted from a crate) ART (JN): `hz_tech_cultural_repatriation` shows a mask lifted from a crate - a mask may be a sacred
      object: show an open crate with a carved stool or a woven textile being returned instead.
- [x] (done: armillary copied; Kelvin splash has no figure) ART (JI): `icons_r14_ji.py` imports an armillary from `icons_r11_rz` - copy the function into the module
      (modules are self-contained). ART (JH): Kelvin machine splash - the figure reads as cheering: one hand on
      the crank, no likeness of a real person. JI / JP / JH splash figures were not repainted in pass 2.
- [x] (done: Earth dishes; Conclave Hall redrawn) ART (JM): the Pulsar Timing Array was painted on the Moon - check the building's map categories in
      `staging\JM` and paint the setting the building really has. ART (JV): Conclave Hall (hats read as
      mushrooms).
- [x] (DONE 2026-12-06 r14-tools: `tools\sheets_r14.py`, 123 old sheets incl. every `_sel_` removed, 110 written from
      the masters; all 799 masters present at promote sizes - `STAGE_B_PREP.md` 4) Tools Stage B: contact sheets are stale where a fix pass rendered only changed ids (`_sel_` sheets hold
      the new pictures; the MASTERS in icon\ big\ splash\ are current) - rebuild every r14 sheet from the masters
      before the catalogue is made.
