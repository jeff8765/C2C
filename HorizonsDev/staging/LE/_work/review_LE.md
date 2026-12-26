# Review of batch LE (the Ledger) - r11-rev-t6, 2026-11-28, on the FINAL plan

All changes are in `_work\gen_le.py` (marked `review r11-rev-t6`) and `_work\verify_le.py`; the staged files are what
the generator writes. Original state copied to the scratchpad before the first change.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_le.py` | 5 PROVISIONAL at hand-back | all 7 from the plan, no PROVISIONAL line; 14 buildings (9 REG incl. 2 space, 4 WW, 1 NW), 0 units, 70 text keys, 26 art rows, 0 re-homes |
| `validate_r11.py` | ERRORS 13, WARNINGS 12 (the author's files on the final plan) | **ERRORS 0, WARNINGS 0** |
| `verify_le.py` | ERRORS 1 (Fine Hall under the Atomic median at its final price) | **ERRORS 0, WARNINGS 0** (now also: capstone within 0.97-1.10 x the rule; WW above 1.6 x the era median is an error) |
| `names_r11.py --batch LE` | 0 clashes | **0 clashes** |

Plan cells: Price Theory 60 (Medieval, cost_col 49), Political Arithmetic 69 (Renaissance), Marginalism 93
(Industrial), National Accounts 116, Game Theory 117, Mechanism Design 119 (all Atomic, cost_col 85 - Mechanism
Design moved Information -> Atomic), Natural Capital Accounts 163 (Transhuman). The report's swaps (National Accounts
/ Game Theory / Mechanism Design) put them in historical order; each item sits on its own subject. Decision 12: Price
Theory keeps its true centuries (Oresme c. 1360 to Bodin 1568) and the School of Salamanca stays on it; no LE text
names its technology's era. The spare (Agent-Based Economics) was not placed.

## 2. Rulings applied

- **Capstone** Cowles Commission: trimmed EXACTLY to `tools\capstone_plan.py`'s rule - investment = prerequisite
  WONDERS' iCost + own (its prerequisites are ordinary buildings): 1.5 x 3370 x Atomic median 5.24 / 1000 = 26.5. Was
  53.7 (1.34 x the author's larger target), now **27.6**: +1 gold +1 research on every Statistical Table Office, +1
  research on every Faculty of Economics, +1 gold +1 research on every National Accounts Bureau. The Price Current
  Office and Games Laboratory lines, +3 / +3 own commerce, Great Merchant points and education went.
  `bForceNoPrereqScaling 1` after `PrereqAmountBuildings`, as round 8's CAPSTONE_BELL (CU): the count stays 2 + 2 on
  the Giant map. The name is the historical body (Cowles Foundation since 1955) - kept.
- **Game Theory Research Center re-home WITHDRAWN**: Decryption Machines new 99 -> Game Theory new 117 (18 columns;
  `rehome_check_r11.py`: SAFE-LATER, 11.5 cost columns) - outside the author's own condition (-15..+9) and round 8's
  d <= +9 for a non-wonder. `rehome_LE.tsv` is empty.
- **World Wonders** at final prices (per 1,000 / era median): School of Salamanca 12.71 -> **7.97 / 6.71 = 1.19 x**
  and Down Survey 9.09 -> **5.45 / 4.07 = 1.34 x** (each lost its player-wide "+1 gold +1 research on every" thread
  building line - empire-wide, no named precedent, and the cause of the excess); Phillips Machine 5.88 / 5.24 = 1.12 x;
  Fine Hall 5.20 -> **5.40** (research 15 -> 17; it had fallen under the median at its final price). Fine Hall and the
  Phillips Machine keep their GlobalBuildingExtraCommerces on ONE thread building each (the round-7/8 pattern).
- No units (the author's reason stands).

## 3-4. Facts and quotations

Sources: helper reports `research\factfetch\fetch_035/036_a31d90f61f.md` (all their corrections were already in the
texts) and my own fetches: es.wikipedia "Martin de Azpilcueta"; archive.org text of Hull's Economic Writings of Sir
William Petty (economicwriting01pettgoog); en.wikipedia raw "Henry Burchard Fine", "Institute for Advanced Study",
"John Forbes Nash Jr.", "Alfred Cowles", "Cowles Foundation"; en.wikiquote "John von Neumann" (helper: passage not
found).

| item | finding | text now |
|---|---|---|
| Azpilcueta quote (Grice-Hutchinson 1952, p. 95) | English wording not on any page; the Spanish original is printed in es.wikipedia (Artola 1982, p. 230) | the passage's closing sentence in a literal translation, marked so in `techs_LE.tsv`: "Money is worth more where and when there is a lack of it than where and when there is abundance." |
| Petty "Terms of Number, Weight, or Measure" (Political Arithmetick preface) | not in the fetched texts (two archive.org scans) | a VERIFIED Petty line from the same edition: dedication of A Treatise of Ireland (1687), "When I find out puzling and preplext Matters, that may be brought to Terms of Number, Weight and Measure, and consequently be made demonstrable ..." |
| von Neumann and Morgenstern, sec. 1.1.2 | not found (helper report 36 item 15; archive.org scan too short) | honest epigraph: the title "Theory of Games and Economic Behavior." (1944) |
| Kuznets quote | wording confirmed (with "therefore,"); Wikipedia dates it 1934 in one place and 1937 in another | quotation names no year; source cell records the disagreement |
| Jevons, Boulding, 47 U.S.C. 309(j)(3)(B) | verbatim (helper report items 13, 14, 18) | unchanged |
| Fine Hall (Wikipedia page 404) | confirmed: finished 1931, paid for by trustee Thomas D. Jones for his close friend Henry B. Fine ("nothing is too good for Harry Fine"), IAS housed there 1933-1939 with Einstein; Nash's Nobel 1994. NOT confirmed: panelled common room / fireplaces / leaded windows, Go and Kriegspiel at tea, the department's move in 1970 and the name Jones Hall | pedia rewritten on the confirmed facts only |
| Hex | Hein invented it in 1942; Nash rediscovered it in 1948 or 1949; players called it Nash (helper report 36 item 6) | "the graduate student John Nash rediscovered a game ... that Piet Hein had invented in 1942" |
| Salamanca "the oldest in Spain" | disputed superlative (Palencia was earlier) | removed |
| Cowles' "own study of 1933 found little sign" | not on the fetched pages; the page says he began by analysing investment newsletters against the market | rewritten so; Econometrica funding confirmed (en.wikipedia "Alfred Cowles": he underwrote the journal, which debuted in 1933) |
| Cowles members' Nobel prizes | confirmed (Koopmans, Arrow, Debreu and others) | kept |

The helper's other findings (Down Survey 1654 contract, fires of 1711 and 1922, Petty's set captured in 1707; MONIAC
1949, Newlyn, Croydon, at least twelve; Statistics Sweden 1749 / Wargentin; Datini; SEEA 1993 / 2012 / 2021;
Marshall 1903; spectrum auctions; kidney exchange) were already reflected in the texts. Single-source standard dates
listed in `factcheck_LE.md` (Oresme, Copernicus, Bodin, King, Vauban, Walras, Menger, AEA, SNA 1953, Nobel years,
Vickrey, Gale-Shapley, NRMP 1998) left as written.

## 5-7. Text rules, engine sense, art

ASCII, no percent sign, word windows (validator clean). No "leads to" / "grew out of" an arrow neighbour (Marginalism,
National Accounts, Game Theory, Mechanism Design, Natural Capital Accounts have LAYOUT arrows; no text names them);
no era names. No living persons except as public history; RAND, LSE, FCC only inside texts. Engine: gates read against
live neighbours (Market, Courthouse / Tax Office, University, Broadcast Tower / Local Radio Station, Hospital);
maintenance modifiers -5 / -10 as live Tax Office class; space buildings CISLUNAR + SOLAR_SYSTEM under the Transhuman
caps (30 and 35 of 60 commerce; one percent line each; happiness + health 1 and 3 of 5). Art: 26 rows, briefs with
shape, material and setting.

## Open / for the coordinator

- The Azpilcueta line is our literal translation of a printed Spanish original (not a printed English wording). If
  the coordinator wants only printed wordings, use the title epigraph "Comentario resolutorio de cambios." instead.
