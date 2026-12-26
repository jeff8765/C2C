# Review of batch RK (the Kiln) - r11-rev-t3, 2026-11-28, on the FINAL plan

All changes in `_work\gen_rk.py` (`emit_rk.py` untouched); staged files regenerated.

## 1. Rebuild and re-check

| check | before (author's staged files) | after |
|---|---|---|
| `validate_r11.py staging\RK` | ERRORS 11 (prices on provisional columns) | ERRORS 0, WARNINGS 0 |
| `gen_rk.py` | PROVISIONAL lines | none |
| `verify_rk.py` | ERRORS 0 (provisional) | ERRORS 0, WARNINGS 0 |
| `names_r11.py --batch RK` | 0 | 0 |

No RK technology dropped, no spare placed. Final: Porcelain Making 55 (Medieval), Plate Glass 76 (Renaissance),
Optical Glass 94 (Industrial), Glass Fiber 109 and Technical Ceramics 113 (Atomic), Thermal Protection Systems 137
(Information), Regolith Glass 161 (Transhuman, moved from Nanotech). No text names an era for its own technology, a
neighbour technology, or "leads to".

## 2. Rulings

- **Jingdezhen NOT re-homed** (ruling): `rehome_RK.tsv` now has no rows.
- Capstone School of Ceramic Engineering (Technical Ceramics 113): rule 1.5 x 5.24 x investment 5,266 = 41.4; the
  author's 58.4 (1.41 x) -> **42.8 (1.03 x)**: the +2 research line on the Heat Shield Tile Plant (a building of a
  LATER technology) and the Dragon Kiln's +1 culture went. `bForceNoPrereqScaling 1` as the installed round-8 Bell
  capstone (CU).
- World Wonders on final prices: **Ravenhead Casting Hall was 2.7 x** the Renaissance median -> production 8 -> 4,
  gold 6 -> 3, its per-Plate-Glass-Works gold line removed: now 1.55 x. Benediktbeuern 1.39 x, Odeillo 1.06 x, Arc Jet
  1.22 x (each with +10 percent research in its own city; local).
- **Heat Shield Refit Bay** (orbital) moved from Thermal Protection Systems (Information, 137) to Regolith Glass
  (161, the thread's latest): no space city exists at an Information technology (decision 13's rule for the Screen).
  Thermal Protection keeps its Earth tile plant and the Arc Jet Complex; Regolith Glass now has three orbital
  buildings, all under the Transhuman caps (no percent, no food).
- Units: none (allowed by decision 10).

## 3-4. Facts and quotations

Checked against the saved helper reports (factfetch 018, 023) as the ruling asked, and pages read by the reviewer:

| item | result |
|---|---|
| Odeillo: started operating 1969, 9,600 mirrors, "up to 3,500 degrees" | the texts already say exactly this (corrected by the author) |
| Utzschneider's Benediktbeuern glassworks 1805 | texts say 1805; Fraunhofer there 1807-1819, grinding 1809, whole works 1811, museum - CONFIRMED on de.wikipedia "Fraunhofer-Glashuette" (en.wikipedia's 1818 is the Optical Institute's directorship, not the glassworks) |
| Crystal Palace panes | were "about 300,000" -> "293,000 panes made by Chance Brothers" (Wikipedia "The Crystal Palace", report 018) |
| Marco Polo quotation | CONFIRMED verbatim in Yule / Cordier 1903, vol. II p. 235 (archive.org text bookofsermarcopo21903polo); VERIFY removed |
| Kao's lecture title | nobelprize.org prints "Sand from Centuries Past: Send Future Voices Fast": quote now in that capitalisation, attributed as the lecture's title |
| Schott, Abbe, Zeiss 1884; Petzval 1840; Slayter 1930s; Hopkins and Kapany 1954; Kao and Hockham 1966; ferrite 1930; barium titanate 1940; Nernst lamp 1897; Orton 1894; Shuttle 24,300 tiles, RCC; Buran 1988 | CONFIRMED in reports 018 / 023 (the texts avoid the disputed Buran tile count) |
| Ravenhead dates and size | not on any page: the text keeps "the 1770s" and no size (author's choice, kept) |

## 5-7. Text rules, engine, art

ASCII; RJ's royal houses not used; no living firm named as an item. XML: resource gates are continuous (Fine Clay,
Sand, Glassware, Carbon Fiber) as live workshops; building gates list the live replacement chains; nothing obsoletes.
Art: 26 rows; the six Earth / three orbital ordinary buildings differ in silhouette.

## Open

- Nothing for the coordinator.
