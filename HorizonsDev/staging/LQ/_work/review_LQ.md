# Review of batch LQ (the Quantum) - r11-rev-t6, 2026-11-28, on the FINAL plan

All changes are in `_work\gen_lq.py` (marked `review r11-rev-t6`) and `_work\verify_lq.py`; the staged files are what
the generator writes. Original state copied to the scratchpad before the first change.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_lq.py` | 6 PROVISIONAL at hand-back | all 7 from the plan, no PROVISIONAL line; 14 buildings (9 REG incl. 2 space, 4 WW, 1 NW), 0 units, 70 text keys, 26 art rows |
| `validate_r11.py` | ERRORS 15, WARNINGS 11 (the author's files on the final plan) | **ERRORS 0, WARNINGS 0** |
| `verify_lq.py` | 0 / 0 (old prices, old capstone rule) | **ERRORS 0, WARNINGS 0** (now also: capstone within 0.97-1.10 x the rule; WW above 1.6 x the median is an error except Nanotech, below) |
| `names_r11.py --batch LQ` | 0 clashes | **0 clashes** |

Plan cells: Air Pressure 68 (Renaissance), Field Theory 94 and Statistical Mechanics 95 (Industrial), Particle
Physics 113 and Solid-State Physics 114 (Atomic), Quantum Entanglement 136 (Information), Dark Matter Searches 148
(Nanotech). Particle Physics before Solid-State Physics is left as it is (report 9a); no text depends on the order.
The capstone sits on Field Theory, and two of its old bonus targets (Seminar, Crystal Growth) came later - moot after
the trim. Spares not placed.

## 2. Rulings applied

- **Re-homes, both WITHDRAWN** (`rehome_check_r11.py` on the final plan):
  - Standard Model (live World Wonder) Modern Physics new 101 -> Particle Physics new 113: SAFE-LATER, but 12 new-grid
    columns (9.5 cost columns) later - over "no re-home moves a live wonder more than 9 columns later".
  - Quantum Lab Quantum Teleportation new 128 -> Quantum Entanglement new 136: the plan put Quantum Entanglement AFTER
    Quantum Teleportation (the author assumed earlier); verdict **RISKY** (Experimental Quantum Computer stranded 6.5
    columns). `rehome_LQ.tsv` is empty. Particle Physics therefore carries no wonder (4 wonders on 4 other techs).
- **Capstone** Physikalisch-Technische Reichsanstalt: trimmed EXACTLY to `tools\capstone_plan.py`'s rule - the
  investment counts prerequisite WONDERS plus its own iCost; its prerequisites are ordinary buildings, so 1.5 x 1740
  x Industrial median 5.63 / 1000 = 14.7 (the author's 37.4 counted the four prerequisite buildings). Was 43.3, now
  **15.1**: +1 research on every Barometer Maker and Spark-Gap Laboratory, +2 research, +1 production; the lines on
  the Seminar and the Crystal Growth Laboratory, +1 gold per Barometer Maker, Great Scientist points and education
  went. `bForceNoPrereqScaling 1` after `PrereqAmountBuildings` (round 8's CAPSTONE_BELL, CU). No coastal requirement
  (decision 19). Its name is a historical body (today's PTB) - kept.
- **World Wonders** at final prices (per 1,000 hammers / era median): Magdeburg Hemispheres 7.74 -> **5.64 / 4.07 =
  1.39 x** (the player-wide "+1 research on every Barometer Maker" removed); Cavendish Laboratory 8.31 / 5.63 = 1.48 x
  (its GlobalBuildingExtraCommerces on two thread buildings kept, the round-7/8 thread pattern); Micius Satellite
  4.01 / 3.49 = 1.15 x; **Gran Sasso 4.31 / 1.64 = 2.6 x - kept on purpose**: the core median dips at Nanotech (1.64
  between Information 3.49 and Transhuman 5.50, decision 17); 4.31 sits between its neighbours' medians, so a player
  sees an ordinary late wonder, not an outlier. Coordinator may trim it to 1.6 x (about 2.6) instead.
- No units (the author's reason stands; decision 10 allows it).

## 3-4. Facts and quotations

Sources: helper report `research\factfetch\fetch_033_aaca2215a7.md` (Magdeburg, Cavendish, PTB, Gran Sasso, Micius,
BEBC, Gargamelle, zone melting, Torricelli, AEDGE, Zwicky abstract, BB84) and my own fetches: en.wikiquote
(Wolfgang Pauli, Erwin Schrodinger), en.wikipedia raw (Fritz Zwicky, Otto von Guericke, Cavendish Laboratory),
archive.org text of Campbell and Garnett's Life of Maxwell (1882).

| item | finding | text now |
|---|---|---|
| Pauli 1931 quote | VERIFIED: en.wikiquote prints exactly this English, letter to Peierls, 29 September 1931, with the German | unchanged; source cell names the check |
| Zwicky 1933 quote | VERIFIED: the same sentence is the blockquote of en.wikipedia "Fritz Zwicky" (ref Zwicky 1933, 110-127) | unchanged |
| Maxwell 1850 quote | VERIFIED in the book's text: "Therefore the true Logic for this world is the Calculus of Probabilities" (page not checked) | capitals restored: "The true Logic for this world is the Calculus of Probabilities." |
| Schrodinger 1935 quote | VERIFIED (en.wikiquote) | unchanged |
| Torricelli, Maxwell 1865, Joyce | Torricelli verified (report item 8); the other two standard | unchanged |
| Micius ground stations Delingha / Lijiang, "in 2017", "the same year" | not on the page (report item 5) | "two ground stations about 1,200 kilometres apart"; no year; "It also shared secret keys" |
| QKD bench test of 1989 over about 32 cm | NOT on the BB84 page (report item 11) | "was put to its first tests on the optical bench" |
| Pfann's zone refining "early 1950s" | page: invented by Bernal, developed by Pfann at Bell Labs; only a 1953 caption | "in the 1950s" |
| Experimenta Nova 1672 | confirmed (en.wikipedia "Otto von Guericke") | kept |
| Duke of Devonshire paid for the Cavendish | confirmed (7th Duke, chancellor, donated the funds) | kept |
| PTR: Siemens gave the land | confirmed (report item 3; no money) | kept |
| Gran Sasso 1,400 m, three halls of 100 m, 1979 / 1987, largest, CUORE Roman lead | confirmed (report item 4) | kept |

Single-source standard history left as written (dates widely printed, no reference disagreement known): Perier 1648,
Boyle / Hooke 1659 / 1662, Boltzmann's gravestone, Kirchhoff 1875, Sommerfeld 1906, Lodge 1894, Davis at Homestake,
GALLEX / Borexino / XENON, Derevianko-Pospelov 2014 and the 2017 GPS search.

## 5-7. Text rules, engine sense, art

ASCII, no percent sign, word windows (validator R11-WORDS clean). "Grew out of" appears only in Air Pressure's pedia
about the barometer and the air pump growing from the discovery that air has weight - not an arrow neighbour; all of
LQ's later arrows are layout arrows and no text names them. No era names for its own technologies. Living scientists
appear only as public history (Aspect, Clauser, Zeilinger); item names: Cavendish Laboratory, Gran Sasso Underground
Laboratory and Micius Satellite are places / a satellite, not brands or firms - kept (the game has CERN Accelerator,
ITER, Hubble). Engine: gates read against live research buildings (University, Electrical Laboratory of TE, Physics
Lab / Laboratory / Accelerator chains, power); space buildings CISLUNAR + SOLAR_SYSTEM under the Nanotech caps (30 and
25 of 40 commerce, 1 of 2 slots, one 3 percent modifier). Art: 26 rows, briefs with shape, material and setting;
thread buildings differ in silhouette.

## Open / for the coordinator

- Gran Sasso at 2.6 x the dipped Nanotech median (reason above) - keep or trim.
