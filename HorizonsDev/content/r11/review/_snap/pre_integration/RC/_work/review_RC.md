# Review of batch RC "the Crown" (round 11) - reviewer r11-rev-t1, 2026-11-28

Plan FINAL. RC rows: Court Ceremonial x45 (Classical, cc40), Coronation Rites x57 and Orders of Knighthood x58
(Medieval, cc49), Court Society x75 (Renaissance, cc60), National Symbols x92 (Industrial, cc70), Self-Determination
x118 (Atomic, cc85), Digital Statehood x165 (moved Nanotech -> **Transhuman**, cc122). Nothing dropped, no spare.
Generator re-run; no PROVISIONAL line.

| check | before | after |
|---|---|---|
| `validate_r11.py staging\RC` | ERRORS 5, WARNINGS 0 | **ERRORS 0, WARNINGS 0** |
| `names_r11.py --batch RC` | - | 0 clashes |
| `_work\verify_rc.py` | - | **ERRORS 0, WARNINGS 0** (taught the Transhuman caps and the exact capstone rule) |
| role scan (final grid) | - | 2 edges, 0 lost, 0 not later, 0 hidden-line faults, **0 windows under 8** |

## Rulings

- **Yeomen of the Guard**: Coronation Rites x57 -> Renaissance Imperial Guard (Flintlock) x66 = **9 columns** - kept.
- **Musketeers of the Guard** keep their clone's link (-> Modern Imperial Guard x98; window 23); no edge into UC.
- Capstone, map-size scaling, empire-wide effects, eras: below.

## Changes (all through `_work\gen_rc.py`)

1. **Capstone Crown Jewels** trimmed to the capstone rule exactly: 34.9 -> **7.2** against 1.5 x 1160 x 4.07 / 1000 =
   7.1 (Court Society, Renaissance): +1 culture on every Office of Ceremonies and every Chapel Royal (both
   prerequisites still strengthened), the tradition; own commerce, happiness, statesman points and tourism went.
   `bForceNoPrereqScaling` 1 as round 8 (CU). Strategy text and hint stay true.
2. **Digital Statehood is Transhuman** (price 4655 -> 7805): State Data Exchange production 2 -> 4, commerce 20 -> 30;
   Digital Citizenship Office commerce 16 -> 22; both under the Transhuman caps (60 / 15 / 5, slots 2 of 2).
3. **No "it leads to <technology>"**. Endings that implied an order: Self-Determination "the protection of minorities
   ... followed from the same principle" (Minority Rights is x109, before it) -> "raised questions of their own";
   Digital Statehood "points toward communities ..." -> "serves communities ..." (no claim about the next technology).
4. **Quotations** (all read by me today):
   - Bagehot "We must not let in daylight upon magic." - verbatim in the 1906 edition (archive.org).
   - Richard II - Wikiquote prints "Can wash the balm from an anointed king" (no "off"); quote changed to that.
   - **La Bruyere** was the author's own translation (not allowed: "the wording as a source prints it") -> Van Laun
     (1885), read in the archive.org scan: "A perfect courtier can command his gestures, his eyes, and his
     countenance; he is profound and impenetrable."
   - **French Constitution Art. 2** was an own translation -> the Conseil constitutionnel's official English: "The
     national emblem shall be the blue, white and red tricolour flag. The national anthem shall be La Marseillaise."
   - ICCPR Art. 1(1) - verbatim in UN Treaty Series vol. 999. Garter motto (inscription), Tuvalu 2023 s. 2(1) (author
     checked constituteproject.org; omissions marked) kept.
5. **Facts**: Court Ceremonial's Shusun Tong "In 200 BC ... Gaozu is said to have remarked" - the remark and the brawl
   are on no page I could read; Wikipedia: he organised the first court worship for Gaozu (202 BC) and carried the
   Qin ritual into the Han -> the text now says exactly that. Wilson's "governed only by their own consent" (address of
   11 February 1918) confirmed (Wikiquote). The other memory items of `factcheck_RC.md` are standard reference dates
   (Pepin 751 / 754, Charlemagne 800, Garter c. 1348, Golden Fleece 1430, Legion of Honour 1802, Versailles 1682,
   Marseillaise 1792 / 1795, UN Res. 1514, Palau 1994, X-Road 2001, e-Residency 2014 ...); no page I read contradicts
   them.

## Values

Magnaura 9.24 / 7.97 (1.16), Reims 7.87 / 6.71 (1.17), St George's 7.02 / 6.71 (1.05), Altar of the Fatherland 6.31 /
5.63 (1.12). **Strong empire-wide effect:** the Altar's +1 experience in every city (`iGlobalExperience` 1, Industrial)
- live precedents Brandenburg Gate (Renaissance, 1) and The Pentagon (Atomic, 2), the same case as RW's Frunze
academy: kept global, named here.

## Engine sense, art

Ordinary buildings have no gate (court institutions); every WW needs its thread building in the city
(construction-only). No obsolescence. Guards are one per player and need the Palace (as their clones). No worker unit
(no WN builds). Art briefs concrete; buildings differ in silhouette (staff and book, choir, shield and trumpet,
mirror-hall academy, flag stands, square with arch, data ring, passport card).

## Open

- Nothing for the coordinator.
