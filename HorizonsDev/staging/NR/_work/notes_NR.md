# Batch NR - "the Reef" (round 14, thread author r14-th9, 2026-12-05)

Generator `_work\gen_nr.py` (+ `emit_nr.py`, same writer as NL), own checks `_work\verify_nr.py`, art `_work\art_NR.tsv`,
technology texts `techs_NR.tsv` + GameText. Checks at hand-back: validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check`
0 PRICE / WEAK; `names_r14.py --batch NR` 0 clashes (all 13 Types claimed for NR); `verify_nr.py` 0 problems.

## 1. The list

| Type | name | kind | technology (column) | gates | effect | chain |
|---|---|---|---|---|---|---|
| BUILDING_HZ_CORAL_NURSERY | Coral Nursery | REG 2745 | Reef Restoration (140) | coastal + a reef feature in reach (Coral Castle's feature list) | +1 commerce on the 3 coast terrains, +1 health, tourism 3 | replaced by Coral Breeding Station |
| BUILDING_HZ_OYSTER_SPAT_HATCHERY | Oyster Spat Hatchery | REG 2745 | Reef Restoration | coastal | +2 health, +2 gold, water pollution -15 | - |
| BUILDING_HZ_SEAGRASS_SEED_STATION | Seagrass Seed Station | REG 2745 | Reef Restoration | coastal | +1 health, +3 research, water pollution -10 | - |
| BUILDING_HZ_MANGROVE_PLANTING_CAMP | Mangrove Planting Camp | REG 2745 | Reef Restoration | coastal | +1 health, +1 gold, PROPERTY_HZ_PREPAREDNESS +6 | - |
| BUILDING_HZ_ARTIFICIAL_REEF_YARD | Artificial Reef Yard | REG 2745 | Reef Restoration | coastal | +2 prod, +3 gold, tourism 3 | - |
| BUILDING_HZ_VIRGINIA_EELGRASS_MEADOWS | Virginia Eelgrass Meadows | WW 16470 | Reef Restoration | coastal, pop 8, Seagrass Seed Station | +10 research, +4 health, +1 commerce on coast, Seed Stations +2 research everywhere, GS 2, water pollution -30, tourism 5 | value 75.6 / target 57.5 (1.31 x) |
| BUILDING_HZ_HARRIS_CREEK_OYSTER_SANCTUARY | Harris Creek Oyster Sanctuary | WW 17190 | **Marine Architecture** (live 134, Information) | coastal, pop 8, Oyster Spat Hatchery | +10 gold, +5 culture, +3 health, +2 happy, Hatcheries +2 gold everywhere, water pollution -40, tourism 5 | value 67.6 / target 60.0 (1.13 x) |
| BUILDING_HZ_ALKALINITY_WORKS | Alkalinity Works | REG 6405 | Ocean Alkalinity Enhancement (166) | coastal | +2 health, +4 prod, +4 gold, air pollution -30 | - |
| BUILDING_HZ_OCEAN_CHEMISTRY_FLEET_BASE | Ocean Chemistry Fleet Base | REG 6405 | Ocean Alkalinity Enhancement | coastal | +4 gold, +8 research, water pollution -30 | - |
| BUILDING_HZ_CORAL_BREEDING_STATION | Coral Breeding Station | REG 7805 | Assisted Evolution (173) | coastal; Coral Nursery or Artificial Reef Yard | +2 commerce on coast, +8 research, +2 health, tourism 5 | replaces Coral Nursery |
| BUILDING_HZ_CORAL_CRYOBANK | Coral Cryobank | REG 7805 | Assisted Evolution | Cryobank (live, round 11) | +12 research, 1 Scientist slot | see 2.4 |
| BUILDING_HZ_CAPSTONE_REEF | Marine Restoration Institute | NW 15610 (capstone) | Assisted Evolution | 2 Oyster Spat Hatcheries + 2 Seagrass Seed Stations, bForceNoPrereqScaling | +17 research, +3 health; Breeding Station / Cryobank +3 research, Seed Station / Fleet Base +2 research, Hatchery / Alkalinity Works +2 gold, Mangrove Camp +2 culture everywhere | value 128.9 / rule 128.8 (exact) |
| BUILDING_HZ_LUNAR_CELL_VAULT | Lunar Cell Vault | REG 10555, MAPCATEGORY_LUNAR | Lunar Biorepository (181) | Lunar Base in the city (as round 11's Cold Trap Cryostore) | +12 research, +8 culture | - |

Technologies (texts only; rows are the plan's): TECH_HZ_REEF_RESTORATION (GROWTH), TECH_HZ_OCEAN_ALKALINITY_ENHANCEMENT,
TECH_HZ_ASSISTED_EVOLUTION, TECH_HZ_LUNAR_BIOREPOSITORY (SCIENCE); no effect tags.

## 2. Decisions and changes against the plan (for the coordinator)

1. **Harris Creek moved to `TECH_MARINE_ARCHITECTURE`** (live, Information era, column 134; in the plan it follows Reef Restoration).
   Reason: the plan put BOTH wonders on Reef Restoration, and PRIMER 4.3 asks one wonder per technology in a batch. The date
   (2011-2015) fits the Information era, so this is not a decision-12 case; priced there (cost_col 97: 17,190). Still the thread's
   wonder. If the coordinator prefers the plan, set `tech=REEF` in the table and re-run: both texts stay true.
2. **Oyster Hatchery Reef -> Oyster Spat Hatchery** (`BUILDING_HZ_OYSTER_SPAT_HATCHERY`): a hatchery is a shore plant whose product is
   spat on shell; claimed for NR.
3. **No food anywhere** (brief: no food gifts). The plan's "+food" intents became: commerce on coast terrains (Nursery, Breeding
   Station, Eelgrass), health and water cleaning (Hatchery, Seed Station), gold / production (Reef Yard, Alkalinity Works).
   "-global warming" became air pollution -30; "-pollution percent" (no such tag) became water pollution -30; "less storm damage"
   became PROPERTY_HZ_PREPAREDNESS +6 (live amounts 2-10).
4. **Coral Cryobank is NOT replaced by the Lunar Cell Vault** (plan: "-> Lunar Cell Vault"). `ReplacementBuildings` works inside one
   city, and the vault can only stand in a Moon city; a replacement would never fire, and an obsolescence would strand Earth's bank.
   The chain is told in the texts instead. Same for "reefs survive warm epochs" (Breeding Station): no tag reads round 13's epochs.
5. Plan date "2001" for the eelgrass seeding is wrong: VIMS gives 1999. Plan "25 kelvin" is 26 K (LRO, 2009). Plan "142 hectares"
   = 348 acres (sources), kept in acres.
6. Chains by `ReplacementBuildings` inside the thread (Coral Nursery -> Coral Breeding Station); the Breeding Station also accepts the
   Artificial Reef Yard so a coast without reef features can reach it. Capstone gates (Hatchery, Seed Station) are never replaced.
   Live gates `BUILDING_HZ_CRYOBANK` and `BUILDING_SPACE_COLONY_LUNAR_BASE` are not replaced by anything.
7. Living scientists are not named in the texts (Virginia, PNAS 2015, BioScience 2024, the 1995 papers); institutions are.

## 3. Sources (fetched 2026-12-05; W = en.wikipedia.org raw page)

- Reef restoration: Rinkevich 1995, Restoration Ecology 3(4):241-251 (cris.haifa.ac.il record); W "Coral reef restoration" (ocean /
  land nurseries, line / tree / fixed, storm fragments, micro-fragmentation from 2006, land spawning by lunar cycles and time of
  evening, selective breeding, hybrid larvae, heat-tolerant corals near 36 C, about 10 C above most). Darwin quote: Project
  Gutenberg 944, ch. XX.
- Harris Creek: chesapeakebay.net blog "construction complete" (350-acre reef, over two billion oysters, one of the largest oyster
  restoration projects in the world, Horn Point spat); dnr.maryland.gov Harris Creek page (348 acres in 90 reefs, 2011 start, first of
  ten tributaries, 42,536 tons fossil shell 2013, Oyster Metrics, seed-only / substrate + seed); W "Harris Creek (Choptank River)".
- Eelgrass: vims.edu/newsandevents/topstories/2020/eelgrass_recovery.php (1930s wasting disease and hurricane; 1999 start; over 70
  million seeds, 4 lagoons; almost 9,000 acres; largest between North Carolina and Long Island Sound; fish, invertebrates, clarity,
  carbon and nitrogen). W "Zostera marina" (several thousand seeds per square metre).
- Mangroves: W "Mangrove restoration" (30 N - 37 S; tides 1-4 m; about 120 countries; at least 35 percent lost, 1-2 percent a year;
  shrimp farms, rice paddies; erosion, sea level, storm surge; carbon; seed dispersal methods; community involvement).
- Artificial reefs: W "Artificial reef" (17th-century Japan, US 1830s logs, ships, rigs, subway cars, reef balls; 1970s tyres off
  Florida, Osborne Reef).
- OAE: W "Ocean acidification" (carbonic acid / bicarbonate chemistry; 422 ppm 2024; alkalinity definition; OAE materials limestone,
  brucite, olivine, quicklime; IPCC AR6 20-50 USD per t CO2); Kheshgi 1995, Energy (Crossref). Quote: W "Roger Revelle" (Tellus 1957).
- Assisted evolution: van Oppen et al., PNAS 2015, doi 10.1073/pnas.1422301112, abstract via Crossref. Darwin quote: Gutenberg 1228.
- Coral Cryobank: nationalzoo.si.edu/node/8503 (Smithsonian release, end of November 2011, partners, sperm and embryonic cells of two
  species, first frozen repository for the Great Barrier Reef, Taronga Western Plains Zoo Dubbo, thawed larvae settle, 1,000 years).
- Lunar biorepository: BioScience 2024, doi 10.1093/biosci/biae058 (31 July 2024; passive; near -196 C; polar sites; starry goby
  fibroblasts; Earth lab then ISS; decades-long programme), abstract via Crossref. W "Hermite (crater)" (26 K, LRO 2009, coldest
  recorded). Genesis 6:19: Gutenberg 10.
- Capstone: W "Australian Institute of Marine Science" (1972, Cape Ferguson, about 50 km from Townsville); Smithsonian release above.

## 4. Doubts

- Coral Nursery needs a reef feature in the city's reach (as Coral Castle): rare on some maps, but the Breeding Station has the Reef
  Yard path, and the capstone does not need the Nursery.
- Value model counts the capstone's empire bonuses at 10 cities; numbers are exact to the rule.
