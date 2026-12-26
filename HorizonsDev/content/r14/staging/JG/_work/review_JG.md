# Review of batch JG "the Vault" (reviewer r14-rev-t1, 2026-12-06)

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_jg.py` | 13 buildings, 59 texts, 21 art rows | same |
| `names_r14.py --batch JG` | 0 clashes | 0 clashes |
| `validate_r14.py` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 (two R11-WORDS quote-length warnings on the way, trimmed) |
| `cost_r14.py check` | 0 PRICE / WEAK; capstone 1.07 counting copies | same (left as designed, coordinator's instruction) |
| `verify_jg.py` | 0 FAIL | 0 FAIL |

## 2. Against the plan

All 13 rows of `plan\thread_buildings_r14.tsv` (JG) present; technology rows 125 / 126 / 170 / 173 / 179 are the plan's
(the generator refuses to run otherwise); texts only. Onkalo re-homed to the live `TECH_INDUSTRIAL_ECOLOGY` (column 131,
enabled, not bGlobal; decision 12); WIPP (1999) on Decommissioning (Atomic) is later than its tech, which decision 12
allows. The plan's "1.9-billion-year-old bedrock" rightly dropped (that is Forsmark).

## 3. Quotes (decision 20) - all now checked against a primary printing by the reviewer

| tech | before | after |
|---|---|---|
| Vitrification | Strauss 1954, via Wikipedia; the NRC copy of the speech refuses automated access | **replaced**: Pierre Curie, Nobel Lecture 6 June 1905 (nobelprize.org PDF of Nobel Lectures 1901-1921), "...the question can be raised whether mankind benefits from knowing the secrets of Nature, whether it is ready to profit from it..." |
| Decommissioning | Eisenhower 1953, via Wikipedia | kept: verbatim in the American Presidency Project and Wikisource texts; source line updated |
| Geological Disposal | Sandia 1993, via Wikipedia | kept: verbatim in SAND92-1382 (Trauth, Hora, Guzowski, November 1993), Appendix F, Team A report, OSTI PDF; source line now cites it |
| Waste Transmutation | Soddy's 1901 exchange, a recollection printed in a 1958 biography, via Wikipedia | **replaced**: Rutherford and Soddy, Philosophical Magazine 1902 ("...these changes must be occurring within the atom, and the radioactive elements must be undergoing spontaneous transformation."), from the Collected Papers reprint |
| Rolling Stewardship | Weinberg, via Wikipedia (its wording "a vigilance from and longevity of" not checkable; Science 1972 not reachable) | **replaced**: IAEA Joint Convention (INFCIRC/546, adopted 5 September 1997), Articles 4 and 11 (vii), "...aim to avoid imposing undue burdens on future generations." |

The Weinberg pedia paraphrase stays, dated "In the early 1970s" (lecture 1971, Science 1972).

## 4. Facts (pages fetched by the reviewer)

Confirmed: OSTI 5579733 (Marcoule pilot 1969, borosilicate), OSTI ETDE 10116195 (AVM hot operation June 1978), OSTI
22257890 (AVM the world's first industrial HLW vitrification facility); W "Waste Isolation Pilot Plant" (660 m, Delaware
Basin about 250 million years, 1999, third after Morsleben and Asse, 10,000 years); W "Onkalo" (1994 law, site 2000,
excavation 2004, 420 / 520 m, trial with empty canisters August 2024); W "Shippingport" (criticality 2 December 1957,
October 1982, dismantling September 1985, 956-ton vessel / shield assembly December 1988, 98 million dollars a 1985
estimate); W "Low Level Waste Repository" (Drigg 1959, containers from 1988).

Changed: "by 1985 it had filled more than a thousand of them" removed (only a search snippet, no fetched page); "The
work cost about 98 million dollars" -> "The cleanup was estimated in 1985 at about 98 million dollars".

## 5. Text rules

ASCII, no percent sign, no ':' in Descriptions; no living person named (Sebeok, Weinberg, Curie, Rutherford, Soddy,
Eisenhower dead; the energy amplifier's proposer unnamed); museum-label tone - processes described only in general terms,
nothing on handling or making radioactive material; agencies and MYRRHA named as institutions.

## 6. Engine sense and balance

- Chain Interim Storage Hall -> Encapsulation Plant (`ReplacementBuildings`); Onkalo's `PrereqOrBuildings` lists both;
  capstone gate (Vitrification Plant, Underground Rock Laboratory) never replaced; `bForceNoPrereqScaling` 1. The
  "nuclear line" gate lists the live Nuclear Plant and all its replacements (closed set, checked by the author).
- Transmutation Reactor `bPower` like the live Nuclear Plant. Earth only; no space rules apply. Food: none.
- Wonders WIPP 55.1 / 53.0 (1.04 x), Onkalo 73.6 / 52.5 (1.40 x), inside 1.6 x.

## 7. Art

21 rows, plain seals, no emblems, no flags or faces. Three repeated silhouettes fixed: the Decommissioning Works icon
(a cut-open vessel under a crane, like the Decommissioning tech icon) now sorted bins under a remote cutting arm; the
Geological Disposal tech icon (a lamp-lit tunnel, like the Rock Laboratory) now a cut-away rock block with one capsule
deep below; the Waste Transmutation tech icon (accelerator pipe into a vessel, like the reactor) now an alchemist's flask
turning lead to gold.

## Open

Nothing for the coordinator.
