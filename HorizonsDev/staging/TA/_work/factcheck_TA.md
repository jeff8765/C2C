# Fact check TA (the Arch) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready-to-use wording) | source |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_ELEVATORS_PEDIA | "Elevators grow out of the factory hoists of the Assembly Line and lead to Civil Engineering." | IMPRECISE (anachronism: Otis 1852-57, the moving assembly line 1913) | "Elevators belong with the powered hoists and conveyors of the factory age, which the Assembly Line also drew on, and lead to Civil Engineering." | https://en.wikipedia.org/wiki/Elisha_Otis ; https://en.wikipedia.org/wiki/Assembly_line |

Not a finding, noted: `techs_TA.tsv` quote_source for Brickmaking calls "thoroughly" the "standard 1769 spelling"; Gutenberg and Bible Gateway's KJV print "thoroughly", the 1611 printing "throughly". The quotation itself is fine.

Wonders checked: Cloaca Maxima (Pliny NH 36.24, Agrippa 33 BC, Ponte Rotto outfall), Qanat of Gonabad (700-500 BC by tradition, ~33 km, 427 shafts, UNESCO 2016 eleven qanats), Canal du Midi (Riquet, 1666 edict, 12,000 workers, 240 km, Riquet d. 1680, opened 1681, UNESCO 1996), Home Insurance Building (1884-85, Jenney, ten storeys, +2 in 1891, demolished 1931), Torre Latinoamericana (opened 30 April 1956, 44 floors, 182 m to the tip, tallest in Latin America at completion, survived 1957 M7.9 and 1985 M8.1, built for La Latinoamericana Seguros - https://en.wikipedia.org/wiki/Torre_Latinoamericana), Ecole des Ponts (1747, Trudaine, Perronet to 1794): no findings.

All seven quotations correct (Genesis 11:3, Vitruvius II.5.1 Morgan, Leonardo / Richter 779, Polybius 10.28 Paton, Adam Smith I.xi, Sullivan 1896, Darwin Beagle ch. XIV).

checked: 7 quotations, 6 wonders (5 WW + 1 NW), 0 events, 16 other texts; findings: 1

## Applied

The finding is applied in `_work\gen_ta.py` (texts only). None left for the coordinator.

- verify: `verify_ta: 0 errors`
- gen: `written: 7 techs, 15 buildings (9 REG, 5 WW, 1 NW), 28 art rows, 3 re-homes, 12 names, 2 hints`
- validate (absolute path): `ERRORS: 0   WARNINGS: 0`
(same as before the edits)
