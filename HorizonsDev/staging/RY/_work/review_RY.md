# Review of batch RY (the Street) - r11-rev-t4, 2026-11-28, on the FINAL plan

All changes through `_work/gen_ry.py` (one check relaxed in `_work/verify_ry.py`); no Type or art id renamed (IB names
RY buildings by Type - untouched).

## 1. Rebuild and re-check

| check | before (staged 05:07) | after |
|---|---|---|
| `validate_r11.py staging\RY` | ERRORS 11 (eight prices off the plan's cost columns, three R9-C1 space prices), WARNINGS 1 (BH exception) | ERRORS 0, WARNINGS 7 (the accepted BH exception + six R11-F4 lines for WN's builds on the Candangos, accepted by decision 15 as for UD / UE) |
| `names_r11.py --batch RY` | 0 clashes | 0 clashes |
| `verify_ry.py` | (provisional) | ERRORS 0, WARNINGS 0 |
| generator | provisional rows | no PROVISIONAL line; all seven technologies placed, none dropped |

Technologies (new grid): Planned Towns 59 (Medieval), Boulevard Planning 90 and Garden Cities 91 (Industrial, swapped
by the architect into historical order), New Towns 117 (Atomic), Slum Upgrading 137 (Information), Arcology Theory
148 (Nanotech), Space Settlement Design 165 (Transhuman - moved from Nanotech; no text names its era).

Layout arrows / tree claims removed: "a tool of Colonialism" (not a neighbour), "the Public Parks of the tree ...
grew into Building Codes", "New Urbanism took up again" (now "the new urbanists of the 1980s"), "one of the Megacities
of the tree", "every Megacity of the south", "the step from Megacities toward Organic Cities ... Colony Arcology",
"Spin Gravity gives ... with it come Deep Space Colonies and the Colony Arcology". Strategy texts no longer end on
"; it leads to <technology>".

## 2. Rulings

- Locator DROPPED (record kept in the generator, not emitted); its merge file `zDepend_Horizons_RY_CIV4UnitInfos.xml`
  is removed by the generator (its only edge Settler -> Locator went with it). The thread stays at one unit
  (verify_ry: units 1-3).
- Candangos: WN's six land builds added (the clone carries BUILD_FARM; same list as UD / UE). 8-column rule: New Towns
  117 -> Robotic Work Crew 131 = 14 columns. Price: the column-median rule gave 1700 (twice the clone, near the Robotic
  Work Crew's 2000) -> 1020 = Modern Era Worker 848 x 1.2 for its 1.2 x work rate. Diff vs clone: Builds, Capture,
  texts, PrereqTech, Type, mesh group 0 art, UnitUpgrades (= the clone's own target), iCost, iWorkRate.
- Habitat Planning Office keeps iHappinessPercentPerPopulation 2 (round 9's BH exception; validator WARN accepted).
  Its Bernal Sphere gate (143) is open before Arcology Theory (148) and Space Settlement Design (165).
- Re-homes: `rehome_check_r11.py` says SAFE for all three, but the acceptance rule on the new grid refuses them:
  Garden City New Urbanism 110 -> Garden Cities 91 = 19 columns earlier (limit -15); Arcosanti 123 -> Arcology Theory
  148 = +25 and Kalpana One 143 -> Space Settlement Design 165 = +22 (no live wonder more than 9 columns later).
  `rehome_RY.tsv` is now empty (header only); the refusals are recorded in the generator (`REFUSED_REHOME`).
- Capstone `BUILDING_HZ_CAPSTONE_STREET` (Garden Cities, 3rd of 7): target 1.5 x 1740 x 5.63 / 1000 = 14.7; now 15.0
  (every Bastide Square +1 gold, every Grand Boulevard and Cottage Estate +1 culture, two Engineer slots; was 39.5 with
  own commerce, Great Engineer points, education); `bForceNoPrereqScaling 1` after PrereqAmountBuildings as round 8's
  CAPSTONE_BELL. Name kept: "Town Planning Institute" is the historical name of a body that today exists only as the
  Royal Town Planning Institute (renamed 1971).
- World Wonders vs core median: Monpazier 9.13 / 6.71 = 1.36, Ringstrasse 6.60 / 5.63 = 1.17, Pilot Plan of Brasilia
  5.92 / 5.24 = 1.13, Metrocable of Medellin 4.65 / 3.49 = 1.33. Empire-wide lines are only GlobalBuildingExtraCommerces
  on the thread's own buildings; Metrocable's +1 trade route and Brasilia's +10 percent production are local.

## 3-4. Facts and quotations (my own page fetches; the only saved report touching RY, fetch_048, was for IB)

- Costa quotation: VERIFIED in Portuguese on pt.wikipedia "Plano Piloto de Brasilia" (item 1 of the Relatorio) - source
  line updated; the English rendering is the author's and faithful.
- Soleri: the book title, marked HONEST EPIGRAPH in `techs_RY.tsv` (accepted by decision 10).
- Becontree 1921-1935, largest public housing estate (Wikipedia) OK; Tudor Walters Report October 1918 with Unwin a
  member OK; Unwin's 1912 pamphlet OK, "twelve houses to the acre" NOT found -> "argued that fewer houses to the acre
  cost a town nothing". Brasilia: 1891 constitution, 1957 contest won by Costa, 21 April 1960, UNESCO 1987 OK; "March
  1957" not found -> "in 1957". Candangos: Cidade Livre founded 19 Dec 1956 for the workers, later Nucleo Bandeirante
  (pt.wikipedia), Giorgi's Os Candangos 1959 OK. Kampung Improvement Programme: Aga Khan Award cycle 1978-1980, 1969
  (akdn.org) OK. Orangi: Wikipedia says the 1980s and spells Akhter -> "In the 1980s Akhter Hameed Khan began".
  Favela-Bairro: Wikipedia "launched in 1993" vs the text's 1994 -> "in the 1990s". Turner, Peru 1957-65, Housing by
  People 1976 OK. Monpazier: Wikipedia 1285, the author's sources 1284 -> "in the 1280s", founding by pareage of
  Edward I and the lord of Biron (Jean de Grailly and the 7 January date removed). Metrocable: Line K 7 August 2004,
  "upwards of 2.5 hours" before, first cable car for daily public transport OK; "about 2 km, four stations, ten
  minutes" and "Spain Library Park of 2007" not found -> removed or worded without the figures.

## 5-7. Text rules, engine sense, art

ASCII, no percent sign, word windows (verify_ry). Kept names: "Metrocable of Medellin" (a public transit line, named as
the structure), "Development Corporation" (a generic kind of body), "Town Planning Institute" (historical name).
XML read against neighbours: capstone tag order as CU's BELL; space buildings at cost_col 108 / 122 under the R9
caps (Nanotech lines, stricter than Transhuman's for the Planning Office); big-city gates are the one-time
ConstructCondition form. Art briefs: one-line shape / material / colour each; the eight ordinary buildings differ in
silhouette; the Locator's art row went with it.

## Open

- None for RY. KZ (catalogue) must be regenerated in the integration pass (the Locator and old capstone effects).
