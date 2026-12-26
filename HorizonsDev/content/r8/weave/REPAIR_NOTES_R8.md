# Repair pass of the round-8 arrow sources - state at hand-over (2026-11-15)

## State on disk
* `TECH_PLAN_R8.tsv`, `weave_src_r8.py`, `columns.tsv`, `check_last.txt`, `TECH_WEAVE_REPORT_R8.md`, `pics\` are the LAST
  VALID weave: 316 techs (141 round 7 + 175 round 8 incl. part 2b), `check` 0 violations, regress_r7 PASS. It still
  has the backwards / absurd sources the coordinator listed. The repair below is NOT applied to it.
* `techweave.py` now has `MAX_ARROW_R8 = 8` (round-8 rows only; round 7 keeps 3). The valid plan passes under it.
* `place_r8.py` changes made for the repair: OR penalties (draft `from` 0, another draft prerequisite 60, a hand
  source 100, bridges 120+, gateway 110), `STRICT` switch (False now; True = arrows only from the draft's from / also
  plus OVR `true_ors`), reach = MAX_ARROW_R8. `place_r8_ovr.py` ends with `_REP` (vetted true predecessors, below).
  DO NOT run `place_r8.py` without `--dry` until the repair placement is complete - it would overwrite the valid source
  with a partial one (11 failures at the moment).

## What was learned
* A longer arrow limit rarely helps in Industrial / Atomic: a long arrow runs through the cells of the columns it
  passes and those columns are full, so it crosses a tech. With STRICT (draft sources only) 108 of 175 rows find no
  cell. Correct sources therefore need either (a) an era move one era later (allowed by the coordinator where the date
  allows), or (b) a TRUE predecessor that stands in the last 1-3 columns of the era (the only ones whose arrows reach
  the era-end columns), chosen row by row.
* Placing a repaired row in an in-era cell takes that cell from another row (Spectroscopy, Sea Rescue ...): repaired
  rows need `prio` so the order is deliberate.

## Vetted true predecessors so far (`_REP` in place_r8_ovr.py)
Home Appliances <- Alternating Current (draft, now reachable); Modern Policing <- Telegraph (police telegraph, Boston
1852 / London 1867); Oil Drilling <- Machine Tools (cable tools, casing); Ethology <- Ecology (Elton 1927, Lorenz,
Tinbergen); Atmospheric Chemistry <- Long-Range Forecasting (the measuring network); Periodic Law <- Spectroscopy
(Bunsen-Kirchhoff elements 1860-61); Variety Theatre <- Gas Lighting (draft) / Incandescent Lighting; Spiritism <-
Pedagogy / Journalism (draft). Ideas not yet tried: Neurology one era later (Atomic: Sherrington 1906, Adrian, EEG
1924) with OR Electronics (valve amplifiers); Electron Microscopy one era later (Information: STM 1981) or an Atomic
predecessor such as Modern Physics if a row is free; Photolithography <- Semiconductors (draft) with prio; Petrochemicals
<- Refining (draft) or Organic Chemistry with prio.

## To finish
1. Audit all 130 round-8 rows whose OR is not the draft `from` (`python _orlist.py` after a dry run): keep those whose
   source truly came first and led to it; give the others a true predecessor (`_REP`) or an era move (`era` in OVR).
2. Re-run until 0 failures, then build / layout / check / regress / render / `weave_report_r8.py`.
3. Report: table of every row whose ERA or COST_COL changed against the last valid plan, and a table of changed
   sources (both requested by the coordinator).

## Session 2 (r8-architect-2, 2026-11-15 from 00:20)
* Backup of the last VALID state: `weave\_valid_0012\` (weave_src_r8.py, plan, columns, grid, check, report; the
  place_r8*.py there are the predecessor's MODIFIED ones). Method change: NO global re-run of place_r8.py. Repairs are
  hand edits of single N(...) rows in `weave_src_r8.py`, then build / check. place_r8.py must never be run non-dry again
  (it would rewrite every row).
* Tools: `_rep_orlist.py` (the 135 non-draft OR rows of the CURRENT plan -> `_rep_orlist.txt`), `_rep_pedia.py`
  (pedia text of core techs), `_rep_explore.py SUFFIX [--era E] [--src "A;B"] [--keep "A"]` (cells one row could move to
  with a given source, everything else fixed). Explorer dumps `_rep_x_*.txt`.
* Geometry fact: Industrial column x80 is full in all ten rows, so every tech at x81-84 must take its arrow from x80-83;
  Atomic free cells are only 98,13 / 99,1 / x103-104.
* Classification draft (judged by real dates and pedia texts; Urban Culture's pedia = gangs; New Urbanism = 1980s;
  Ecology = late-1960s environmentalism; Linguistics = Panini; Meritocracy = Qin/Han; Glass Blowing = 1st c. BC):
  BACKWARDS/ABSURD (to repair): Ind: Aerodynamics, Oil Drilling, Neurology, Psychoanalysis(<-Expressionism 1905),
  Climatology, Comparative Religion(<-Psychoanalysis), Spiritism, Home Appliances, Variety Theatre, Modern Policing,
  Periodic Law. Atomic: Electronic Games(<-3D Modelling), Immersive Cinema / Theme Parks / Airlines / Suburbia
  (<-Urban Culture), Electron Microscopy, Photolithography, Petrochemicals, Traffic Control / Civil Defense
  (<-New Urbanism), Gene Banks, Upper-Air Soundings, Atmospheric Chemistry, AI(<-Robotics), Ethology. Info: Generative
  Art, Adaptive Optics, Electric Vehicles, Reusable Launchers, Existential Risk Studies, Language Models. Early: Epic
  Poetry, Public Baths, Perfumery, Fortification, Historiography, Provincial Administration, Memory Arts, Window Glass,
  Kites, Chancery, Castle Building, Quarantine, Mineral Acids, Resident Embassies. Late: Commons Governance,
  Interstellar Precursors, Artificial Magnetospheres, Deep-Time Semiotics, Interstellar Laser Links. All other
  non-draft sources: OK (loose but earlier, honest sentence) - future-era rows judged by the game's order.
* 00:55 METHOD IN USE: `_rep_edits.py` (EDITS dict) + `./_rep_run.sh` (= `_rep_apply.py`: valid source + EDITS ->
  weave_src_r8.py, then build / layout / check). 27 rows edited, check 0 violations. Done: Ancient (Epic Poetry,
  Perfumery, Census <- Monarchy; Public Baths <- Leisure 29,1 w/o Plumbing), Classical (Prov. Admin <- Siege Warfare
  41,3; Historiography <- Geography 39,3; Memory Arts <- Poetry 44,5 -> Education; Window Glass <- Mosaic Working 43,7),
  Medieval (Kites <- Medieval Lifestyle 46,3 + Sericulture; Mineral Acids <- Banking 54,19; Chancery <- Education;
  Castle <- Chancery; Quarantine <- Compass), Resident Embassies <- Jurisprudence, leaves aligned with the faith
  authors' new leaf_under. Industrial: Neurology / Modern Policing / Aerodynamics / Climatology moved to RENAISSANCE
  (Willis 1664, Paris police 1667, Cayley 1799, Hadley/Humboldt), VT <- Mass Transit 81,7, Periodic Law <- Intl Orgs
  81,17; Seaside Resorts, Open-Pit Mining one column right (x83 needs 3). Fortification <- Monarchy and Census-type
  loose rows kept. STILL OPEN in Industrial (no true predecessor reaches any cell): Oil Drilling, Home Appliances,
  Psychoanalysis (Expressionism 1905 vs 1895), Comparative Religion (<- Psychoanalysis), Spiritism (leaf).
  NEXT: Atomic rows, Information rows, late rows; then report tables.
* 08:50 DONE (coordinator's bound: repair only sources that came LATER; keep the rest as LOOSE). 32 rows edited
  (`_rep_edits.py` + `_rep_edits_b.py`): + Petrochemicals -> INDUSTRIAL <- Oil Drilling (82,13, to Plastics; Oil
  Drilling no longer -> Plastics), Suburbia -> INDUSTRIAL <- Mass Transit (81,3, to Franchises + New Urbanism), Theme
  Parks <- Astronautics (99,1), Electronic Games <- Guided Weapons (same cell). check 0 violations (check_last.txt),
  regress_r7 PASS, freeze_selftest 17/17, pics + TECH_WEAVE_REPORT_R8.md regenerated, REPAIR_REPORT_R8.md written by
  `_rep_report.py` ((a) 14 rows, (b) 28, (c) 22 LOOSE). place_r8.py now refuses to write without --force-overwrite.
  NOTE: regress_r7.py part B writes the r8-EMPTY plan / columns / grid / out\ into this folder - always run
  `./_rep_run.sh` after it (done); `out\` is stale (r8-empty emit) until Stage 3 emits.
* 08:55 STAGE 3 DONE: emit (316 techs, leaves with bGlobal / FirstFreeProphet / no bTrade, 0 placeholders) + verify 55/0;
  weave_conf.R8_TEXT_BATCHES / R8_THREAD_DEFAULTS / LEAF_*; weave_emit.py leaf tags (backup
  `_valid_0012\weave_emit.py.pre-stage3`); tools list = CHANGES_R8.md section 9.
* 09:37 FINAL emit + verify after all reviews: no warning, 55/0, not stale; module 5fe6077e..., patch json unchanged; hashes in CHANGES_R8.md section 9.
