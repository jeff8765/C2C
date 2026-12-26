ACCEPTED (after fixes, 2026-11-15 00:33) - the FIX is applied: Siege Miners and Sappers iBombardRate 18 (help texts reworded); note 4 also taken (Grain Barge food 204); hz_validate 0 / 0, validate_r8 0 / 0, verify_mb 0 errors / 2 intended warnings

# Review of batch MB (fourteen units, Medieval and Renaissance)

Reviewer: r8-rev-units. Read: `notes_MB.md`, `_work\gen_mb.py` (table), `_work\diff_mb.txt` (spot), all staged XML,
every text. Checker: `content\r8\review\_work\r8-rev-units\units_check.py` (output `out_MB.txt`), plus a scan of every
live unit's `iBombardRate`, `iCityAttack` and `iBaseFoodChange` by column.

Runs: `hz_validate` 0 / 0; `validate_r8` 0 / 0; `verify_mb` 0 errors / 2 intended warnings (lines that end);
`names_r8 --batch MB` 0 clashes; my checker: 3 "only human-only UnitAIs" (Grain Barge, Mule Train, Conestoga Wagon) -
declared human-only in the notes, as their live peers are; nothing else.

## Findings

1. **FIX - bombard rates of Siege Miners (24) and Sappers (28) are above every live unit up to x80.**
   `Horizons_MB_CIV4UnitInfos.xml`, `UNIT_HZ_SIEGE_MINERS` (x45) and `UNIT_HZ_SAPPERS` (x62). Live `iBombardRate`
   from x44 to x80: Trebuchet 16 (x44), Bombard 10, Falconet / Culverin 10, Great Bombard 14, Heavy Cannon 12, Mortar
   14, Light Artillery 14, Artillery 16 (x80); nothing exceeds 20 before the battleships of x81. At 24 / 28 two Sappers
   strip more than half a city's defence in one turn - the strongest wall-breaker of the game for 35 columns, and the
   AI values bombard for ATTACK_CITY. Their real edge is already in the kit (Sappers +75 city attack, Siege Miners
   ignore building defence). **Do:** `iBombardRate` 18 for both (one notch above the Trebuchet / Artillery
   reference), or lower; adjust the help / notes numbers.
2. **NOTE - engine.** All 14 carry `MAPCATEGORY_EARTH`, `FormationType`, their own group-0 art define, live enabled
   technologies, DefaultUnitAI inside UnitAIs. The 10 merge entries hold `Type` + `UnitUpgrades` + `FormationType`
   (DEFAULT); none of the ten live units has a lost tag (re-checked against core and every loaded module entry). The
   brief's Outrigger -> Longship edge is there.
3. **NOTE - hurry food on a sea unit (the author's open point).** `CvUnit::canHurryFood` (`CvUnit.cpp` 27777-27790)
   tests only: a non-zero food value, an own city on the plot, not one turn from growth - no domain test. A Grain
   Barge in an own coastal city can hurry food; whether the button shows is for the game test.
4. **NOTE - Grain Barge value.** 240 food for 240 hammers at x44, while the Food Train at the same column gives 204 for
   240 (Conestoga 380 / 450, Food Freight 594 / 660). About 18 percent better per hammer than its exact peer; human-only
   and coast-bound, so not a finding - 204-220 would match the line if you touch the table anyway.
5. **NOTE - Horse Artillery sub-combats** (author's open point): MOTILITY_RIDING / SPEED_FAST / MOUNT_HORSE are what the
   live Dragoon and horse units carry; under Size Matters only GROUP / SIZE / QUALITY combats scale (facts 9), and
   those are the Falconet's, unchanged. Equipment promotions keyed to MOUNT_HORSE would now reach it - fitting for a
   horse-drawn gun. No action.
6. **NOTE - play otherwise in line.** Hobelars 11 at x45 (Mounted Infantry 8 x35 -> Knight 14 x50, Dragoon 19 x59),
   Horse Artillery 17 with two moves (Falconet 15 x55, Light Artillery 30 x75), Survey Barque 12 weaker and dearer than
   the Privateer (17) but an explorer with cargo, workers at 240 / 280 / 320 work rate between the animal workers and
   the Industrial worker, Barber-Surgeon between Doctor and Surgeon.
7. **NOTE - facts.** Spot-checked well over a third: Grand Canal 604-609 and the Ming renovation 1411-1415 with 11,775
   barges; Hobelars 1296 / Edward I / 1346; Rochester 1215 (picks, the pig fat letter of 25 November, surrender
   30 November, the round tower); Worcester 3 September 1651 bridges over Severn and Teme, Parma's Scheldt bridge 1584,
   Eble at the Berezina; Barber-Surgeons 1540 / 1745, Pare's 1545 book; Drake and Le Testu April 1573; Gentleman's 1614
   estimate given as his; Frederick's horse artillery 1759; navvies' 250,000 and three deaths a mile; Maastricht 1673
   (d'Artagnan 25 June, surrender 30 June); Logan's "Conestogoe Waggon" 1717; Black Ball Line 1818; Endeavour (Whitby
   1764, Plymouth 26 August 1768, transit 3 June 1769, Australia 19 April 1770, Botany Bay ten days later, home July
   1771). Siege Miners and Sappers read as museum labels. No quotation. ASCII only.
8. **NOTE - cross-batch edges wanted** (to `unit_links.tsv` with my final list): MA Road Builders -> MB Assarters;
   MB Survey Barque, Grain Barge, Sappers, Pontoon Train -> MC units where MC has a fitting next step (see REVIEW_MC).
