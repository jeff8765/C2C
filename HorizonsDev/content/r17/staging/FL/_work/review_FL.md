# Review of batch FL (round 17 "Mosaic", Classical) - reviewer r17-rev2, 2026-12-19

## 1. Rebuild and re-check (last lines)

| check | before | after |
|---|---|---|
| `gen_fl.py` | FL: 0 text fault(s) | FL: 0 text fault(s) |
| `validate_r17.py staging\FL` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 |
| `cost_r17.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `value_r17.py` | 25 buildings, **1 flagged** (Fullonica DOMINATED by FQ's Wool Scouring Yard), production share 0.44 | 25 buildings, 0 flagged, production share 0.44 |
| `names_r17.py --batch FL` | 0 clashes | 0 clashes |
| `verify_fl.py` | 0 faults | 0 faults |

The flag was new: FQ staged its Wool Scouring Yard (Soap Making, Ancient, 160 hammers: +2 production +2 gold, +1
production on Sheep) after the author's last run, and it beat the Fullonica (208 hammers: +2 production +2 gold).

## 2. Against the plan

18 plan rows, need 25, staged 25 (18 ordinary, 1 NW, 6 WW); every row met (validator R17-NEED, `verify_fl.py`); no
religion / corporation / civic / resource gate; water gates only where water is the point (Mill Race river; Bottomry
Office and Fishermen's Lookout coast).

## 3. Worth building

Live neighbours printed (`content\r3\showb.py`): Athletic Fields, core Hippodrome, Calligraphy School, Mosaic Workshop,
Waterproof Cement Maker, Weather Vanes, Insurance Office, Mirror Maker's Workshop, Mnemonist's School, FQ's Wool
Scouring Yard. Every ordinary building 18.2-24.2 per 1,000 (band 17.7-27.4), Royal Stud 22.3 (NW band 21.0-24.4), every
WW 15.6-21.3 (band 14.2-22.7). Workplaces all carry production (8 of 18 ordinary = 0.44).
- **Changed - Fullonica:** + BonusYieldModifiers Wool +10 percent production (BONUS_WOOL trades from Animal Husbandry,
  long before column 35): a fullery finishes woollen cloth, so it works better with Wool, and it is no longer a dearer
  copy of the Wool Scouring Yard. 18.3 -> 21.2 per 1,000, flag gone; strategy text says so.
- Not copies: Pozzolana Pit (ungated production / gold) vs Waterproof Cement Maker (gives the cement resource, needs
  the Lava Rock Gatherer); Declamation Hall (culture / research, never obsolete) vs Mnemonist's School (education,
  retires into the Lyceum); Tesserae Cutters' Yard (production) vs Mosaic Workshop (gold / culture, Pottery + Dye);
  Hippodrome of Constantinople (a dated monument) vs the core ordinary Hippodrome.
- Author's doubt on the Hippodrome's Great General points: kept. The live core Hippodrome already trains mounted units
  (+1 XP mounted); a racecourse that seasons horsemen and yields Great General points follows that line.
- Insurance (need 2) with two ordinary buildings and no wonder: right by decision 8 (no true Classical anchor).
- Preparedness 2 / 4 (Bottomry Office, Fishermen's Lookout) is real but tiny (the property drains with population and
  decays 3 percent a turn, so it stays below the first level); it is valued at 0.2-0.4 a turn and neither building
  depends on it. Left in.

## 4. Theme

Each item is what its technology brought; wonders 7 of 25 (0.28); World Wonder dates 507 BC - early 4th century AD,
all Classical. Burial Club speaks of the first Christians with respect (source wording).

## 5. Facts

The author fetched every source (`_work\src`) and cut unsourced claims. I re-checked the riskiest numbers and dates
against those pages (helper `rev_grep.py`): Aigai (largest building of classical Greece, Pytheos "suggested", 168 BC,
16-year restoration, reopened January 2024, two or three storeys, gallery), Hippodrome (AD 203 / 324, 450 x 130 m,
100,000, Kathisma, Thutmose obelisk "and his successors" - it came under Theodosius, 30,000 dead in 532), Gortyn (30 m,
12 columns, 600 lines, longest but one, single sculptor, 1857, Halbherr near a mill), Hadrian's Villa (118/119, 128,
over 30 buildings, a square kilometre > Pompeii, Borromini, 1999), Pnyx (507 BC, 345-335 BC, 6,000 then 8,000-13,000),
Dikasterion (6,000 over thirty, 201/401/501, 1,500, two then three obols, Wasps, no deliberation), Nisaean horses
(160,000 / 60,000, Herodotus c. 430 BC, Strabo, Carrhae), stirrups (302, 322, 415, Avars), Loriners 1261, Aratus
(422 verses, Theophrastus On Weather Signs, Virgil, Cicero), Catoptrics (Theon, falsely ascribed to Ptolemy, Latin
only, Alhazen -> Roger Bacon), Farnese Atlas (65 cm, 41 of 48, c. AD 150), Villa del Casale (Grove, 3,500 m2,
Carthage, Maximian proposed, 12th-century landslide, 1997), Pozzolana (Cosa, 2,100 years, Santorin earth, two to one,
four kinds), Fullo (eleven at Pompeii, Stephanus, sulphur, screw press), Bottomry (Hammurabi, catastrophe bond,
Zenothemis, Cato), collegia (common property, treasury, right to an attorney, large portions of a town). All found;
no text change needed.

## 6. Text rules

ASCII, no percent sign, no ':' in a Description, word windows (generator: 0 text faults; validator 0 warnings).
Museum tone on the Composite Bow Workshop; no living persons, no brands.

## 7. Art requests

`art_FL.tsv` 32 rows (25 buttons + 7 splashes); every brief gives shape, material / palette and setting. Silhouettes
within the batch differ (checked the near pairs: Pnyx platform vs Declamation Hall speaker; Ludus wax tablet vs
School of Optics mirror beam; Composite Bow vs Loriner's stirrups). No change.

**Cross-batch flag (coordinator, INSTALL_R17 section 3): Andron DOMINATED by FH Funerary Papyrus Workshop** (both +1
happiness, commerce 2/0/2). The Andron is now the symposium room: +1 happiness, culture 3, +10 percent trade route
yield (guests from other cities), Great Statesman 1; gold dropped. A first try without the trade line was DOMINATED by
FP's Trance Dance Circle (culture 4, happiness 2, a GP point). Value 5.76 a turn, 26.67 per 1,000 (band 17.7-27.4).
`value_r17.py` on all twelve staging folders together: 326 buildings, 0 flagged. FL: validator 0/0, cost 0 PRICE/WEAK,
names 0 clashes, `verify_fl.py` 0 faults. FH not touched.

## Open

Nothing for the coordinator from FL.
