# Review of batch ZJ (round 14, infill F2 Renaissance / Industrial) - reviewer r14-rev-f, 2026-12-05

Method as in `..\..\ZL\_work\review_ZL.md`. Live texts printed by `_work\rev_live.py`, fact extracts
`_work\rev_facts_zj.out` (checks `rev_checks_zj.txt`), drops by `..\..\ZI\_work\rev_drop.py`; verifier
`..\..\ZI\_work\verify_infill.py ZJ`.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zj.py` | 15 buildings | 13 buildings (2 dropped) |
| `names_r14.py --batch ZJ` | 0 clashes | 0 clashes (claims of the 2 dropped names released) |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_infill.py ZJ` | 15 plan rows, 0 FAIL | 15 plan rows, 13 buildings, 0 FAIL |

## 2. Duplicates of live buildings (the notes' neighbour list holds only ordinary buildings of the same tech; wonders
and earlier-tech buildings of the same function were missed)

| new | live building | verdict / change |
|---|---|---|
| Masquing House (Court Society col 75) | **Court Theatre** (Opera col 63: the palace theatre of court spectacle, +1 happiness +3 culture, Great Artist 1, tourism 2 - the same four lines) | **dropped** |
| Burial Club (Mutual Aid) | **Friendly Society Hall**, same tech (its text: the society paid for funerals; the club's own source calls a burial club a kind of friendly society) | **dropped** |
| Horse Infirmary | **Veterinary College**, same tech (school with its animal hospital: animals heal 10, research, disease) | made its add-on (`PrereqInCityBuildings BUILDING_HZ_VETERINARY_COLLEGE`, Horse gate kept); the Lyon capstone is not retold (one clause) |
| River Police Office (Enclosed Docks) | **Thames Marine Police Office** world wonder (Modern Policing col 74): the same 1797-1800 Harriott / Colquhoun / Wapping story | kept as the ordinary river station; text rewritten as a description of the work with no history claimed |
| Moral Treatment Retreat | **York Retreat** world wonder, same tech (Tuke 1796) | kept (the plan's sidegrade to the Insane Asylum); text now tells Chiarugi (1785-1788), Pussin and Pinel (1797), Esquirol's ten hospitals - same source page |
| Learned Journal Press | The Royal Society wonder (one sentence on the Transactions) and the Philosophical Society (its gate) | kept: the press is the journal, the wonder the society |
| Mirror Silvering Works | live Mirror Maker's Workshop (Catoptrics; retires only at Rapid Prototyping) | kept: glass silvering on plate glass is the next technology. **Coordinator**: the live workshop could list the Silvering Works in its ReplacementBuildings at stage B (a live edit, not mine) |
| Watch House / Hue and Cry Office | Police Radio Room (same tech), Sheriff's Office (col 79), Bow Street wonder? (none live) | kept; the Watch House retirement into the Sheriff's Office stands (author's XR note) |

No duplicate for Consistory Court, Assay Office (Mint of Potosi is a wonder of minting), Air-Pump Laboratory (Barometer
Maker, Pneumatic Institution later), Board of Longitude Office (Orrery Workshop, Almanac Office), Lamplighters' Depot
(add-on of Street Lanterns; core Gas Lamps is the lamps), River Conservancy.

## 3. Strength, obsolescence, gates

Author's section 3 holds for the remaining 13; no food gift (River Conservancy river-tile commerce). Chains checked:
Watch House -> Sheriff's Office at Deputization (col 79 > 74; replacements Sheriff's Office / Police Station / Police
Precinct are all later), Lamplighters' Depot -> Arc Light Station at Arc Lighting. Gates never replaced before the
item's column (Philosophical Society, Plate Glass Works, Street Lanterns, Veterinary College).

## 4. Facts

Checked in the saved pages: Consistory (November 1541, a dozen elders, 1555, one-fifteenth), Assay office 1260 /
Boileau / Louis IX, hallmark history, Philosophical Transactions (6 March 1665, second journal, first Monday, 136
issues, 1677, title), Boyle (1657 Guericke, Hooke, 1659, 1660 title, desktop, limitations), moral treatment (new
text), night watch (13th c., curfew, householders, 1705 act), Bow Street (1749, six men, John Fielding, information),
Police Gazette 1772, Board of Longitude (1707 Scilly, 1714, 24 commissioners, 1737, Mayer, Euler, 1828), RVC (1791,
Granville Penn, Camden, Vial de St Bel, 1792, 1793, Blaine, Clark), silvering (Ptolemaic, tain, tin-mercury, Liebig
1835 / 1856, Steinheil and Foucault), lamplighters (Winsor 1807, Zagreb and Wroclaw), Tulla (Linth 1807, 1817,
200-250 m, 355 -> 275 km). Changes besides the two rewrites: Horse Infirmary "an animals' hospital at Camden Town in
1932" -> "the Beaumont Animals' Hospital in 1932" (the page names no place); silvering sentences put in date order.

## 5. Text rules and art

ASCII, no percent sign, no ':' in names, no living persons. 13 art rows, silhouettes differ. Nothing to fix.

## 6. Open (coordinator)

- Court Society and Mutual Aid keep only their live ordinary buildings (Noble Academy; Friendly Society Hall).
- Mirror Maker's Workshop -> Mirror Silvering Works replacement link (live edit, stage B), if wanted.
