# Review of batch NR "the Reef" (reviewer r14-rev-t1, 2026-12-05)

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_nr.py` | 13 buildings, 55 text entries, 20 art rows | same |
| `names_r14.py --batch NR` | 0 clashes | 0 clashes |
| `validate_r14.py` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_nr.py` | 0 problems | 0 problems |

## 2. Against the plan

- All 13 plan rows present; Oyster Hatchery Reef -> Oyster Spat Hatchery (same Type family, claimed), Harris Creek on the
  live `TECH_MARINE_ARCHITECTURE` (one wonder per technology; Information, enabled, not bGlobal; its arrow from Megacities
  now runs through Reef Restoration, so it still comes after the thread's first tech) - accepted by decision 16.
- The plan's Coral Cryobank -> Lunar Cell Vault replacement is dropped, rightly: `ReplacementBuildings` acts within one
  city and the vault stands only in a Moon city. Breeding Station "reefs survive warm epochs" has no tag; told in text.
- Technologies: the four NR rows of `plan\techs_r14.tsv` (140, 166, 173, 181) = the generator's set; texts only.

## 3. Food effects converted (judged)

| plan | substitute | verdict |
|---|---|---|
| Coral Nursery "+food and +commerce from coast and ocean plots" | +1 commerce on the three coast terrains (`TerrainYieldChanges`), +1 health, tourism 3 | good: keeps the plot-yield shape without food |
| Oyster hatchery "+food, cleaner water" | +2 health, +2 gold, water pollution -15 | good |
| Seagrass Seed Station "+food from coast" | +1 health, +3 research, water pollution -10 | acceptable (a research station) |
| Artificial Reef Yard "+fishing yield" | +2 production, +3 gold, tourism 3 | acceptable; a coast-commerce line would be closer but would make three buildings alike |
| Alkalinity Works "-global warming, +food from ocean" | air pollution -30, +4 production, +4 gold, +2 health | acceptable: no warming tag; air pollution is the nearest property |
| Fleet Base "-pollution percent" | water pollution -30 | good (no percent tag) |
| Mangrove "less storm damage" | `PROPERTY_HZ_PREPAREDNESS` +6 (live amounts 2-10) | good |
| Breeding Station (warm epochs) | +2 commerce on coast terrains, +8 research, +2 health | good |

## 4. Facts (pages fetched by the reviewer, 2026-12-05)

- Quotes verbatim: Darwin, Voyage of the Beagle ch. XX (Gutenberg 944, "how utterly insignificant are the greatest of
  these, when compared to these mountains of stone accumulated by the agency of various minute and tender animals!");
  Revelle and Suess 1957 (as quoted in W "Roger Revelle"); Genesis 6:19 KJV (Gutenberg 10); Darwin, Origin (Gutenberg
  1228, "man can and does select the variations given to him by nature, and thus accumulate them in any desired manner").
  **Fixed:** that last sentence stands in chapter XIV "Recapitulation and Conclusion", not chapter IV - source line corrected.
- Crossref: Rinkevich 1995, Restoration Ecology 3(4) 241-251 ("gardening coral reefs"); Kheshgi 1995, Energy 20(9)
  915-922; van Oppen et al., PNAS, published 2 February 2015 (abstract wording "acceleration of naturally occurring
  processes ... (human)-assisted evolution ... public dialogue on the risks and benefits"); BioScience 74(8), online
  31 July 2024 (passive lunar biorepository, near -196 C, polar sites, starry goby fibroblasts, ISS, decades-long programme).
- W "Coral reef restoration" (micro-fragmentation 2006; spawning at the same time of evening on lunar cycles; hybrid larvae;
  36 C, about 10 C above typical), W "Ocean acidification" (422 ppm 2024, 280 pre-industrial, limestone / brucite / olivine,
  quicklime, IPCC AR6 20-50 USD per t CO2), vims.edu 2020 eelgrass story (1930s disease and hurricane, 1999, 70 million
  seeds, 4 lagoons, almost 9,000 acres, largest between North Carolina and Long Island Sound, carbon and nitrogen not a goal
  at the start), dnr.maryland.gov Harris Creek (2011 start, 2015 initial phase, 348 acres, 90 reefs, fully restored per
  Oyster Metrics), chesapeakebay.net 7 October 2015 (over two billion oysters, one of the largest in the world, first of ten
  tributaries, Horn Point hatchery), W "Harris Creek (Maryland)" (42,536 tons of Florida fossil shell in 2013, cites the
  Baltimore Sun), nationalzoo.si.edu release of 27 December 2011 (partners, two weeks at the end of November, two species,
  Dubbo, larvae from thawed sperm settle, 1,000 years), W "Australian Institute of Marine Science" (1972, Cape Ferguson,
  50 km from Townsville), W "Hermite (crater)" (LRO 2009, 26 K, coldest recorded), W "Mangrove restoration" (30 N - 37 S,
  tides 1-4 m, about 120 countries, at least 35 percent lost, 1-2 percent a year), W "Artificial reef" / "Osborne Reef"
  (17th-century Japan kelp, 1830s logs, 1972 tyre reef, storms).

Changed:
- Harris Creek pedia: "In 2011 it became the first tributary in a plan to restore ten" -> "Large-scale restoration began
  there in 2011, the first of ten tributaries of the bay to be restored" (the two sources' wording); grammar "the one of
  the largest" -> "one of the largest".
- Mangrove pedia: "store more carbon than most coastal habitats" (no fetched source) -> "take up and store carbon".

## 5. Text rules

ASCII, no percent sign, no ':' in Descriptions; no living scientist named (institutions only); Genesis quoted with its
reference; proposals named as such (OAE, assisted evolution, lunar biorepository, full-scale works).

## 6. Engine sense and balance

- Neighbours: Information REG at 2745 (+2 health +2 gold, +3 research +1 health, +2 prod +3 gold) beside live Atomic /
  Information buildings of 1685-1845 with +3-5 yields; Transhuman 6405-7805 (+4 prod +4 gold +2 health; +4 gold +8
  research; +12 research + Scientist) beside Photonic Uplink Array (+10 gold +15 research), Nano Reclamation Yard;
  Lunar Cell Vault (10555, +12 research +8 culture) beside round 11's Cold Trap Cryostore (2985, +5 prod +8 gold +4
  research) - not stronger.
- Space: the vault is `MAPCATEGORY_LUNAR`, `iHurryCostModifier` 10000, cost ratings 1/1/1/1, gate Lunar Base as the
  Cold Trap Cryostore; no food; R11-SPACE clean.
- Chains: Coral Nursery -> Coral Breeding Station (`ReplacementBuildings`), the station's `PrereqOrBuildings` lists the
  Nursery and the Artificial Reef Yard. Live gates Cryobank (Earth, Cryopreservation) and Lunar Base: not replaced.
- Capstone: 2 Oyster Spat Hatcheries + 2 Seagrass Seed Stations (never replaced), `bForceNoPrereqScaling`, value 128.9 vs
  rule 128.8. Wonders 75.6 / 57.5 (1.31 x) and 67.6 / 60.0 (1.13 x). Coastal gate `bWater` as live harbours.

## 7. Art

20 rows, all with shape / material / setting. Changed the Reef Restoration tech icon (a gloved hand pressing a coral
fragment onto bare rock) so it no longer repeats the Coral Nursery's "coral on a white frame" silhouette.

## Open

Nothing for the coordinator.

## Later (decisions 19, 22, 23, 25 read after the first pass)

- Decision 19: no living person named in NR texts (Darwin, Revelle, Suess dead; papers named by journal and year).
- Decision 22: food may now return where it was the thing's whole point. Judged: the oyster hatchery and Harris Creek
  are restoration works (a sanctuary is closed to harvest), the Reef Yard and Nursery serve reefs and visitors - the
  substitutes stand, no food restored.
- Capstone: counting-copies ratio 0.59 (decision 25 bar) - left for the one capstone pass (decision 23).
