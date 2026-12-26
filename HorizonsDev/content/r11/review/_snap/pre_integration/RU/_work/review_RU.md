# Review of batch RU (the Courier) - r11-rev-t2, 2026-11-28

Plan FINAL. All fixes through `_work\gen_ru.py` (and `notes_RU.md`); generated files not edited by hand.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_ru.py` | ran, but printed `PROVISIONAL: TECH_HZ_MATERIALS_HANDLING` although the plan is final (no dropped-tech guard) | runs; no PROVISIONAL line; after the marker `MUST` = the plan's 6 RU rows |
| `names_r11.py --batch RU` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RU` | ERRORS 2 WARNINGS 4 | ERRORS 0 WARNINGS 0 |
| `verify_ru.py` | ERRORS 1 | ERRORS 0 WARNINGS 0 |

## 2. The final plan

T = 6: Merchant Couriers (x58), Public Post (x59, Medieval - texts keep 1490 / 1635), Postal Reform (x92, cc70),
Operations Research (x117, cc85), Supply Chains (x137, cc98), Orbital Refueling (x150, cc109).

- **Materials Handling (dropped)**: its four texts and its `techs_RU.tsv` row removed (the Rommel quotation went with
  them). The **Pallet Depot** moved to Operations Research (the same era, Atomic); its gate (Modern Warehouse) is
  unchanged. The **Speicherstadt** World Wonder was REMOVED: with T = 6 the quota is three World Wonders, at most one
  per technology, and its only same-era home already holds Bawdsey Manor (the operational-research wonder proper);
  the earlier Postal Reform holds the UPU Monument. Its art rows and great-person name (Franz Andreas Meyer) went
  with it; the hint was rewritten. Its sources stay listed in `notes_RU.md` (marked removed) should a wonder batch
  want the subject later.
- Strategy texts lost their generated "; it leads to <technology>" endings.

## 3. Rulings

- **Capstone General Post Office trimmed exactly**: target 1.5 x own iCost 1740 x Industrial median 5.63 / 1000 = 14.7;
  was 25.3, now 14.7 (kept: +1 gold on every Courier House and Letter Office; own +1 gold +1 culture, Great Merchant
  points 1, tourism 3; removed: its trade route, +3 gold, +1 research, +1 culture, 1 GP point).
  `bForceNoPrereqScaling 1` as the installed round-8 BUILDING_HZ_CAPSTONE_BELL (see review_RM.md: only BELL of the
  round-8 capstones has it); FreePromoTypes TRADITION_COURIER present.
- **Orbital Propellant Depot re-home: NOT made.** `rehome_check_r11.py` says SAFE-LATER, but +11 columns by the tool and
  +14 on the new grid (x136 -> x150) - over the ruling's +9.
- **Datini quotation** (only "attributed" in it.wikipedia) replaced by an honest epigraph: "As cold waters to a
  thirsty soul, so is good news from a far country." - Proverbs 25:25 (KJV; read at en.wikisource
  "Bible (King James)/Proverbs"). Pegolotti's Pratica was tried first; no fetchable page prints its wording.
- **Bawdsey Manor** fell under the Atomic median at its final price (4.09 < 5.24): research 24 -> 38, now 5.47 (ceiling
  1.6 x = 8.4). Palazzo Datini 6.74 / 6.71, UPU Monument 6.77 / 5.63.
- Empire-wide lines: only the capstone's per-copy gold and the two whitelisted tech effects (2 of 6 = one third:
  Merchant Couriers iTradeMissionModifier 25, Postal Reform iGlobalTradeModifier 5 - precedents in the notes). No
  wonder has a trade route in every city.
- **Units** on the new grid: Company Courier 58 -> Freight 87 (29 columns); Propellant Tender 150 -> Repair Tender 160
  (10 columns, at least 8). No new merge edge.
- Space buildings at cc109: under the Nanotech ordinary caps (validator clean).

## 4. Facts (read today on en.wikipedia unless noted)

- Confirmed: Datini 1870, 500 account books, 150,000 papers in a stairwell; MEV-1 docked with Intelsat 901 in February
  2020, 4 years past its life; NASA 1970s STS tug; Worsdell's 1838 patent (Crewe Works).
- Rewritten because no page confirms them: couriers "on agreed days", "the letters of several firms at once" in the
  tech text; Courier House "Florence, Lucca and Venice", copy books and duplicates (now general); Company Courier "noted
  on each letter when sent and arrived" (now: the 150,000 Datini papers are read for how news travelled); OTV "later
  studies called it an orbital transfer vehicle" -> the 1984 Orbital Maneuvering Vehicle design studies (Space tug
  page); Oldenburg "from 1665" -> "founded and edited" (the page gives no year); Worsdell's life dates removed.
- No factfetch report covered RU's subjects except the coordinator's Datini reports 35/36 (attribution only) - reflected.

## 5. Open

- Witherings' 1635 words are as quoted in Wikipedia "Thomas Witherings" (author's check), with the opening ellipsis.
- Montgomery Blair's life dates (1813-1883) not re-checked today (standard).
