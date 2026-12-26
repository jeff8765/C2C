# Review of batch RA (the Alms) - r11-rev-t3, 2026-11-28, on the FINAL plan

All changes in `_work\gen_ra.py`; staged files regenerated.

## 1. Rebuild and re-check

| check | before (author's staged files) | after |
|---|---|---|
| `validate_r11.py staging\RA` | ERRORS 7 (prices on provisional columns) | ERRORS 0, WARNINGS 0 |
| `gen_ra.py` | PROVISIONAL lines | plan source plan, none |
| `verify_ra.py` | 0 problems (provisional) | 0 problems |
| `names_r11.py --batch RA` | 0 | 0 |

No RA technology was dropped; no spare placed. Final columns: Almsgiving 46 (Classical), Pious Endowments 57
(Medieval), Poor Relief 75, Mutual Aid 76 (Renaissance; Mutual Aid moved from Industrial), Philanthropy 92
(Industrial), Welfare State 119 (Atomic), Life-Support Rights 165 (Transhuman). No text names an era for its own
technology, a neighbour technology, or "leads to".

## 2. Rulings

- Capstone Beveridge Committee (Welfare State 119): rule on the final prices 1.5 x 5.24 x investment 7,110 = 55.9
  (the author's 50.9 was on provisional prices). The author's 62.0 -> **56.0 (1.00 x)**: own +4 culture and the
  Settlement House's +1 culture line removed; kept every Community Chest +1 happiness, every Friendly Society Hall
  +1 gold +1 research, every Settlement House +1 research, crime -10, Great Statesman 2, tradition ALMS.
  `bForceNoPrereqScaling 1` as the installed round-8 Bell capstone (CU).
- Bara Imambara: 29.5 = **2.08 x** the Renaissance median at its final price (3,480), above 1.6 x -> its continent-wide
  happiness (`iAreaHappiness` 1, worth 15.75 of the 29.5) removed, own happiness 2 -> 3: now 16.9 = 1.19 x. Strategy
  rewritten (no continent).
- Other World Wonders on final prices: Pillars of Ashoka 1.09 x (its +1 health on the continent: live Classical
  precedent Pont du Gard, +2), Fuggerei 1.05 x, Hull House 1.06 x. No trade-route lines anywhere.
- Re-homes (`rehome_check_r11.py`, final plan; d on the new grid): Almshouse Civil Service 48 -> Almsgiving 46
  SAFE-EARLIER d -2; Foundation Usury 51 -> Pious Endowments 57 SAFE-LATER d +6; Workhouse Social Contract 67 -> Poor
  Relief 75 SAFE-LATER d +8. TOGETHER: nothing waits longer. All three kept (ordinary buildings within +9).
- Units: none (allowed). Space buildings (Life-Support Rights, Transhuman): under the caps, no percent, no food.

## 3-4. Facts and quotations (Wikipedia / Wikiquote / Sefaria read 2026-11-28 unless noted)

| item | result |
|---|---|
| Carnegie "The man who dies thus rich dies disgraced." | CONFIRMED verbatim (Wikiquote, "Wealth", p. 664); VERIFY removed from `techs_RA.tsv` |
| Mishnah tamchui / kuppah, "collected by two and given out by three" | CONFIRMED (Mishnah Peah 8:7, Sefaria); "daily" and "weekly" are not in that mishnah: removed |
| Justin Martyr, Sunday collection for the poor | CONFIRMED (Wikipedia "First Apology") |
| Fan Zhongyan's charitable estate | CONFIRMED; the year 1050 not found: removed |
| Merton 1264 | page: statutes in the 1260s (final 1274) -> "in the 1260s" |
| Leisnig 1523, Luther | CONFIRMED (de.wikipedia "Leisniger Kastenordnung"); Ypres 1525 not found: clause removed |
| Rose's Act 1793, friendly-society members "in millions" | not found: now "British law began to protect registered societies at the end of the eighteenth century ... national orders with branches in every town" |
| Birmingham building society 1775 (Ketley's), Raiffeisen 1864 (de.wikipedia), Schulze-Delitzsch 1850 | CONFIRMED |
| Carnegie libraries about 2,500 (2,509), Nobel 1901, Rockefeller charter 1913, hookworm, yellow fever | CONFIRMED |
| Rockefeller Mexico programme "from 1943", "wheat" | page: a 1941 maize grant -> "from the 1940s ... high-yielding crops" |
| New Zealand Social Security Act 1938, Fifth Lateran Council 1515 (Inter multiplices) | CONFIRMED |
| Toynbee Hall 1884, the Barnetts | CONFIRMED |
| Jane Addams Nobel Peace Prize 1931 | CONFIRMED |
| Social Security: first office 1936, first monthly benefits January 1940 | CONFIRMED |
| Beveridge committee June 1941 | CONFIRMED (10 June 1941); "People queued to buy it, and it was sent to the troops abroad" not found: removed; the splash no longer shows a queue |
| German social insurance of the 1880s | not on the page read; kept (standard: Bismarck's laws of 1883-1889) |
| river Gomti at Lucknow | CONFIRMED (the river gate stands) |
| Basil 370, Haseki imaret 1552 | CONFIRMED (author's helper report 021) |

## 5-7. Text rules, engine, art

Living faiths (Judaism, Christianity, Islam, Buddhism) are described from their own texts; the Bara Imambara as a
Shia hall of mourning for Imam Husain. ASCII; no brands. XML read against live neighbours (Almshouse, Philanthropic
Organization): crime-reduction property sources, small gold upkeep on the givers. Art: 25 rows; the Beveridge splash
now shows the committee room; briefs describe shape, material and setting.

## Open

- Nothing for the coordinator.
