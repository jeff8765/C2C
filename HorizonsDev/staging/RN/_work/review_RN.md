# Review of batch RN (the Net) - r11-rev-t4, 2026-11-28, on the FINAL plan

All changes through `_work/gen_rn.py` (the capstone rule in `_work/verify_rn.py` aligned with the other reviews); no
Type or art id renamed.

## 1. Rebuild and re-check

| check | before (staged 06:38) | after |
|---|---|---|
| `validate_r11.py staging\RN` | ERRORS 7 (five prices off the plan's cost columns, two R9-C1 space prices), WARNINGS 0 | ERRORS 0, WARNINGS 2 (R11-F4: WN's Breakwater build on the two craft, accepted by decision 15) |
| `names_r11.py --batch RN` | 0 clashes | 0 clashes |
| `verify_rn.py` | - | 0 problems (unit windows, role scans, values) |
| generator | | plan source: plan, no PROVISIONAL line, none dropped |

Technologies (new grid): Fish Salting 33 (Ancient, moved from Classical), Herring Fishery 58 and Salt Cod Trade 59
(Medieval; Salt Cod moved from Renaissance), Fish Hatcheries 93 and Fisheries Science 94 (Industrial; the architect's
cell swap puts the hatcheries first - Fish Hatcheries now prices at cost column 70), Fisheries Management 116 (Atomic),
Habitat Aquaculture 166 (Transhuman). No text names an era or claims a layout arrow; the Strategy texts are written per
technology and never end on "leads to".

## 2. Rulings

- Capstone `BUILDING_HZ_CAPSTONE_NET` (Fish Hatcheries): COASTAL now (`bWater`, decision 19 - its tradition is for
  ships and work boats, NA row NET); `bForceNoPrereqScaling 1` after PrereqAmountBuildings as round 8's
  CAPSTONE_BELL; trimmed: target 1.5 x 1740 x 5.63 / 1000 = 14.7, now 14.4 = 0.98 (capstone_plan.py accepts 0.97;
  was 22.8): every Fish-Salting Vats +1 gold, Herring Packing House +1 research, Flake Yard +1 culture; Great
  Scientist points and education removed. NOTE: the author's verify_rn counted the prerequisite ordinary buildings
  into the investment (target 32.6); I aligned it with capstone_plan.py and the other round-11 reviews (RM RP RU RW
  LA RL RY: own iCost; prerequisite WONDERS only would be added). RT's review counted the ordinary prerequisites -
  the coordinator may want one reading for all.
- He'eia Fishpond: after the cell swap it priced at Industrial (5220) and was 0.59 x the core median -> +1 health in
  every city of the continent (`iAreaHealth`, as Baelo Claudia) -> 6.19 / 5.63 = 1.10. Other wonders: Baelo Claudia
  15.7 / 12.45 = 1.26, Scania Market 8.03 / 6.71 = 1.20, Red Bay 7.63 / 6.71 = 1.14. Foreign-trade percent and trade
  routes are local.
- WN's sea builds (decision 15): the Breakwater (Artificial Harbors, 45) added to the Gaditan Hippos (33-49) and the
  Steam Trawler (94-128); the Hydrophone Array NOT added - its technology is now WN's fallback Language Models (137),
  after both craft are obsolete (Rudder 49, Machine Learning 128). (UR's reviewer added both to its boats.)
- Food: only the Fisheries Quota Board adds food, in the live Fishmonger's BonusYieldChanges form - unchanged; the
  orbital buildings have none.
- Units, 8-column rule: Gaditan Hippos 33 -> Workboat (Middle Ages) 49 = 16 columns; Steam Trawler 94 -> Constructor
  Ship 128 = 34; role scans clean, merge edges keep the live targets.
- Re-homes: Herring Buss Mercantilism 66 -> Herring Fishery 58 (d = -8), `rehome_check_r11` SAFE-EARLIER - ACCEPTED.
  Lunar Fish Farm REFUSED: Habitat Aquaculture is at 166, not 150 or earlier (d = +25); removed from `rehome_RN.tsv`.

## 3-4. Facts and quotations

Saved reports (fetch_024, fetch_032) were already used by the author for Baelo Claudia, Scania, Red Bay and He'eia -
their corrections and NOT FOUNDs are in the texts (checked line by line: founding at the end of the 2nd c. BC, no
"vitten", no disputed Red Bay start year, He'eia 1200s-1400s / 2.1 km / 36 ha / since 2001). The three single-source
facts of the ruling, re-checked by my own fetches: the 1952 Santiago Declaration could not be found -> replaced by
what Wikipedia "Exclusive economic zone" prints: Chile (23 June 1947) and then Peru (1 August 1947) claimed 200-mile
zones; Baranov's year 1918 not found -> "soon after" (GP note without the year); England's fish days of 1563 not
found -> "the long voyages to the cod grounds were valued as a nursery of seamen for the navy". Also removed: the
Khorsabad horse-prow relief (memory; the Dur-Sharrukin page has no such relief). Confirmed: BIOS-3 at Krasnoyarsk,
begun 1965, Chlorella recycling the air ("from the 1960s"). Quotations: Pliny, Shakespeare, Soncino, Thoreau,
Huxley, UNCLOS art. 61(2) (an honest epigraph from a primary document), Tsiolkovsky - as the author's factcheck reads
them; not re-fetched (all marked read on 2026-11-28 with their pages).

## 5-7. Text rules, engine sense, art

ASCII, no percent sign, word windows (verify_rn). Names: no brands; "Commission of Fish and Fisheries" is the
historical name of a body that no longer exists (Bureau of Fisheries from 1903). XML: capstone tag order matches the
installed BELL (bWater is a gate before PrereqAmountBuildings, as live coastal wonders put it); orbital buildings at
cost_col 122 within the Transhuman caps (no food, one percent modifier at most - none here). Art briefs one line each;
the eight ordinary buildings differ in silhouette.

## Open

- Coordinator: one reading of the capstone investment (own cost vs. own + ordinary prerequisites) across the threads.
