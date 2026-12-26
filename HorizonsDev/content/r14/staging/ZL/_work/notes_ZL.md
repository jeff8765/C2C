# Batch ZL - round 14 "Cavalcade", Part II infill F4 (Atomic): 40 ordinary buildings

Author `r14-infill-b`, 2026-12-05. Plan rows: `content\r14\plan\infill_r14.tsv`, batch F4 (DECISIONS_R14 10: F4 = ZL).
Generator `_work\gen_zl.py` (+ `emit_zl.py`, the RK pattern); verifier `_work\verify_zl.py ZL F4`; neighbour dump
`_work\neigh.py F4` -> `_work\neigh_F4.txt`; source texts fetched by `_work\fetch.py` into `_work\src\` (Wikipedia plain
extracts via the MediaWiki API, 2026-12-05). Files: `Modules\Horizons\Horizons_ZL_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZL_CIV4GameText.xml`, `art_ZL.tsv` (40 button rows).

State: validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` 0 PRICE / WEAK; `names_r14.py --batch ZL` 0 clashes (all
40 names claimed for ZL); `verify_zl.py ZL F4` 0 errors (40 of 40 plan rows, all homes live / enabled / not bGlobal /
column 102-119).

**Reviewed 2026-12-05 by r14-rev-f: see `review_ZL.md`** - Transistor Plant dropped (duplicate of core Factory
(Transistors)); Lunar Sample Laboratory needs Moon Rocks; Assisted Conception Unit replaced by the core Fertility
Clinic; Air Quality Monitoring Station / Exit Poll Centre need their live siblings; Chip Packaging Plant retires into
the EMD. Now 39 buildings; the table below is the author's original.

## 1. The list (every price = house rule at the tech's cost_col, `cost_r14.price('REG', tech)`)

| Type | name | technology (col) | iCost | effect and gates |
|---|---|---|---|---|
| BUILDING_HZ_REHEARSAL_ROOMS | Rehearsal Rooms | TECH_HZ_ROCK_AND_ROLL (102) | 1130 | +1 happiness, +3 culture; needs power |
| BUILDING_HZ_DRIP_IRRIGATION_FARM | Drip Irrigation Farm | TECH_HZ_DESERT_RECLAMATION (108) | 1410 | +2 food, -1 gold; needs desert, dunes or scrub near the city |
| BUILDING_HZ_DUNE_FIXATION_STATION | Dune Fixation Station | TECH_HZ_DESERT_RECLAMATION (108) | 1410 | +1 food, +1 health, air pollution -5; needs desert, dunes or scrub near the city |
| BUILDING_HZ_SEISMIC_RETROFIT_OFFICE | Seismic Retrofit Office | TECH_HZ_EARTHQUAKE_ENGINEERING (108) | 1410 | +1 health, -2 gold, flammability -10, preparedness 4 |
| BUILDING_HZ_CORE_REPOSITORY | Core Repository | TECH_HZ_PLATE_TECTONICS (108) | 1410 | +4 research, -2 gold, education 3; needs a Geology Lab or University |
| BUILDING_HZ_NETWORK_OPERATIONS_CENTRE | Network Operations Centre | TECH_HZ_PACKET_SWITCHING (108) | 1410 | +3 gold, +3 research; needs power and a Telephone Network or Computer Network |
| BUILDING_HZ_CYCLOTRON_LABORATORY | Cyclotron Laboratory | TECH_HZ_PARTICLE_PHYSICS (113) | 1685 | +4 research, +1 health, education 3; needs power and a Physics Lab or Laboratory |
| BUILDING_HZ_AIR_FREIGHT_TERMINAL | Air Freight Terminal | TECH_HZ_AIRLINES (113) | 1685 | +1 trade route, +2 gold, air pollution 2; needs an Airport (or a later airfield or airport) |
| BUILDING_HZ_AIRLINE_CATERING_KITCHEN | Airline Catering Kitchen | TECH_HZ_AIRLINES (113) | 1685 | +1 food, +2 gold; needs an Airport (or a later airfield or airport) |
| BUILDING_HZ_CLINICAL_GENETICS_CLINIC | Clinical Genetics Clinic | TECH_HZ_DNA_SEQUENCING (113) | 1685 | +2 health, disease -5; needs a Hospital, Medical Clinic or Healthcare Megacomplex |
| BUILDING_HZ_PRIMATE_RESEARCH_CENTRE | Primate Research Centre | TECH_HZ_ETHOLOGY (113) | 1685 | +3 research, +2 culture, education 3; needs a Ranger Station, Zoo or Zoological Station |
| BUILDING_HZ_AIR_QUALITY_MONITORING_STATION | Air Quality Monitoring Station | TECH_HZ_ATMOSPHERIC_CHEMISTRY (113) | 1685 | +1 health, air pollution -12; needs power |
| BUILDING_HZ_AREA_CONTROL_CENTRE | Area Control Centre | TECH_HZ_AIR_TRAFFIC_CONTROL (114) | 1685 | +2 gold, +5 percent trade route yield, air units trained here +2 experience; needs power and an airport |
| BUILDING_HZ_TRANSISTOR_PLANT | Transistor Plant | TECH_HZ_SOLID_STATE_PHYSICS (114) | 1685 | +3 production, +2 research, air pollution 2; needs power and a Factory; at Nanoelectronics it becomes an Electronics Manufacturing District |
| BUILDING_HZ_SODIUM_STREET_LIGHTING | Sodium Street Lighting | TECH_HZ_GAS_DISCHARGE_LAMPS (114) | 1685 | +2 gold, crime -8; needs power and Street Lanterns; at Solid-State Lighting it becomes LED Street Lighting |
| BUILDING_HZ_PLATFORM_FABRICATION_YARD | Platform Fabrication Yard | TECH_HZ_OFFSHORE_ENGINEERING (115) | 1685 | +4 production, water pollution 2; coastal city |
| BUILDING_HZ_CORONAGRAPH_STATION | Coronagraph Station | TECH_HZ_HELIOPHYSICS (115) | 1685 | +4 research, education 3; needs an Observatory |
| BUILDING_HZ_CHIP_PACKAGING_PLANT | Chip Packaging Plant | TECH_HZ_PHOTOLITHOGRAPHY (115) | 1685 | +2 production, +3 gold, air pollution 1; needs power and a Photomask Shop (or an Electronics Manufacturing District) |
| BUILDING_HZ_BALLOON_LAUNCH_FACILITY | Balloon Launch Facility | TECH_HZ_STRATOSPHERIC_BALLOONING (115) | 1685 | +4 research, education 2 |
| BUILDING_HZ_HUMAN_FACTORS_LABORATORY | Human Factors Laboratory | TECH_HZ_COGNITIVE_SCIENCE (115) | 1685 | +2 production, +1 happiness, education 2; needs a University |
| BUILDING_HZ_TELEVISION_ARCHIVE | Television Archive | TECH_HZ_VIDEOTAPE (115) | 1685 | +3 culture, +1 research, education 2; needs power |
| BUILDING_HZ_HOUSEHOLD_SURVEY_OFFICE | Household Survey Office | TECH_HZ_NATIONAL_ACCOUNTS (116) | 1685 | +2 gold, -5 percent maintenance |
| BUILDING_HZ_FISHERY_PATROL_BASE | Fishery Patrol Base | TECH_HZ_FISHERIES_MANAGEMENT (116) | 1685 | +1 food, ships trained here +2 experience, water pollution -3; coastal city |
| BUILDING_HZ_COASTAL_RESEARCH_STATION | Coastal Research Station | TECH_HZ_COASTAL_ENGINEERING (116) | 1685 | +3 research, +1 health, education 2; coastal city |
| BUILDING_HZ_INDUSTRIAL_DIAMOND_TOOL_WORKS | Industrial Diamond Tool Works | TECH_HZ_DIAMOND_SYNTHESIS (116) | 1685 | +4 production, air pollution 1; needs power and a Factory |
| BUILDING_HZ_ATHLETES_VILLAGE | Athletes' Village | TECH_HZ_MEGA_EVENTS (117) | 1685 | +1 happiness, +2 culture, tourism 3 |
| BUILDING_HZ_RECONSTRUCTIVE_SURGERY_UNIT | Reconstructive Surgery Unit | TECH_HZ_PLASTIC_SURGERY (117) | 1685 | +1 health, -10 percent war weariness; needs a Hospital, Medical Clinic or Healthcare Megacomplex |
| BUILDING_HZ_STRATEGIC_STUDIES_INSTITUTE | Strategic Studies Institute | TECH_HZ_GAME_THEORY (117) | 1685 | +2 gold, +3 research, education 3; needs a University |
| BUILDING_HZ_LUNAR_SAMPLE_LABORATORY | Lunar Sample Laboratory | TECH_HZ_COMPARATIVE_PLANETOLOGY (117) | 1685 | +5 research, education 3; needs power and a Physics Lab or Laboratory |
| BUILDING_HZ_PLANETARY_IMAGE_FACILITY | Planetary Image Facility | TECH_HZ_COMPARATIVE_PLANETOLOGY (117) | 1685 | +2 research, +2 culture, education 3 |
| BUILDING_HZ_MINE_RESCUE_STATION | Mine Rescue Station | TECH_HZ_OCCUPATIONAL_SAFETY (117) | 1685 | +1 production, +1 happiness, preparedness 3 |
| BUILDING_HZ_MANGROVE_NURSERY | Mangrove Nursery | TECH_HZ_BUILDING_WITH_NATURE (117) | 1685 | +1 food, +1 health, preparedness 2; coastal city |
| BUILDING_HZ_OYSTER_REEF_BREAKWATER | Oyster Reef Breakwater | TECH_HZ_BUILDING_WITH_NATURE (117) | 1685 | +1 food, water pollution -6, preparedness 2; coastal city |
| BUILDING_HZ_CONSUMER_ADVICE_CENTRE | Consumer Advice Centre | TECH_HZ_CONSUMER_PROTECTION (118) | 1685 | +1 happiness, +2 gold, crime -3 |
| BUILDING_HZ_COOL_ROOF_WORKS | Cool Roof Works | TECH_HZ_ALBEDO_MODIFICATION (118) | 1685 | +1 health, +1 production, air pollution -4; needs power |
| BUILDING_HZ_MARINE_CLOUD_BRIGHTENING_TRIAL | Marine Cloud Brightening Trial | TECH_HZ_ALBEDO_MODIFICATION (118) | 1685 | +4 research, education 2; coastal city |
| BUILDING_HZ_EXIT_POLL_CENTRE | Exit Poll Centre | TECH_HZ_OPINION_POLLING (119) | 1685 | +1 happiness, +2 gold |
| BUILDING_HZ_ROCKET_TEST_STAND | Rocket Test Stand | TECH_HZ_SOLID_PROPELLANTS (119) | 1685 | +2 research, +5 percent space production, +10 percent production of missiles, flammability 10, air pollution 2; needs power |
| BUILDING_HZ_ASSISTED_CONCEPTION_UNIT | Assisted Conception Unit | TECH_HZ_FAMILY_PLANNING (119) | 1685 | +1 health, +1 happiness; needs a Hospital, Medical Clinic or Healthcare Megacomplex |
| BUILDING_HZ_IMAGE_PROCESSING_LABORATORY | Image Processing Laboratory | TECH_HZ_DIGITAL_IMAGING (119) | 1685 | +5 research, education 3; needs power and Computers |

## 2. Weight against the live neighbours (printed by `neigh.py F4`; one or two per tech - these techs are thin)

Rule used: a new building carries at most what its live neighbour on the same tech carries, usually less, and never a
percent bonus the neighbour lacks except where named here. Techs without any live ordinary building (Desert
Reclamation, Comparative Planetology, Building with Nature, Albedo Modification) were weighed against neighbours of the
same column (Smog Control Board, Seed Bank, Storm Surge Barrier, Safety Inspectorate: 1-2 health, 1 happiness, 1-3
yield, 2-6 commerce, one property line).

| new | neighbour on the tech (live) | judgement |
|---|---|---|
| Rehearsal Rooms 1 happy + 3 culture | Record Pressing Plant 4 gold + 2 culture + Hit Singles bonus | lighter |
| Drip Irrigation Farm 2 food - 1 gold / Dune Fixation 1 food 1 health | (none) Seed Bank 1 food 2 health -2 gold | equal; both gated to desert / dunes / scrub vicinity |
| Seismic Retrofit Office 1 health -2 gold, flamm. -10, preparedness 4 | Shake Table Lab -5 gold +6 research, 2 specialists, flamm. -10 | lighter |
| Core Repository -2 gold +4 research, education 3 | Seismograph Station -5 gold +5 research, 1 happy, scientist, education 5 | lighter |
| Network Operations Centre 3 gold 3 research | Packet Exchange 5 research, 1 trade route, education 5 | lighter |
| Cyclotron Laboratory 4 research 1 health, education 3 | Bubble Chamber Hall 7 research, scientist, education 6 | lighter |
| Air Freight Terminal 1 route 2 gold / Catering Kitchen 1 food 2 gold | Air Mail Service 1 route 3 gold 2 espionage | lighter |
| Clinical Genetics Clinic 2 health, disease -5 | Sequencing Centre 5 research 1 health, disease -10 | lighter |
| Primate Research Centre 3 research 2 culture, education 3 | Ethology Field Station 4 research 2 culture, education 5 | lighter |
| Air Quality Monitoring Station 1 health, air -12 | Smog Control Board 1 health, air -25 | lighter |
| Area Control Centre 2 gold, +5 trade route yield, 2 air XP | Aerodrome Control Tower +10 trade route yield, airlift 1, air capacity 2 | lighter |
| Transistor Plant 3 prod 2 research | Crystal Growth Lab 6 research 2 prod, education 5 | equal |
| Sodium Street Lighting 2 gold, crime -8 | Neon Sign Works 1 happy 4 gold 3 culture; LED Street Lighting (its successor) 1 happy, -5 maint., crime -12 | lighter than the successor |
| Platform Fabrication Yard 4 prod, water poll. 2 | Offshore Supply Base 3 prod 3 gold, +10 sea unit production | lighter |
| Coronagraph Station 4 research, education 3 | Solar Tower Telescope 7 research 1 culture, scientist, education 5 | lighter |
| Chip Packaging Plant 2 prod 3 gold | Photomask Shop +5 production percent, 3 gold 2 research | lighter |
| Balloon Launch Facility 4 research, education 2 | Pressure Gondola Works 3 prod 4 research, engineer, education 2 | lighter |
| Human Factors Lab 2 prod 1 happy, education 2 | Cognitive Therapy Clinic 2 happy, doctor, -4 gold | equal |
| Television Archive 1 research 3 culture, education 2 | Video Rental Store 4 gold 1 culture + 2 bonus happiness | equal |
| Household Survey Office 2 gold, -5 maintenance | National Accounts Bureau 5 gold 3 research, -5 maintenance, education 3 | lighter |
| Fishery Patrol Base 1 food, 2 sea XP, water -3 | Fisheries Quota Board +1 food on 7 sea bonuses, 2 gold, water -5 | lighter |
| Coastal Research Station 3 research 1 health, education 2 | Storm Surge Barrier 2 health 1 happy 1 prod | equal |
| Industrial Diamond Tool Works 4 prod | Diamond Press Works 3 prod +5 production percent, 2 gold 1 research | lighter |
| Athletes' Village 1 happy 2 culture, tourism 3 | Organising Committee 1 happy 4 gold 3 culture, tourism 8 | lighter |
| Reconstructive Surgery Unit 1 health, -10 war weariness | Burns Unit 2 health 1 happy, heal 5, disease -10 | equal (war weariness is the plan's line) |
| Strategic Studies Institute 2 gold 3 research, education 3 | Experimental Games Lab 5 research 2 espionage, scientist, education 4 | lighter |
| Lunar Sample Lab 5 research / Planetary Image Facility 2 research 2 culture (education 3 each) | (none) Experimental Games Lab, Burns Unit at column 117 | equal |
| Mine Rescue Station 1 prod 1 happy, preparedness 3 | Safety Inspectorate 2 health 1 happy 1 prod, flamm. -10, disease -5 | lighter |
| Mangrove Nursery 1 food 1 health / Oyster Reef Breakwater 1 food, water -6 (preparedness 2 each) | (none) Storm Surge Barrier 2 health 1 happy 1 prod | equal |
| Consumer Advice Centre 1 happy 2 gold, crime -3 | Product Testing Lab 1 health 1 happy 2 research, crime -3, disease -3 | equal |
| Cool Roof Works 1 health 1 prod, air -4 / MCB Trial 4 research, education 2 | (none) Product Testing Lab (col 118) | equal |
| Exit Poll Centre 1 happy 2 gold | Polling Institute 1 happy 3 gold 3 research | lighter |
| Rocket Test Stand 2 research, +5 space production, +10 missile production, flamm. 10 | Propellant Casting Plant +10 space production, +15 missiles, 3 prod 2 research, flamm. 25 | lighter (the two percents are the neighbour's own lines, smaller) |
| Assisted Conception Unit 1 health 1 happy | Family Planning Clinic 2 health 1 happy, education 8, disease -5 | lighter |
| Image Processing Lab 5 research, education 3 | Digital Cinema 3 gold 4 culture 1 happy, education 3, tourism 2 | equal |

No food or population gifts (food appears only as a small flat yield on four farm / sea buildings, never a one-time
gift); no empire-wide effect: `DomainFreeExperiences`, `iTradeRouteModifier`, `iWarWearinessModifier`,
`iSpaceProductionModifier`, `UnitCombatProdModifiers`, `iMaintenanceModifier` are all city-local tags with live
precedents among the neighbours above (counts in `hz_refs_r14.json`: 82, 221, 119, 14, 50, 226 live uses).

## 3. Changes against the plan rows (for cause)

- **Transistor Plant**: the plan wanted "obsoletes at Photolithography into the Photomask Shop line". Both techs sit in
  the same cost column (x 85.5), so the validator refuses it (ObsoleteTech not later than PrereqTech). It now retires
  as the Photomask Shop itself does: `ObsoleteTech TECH_NANOELECTRONICS`, `ObsoletesToBuilding` +
  `ReplacementBuildings BUILDING_ELECTRONICS_MANUFACTURING_DISTRICT` (a core replacement target).
- **Sodium Street Lighting**: as planned - `PrereqOrBuildings BUILDING_HZ_STREET_LANTERNS` (live, LB; never replaced),
  `ObsoleteTech TECH_HZ_SOLID_STATE_LIGHTING` (col 136) into `BUILDING_HZ_LED_STREET_LIGHTING` (live, LB).
- **Television Archive**: "upgrades from Film Archive" - the Film Archive is a planned building of batch ZK (r14-infill-a,
  plan row F3 "obsoletes into Television Archive"). The edge belongs on ZK's entry (`ReplacementBuildings` points
  forward), so ZL names nothing of ZK. **ZK must name `BUILDING_HZ_TELEVISION_ARCHIVE` (claimed by ZL) as its
  ObsoletesToBuilding / ReplacementBuildings with `ObsoleteTech TECH_HZ_VIDEOTAPE` or later; ZK then needs ZL installed
  with it** (R14_TOOLS A, known limits).
- Air Freight Terminal / Airline Catering Kitchen "need Airport": `PrereqOrBuildings` = the live gate list of the Air
  Mail Service on the same tech (AIRPORT, COMMERCIAL_AIRPORT, AIRFIELD, MILITARY_AIRBASE, AEROSPACE_COMPLEX), so the gate
  survives the Airport's replacement by the Commercial Airport.
- Chip Packaging Plant "needs Photomask Shop": `PrereqOrBuildings` Photomask Shop + Electronics Manufacturing District
  (its replacement), the chain listed in full.
- Coronagraph Station: Lyot's coronagraph is dated **1931** by the fetched source (the plan said 1930).
- Marine Cloud Brightening Trial: the plan's "Great Barrier Reef trial 2020" - the fetched source dates the small-scale
  reef tests to 2024 within the Reef Restoration and Adaptation Program; the text says "the 2020s". No global-warming
  property exists (`PROPERTY_GLOBAL_WARMING` is not a live Type), so the trial gives research and education only.
- Mangrove / oyster "coastal protection", Seismic Retrofit "less quake damage", Mine Rescue: no quake / storm tag exists;
  `PROPERTY_HZ_PREPAREDNESS` (live, YP) carries it, as on the live Missile Warning Radar and Local Resilience Forum.
- Athletes' Village "later housing (growth)" and Assisted Conception Unit "growth": no growth effect (brief: no food or
  population gifts); happiness / health instead.

## 4. Sources (fetched 2026-12-05; plain text in `_work\src\`, file name = title)

Wikipedia articles: Music rehearsal space; Drip irrigation (Blass 1959, Hatzerim 1964, Arava saline trials, Fan Shengzhi
shu); Shapotou, Zhongwei (Tengger, Yellow River, Baotou-Lanzhou railway, 1950s); Sand fence; Seismic retrofit
(Northridge 1994, base isolation, unreinforced masonry); Deep Sea Drilling Project (1968-1983, Glomar Challenger, three
repositories US / Germany / Japan, sea-floor spreading); Network operations center (New York 1962, 1977); Cyclotron
(Lawrence 1929, 2 January 1931, patent 1932, Nobel 1939, ~1,500 isotope cyclotrons, F-18); Cargo airline; Airline meal
(Handley Page Transport October 1919, United's first kitchen); Medical genetics; Primate research center (Kyoto
University institute at Inuyama, US national centres, Barbados); Environmental monitoring (air quality, diffusion
tubes); Area control center (ICAO, ARTCC, 22 centres); History of the transistor (23 December 1947, Bardeen, Brattain,
Shockley, germanium point contact); Sodium-vapor lamp (around 1920, sodium-resistant glass, red warm-up, monochromatic);
Offshore construction (modules, 1970s crane vessels, 14,000 tonnes); Coronagraph (1931, Lyot stops); Bernard Lyot (Meudon,
Pic du Midi, 1938 film); Integrated circuit packaging; High-altitude balloon (Piccard 16,201 m, 1930s); Ergonomics
(Fitts and Jones 1947, Murrell, Admiralty 1949); Fisheries management (EEZ, enforcement, 2007 study); Synthetic diamond
(ASEA 16 February 1953, Hall 16 December 1954, announced 15 February 1955, abrasives / tools); Olympic Village (Paris 1924
rules, Los Angeles 1932 for 2,000 with hospital, fire station, post office; Helsinki 1952); Reconstructive surgery; Harold
Gillies (Aldershot ward, Queen's Hospital Sidcup June 1917, 11,000 operations on 5,000 men); Strategic studies; Lunar
Receiving Laboratory (382 kg, 2,200 samples, six missions 1969-1972, facility of 1979); Regional Planetary Image Facility
(1977, open to the public); Mine rescue (Seaham 1881, Proto, Howe Bridge 1908, Coal Mines Act 1911); Mangrove
restoration (goliath grouper, storm surge); Oyster reef restoration (eastern oyster keystone, filter feeding); Citizens
Advice (first 200 bureaux 4 September 1939); Cool roof / Reflective surfaces (IPCC: whitening roofs); Marine cloud
brightening (Latham 1990, Latham and Salter ships, reef tests 2024, RRAP); Exit poll (Denver 1940s, van Dam 15 February
1967, Mitofsky); Rocket engine test facility (flame trench, deluge, blast walls, bunkers); In vitro fertilisation (Louise
Brown July 1978, Royton / Oldham, Edwards Nobel 2010, twelve million by 2023); Digital image processing (Bell Labs, JPL,
MIT, Ranger 7 1964).

Television Archive: Quadruplex videotape (Ampex, released for broadcasting 1956), Lost television broadcast (wiping
"especially in the 1960s and 1970s", tapes reused because expensive, copies sent abroad) - fetched with `fetch_raw.py`
(index.php?action=raw) when the API was rate-limited.

Written without dates or numbers (general description only): household surveys; the coastal research station (no named
station).

## 5. Open

- Button art: 40 icon rows in `art_ZL.tsv`; silhouettes differ (checked by eye: towers, tables, rooms, objects).
