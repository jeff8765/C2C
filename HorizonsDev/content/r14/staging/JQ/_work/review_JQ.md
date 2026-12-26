# Review of batch JQ (the Proof) - r14-rev-t3, 2026-12-05

## Checks, before -> after
- Before: gen ok; names 0 clashes; validator `ERRORS: 0  WARNINGS: 0`; cost check 13 ok, 0 PRICE / WEAK, 1 CAPSTONE-LOW;
  `verify_jq.py` `ERRORS 0 WARNINGS 0`.
- After: the same lines. CAPSTONE-LOW (Mathematical Research Institute, value 15.6, inclusive bar 26.9, ratio 0.58) is
  left to the decision-23 capstone pass.

## Against the plan
- 5 technologies = the 5 JQ rows of `plan\techs_r14.tsv`, Types unchanged. 10 ordinary, 2 WW, capstone: all present.
- Decision 12: Disquisitiones (1801) on Number Theory (Renaissance, col 80) and the IAS (1930) on Set Theory
  (Industrial, col 99) are LATER than their tech's era - the rule does not move them. Stay.
- Decision 17: capstone (Mittag-Leffler 1916, Oberwolfach 1944, IHES 1958) on Set Theory (Industrial): one era later at
  most for its earliest example - stays.
- Plan effects replaced (notes section 2): Mathematical Society's empire-wide line became local research and a
  Scientist slot (it is buildable everywhere, so an empire-wide line would stack); Formal Proof Library's "pct in
  computing" became +2 production. Both reasonable.

## Facts (pages in `_work\src`, read by me)
- Spot-checked: Viete 1591 and the League letters; Rudolff 1525; Ries (Erfurt 1518, Annaberg 1522/23); Fiore's thirty
  questions, Ferrari match; Tripos (1824 name, 1780-1909 order of merit, 211 questions); Bordin 1835, Kovalevskaya 1888,
  Hadamard 1896; Gauss 1798 / 1801; LMS 16 January 1865; IAS (1930, Bamberger / Fuld, dental school, Fine Hall 1933,
  Fuld Hall 1939); Mittag-Leffler 1916; Oberwolfach 1944.
- Decision 19: every person named is dead (Appel d. 2013, Haken d. 2022, de Bruijn d. 2012, Motchane d. 1990).
- Quotes (decision 20; all five were second-hand):
  - Symbolic Algebra (Viete): "Quod est, Nullum non problema solvere" checked in the 1591 Tours printing
    (archive.org bub_gb_BWTyywN39KEC). Kept.
  - Number Theory (Gauss): Sartorius 1856 p. 79 (archive.org bub_gb_h_Q5AAAAcAAJ) says "die Arithmetik", reported
    speech; wikiquote's "number theory" was a gloss. Now "...and arithmetic the queen of mathematics", "in his own
    words as reported by" Sartorius; literal translation by the reviewer.
  - Set Theory (Hilbert 1926): English with no named translator, and Hilbert was quoted twice in five techs (decision
    24). REPLACED by Dedekind 1888, Beman's translation 1901 (archive.org essaysontheoryof00dedeuoft): "...numbers are
    free creations of the human mind..."
  - Proof Assistants (Leibniz): the Latin checked in Gerhardt VII (1890) p. 200 (archive.org diephilosophisch0007leib);
    wikiquote names no translator, so the line is now the reviewer's literal translation (source column says so).
  - Automated Mathematics (Hilbert 1930): known only from wikiquote. REPLACED by Ada Lovelace, Note G, Taylor's
    Scientific Memoirs III (1843), checked in archive.org india.history.resource.53369: "The Analytical Engine has no
    pretensions whatever to originate any thing. It can do whatever we know how to order it to perform." - the
    challenge this technology answers.

## Changes (all through `gen_jq.py`)
1. The quote fixes above (texts and `techs_JQ.tsv` source column).
2. Art: the IAS splash had a scholar "with a shock of white hair" (a recognisable real person) - removed.

## Engine sense and balance
- Chains: Reckoning School and Tripos Hall -> Mathematical Seminar (Set Theory), Formal Proof Library -> Theorem Foundry
  (Automated Mathematics), ObsoletesToBuilding + ReplacementBuildings. The wonders gate (PrereqInCityBuildings) on the
  Academy Prize Committee and the Seminar, the capstone on Cossist's Study and Seminar, its GBEC also on the Challenge
  Board - all never obsolete. No lock-out.
- Wonders inside the band: Disquisitiones 15.9 / 14.2 (1.12 x), IAS 34.6 / 29.4 (1.18 x). The IAS's 25 percent Great
  People rate is city-local as in core wonders.
- Ordinary buildings: research-and-education lines at the house price; cost check finds none WEAK or overpriced.
- Art briefs: siblings differ (desk / study / board / hall / medal; round table / lectern / pillar; cartridge shelves /
  white machine; brick hall vs timber lodge). No emblems or faces.

## Open
- Capstone 0.58 of the inclusive bar: the decision-23 pass.
- Two quotes (Gauss, Leibniz) now carry the reviewer's own literal translations, said in the source column.
