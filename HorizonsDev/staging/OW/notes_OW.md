# Batch OW - wonders of orbital cities (round 3 "Orbitals")

20 new buildings: 13 World Wonders, 7 National Wonders. New files only; nothing existing is edited.

| file | content |
|---|---|
| `Modules\Horizons\Horizons_OW_CIV4BuildingInfos.xml` | 20 `BUILDING_HZ_*` entries |
| `XML\GameText\Modules\Horizons\Horizons_OW_CIV4GameText.xml` | 60 keys (name, `_PEDIA`, `_STRATEGY`) |
| `art_requests_OW.tsv` | header + 40 rows (icon + splash per wonder) |
| `_work\gen_ow.py` | generator: all three files come from its one data table - edit there, then `python gen_ow.py` |
| `_work\val_tree.txt` | last whole-tree validator output |

## Validator

Batch alone (`python tools\hz_validate.py staging\OW`):

    new buildings: 20 (WW 13, NW 7, regular 0); events: 0; triggers: 0; text keys: 60
    ERRORS: 23   WARNINGS: 0

All 23 are cross-batch references that only resolve when the other batches are in the scanned tree: 20 x "unknown
building BUILDING_HZ_..." for OH Types and 3 x "unknown identifier UNIT_HZ_..." for the OU seed ships.

**Whole tree** (`python tools\hz_validate.py staging`, OH / OP / OT / OU all staged): `new buildings: 306 (WW 153,
NW 27, regular 126) ... text keys: 2129` / **`ERRORS: 0   WARNINGS: 2`**. The two warnings are batch LD's (leader names
shared with great-person units); nothing in OW. No name clashes with the base mod, rounds 1-2 or any staged round-3
batch; no "prerequisite unlocked later" warnings.

## Review fixes (2026-11-12, second pass), all applied

Tsiolkovsky's Greenhouse food per citizen 100 -> 500 (a city eats 3.6 P + 0.2 P^2, so k food per citizen raises the
ceiling by only about 2.4 k citizens; strategy now "which raises the size the city can reach"); Dyson Tree Grove food
per citizen 50 -> 250; Orbital Heritage Trust culture per Cislunar colony core 2 -> 15; Island One pedia: The High
Frontier dated 1976 (copyright year, as OP and OH cite it); Aldrin Cyclers strategy adds "(an orbital city trades only
with cities joined to it by trajectory routes)" - the coordinator is checking that clause in game. No OW text names
OH's renamed "Habitat Assembly Hall" (now Habitat Council Hall) or OT's "Habitat Archipelago" (now Habitat Flotilla).

## Coordinator pre-review changes (2026-11-12), all applied

1. Dyson Tree Grove: `LocalSpecialistYieldChanges` on SPECIALIST_CITIZEN dropped (an in-game 340-citizen city had 0
   plain Citizens - every post was a real specialist). Now `iHealthPercentPerPopulation` 10 + `YieldPerPopChanges` food
   50, keeping +2 health everywhere, +40 culture and air pollution -20. Strategy rewritten.
2. Orbital Migration Authority: Emigrant Liner and Exodus Fleet removed from `UnitProductionModifiers` and from the
   texts (they are Earth-only units; the modifier is city-local). The three seed ships keep +50 percent.
3. The Topopolis: + flat food 4000 (`YieldChanges`, about one more hull's worth), `YieldPerPopChanges` now 0 / 150 / 250.
   Gates unchanged.
4. Habitat Registry: 8 gold and 6 research on each Cislunar and Deep-Space colony core (was 3 / 2).

## The wonders

Costs follow the house curve (WW 27,255 rising to 36,755 by column; NW 20,255-25,255; Topopolis 60,255 as the brief
asks; Space Studies Institute 5,010 = the Earth cost table the validator demands for an x94 National Wonder). Space
entries: `iHurryCostModifier` 10000, WW ratings 3/0/1/2 + `iConquestProb` 100 + `iAsset` 20, NW ratings 1/0/0/1 +
`bNeverCapture` + `iAsset` 10, `fVisibilityPriority` 1, as FB10 and IG. No `bNukeImmune` (FB10 space wonders have none).

| # | name | class | city | tech (x) | effect | gate |
|---|---|---|---|---|---|---|
| 1 | Noordung's Wheel | WW | cislunar | Mesh Networks (101) | +1 research per citizen; +30 culture; +2 sight | Cislunar Microsatellite Constellation in city |
| 2 | Orbital Heritage Trust | NW | cislunar | Lunar Tourism (103) | +15 culture on every Cislunar colony core you own; +20 gold, +30 culture, tourism +20 | own Skylab and Mir |
| 3 | Kalpana One | WW | cislunar | Automated Urbanization (104) | health = 15 percent of population; +2 health; +30 culture; disease -15 | population 20 |
| 4 | Tsiolkovsky's Greenhouse | WW | both | Vertical Farming (105) | +5 food per citizen; +1 health in all cities; +20 culture | population 15 |
| 5 | Island One | WW | cislunar | Superstrong Alloys (106) | +3 gold +2 culture on every Bernal Sphere you own; +40 gold, +20 culture, +3 happiness | Bernal Sphere in city |
| 6 | The Aldrin Cyclers | WW | both | Planetary Economics (108) | +2 trade routes, +1 trade route in all cities, +25 percent trade route yield; +40 gold, +20 culture | Ring Bazaar in city |
| 7 | Habitat Registry | NW | both | Binary Legislation (111) | +8 gold +6 research on every Cislunar and Deep-Space colony core you own; +20 gold, +15 culture | 4 Cislunar colony cores in empire (no world-size scaling) |
| 8 | Orbital Migration Authority | NW | both | Planetary Trade (111) | +1 population in every city (once); 20 percent less food to grow here; +50 percent production of the three OU seed ships (Habitat Seedship, Colony Ark, Swarm Seeder) here; +20 gold, +15 culture | population 30 |
| 9 | Hull Standards Bureau | NW | both | Megastructure Engineering (113) | +25 percent production of all six OH hulls in every city; +30 production, +15 culture, 2 engineer slots | Zero-G Assembly Halls in city |
| 10 | The Coriolis Clinic (new) | NW | both | Speculative Physiology (116) | +2 health in all cities; +3 health, 3 doctor slots, disease -25; +20 research, +15 culture | population 40 |
| 11 | The Great Lightsail Regatta | WW | both | Photonic Satellites (117) | happiness = 10 percent of population; +2 happiness in all cities; +60 culture, tourism +20 | Sunward Promenade in city |
| 12 | The Droplet Curtain (new) | WW | both | Thermal Negation (118) | +1 production per citizen; +20 culture | Radiator Vane Array in city, population 60 |
| 13 | Bubbleworld | WW | deep space | Asteroid Extraction (119) | +60 production, 2 engineer slots, +3 great engineer points; +30 culture, +2 happiness | FEATURE_ASTEROIDS in the city's plots |
| 14 | Ceres Megasatellite | WW | deep space | Colony Arcology (124) | +5 gold +5 research on every Habitat Constellation you own; +40 food, +30 culture | TERRAIN_ASTEROID_SURFACE in reach, Habitat Constellation in city |
| 15 | Monument to the First Billion | WW | both | Colony Governance (127) | +1.5 culture per citizen; +1 happiness in all cities; tourism +15 | population 150 |
| 16 | The Sunlight Commons (new) | WW | both | Cosmic Perspective (128) | +2 happiness and +2 health in all cities; +50 food, +3 health, +40 culture | Habitat League Chamber in city |
| 17 | The Bernal Academy (new) | NW | both | Data Archival (129) | +4 research on every Freefall Institutes you own; +40 research, +20 culture, 2 scientist slots, education +20 | Freefall Institutes in city |
| 18 | The Dyson Tree Grove | WW | deep space | Adaptive Radiation (130) | +2.5 food per citizen; health = 10 percent of population; +2 health in all cities; +40 culture; air pollution -20 | TERRAIN_TRANSNEPTUNIAN_SPACE or TERRAIN_KUIPER_BELT_OBJECT in reach |
| 19 | The Topopolis | WW | deep space | Orbital Engineering (133) | +4000 food; +1.5 production and +2.5 commerce per citizen; +2 happiness in all cities | Habitat Belt in city, TERRAIN_INNER_SOLAR_SYSTEM in reach, population 250 |
| 20 | Space Studies Institute | NW | EARTH | Lunar Bases (94) | +25 percent production of Slag Shield Shell and Bernal Sphere in every city; +15 research, +5 culture, 2 scientist slots, +2 great engineer points, education +5 | population 12 |

**Population gates are one-time** (lead's correction, 2026-11-12): every "population N" in the table is
`<ConstructCondition><Greater><AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>N-1</Constant></Greater></ConstructCondition>`,
checked only in `CvCity::canConstruct`; the finished wonder stays active if the city later shrinks. No entry uses
`iPrereqPopulation` (continuous - it would switch off a food / housing wonder exactly when the city is shrinking).
Constants: Kalpana 19, Tsiolkovsky 14, Migration Authority 29, Clinic 39, Droplet Curtain 59, Monument 149,
Topopolis 249, Space Studies Institute 11. None of these wonders had another ConstructCondition, so no `<And>` was needed.
Each strategy line says how many citizens the city needs to build it.

Spread: Information 1 (the Earth NW, as briefed), Nanotech 6 (x101-x108), Transhuman 7 (x111-x119), Stellar 6 (x124-x133).
Gates: every wonder but Noordung's (in-city building), Heritage Trust (set) and Monument / Kalpana / Tsiolkovsky /
Migration / Clinic (population) has an in-city OH or live building; three deep-space wonders add a terrain / feature
vicinity gate. Deep-space-only wonders also list `BUILDING_SPACE_COLONY_DEEP_SPACE` in the city (FB10 pattern).

Round-3 population mechanics used (13 of 20): `CommercePerPopChanges` (1, 15), `YieldPerPopChanges` (4, 12, 18, 19),
`iHealthPercentPerPopulation` (3, 18), `iHappinessPercentPerPopulation` (11),
population `ConstructCondition` (3, 4, 8, 10, 12, 15, 19, 20), `GlobalBuildingExtraCommerces` on colony cores (2, 7) and on OH
buildings (5, 14, 17), `GlobalBuildingProductionModifiers` on OH buildings (9, 20), `iPopulationgrowthratepercentage`
and `iGlobalPopulationChange` (8).

## Design decisions

* **The four inventions** fill the gaps the list left: heat rejection (The Droplet Curtain - the liquid droplet radiator
  studied in the 1980s, scaled up; per-citizen production because heat is what limits industry in space), mirrors and
  light plus self-government of the swarm (The Sunlight Commons - a league that shares out sunlight like water rights;
  empire-wide happiness / health), medicine of the spin-born (The Coriolis Clinic - builds on Graybiel's real
  Pensacola slow-rotation-room experiments; empire health and doctors), education (The Bernal Academy, named for
  J. D. Bernal; research on every Freefall Institutes). Three of the four are Stellar or late Transhuman so the
  Stellar column has 6 wonders. I did not add an outer-dark city: the Dyson Tree Grove already lives there.
* **Per-citizen magnitudes** sit in the brief's band: 100 (1 per citizen) for research / food / production, 150 for
  the Monument's culture (its 150-population gate makes it a late, big-city wonder), and 0 / 150 / 250 plus a flat
  4000 food on the Topopolis (the flagship, buildable from 250 citizens; coordinator's numbers: the flat food raises the
  city's ceiling by about one hull's worth; at 300 citizens +450 production / +750 commerce). Percent-per-population: 15 health (Kalpana), 10 happiness (Regatta). Flat
  values copy FB10 (culture 20-60, gold 20-40, research 15-40).
* **Habitat Registry scaling**: 4 Cislunar colony cores with `bForceNoPrereqScaling` 1. Reason: cislunar space on the
  C2C_Sol map is a fixed ring around Earth whose size I could not verify per world size; with scaling a Huge map would
  ask for 8 (+80 percent) and the NW could become unbuildable. Its reward already grows with the empire (per core).
  Only cislunar cores are counted because deep-space cores arrive at x111, the Registry's own column.
* **Orbital Heritage Trust**: Skylab and Mir are live World Wonders (x85 Space Stations), neither has an ObsoleteTech,
  so both stay required forever - they are the anchors under the HL rule; nothing is waived. Consequence: only the
  player who owns both (built or captured) can build the Trust. That is the legacy-set design, but it is a hard gate.
  Reward = culture on every Cislunar colony core, so it scales with the number of cislunar habitats.
* **Space Studies Institute** tech: TECH_LUNAR_BASES (x94, Information era). Skylab / Mir / Space Station sit at
  TECH_SPACE_STATIONS, which is x85 and Atomic era here, so it fails "Information-era"; of the Information-era
  spaceflight techs (Space Tourism x91, Commercial Spaceflight x93, Lunar Bases x94, Asteroid Belt Probes x95, Asteroid
  Mining x96) Lunar Bases matches the institute's purpose (lunar materials, mass drivers). I did not check where
  UNIT_SPACE_SHUTTLE sits (its P2K entry gave me no PrereqTech in the excerpt I read). Gate is only population 12 (a
  University prerequisite risks the replacement-chain lock-out; one-time ConstructCondition like the others). Its production bonus targets the first OH life-support
  and hull buildings; the Hull Standards Bureau adds a further 25 percent on all six hulls later - they stack on the
  Bernal Sphere, deliberately small each.
* **Orbital Migration Authority**: `UnitProductionModifiers` is city-local, so the Authority also gets
  `iGlobalPopulationChange` 1 (one growth threshold of food to every city once, on completion - CvCity.cpp 14467) and
  `iPopulationgrowthratepercentage` -20 (local; live range -5 to -25 on regular buildings; negative = less food needed).
  `iGlobalPopulationgrowthratepercentage` exists in the DLL but no live building uses it, so I did not use it.
  Only the three seed ships are in `UnitProductionModifiers`: OU's Emigrant Liner and Exodus Fleet need an Earth
  Commercial Spaceport / Space Station, so a city-local modifier in an orbital city could never reach them.
* **Dyson Tree Grove**: `PrereqOrTerrain` and `PrereqOrFeature` are separate AND-ed groups in
  `CvCity::isValidTerrainForBuildings`, so "terrain OR Oort-cloud feature" cannot be expressed; I used the two outer-dark
  terrains as one OR group and left FEATURE_OORT_CLOUD out. Effect: health 10 percent of population and +0.5 food per
  citizen (trees that hold air and feed the city); the first draft's per-Citizen-specialist food was dropped after the
  coordinator's in-game test showed no plain Citizens in a large orbital city.
* **Aldrin Cyclers vs Mars Cycler**: a live Earth NW "Mars Cycler" (P2K, x111, 600 gold + free Martian effect building)
  exists. Different name, class and city; the brief fixed the Aldrin Cyclers, so I kept it and made it a trade-route
  wonder rather than a gold one.
* **No production percentage modifiers** anywhere (FB10's rule); production comes only as flat or per-citizen yield and
  as `GlobalBuildingProductionModifiers` on specific buildings.
* OH hulls have no `ReplacementBuildings` (checked in the staged OH file), so in-city hull prerequisites and the
  Bernal Sphere / Habitat Constellation / Freefall Institutes rewards stay active as the chain grows. Note: OH gives the
  Bernal Sphere free to new cities (`NewCityFree`, Orbital Megastructures), so Island One's reward counts nearly every
  orbital city late on - +3 gold / +2 culture each was sized with that in mind.

## Uncertainties

1. **OU unit Types** - if batch OU renames any of the three seed ships, the Migration Authority entry must follow.
2. **Pedia facts worth a second check**: Noordung's book is dated 1929 (it appeared at the turn of 1928/29); NASA's
   English translation 1995 (SP-4026). Kalpana One "presented in 2007" (the AIAA paper "The Kalpana One Orbital Space
   Settlement Revised"); the low-equatorial-orbit argument is from later papers by Globus and co-authors, which is how
   the text puts it. Island One "about half a kilometre across, about twice a minute" (O'Neill: ~500 m, 1.9 rpm). The
   Ceres megasatellite's space elevator and growability are from Janhunen's 2021 arXiv paper as I remember it; I left
   out sizes and population figures I was not sure of. Dandridge Cole's employer is given only as "General Electric".
   Dyson's comet trees: 1972 Bernal Lecture and Imagined Worlds (1997), per the brief. Gunkel's topopolis is undated in
   the text on purpose.
3. **Balance not testable statically**: whether +1 food per citizen (Tsiolkovsky, x105) is too strong under the
   space-city quadratic food consumption of the July rebalance; whether 150 population by Colony Governance (x127) is
   reachable as intended (guide: ~130 at the end of Transhuman); AI valuation of the per-citizen tags (no live example).
4. **`ConstructCondition` with `Greater` / `ATTRIBUTE_POPULATION` has no live building precedent** (the guide says the
   coordinator tests it in game). If it misbehaves, all eight population gates in this batch use it - one switch in
   `gen_ow.py` (`prereqpop`). Topopolis at 250 by x133 assumes the guide's ~340-citizen late-Stellar scale.
5. **Two WW share a gate building with others**: the Regatta needs a Sunward Promenade (OH culture district), the
   Sunlight Commons a Habitat League Chamber - both are ordinary buildings every orbital city can have, so no conflict.
6. `<Strategy>` text names OH buildings by their staged English names (Bernal Sphere, Ring Bazaar, Zero-G Assembly Halls,
   Sunward Promenade, Radiator Vane Array, Habitat Constellation, Habitat League Chamber, Freefall Institutes, Habitat
   Belt, Slag Shield Shell); if OH renames one, the strategy line goes stale (not a validator error).

## Core-file changes needed

None.
