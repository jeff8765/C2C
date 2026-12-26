# Review of batch RD (the Cradle) - r11-rev-t3, 2026-11-28, on the FINAL plan

All changes in `_work\gen_rd.py`; staged files regenerated.

## 0. Were the staged files RD's own?

Decision 10: RA's author once ran RD's generator. I copied the staged folder before touching anything and re-ran
`gen_rd.py` unchanged on the final plan: the only differences were eight `iCost` values (seven buildings, one unit),
all of them the final plan's prices for the five technologies that were provisional when the files were written.
Every text, art row, tsv and json was byte-identical. **The staged files were exactly what RD's own generator writes.**

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `validate_r11.py staging\RD` | ERRORS 9 (7 prices on provisional columns, 2 x R9-E8 growth) | ERRORS 2 (the two R9-E8 growth lines - see 2), WARNINGS 0 |
| `gen_rd.py` | plan source plan | plan source plan, no PROVISIONAL |
| `verify_rd.py` | 5 problems (4 prices, Rotunda too weak) | 0 problems |
| `names_r11.py --batch RD` | 0 | 0 |

No RD technology was dropped. Era moves (decision 12): Midwifery Ancient -> Classical, Obstetrics Renaissance ->
Medieval, Spaceborn Childhood Nanotech -> Transhuman. The Accoucheurs' help called them "a Renaissance healer" ->
"an early modern healer"; the Innocenti strategy "of the Renaissance" -> "of Florence".

**Neighbour names removed** (the author had flagged them): every "it leads on to ..." in the seven strategies and the
closing sentences that named Anatomy, Humanism, Germ Theory, Anesthesia, Human Rights, Counterculture, Minority
Rights, Molecular Biology, Personalized Health, Anti-Aging Medicine, Deep Space Colonies and Generation Ships were
rewritten so that no text names a neighbouring technology.

## 2. Rulings

- Capstone (International Union for Child Relief, Child Protection 95, Industrial): rule 1.5 x 5.63 x investment
  4,046 = 34.2; the author's 49.2 -> now 34.8 (1.02 x): every Birthing House +1 happiness, every Foundling Wheel +1
  culture, every Lying-in Hospital +1 research, education 5, Great Statesman 1, tradition. Dropped: own culture 3,
  the Lying-in Hospital's +1 gold. `bForceNoPrereqScaling 1` as the installed round-8 Bell capstone (CU).
- World Wonders on final prices: Mammisi 1.20 x (its +1 health on the continent has the live Classical precedent of
  the Pont du Gard, +2), Innocenti 1.26 x (per-building happiness: many live precedents), **Rotunda was 0.97 x** the
  Medieval median (Obstetrics moved to Medieval) -> health 3 -> 4, now 1.08 x; Dom Sierot 1.06 x.
- Growth percent on the two orbital buildings (-3 each) = their one percent modifier, ACCEPTED by decision 10 and kept.
  `validate_r11.py` (rule R9-E8, which counts a growth rate as food) still reports both as ERRORS. One switch in the
  generator, `SPACE_GROWTH`, removes them if the coordinator prefers the validator. **Coordinator: decide.**
- Re-homes (`rehome_check_r11.py`, final plan): Orphanage Civil Service 48 -> Foundling Hospitals 55 SAFE-LATER d +7
  (Foundling Hospitals is at 55, the ruling's limit): KEPT. Spin Nursery (TO) Spin Gravity 144 -> Spaceborn Childhood
  166: d +22 for an ordinary building: WITHDRAWN (the Creche still needs it in the city; it is available earlier).
- Units on the new grid: Accoucheurs Obstetrics 60 -> Health Visitors 95 (35 columns); Health Visitors 95 -> Medical
  Lab Technician (Nano Architecture 139, 44 columns). Role scan clean (verify_rd). No duplicate of a units-plan unit
  (UB's Midwives are not written here).
- **Family civics (IA)**: the six RD Types they name (BIRTHING_HOUSE, FOUNDLING_WHEEL, JUVENILE_COURT,
  FAMILY_PLANNING_CLINIC, GERIATRIC_WARD, SPACEBORN_CRECHE) are unchanged, and none of the six changed character
  (effects and gates as handed back; only the final plan's prices). The capstone, the only building whose effects
  changed, is not named by IA.

## 3-4. Facts and quotations ("memory" items; Wikipedia pages read 2026-11-28 unless noted)

| item | result |
|---|---|
| Kahun papyrus "about 1800 BC", "the oldest surviving medical text of any kind" | page: about 1825 BC, Lahun, Petrie 1889; "oldest" not stated -> "about 1825 BC ... among the oldest surviving medical texts" |
| Datheus of Milan 787 | not on the page: removed (homes founded by the Church; town hospitals "in the later Middle Ages") |
| Chinese infant-nurturing halls | not confirmed: removed |
| Paris 1670, Coram 1739, first public art gallery, the 1739 corporate name, 1811 decree wheels | CONFIRMED |
| della Robbia roundels c. 1487, first child 5 February 1445 | CONFIRMED |
| Roesslin 1513, Bourgeois 1609 | CONFIRMED |
| Chamberlen forceps secret "about a century" | page: 150 years -> "for generations" |
| Semmelweis 1847 chlorinated lime; Simpson 1847 | CONFIRMED |
| Mary Ellen Wilson, Bergh | CONFIRMED; 1889 Act "children's charter" CONFIRMED |
| Illinois "On 1 July 1899 passed" | page: first case 3 July 1899 -> "In 1899 ... heard its first case in July"; Children Act 1908 juvenile courts CONFIRMED |
| Sanger Brownsville 1916, IPPF Bombay 1952, India 1952, the pill 1960, Jacobs 1882 | CONFIRMED |
| Baltimore study 1958 | not found: sentence made general (no name, no year) |
| Warren "In 1935 took charge" | page marks it dubious -> "In the 1930s ... at the West Middlesex Hospital" |
| Metchnikoff 1903, Nascher 1909, Hayflick and Moorhead 1961 | CONFIRMED |
| Hotel-Dieu childbirth ward | not confirmed: removed; London lying-in "from 1747" -> "from 1749" (British Lying-In, Wikipedia "Maternity hospital") |
| Rotunda "On 15 March 1745", "first maternity hospital of its kind in the British Isles" | day removed; now "the model for the lying-in hospitals of London" (page); theatre, gardens, Cassels 1757, oldest in continuous use CONFIRMED |
| Deir el-Medina birth-arbour sherds | not confirmed; page: a raised brick platform that may have been a birthing bed -> text says that |
| Korczak's home building "still stands" | not confirmed: replaced by "Korczak's diary of the ghetto survived the war" (page) |
| League of Nations "September 1924" | Wikipedia 26 November, Humanium 26 September: month removed ("in 1924") |
| quail on Mir 1990, medaka STS-65 1994 | CONFIRMED |
| Declaration of Geneva preamble quote | CONFIRMED verbatim (hrlibrary.umn.edu, Humanium) |
| Proclamation of Teheran para 16 quote | CONFIRMED verbatim (hrlibrary.umn.edu) |
| UN Principles for Older Persons 17 | the UN pages refused the fetch; kept on the author's search and the standard text |
| Exodus 1:17 KJV, NASA SP-413, Holmes 1843 | KJV standard; the other two read by the author |

## 5-7. Text rules, engine, art

ASCII; the Union's display name is a translation, not the living organisation's brand (kept, as the author argued);
the Mammisi described from its reliefs (a religion no longer practised). XML: Juvenile Court needs a Courthouse,
Lying-in the live medical chain, Creche the live Spin Nursery; orbital buildings under the round-9 caps except the
growth question above. Art: 27 rows, briefs describe shape, material and setting; eight ordinary buildings differ.

## Open

- Coordinator: growth percent on the orbital buildings vs validator R9-E8 (switch `SPACE_GROWTH`).
