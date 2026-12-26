# validate_r12.py over the Act I batches - what remains (r12-tools, 2026-12-01 ~20:40)

`python tools\validate_r12.py staging\<B>` run per batch on what was staged at 20:40. The validator itself:
`tools\R12_TOOLS.md` section D (rules `--rules`). Fixed in the tool before this run (they were tool gaps, not batch
faults):

- round-12 technologies: read from `content\r12\TECH_PLAN_R12.tsv` (round 12 rows, x_new + cost_col), plus every Type of
  `content\r12\plan\tech_types_KT.tsv` and of the weave output `content\r12\weave\out\Horizons_TX_CIV4TechInfos.xml`
  that the archived round-11 unit lacks; part B (`validate_r10_layers.py --r11 --r12`) knows them too. Content is
  priced at TECH_PLAN_R12's `cost_col` (decision 15).
- the cost table now holds round 11's technologies too (installed since 11-29, no row in `content\r7\cost_columns.tsv`):
  KB's four wonders on Artificial Harbors, Frontier Settlement, New Towns and Supply Chains are cost-checked.
- `bCanMoveSeaUnits` on improvements is engine-read (CvImprovementInfo.cpp 924): accepted (KA's canals).
- round 6's natural-wonder rules apply only to Types with `_PLATY_` (R12-FEAT): KS's seven stage features are judged
  as ordinary features; `<iAppearance>-1` stays required for them (normalizeAddExtras).
- KP's wrapper hook `hzWorldwrightStoryTurn` (KE's 30 triggers) is known (R12-HOOK); KE ships only with KP.
- KB's 17 marker buildings (iCost -1, granted) have no technology on purpose (R12-MARK).
- the Polder re-home: `tools\rehome_r12.py` reads `staging\KA\rehome_KA.tsv` AND `content\r12\rehome_r12.tsv` (a
  conflict between them is refused); `check`: 3 rows pending (Polder improvement and build -> Dikes and Sluices 52,
  Super-Greenhouse Works -> Super-Greenhouse Gases 159), 0 refused. Applied by assemble's Act I step.

| batch | ERRORS | WARNINGS | what remains |
|---|---|---|---|
| KA | 0 | 7 | none of KA's own: the 7 are part B's C2 lines on INSTALLED improvement pairs of rounds 10 / 11 (CW, NW, CE: well + pivot, inn + watchtowers, capture + survey) that round 10's plan table does not list - printed for every folder with improvements |
| KB | 0 | 1 | `TXT_KEY_BUILDING_HZ_MARK_LEVELLED_2_PEDIA`: 79 words, PRIMER 5 wants 90-160 (a marker's pedia; harmless - lengthen or accept) |
| KE | 0 | 0 | - |
| KS | 0 | 7 | the same 7 C2 lines as KA (not KS's) |
| KT | 0 | 0 | - |
| KP | 0 | 0 | - |

Added after decision 21 (~21:1x): **R12-ART** - an improvement art define may draw a model the batch delivers under its
own `Assets\art` (KA's two canal tiles today, the `_NS` / `_EW` variants when they land); the file must be there and pass
`art3d\nifkit.py verify`. Any other round-12 art define naming a Horizons model (KS's feature varieties) gets the same
check. KA: both canals "draws the batch's own model ... nifkit verify ok"; KA and KS: ERRORS 0.

**R12-VAR** (decision 21, ~21:3x): KA's four graphical-only canal variants (`..._CANAL_NS / _EW`) reuse their base's
text key on purpose - the "English name is also used by" lines against the base or a sibling variant are not counted.
KA now: ERRORS 4 = the four R12-ART lines for the variants' models (`hz_impr_*_canal_ns / _ew`), which clear when
`r12-model-c` stages them; WARNINGS 11 = the 7 C2C lines of installed pairs + 4 "art file not found" reminders for the
same models.

All six together (with VK, JK): ERRORS 0. Logs: the scratch runs; run again any time - the validator reads the
staging at run time and is stable (no rule changes planned).
