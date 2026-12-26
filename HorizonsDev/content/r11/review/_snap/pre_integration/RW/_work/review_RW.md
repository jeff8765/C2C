# Review of batch RW "the Sword" (round 11) - reviewer r11-rev-t1, 2026-11-28

Plan: FINAL (`TECH_PLAN_R11.final`; RW rows unchanged by the last swap pass). Generator re-run on the final plan; no
PROVISIONAL line. Backup of the batch as handed back: scratchpad zip (not kept in the batch).

| check | before | after |
|---|---|---|
| `validate_r11.py staging\RW` | ERRORS 13, WARNINGS 4 (Operational Art unknown x3, 10 prices, 4 orphan text keys) | **ERRORS 0, WARNINGS 0** |
| `names_r11.py --batch RW` | - | 0 clashes |
| `_work\verify_rw.py` | (failed on the plan) | **ERRORS 0, WARNINGS 0** |

## What changed (all through `_work\gen_rw.py`; `verify_rw.py` taught the new rules)

1. **Operational Art dropped** (DECISIONS_R11 18). `MUST` now takes only plan rows once the plan is final; the
   technology's four texts and its `techs_RW.tsv` row are gone (its TECHS entry is kept in the generator as a
   record, deleted at run time). Army Group Headquarters and the Frunze Military Academy moved to **General Staff**
   (Industrial, x91): the thread has no other Atomic technology, and General Staff is an honest home - army groups
   are a First World War institution, and the Frunze academy was founded in 1918 as the Red Army's Academy of the
   General Staff. General Staff now holds one World Wonder (Frunze) besides the capstone; one wonder per technology
   holds. Its strategy text names the two.
2. **Units: all three dropped** under the general 8-column rule on the final grid (`grid_after.tsv`; my scan
   adapts `staging\UC\_work\role_scan_uc.py`):
   Condottieri Free Companies x58 -> Cuirassier x63 = 5 (no honest earlier technology); Line Infantry - Military
   Drill landed at x68 (>= 66), so per ruling it went to Flintlock x66 -> Rifleman x71 = 5: "if that also fails,
   drop it"; Mechanized Corps - its technology was dropped; on General Staff + Armored Vehicles it opens at x99 ->
   M60 x106 = 7, and tanks cannot honestly come before x99. The UM formations (White Company, Catalan Company) keep
   the mercenary theme. The generator keeps the three as `DROPPED_UNITS`, writes no unit files and deletes the stale
   ones (`Horizons_RW_CIV4UnitInfos.xml`, `..._ArtDefines_Unit.xml`, `diff_RW.txt`). Military Drill's `iPower:10`
   went with its unit (verify rule: iPower only with a military unit). `ID`'s civic rename "Condotta" (made because
   the unit held "Condottieri") is harmless and stays.
3. **Capstone Kriegsakademie** trimmed to the capstone rule exactly: value 39.4 -> **14.7** against 1.5 x 1740 x 5.63
   / 1000 = 14.7 (Industrial). Kept: +1 research on every Drill Ground and every Kriegsspiel Room
   (`GlobalBuildingExtraCommerces`), +3 experience, +25 percent Great General rate (unvalued), the tradition. Gone:
   own commerce, Great General points, education. `bForceNoPrereqScaling` 1 right after `PrereqAmountBuildings`, as
   round 8's installed `BUILDING_HZ_CAPSTONE_BELL` (Horizons_CU); engine reads it in `CvPlayer.cpp` 7441. verify now
   errors outside -3 / +5 percent of the target and without the tag.
4. **No "it leads to <technology>"** in any technology strategy (the suffix built from `required_by` is gone).
   Pedia endings that claimed an order the plan contradicts were rewritten: Network-Centric Warfare ("led to
   military robots" - Military Robotics is x134, before it) and Spacepower Doctrine ("planetary defence ... grew out
   of this thinking" - Planetary Defenses is x161, before it).
5. **Spacepower Doctrine moved to Transhuman** by the plan (price 3805 -> 7205): Orbital Command production 4 -> 6,
   research 6 -> 10, espionage 10 -> 14; Orbital Tactics School research 15 -> 20, culture 5 -> 8, espionage 6 -> 8.
   Both far under the Transhuman caps (commerce 24 / 36 of 60, production 6 of 15, h+h 0 / 1 of 5, one slot, no
   percent, no food); verify knows the Transhuman caps now.
6. Texts: "preserve its oldest known copy" -> "preserve an early copy of it" (Yinqueshan); "did the killing" -> "did
   the shooting" (museum tone); Hawkwood's great-person note "from 1363 or 1364" as the text.
7. Re-home Sun Tzu's Art of War -> Military Treatises: `rehome_check_r11.py` on the final plan **SAFE-LATER**
   (column 33 -> 40, +7, within 9 for a live wonder; nothing stranded). Accepted per DECISIONS_R11 10; the row's
   reason is updated.

## Values (verify_rw, wonder_rebalance model, per 1,000 hammers / era median)

Campus Martius 8.36 / 7.97 (1.05 x), Gattamelata 7.02 / 6.71 (1.05), Duytsche Mathematique 5.58 / 4.07 (1.37),
Frunze Military Academy 6.86 / 5.63 (1.22) - all between 1 and 1.6. **Strong empire-wide effect:** Frunze's +1
experience in every city (`iGlobalExperience` 1). Live precedents: Brandenburg Gate (Military Tradition,
Renaissance, 1) and The Pentagon (Logistics, Atomic, 2); the Industrial era lies between them, so it stays global.

## Quotations (step 4)

- Sun Tzu I.18 "All warfare is based on deception." - verbatim, classics.mit.edu (Giles) - fetch_067 item 2.
- Machiavelli XII, both lines - verbatim, marxists.org (the Marriott text; the page names no translator) - fetch_067.
- Vegetius I opening (Clarke 1767) - verbatim, Wikiquote with Clarke named - fetch_067.
- **Moltke** - the wording was a repaired one; now the wording Quote Investigator prints ("...beyond the first
  encounter with the main enemy forces"), source line names Ueber Strategie (1871), Militaerische Werke (1900) and QI.
- **Cebrowski / Garstka** - usni.org refuses bots (403); I read the article in the Wayback snapshot of 2026-09-17
  (Proceedings Volume 124/1/1,139, January 1998). The "wealth" line is NOT the opening sentence; it is the end of a
  sentence of the first section. The quote is now that sentence verbatim ("We can gain some insight through the
  general observation that nations make war the same way they make wealth."), source line corrected. The January
  1998 date in the pedia is confirmed.
- Outer Space Treaty Art. IV - primary document, kept.
- Svechin's line went with Operational Art.

## Facts (step 3)

The fetch reports for the Sword (fetch_043, 049, 052, 067) agree with the texts: White Company into Italy 1361,
Sforza and Milan 1450, Moltke chief of staff from 1857, NCW in Proceedings 1998. Spot-checked from the author's list
without a contradiction: Courtrai / Bannockburn / Laupen / Sempach / Cerignola dates, Frunze dates, Kriegsschule
1810. Nothing in the texts calls its own technology by an era name (scan for era words: "medieval war" on Free
Companies, which the plan files under Medieval).

## Engine sense, art

Capstone XML read against `BUILDING_HZ_CAPSTONE_BELL` (installed): same shape. All Earth military buildings gate
on the live Barracks / Garrison / Military Base OR chain; WWs on a thread building in the city (construction-only).
Art: 26 rows, every brief says shape / material / setting; the two map buildings of General Staff differ (table with
blocks vs wall map with a telephone), the two orbital ones too (ring module vs console window). No worker unit, so
no WN builds (DECISIONS_R11 15).

## Open

- `PROMOTION_HZ_TRADITION_SWORD` is staged by NA (the validator knows it; `USE_TRADITION` stays True).
- IC (Doctrine) pairings with RW buildings are the civics reviewer's; every RW building Type is unchanged.
