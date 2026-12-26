# Round 12 - the weave of generation r12 (batch KT, the Earthworks thread) - agent r12-kt, 2026-12-01

Generation r12 = the INSTALLED round-11 tree (rounds 7 + 8 + 11, 518 pack techs) + 22 technologies of the Earthworks
thread. Nothing under `Assets` or `HZ\final` was written; the game was not started. Output: `content\r12\TECH_PLAN_R12.tsv`
(540 rows; sha256 29a9f4d9...) and the scratch emit in `content\r12\weave\out\` (module file, core patch script + data,
placeholder texts = 0 keys, `emit_summary.json`).

## 1. Proof lines (all re-run after the last text change)

    python techweave.py check -q     -> check_last.txt      violations: 0
    python techweave.py verify       -> verify_last.txt     55 checks, 0 FAILED (patch on a scratch copy of the
                                                             pre-horizons backup, independent re-read, revert = original bytes)
    python diff_installed_r12.py     -> diff_installed_last.txt
         columns 1-26: 143 installed core entries, 0 differences (raw entry text of the emitted core file against the
         INSTALLED Assets\XML\Technologies\CIV4TechInfos.xml); 944 entries, same Types in the same order;
         17 core entries change, all right of column 26, only in OrPreReqs / AndPreReqs (no other tag);
         module file: 518 installed entries kept (0 lost), 8 changed (AndPreReqs only: the amendments), 22 new
    python regress_r11.py            -> regress_r11_last.txt   REGRESS R11 OK: with the round-12 block empty the tool
         reproduces the installed round-11 plan, columns, module file (all lines but the header comment), patch script,
         placeholder texts and core_patch_techs.json (every key but "about")

- **Columns unchanged:** 0 inserted columns (44 earlier ones carried); no tech of rounds 7 / 8 / 11 or of the core moves
  (`build`: "0 moved"); every round-12 tech takes a free cell of an existing column.
- **Every prerequisite resolves** (rule `resolve` of check, and verify's independent parser): 0 violations.
- **Cut-off 26:** no round-12 tech at column 26 or earlier (the first is column 34); no tech at column <= 26 gains or changes
  a prerequisite (rule `cutoff` 1-3, and the raw-text diff above).
- **Costs** = the column's cost exactly as round 11 costed new techs (`Columns.cost_of`; no new layer since no column is
  inserted): `iCost` = the column cost, `cost_col` = the old column (rules `cost` of check, verify T0).
- **Arrows:** exactly one OR per new tech, strictly left, span 1-2 columns (limit `MAX_ARROW_R12` = 3); no arrow
  through an occupied cell, no installed arrow through a new cell, no new overlapping vertical runs (rules `crossing`,
  `tangle`); AND icons 0-2 per new tech (limit 3), no icon implied by another prerequisite (18 implied icons pruned,
  `pruned_ands_r12.tsv`); core techs keep at most 4 icons (Corporation and Industrial Ecology now have 4).
- Every new tech has a dependent, a chain to an installed tech and lies on the mandatory path to Kardashev Ascension;
  no optional tech becomes mandatory; nothing becomes easier; eras and gateways hold.

## 2. The 22 technologies (cell, plan cell in brackets)

| # | technology | cell (plan col) | era | cost / cost_col (plan) | arrow from (span) | AND icons | required by |
|---|---|---|---|---|---|---|---|
| 1 | Earthen Dams | (34,7) (34) | ANCIENT | 387 / 31 (31) | Fortification (1) | Irrigation | Canal Systems (icon) |
| 2 | Diversion Weirs | (42,13) (42) | CLASSICAL | 749 / 38 (38) | Siege Warfare (1) | Canal Systems | Machinery (arrow taken over) |
| 3 | Dikes and Sluices | (52,11) (52) | MEDIEVAL | 1503 / 45 (45) | Optics (1) | Windmills | Commercial Whaling (arrow taken over); Frontier Settlement (icon, amendment) |
| 4 | Flash Locks | (59,15) (54) | MEDIEVAL | 2143 / 49 (47) | Ingenious Devices (1) | - | Canal Locks (icon, amendment) |
| 5 | Windmill Drainage | (60,7) (65) | MEDIEVAL (plan Renaissance) | 2175 / 49 (53) | Planned Towns (1) | - | Corporation (icon); River Hydraulics |
| 6 | River Hydraulics | (69,19) (69) | RENAISSANCE | 3274 / 56 (56) | Air Pressure (1) | Windmill Drainage | Enclosed Docks (icon, amendment); River Regulation |
| 7 | River Regulation | (77,3) (77) | RENAISSANCE | 4824 / 60 (60) | Royal Manufactories (1) | River Hydraulics | Hydroelectricity (icon); Steam Dredging; Perennial Irrigation |
| 8 | Steam Dredging | (81,19) (81) | INDUSTRIAL | 5745 / 64 (64) | Railroad (1) | River Regulation | Refining (arrow taken over); Ship Canals |
| 9 | Ship Canals | (86,15) (86) | INDUSTRIAL | 7180 / 68 (68) | Imperialism (1) | Civil Engineering, Steam Dredging | Artillery (arrow taken over); Foreign Policy (icon) |
| 10 | Perennial Irrigation | (95,19) (91) | INDUSTRIAL | 9020 / 70 (70) | Mail Order (1) | Agricultural Engineering, River Regulation | Nitrogen Fixation (icon, amendment); River Basin Planning |
| 11 | Soil Mechanics | (101,11) (98) | ATOMIC | 11196 / 76 (73) | Mechanized Warfare (1) | - | Advanced Aviation (arrow taken over); Earthquake Engineering (icon, amendment) |
| 12 | River Basin Planning | (103,9) (102) | ATOMIC | 11665 / 77 (76) | Franchises (2) | Perennial Irrigation | Conglomerates (arrow taken over); Green Revolution (icon, amendment) |
| 13 | Desert Reclamation | (108,5) (108) | ATOMIC | 14003 / 81 (81) | Ecology (2) | - | Recycling (arrow taken over) |
| 14 | Building with Nature | (117,19) (126) | ATOMIC (plan Information) | 18738 / 85 (90) | Machine Translation (1) | Coastal Engineering | Industrial Ecology (icon) |
| 15 | Comparative Planetology | (117,13) (117) | ATOMIC | 18738 / 85 (85) | Diamond Synthesis (1) | Atmospheric Chemistry | Albedo Modification; Planetary Quarantine |
| 16 | Albedo Modification | (118,13) (146) | ATOMIC (plan Nanotech) | 18905 / 85 (106) | Comparative Planetology (1) | Climate Models | Solar Geoengineering (icon, amendment); Super-Greenhouse Gases; Solid-State Greenhouse |
| 17 | Planetary Quarantine | (122,9) (122) | INFORMATION | 20260 / 87 (87) | Planetary Exploration (1) | Comparative Planetology | Exoplanet Discovery (arrow taken over); Space Law (icon, amendment) |
| 18 | Super-Greenhouse Gases | (159,13) (160) | TRANSHUMAN | 77770 / 117 (118) | Gaia Ecology (1) | Planetary Manufacturing, Albedo Modification | Thermal Negation (arrow taken over) |
| 19 | Solid-State Greenhouse | (162,19) (150) | TRANSHUMAN (plan Nanotech) | 86834 / 120 (109) | Regolith Glass (1) | Albedo Modification | Soil Genesis |
| 20 | Soil Genesis | (163,13) (163) | TRANSHUMAN | 90183 / 121 (121) | Molecular Scanning (1) | Ecopoiesis, Solid-State Greenhouse | Extraterrestrial Agriculture (arrow taken over) |
| 21 | Artificial Lunar Atmosphere | (170,7) (170) | STELLAR | 134744 / 126 (126) | Launch Arcology (1) | Volatile Import, Paraterraforming | Lunar Terraforming (icon) |
| 22 | Atmospheric Freeze-Out | (171,17) (172) | STELLAR | 139278 / 127 (128) | Guided Succession (1) | Planetary Sunshades | Gravity Control (icon) |

All arrows are LAYOUT arrows except Air Pressure -> River Hydraulics, Comparative Planetology -> Albedo Modification and
Planetary Exploration -> Planetary Quarantine (true predecessors): no text says a tech "grew out of" its arrow source.

**The 25 installed technologies that now require a new one** (17 core, by the core patch; 8 pack, by amendment):
Canal Systems, Machinery, Commercial Whaling, Corporation, Hydroelectricity, Refining, Artillery, Foreign Policy,
Advanced Aviation, Conglomerates, Recycling, Exoplanet Discovery, Industrial Ecology, Thermal Negation, Extraterrestrial
Agriculture, Lunar Terraforming, Gravity Control (core); Frontier Settlement, Canal Locks, Enclosed Docks, Nitrogen
Fixation, Green Revolution, Earthquake Engineering, Space Law, Solar Geoengineering (pack, `amendments_r12.tsv`).

## 3. Where the plan's cell or edge was impossible (nearest legal choice taken)

The plan's free cells were read from tables; in the installed tree almost every free cell of columns 41-160 lies on an
installed arrow (a tech there would be crossed - rule `crossing`). Two legal ways remain: a CLEAN free cell (no arrow
through it), or a crossed cell whose single arrow A -> B is TAKEN OVER (form a: the new tech takes A as its arrow and B's
arrow now comes from the new tech, so B needs it; nothing becomes easier). Every choice below is the nearest legal one to
the plan's column that does not make an absurd tech the dependent where a better one existed.

- Clean cell, different column: Flash Locks 54 -> 59; Windmill Drainage 65 -> 60 (no usable Renaissance cell before
  Corporation 66; the first drainage mills are medieval - era move as DECISIONS_R11 12); Perennial Irrigation 91 -> 95;
  Building with Nature 126 -> 117 (Information has no usable cell; Ecological Engineering 125 can no longer precede it);
  Albedo Modification 146 -> 118 (Nanotech has no clean cell; its crossed cells would make Skyroads, Quantum Computing or
  Ion Beams need it; Sagan's and Burns-Harwit's papers are of 1973); Solid-State Greenhouse 150 -> 162 (Ecopoiesis 160
  cannot follow it; required by Soil Genesis instead); Atmospheric Freeze-Out 172 -> 171.
- Arrow taken over (dependent changed): Diversion Weirs -> Machinery (plan: Waterwheels, which needs Machinery - an icon
  would be implied); Dikes and Sluices -> Commercial Whaling (+ Frontier Settlement as planned); Steam Dredging -> Refining
  (Civil Engineering would carry 5 icons; it is reached through Ship Canals' icon instead); Ship Canals -> Artillery (+
  Foreign Policy as planned); Soil Mechanics -> Advanced Aviation (98,7 lay on Propaganda -> Consumerism; Highway Systems
  101 cannot follow 101,11; + Earthquake Engineering as planned); River Basin Planning -> Conglomerates (+ Green Revolution
  as planned); Desert Reclamation -> Recycling (Ecological Engineering needs it through Biomaterials - its icon would be
  implied and give it 5); Planetary Quarantine -> Exoplanet Discovery (+ Space Law as planned); Super-Greenhouse Gases ->
  Thermal Negation (Planetary Climate Engineering needs it through Weather Control - an icon would be implied); Soil
  Genesis -> Extraterrestrial Agriculture (the planned dependent itself).
- Comparative Planetology is not an icon of Planetary Exploration (it would carry 5 icons); it is required by Albedo
  Modification and Planetary Quarantine. Masonry, Surveying, Steam Power, Civil Engineering, Geology, Hydroelectricity,
  Green Revolution, Astrogeology, Astrobiology, Designer Microbiology and the like are pruned icons: the arrow source
  already implies them.

## 4. For the coordinator and the later batches

1. **Cost columns moved** (content priced by `cost_col`; KB / KS / KU must re-read `TECH_PLAN_R12.tsv`): Flash Locks 47 ->
   49, Windmill Drainage 53 -> 49, Soil Mechanics 73 -> 76, River Basin Planning 76 -> 77, Building with Nature 90 -> 85,
   **Albedo Modification 106 -> 85**, Solid-State Greenhouse 109 -> 120, Super-Greenhouse Gases 118 -> 117, Atmospheric
   Freeze-Out 128 -> 127. The others are as planned.
2. **The Coming Martian Spring** (KS, project at Albedo Modification) would now open in the Atomic era (column 118). If
   the project should keep its Nanotech timing, KS can put it on Solar Geoengineering (147, which now requires Albedo
   Modification) or give it a second technology. The coordinator's call.
3. The plan's re-home of The Super-Greenhouse Works (169 -> 160) becomes 169 -> 159 (d = -10).
4. **Tool facts for r12-tools** (the round-12 unit REPLACES the installed one, same file names, as in round 11): the
   module file now also changes 8 INSTALLED pack entries (AND lists only); removing round 12 must put the round-11 unit
   back (`tools\tech_units\r11` does not exist yet - archive it from the installed files first, as round 11 archived
   round 8's). `integrate.py` / `core_units.py` / `assemble.py` know generations r7 / r8 / r11 only.
5. Side effects (they stay, like round 11's): 17 AND icons of the installed tree become implied by the new requirements
   (listed in `check_last.txt`, e.g. Waterwheels' Canal Systems icon, now implied by Machinery). No icon was removed.

## 5. The tool (changes against `content\r11\weave`, all marked in the files)

`weave_conf.py` profile r12 (cut-off 26, `MAX_ARROW_R12` 3, `R12_NEW_COLUMNS` False, the freeze
`r11_frozen\TECH_PLAN_R11.tsv` + `columns_R11.tsv` with sha256 checks, the `KT` text batch and thread default);
`techweave.py` (rule `frozen` against the r11 freeze, accepting AMENDMENTS = appended round-12 Types in an `and` list;
rule `cutoff` with amendments and "no round-12 column"; round-12 arrow limit; installed icons that become implied are
side effects); `weave_build.py` (carries rounds 7 + 8 + 11 from the freeze; `slot` may be a live column; a `to` form c
naming an installed pack tech is an amendment, written to `amendments_r12.tsv`); `weave_emit.py` (thread default KT
only). New: `weave_src_r12.py` (the 22 rows with the reasons), `diff_installed_r12.py`, `regress_r11.py`. Commands, in
`content\r12\weave`: `python techweave.py build | layout | check | emit | verify`, `python diff_installed_r12.py`,
`python regress_r11.py`. `render`, `survey` are round 11's, untested here.
