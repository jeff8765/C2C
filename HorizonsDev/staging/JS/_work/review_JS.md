# Review of batch JS (the Signal Box) - r14-rev-t4, 2026-12-05

Generator backup before the review: `_work\gen_js.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before: validate `ERRORS: 0  WARNINGS: 0`; names 0 clashes; cost check 0 PRICE / WEAK, 1 CAPSTONE-LOW (0.66 inclusive /
  0.49 counting copies - left to the capstone pass, decisions 23 / 25).
- After: the same (`ERRORS: 0  WARNINGS: 0`, 0 clashes, 0 PRICE / WEAK, the one CAPSTONE-LOW).

## 2. Against the plan
- 13 plan rows present with plan name and technology; techs = the 3 plan rows (Block Signalling col 99, Automatic Train
  Control col 115, Virtual Coupling col 153; all new, none `bGlobal`, all >= 40). Coverage check of the generator silent.
- Capstone "Railway Signalling Works" is named for a KIND of institution: stays on Automatic Train Control (decision 26).

## 3. Facts (pages fetched by the reviewer 2026-12-05: Lille Metro, Interlocking, Armagh rail disaster (+ raw infobox:
deaths = 80), Victoria line, Absolute block signalling, Signalling control; the author's saved copies for John Saxby,
Westinghouse Brake and Signal Company, Severn Bridge Junction)
- Confirmed: Lille 1978 / 25 April 1983 / Port Island two years earlier / 66 s / CH Dron 2000; Saxby patent June 1856,
  13,000 levers LNWR 1873, Prerov 1894, first all-relay interlocking 1929, NX Brunswick 1937; Armagh 12 June 1889, 80
  dead, Act within two months; block 44 pct 1872, Cooke's 1842 book; first box 1843 Bricklayers Arms; Victoria line
  1 September 1968, first full-scale automatic railway; Saxby works Kilburn 3,000, Creil 1878, George Street 1868, Type 5.
- Fixed: capstone pedia said Saxby and Farmer "merged with Evans O'Donnell" - the 1920 merger joined Westinghouse Brake,
  Evans O'Donnell and Saxby and Farmer; "works beside Chippenham station" not in the source (now "about 35 acres at
  Chippenham"); dropped "relays" from the product list (source: brakes, signalling, rectifiers ...); opening sentence
  "Every railway signal in the world was once made in a handful of works" (an overclaim) rewritten.
- Fixed: Train Control Centre pedia credited the Victoria line's faster trains to automatic running alone; the source
  names fewer stops, ATO and modern design.
- Fixed: Severn Bridge pedia now says the five lines converge at Shrewsbury and meet in a triangle by the junction
  (the source's wording; the five lines do not all meet in the triangle).

## 4. Quotes
- Block Signalling: Dickens, The Signal-Man (1866) - verbatim in Gutenberg 1289, lines 1719-1720. OK.
- Automatic Train Control: Capek, R.U.R., Act One, Domin, Selver / Playfair 1923 - verbatim in Gutenberg 59112 (whose
  header names both translators). OK.
- Virtual Coupling: arXiv 2507.02383 abstract - verbatim, but it is the SECOND sentence (quote_source corrected). An
  honest epigraph from the research literature; cited by title because its authors are living (decision 19). OK.

## 5. Text rules, engine sense, balance
- ASCII, no percent sign, no ':' in names, no living persons in texts, no brands as item names (Westinghouse only as
  history in a pedia). OK.
- Live neighbours printed: Railroad Station (655, +3 prod +3 gold), Telegraph Station (710), Maglev Station (1925, +4 prod
  +4 gold), E-Bank (VR, 2105, +25 gold), Vacuum Freight Tube (Supersonic Rails, 4145). The ordinary buildings are not
  stronger than these. Gates: construction-only `PrereqOrBuildings` of four live stations, `bPrereqPower` - all met.
- Wonders: Severn Bridge 1.07 x Industrial median, VAL 1.18 x Atomic median - inside the rule. GBEC only on the thread's
  own buildings (precedent RK).
- DECISION 26 APPLIED: Signal Box and Interlocking Tower lost `ObsoleteTech` + `ObsoletesToBuilding` (the free hand-over);
  the chains now work by `ReplacementBuildings` only. Every gate that names a replaced building also names its successor
  (Severn: Signal Box / Power Signal Box; VAL: Train Control Centre / Convoy Control Centre); the capstone's gate names
  never-replaced buildings. Food: none.
- Capstone strength not touched (decisions 23 / 25).

## 6. Art
- 19 rows, each with a looks-like brief. The Severn Bridge icon read too much like the Signal Box's (both a brick box):
  now "very long, low ... along a curving railway triangle, a stone river bridge below". No flags, emblems or real faces.

## Open
- Capstone: counting-copies ratio 0.49 - the capstone pass.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_js.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, no own verifier in `_work`.

- Ratio: investment counting copies 3210 + 2 x 870 + 2 x 870 = 6690, bar 52.6: ratio 0.49 -> 1.02 (value 25.6 -> 53.4).
- Changed: Signal Box / Power Signal Box +1 -> +2 gold, Signal Works / Relay Interlocking Room +1 -> +2 research, Great Engineer points 1 -> 2, new +2 production in its city.
