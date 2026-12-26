# Review of batch RO (the Harbor) - r11-rev-t3, 2026-11-28, on the FINAL plan

All changes in `_work\gen_ro.py` and `_work\verify_ro.py`; staged files regenerated.

## 1. Rebuild and re-check

| check | before (author's staged files) | after |
|---|---|---|
| `validate_r11.py staging\RO` | ERRORS 10, WARNINGS 5 (Steam Dredging unknown, 8 prices on provisional columns) | ERRORS 0, WARNINGS 0 |
| `gen_ro.py` | PROVISIONAL lines | none (`MUST` keeps only plan rows once the marker exists) |
| `verify_ro.py` | ERRORS 9 | ERRORS 0, WARNINGS 0 |
| `names_r11.py --batch RO` | 0 | 0 |

Final plan (new grid): Artificial Harbors 45 (Classical), Enclosed Docks 75 (Renaissance), **Free Ports 95 (Industrial,
moved from Renaissance)**, Coastal Engineering 116 (Atomic), **Ocean Launch Platforms 118 (Atomic, moved from
Information)**, Lunar Landing Fields 151 (Nanotech).

**Steam Dredging dropped**: texts and `techs_RO.tsv` row gone; the Dredge Yard and the Steam Tug moved to Free Ports,
the thread's only Industrial technology. The Free Ports pedia gained two sentences on steam dredgers and tugs (and lost
Marseille 1669, not confirmed); its strategy names the four items. The dropped pedia's facts (Clyde, Suez dredgers)
went with it; the Bertha (Wikipedia "Dredging", built 1844 to Brunel's design) moved into the Dredge Yard pedia.

## 2. Rulings

- Re-homes (`rehome_check_r11.py`, final plan): **Delta Works** Civil Defense 111 -> Coastal Engineering 116,
  SAFE-LATER, d +5 (Coastal Engineering is at 116 >= 96): kept. **Free Port** Economics 71 -> Free Ports 95: d +24 for
  an ordinary building (limit +9): REFUSED. **Suez Canal**: its target was dropped; to Free Ports it is RISKY (strands
  BUILDING_HZ_LEGACY_CANALS): REFUSED. `rehome_RO.tsv` has one row.
- Capstone West India Docks (Enclosed Docks, 75): its prerequisite Bonded Warehouse now sits on Free Ports, 20 columns
  LATER, which would have held the capstone back to 95. Prerequisites are now 2 Wet Docks + 2 Harbor Moles (earlier,
  never obsolete); `GlobalBuildingExtraCommerces` +1 gold on each; +3 gold, crime -10, Great Merchant 2, tradition.
  Value 18.3 against the rule 1.5 x 4.07 x investment 2,880 = 17.6 (1.04 x; the author's version was about 2 x).
  `bForceNoPrereqScaling 1` as the installed round-8 Bell capstone (CU). Lost on the way: its own trade route and the
  +20 percent sea-unit production (needed to reach the rule).
- World Wonders on final prices: Cothon 1.15 x (Classical), Porto Mediceo 1.11 x (Industrial now), Afsluitdijk 1.35 x
  (Atomic). **San Marco Platform**: its technology moved to the ATOMIC era, so it fell to 0.88 x the Atomic median at
  its final price 10,110 -> research 20 -> 30, now 1.07 x. The checker now refuses a WW below 1.0 or above 1.6 x.
- Empire-wide lines: Afsluitdijk's +1 happiness in every Storm Surge Barrier has the live precedent of the Delta Works
  (Atomic, +1 in every levee / seawall). Trade routes and foreign-trade percent stay local (Cothon, Porto Mediceo).
- Units on the new grid: Revenue Cutter Enclosed Docks 75 -> its target Coast Guard Cutter (Coast Guard 99): 24
  columns. Steam Tug on Free Ports 95, no upgrade (no edge into UR's Destroyer Tender, as ruled). Neither is a work boat:
  no WN builds added (decision 15). The checker now measures the window on `grid_after.tsv`.

## 3-4. Facts and quotations (Wikipedia pages read by the reviewer 2026-11-28)

| item | result |
|---|---|
| Free Ports quote | the author's English translation REPLACED by the Italian as it.wikipedia "Leggi livornine" prints it (1593 livornina): "A tutti Voi Mercanti di qualsivoglia Nazione, Levantini, Ponentini, Spagnuoli, Portughesi, Grechi, Tedeschi, Italiani, Ebrei, Turchi, Mori, Armeni, Persiani." |
| Suez Canal Company motto | gone with Steam Dredging (never verified) |
| Afsluitdijk inscription | CONFIRMED on nl.wikipedia: "Een volk dat leeft bouwt aan zijn toekomst." (no comma; Hildo Krop's relief in Dudok's Vlieter monument); quote now the Dutch original with the English as a bracketed gloss |
| Conrad, Apollo 12 | ALSJ prints "Right down the middle of the road!!!" - restored as printed |
| Marseille free port 1669 | not on any page read: removed |
| Singapore, Hong Kong | Singapore founded as a free port (Raffles), Hong Kong "became an important free port": text now says exactly that |
| Pisa silting | Wikipedia: Pisa's port silted in the 13th century - "when" became "after ... had silted up" (both texts) |
| Livorno's Jewish community "among the most important in Europe" | not confirmed: now "grew large and governed itself through its own council" (council of sixty, 1693) |
| Tacca's captives 1622-1626 | Wikipedia "Livorno" has the commission in 1602 and other dates; years removed |
| Cothon: 220 ships, two Ionic columns per shed, admiral's view, 1970s excavations dating to the 2nd century BC | CONFIRMED (Wikipedia "Carthage Punic Ports", "Cothon"); "found the ship sheds" replaced by what the page says |
| San Marco "two former oil platforms" | the page counts three in the station: number removed; Formosa Bay in the splash -> off Malindi |
| Uhuru on Kenya's independence day | launch 12 December 1970 confirmed; Kenya's independence 12 December 1963 is standard - kept |
| booster on a barge 8 April 2016 | CONFIRMED (SpaceX CRS-8, drone ship in the Atlantic) |
| Charlotte Dundas | details confirmed; "the first useful steamship" -> "Towing was one of the first useful tasks found for the steamboat" (the page calls her the second successful steamboat) |
| Bertha 1844, Brunel | CONFIRMED (Wikipedia "Dredging") |
| Glasgow / Rotterdam / Hamburg as dredged ports | memory only: removed |
| Bonded warehouses 1733 / 1803 | CONFIRMED; "whisky is still matured in bond" kept (standard) |

Still memory (low risk, kept): Vitruvius on Puteoli ash; British customs cutters in the 18th century; great-people dates.

## 5-7. Text rules, engine, art

No era names, no "leads to" / "grew out of"; ASCII; "Sea Launch" avoided as a name. XML: every Earth building keeps
`bWater`; space buildings under the round-9 caps (Lunar pad LUNAR only, per the PH ruling). Art: the Steam Dredging tech
icon row went; 26 rows, briefs describe shape, material and setting; "Formosa Bay" fixed in San
Marco's splash.

## Open

- Coordinator: four World Wonders for six technologies (quota of the seven drafted ones; one per technology).
- The Delta Works re-home is a pack (CU) staged-line change for the re-home tool at integration.
