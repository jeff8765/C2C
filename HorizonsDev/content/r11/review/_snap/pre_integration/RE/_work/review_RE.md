# Review of batch RE (the Feast) - r11-rev-t4, 2026-11-28, on the FINAL plan

All changes through `_work/gen_re.py` (the capstone rule in `_work/verify_re.py` aligned with the other reviews, and a
1.6 x ceiling check added for World Wonders); no Type or art id renamed. The thread has no unit (allowed, decision 10).

## 1. Rebuild and re-check

| check | before (staged 06:27) | after |
|---|---|---|
| `validate_r11.py staging\RE` | ERRORS 6 (four prices off the plan's cost columns, two R9-C1 space prices), WARNINGS 1 | ERRORS 0, WARNINGS 1 (the Habitat Festival Hall's per-citizen happiness, accepted: round 9's BH exception, decision 10) |
| `names_r11.py --batch RE` | 0 clashes | 0 clashes |
| `verify_re.py` | - | 0 problems |
| generator | | plan source: plan; no PROVISIONAL line; seven technologies placed, none dropped |

Technologies (new grid): New Year Festivals 34 (Ancient), Civic Festivals 44 (Classical), Carnival Season 57
(Medieval), Pleasure Gardens 75 (Renaissance), World Exhibitions 87 (Industrial), Mega-Events 117 (Atomic), Station
Festivals 165 (Transhuman). No era moved; no text names an era or claims a layout arrow; the Strategy texts are
written per technology (no "leads to").

## 2. Rulings

- Re-homes (final plan, new-grid d): all four ACCEPTED - Theatre of Dionysus Drama 43 -> Civic Festivals 44 (SAFE-LATER,
  +1, a live wonder within 9), Festival Democracy 38 -> 44 (SAFE-LATER, +6), Crystal Palace Imperialism 85 -> World
  Exhibitions 87 (SAFE-LATER, +2), World's Columbian Exposition Package Tours 89 -> 87 (SAFE-EARLIER, -2); together
  nothing waits longer.
- Capstone `BUILDING_HZ_CAPSTONE_FEAST` "Compagnie della Calza" (Carnival Season): "already meets its target" was
  measured by the author against own cost + prerequisites (investment 2480, value 30.2 against 25.0). On the rule as
  capstone_plan.py and the other reviews apply it (own iCost 760: 1.5 x 760 x 6.71 / 1000 = 7.65) it was 3.9 x ->
  trimmed to 7.9 (every Akitu House and Theoric Fund +1 culture, tourism 5; the player-wide +1 happiness on every
  Theoric Fund, own culture and Great Artist points removed). `bForceNoPrereqScaling 1` after PrereqAmountBuildings
  as round 8's CAPSTONE_BELL. The Compagnie no longer exist (historical name).
- Habitat Festival Hall keeps iHappinessPercentPerPopulation 2 under the BH exception (with its one-time gate of more
  than 100 citizens).
- World Wonders vs core median: Avenue of Sphinxes 14.1 / 12.45 = 1.13, Vauxhall Gardens 7.67 -> 6.12 / 4.07 = 1.50
  (was 1.88: own +1 happiness removed, Great Artist points 2 -> 1), Royal Exhibition Building 8.69 / 5.63 = 1.55,
  Tower of the Sun 6.41 / 5.24 = 1.22. Empire-wide lines: the three "every <thread building> +1 happiness" lines
  (BuildingHappinessChanges) reach only cities that build the thread's own buildings - kept; the Avenue's +1
  happiness on its continent (iAreaHappiness) is the Ancient wonder's one area line. No trade route in every city.

## 3-4. Facts and quotations (saved report fetch_022 + my own page fetches)

- Pepys, 28 May 1667: VERIFIED verbatim on en.wikisource "Diary of Samuel Pepys/1667/May" - the quotation now runs to
  "is mighty divertising". Scott, Midwinter 1911: VERIFIED verbatim on en.wikisource "Scott's Last Expedition/Volume
  1/Chapter 11". Prince Albert: en.wikiquote cites the "most wonderful transition" passage to the Mansion House
  speech of 21 March 1850 (The Principal Speeches and Addresses, 1862, pp. 109-110) - occasion confirmed. Source lines
  in `techs_RE.tsv` updated.
- fetch_022's findings are in the texts (Akitu slap "to induce humility", Opet 11 / 24 / 27 days, Vauxhall from 1728 and
  the 1749 "audience of 12,000" as "a reported twelve thousand", Great Exhibition dates and six million, Tower of the
  Sun's faces and 2018 reopening).
- The author's memory list, re-checked: Abbey of Misrule - Scotland's Abbot of Unreason confirmed; the Conards of
  Rouen, the Mere Folle of Dijon, Natalie Zemon Davis's 1971 essay and the Scottish act of 1555 NOT found -> the pedia
  rewritten without them. Compagnie della Calza - it.wikipedia: Accesi and Sempiterni, Aretino's La Talanta for the
  Sempiterni in 1542 with Vasari's scenery, a wooden theatre by Palladio for a company "not named" (recent sources say
  the Accesi) -> the text names no company and no year for Palladio's theatre; "Immortali" and "prepared the way for
  the public opera houses" removed. Sennacherib's Akitu house: built outside the walls of Ashur (Wikipedia: 683 BC)
  confirmed; "planted with a garden" removed. Theoric fund (Eubulus about 350 BC; Demosthenes and the war money)
  confirmed. Royal Exhibition Building dome after Florence cathedral, Tower of the Sun through the Big Roof with the
  Tree of Life inside, Expo 67's islands (built partly from the metro's spoil), Tokyo's expressways for 1964, the Prater
  opened by Joseph II in 1766, Tivoli 1843, Hayman's supper-box paintings and Roubiliac's Handel (1738, for Tyers) -
  all confirmed. Changed: Vauxhall's lamps "lit all at once" -> "lit at night by thousands of lamps" (as the page);
  France's national exhibitions "from 1798" (its page did not load) -> "from the end of the eighteenth century".
- Festivals of living faiths are told with respect: the Kumbh Mela from its own tradition and UNESCO's listing; Nowruz
  as a living festival.

## 5-7. Text rules, engine sense, art

ASCII, word windows, Strategy without digits (verify_re). Earth buildings sit in the live happiness range of their
columns (the generator names each building's neighbours). Orbital buildings at cost_col 122 under the Transhuman caps.
Art briefs one line each; the nine ordinary buildings differ in silhouette.

## Open

- Coordinator: one reading of the capstone investment across the threads (RT counted the ordinary prerequisites).
