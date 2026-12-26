# Batch FS (round 17 "Mosaic") - notes of r17-a7

Nanotech, Transhuman and Stellar (Galactic) eras: 29 plan technologies, need 38, staged 38 (REG 27, NW 9, WW 2;
wonders 11 of 38 = 0.29; production on 14 of 27 ordinary = 0.52). Generator `_work/gen_fs.py` (ONE table); never
hand-edit the XML. All 38 names claimed for FS with `names_r17.py --mine FS` (Pulsar Timekeeping Office released,
replaced by Pulsar Clock Tower: it was too close to the live Pulsar Timing Array on the same technology).

## 1. The list

Columns: plan tech (live column) | Type (BUILDING_...) | name | kind | where / gates | effect | anchor | live neighbour
(same technology or next column, same kind where one exists)

| tech (col) | Type | name | kind | where / gates | effect | anchor | neighbour |
|---|---|---|---|---|---|---|---|
| NANOTECH_LIFESTYLE (145) | HZ_NANOFILTRATION_WATER_WORKS | Nanofiltration Water Works | REG | Earth | +2 health, +6 prod, +5 gold, water poll. -4 | nanofiltration water softening | Ring Playing Fields (space, same tech) |
| NANOPUNK (148) | HZ_NANOTOXICOLOGY_LABORATORY | Nanotoxicology Laboratory | REG | Earth | +10 research, +2 health, education 4 | nanotoxicology (inhalation, lungs, translocation) | (tech had no building) |
| NANOPUNK (148) | HZ_NANOTECHNOLOGY_INITIATIVE_OFFICE | Nanotechnology Initiative Office | NW | Earth | +30 res, +15 gold, +10 pct res, GS 2, edu 10 | US National Nanotechnology Initiative 2000 / Act 2003 | Hanlin Academy (NW peer in value test) |
| BIOPUNK (149) | HZ_COMMUNITY_BIOLOGY_LAB | Community Biology Lab | REG | Earth | +8 res, +4 cult, +1 happy, edu 5 | Genspace, Brooklyn, 2009 / 2010 | core Biology Lab (older, different era) |
| BIOPUNK (149) | HZ_BIOLOGICAL_PARTS_REGISTRY | Biological Parts Registry | NW | Earth | +25 res, +15 cult, +10 gold, +10 pct res, +1 health, GS 2, edu 6 | Registry of Standard Biological Parts, MIT 2003 | Hanlin Academy (dominated it before +health/+gold) |
| HZ_CARE_ROBOTICS (149) | HZ_REHABILITATION_ROBOTICS_CENTRE | Rehabilitation Robotics Centre | REG | Earth | +3 health, +1 happy, +4 res, 1 Doctor | MIT-Manus; Hardiman | Assisted Living Wing (same tech) |
| HZ_STRUCTURAL_COLOUR (153) | HZ_SYNTHETIC_OPAL_WORKS | Synthetic Opal Works | REG | Earth | +10 prod, +12 gold, +6 cult | opal sphere lattice; Gilson 1974 | Photonic Pigment Plant (same tech) |
| HZ_VIRTUAL_COUPLING (153) | HZ_PLATOON_FREIGHT_DEPOT | Platoon Freight Depot | REG | Earth | +8 prod, +18 gold, air poll. -3 | SARTRE platooning 2009-2012 | Convoy Control Centre (same tech) |
| CRYSTALPUNK (162) | HZ_HYDROTHERMAL_CRYSTAL_WORKS | Hydrothermal Crystal Works | REG | Earth | +14 prod, +10 gold, +6 res | hydrothermal synthesis; Schafhaeutl 1845, Bunsen 1848 | (tech had no building) |
| CRYSTALPUNK (162) | HZ_ALPINE_ARCHITECTURE | Alpine Architecture (proposal) | WW | Earth | +40 cult (double time), +20 gold, +4 happy, GA 3 | Bruno Taut, Alpine Architecture 1917 (published proposal) | - |
| CYBERPUNK (162) | HZ_BUG_BOUNTY_OFFICE | Bug Bounty Office | REG | Earth | +15 gold, +15 res, +10 esp | Hunter and Ready 1983; Hack the Pentagon 2016 | (tech had no building) |
| CYBERPUNK (162) | HZ_COMPUTER_EMERGENCY_RESPONSE_TEAM | Computer Emergency Response Team | NW | Earth | +30 res, +20 gold, +10 esp, Great Spy 2 | CERT/CC Pittsburgh Nov 1988 after Morris worm | - |
| HZ_SUPER_GREENHOUSE_GASES (166) | HZ_GREENHOUSE_GAS_DESIGN_LAB | Greenhouse Gas Design Lab | REG | MARTIAN + Martian colony | +35 res, +15 gold, +8 cult | fluorinated super-greenhouse gases, 170 kt/yr for 70 K | Super-Greenhouse Works (WW, same tech); Martian CFC Generator (col 169) |
| HZ_SOLID_STATE_GREENHOUSE (169) | HZ_SILICA_AEROGEL_WORKS | Silica Aerogel Works | REG | MARTIAN + colony | +15 prod, +25 gold, +20 res, +1 health | Kistler 1931; Wordsworth et al. 2019 (tech pedia) | Aerogel Warming Canopy (MAR, col 169, the canopy this works supplies); core Aerogel Factory (Earth) |
| HZ_SOLID_STATE_GREENHOUSE (169) | HZ_MARTIAN_EXTENSION_SERVICE | Martian Extension Service | NW | MARTIAN + colony | +40 res, +30 gold, +20 cult, +15 prod, +2 happy | Smith-Lever Act 1914 extension service | Martian Ecopoiesis Bureau (NW, col 167) |
| HZ_AUTOMATED_MATHEMATICS (170) | HZ_VERIFIED_SOFTWARE_LAB | Verified Software Lab | REG | Earth | +25 res, +15 gold, +12 esp | seL4 (NICTA 2006, proof 2009) | Theorem Foundry (same tech) |
| HZ_EMERGENCY_PRESERVATION (170) | HZ_RESUSCITATION_RESEARCH_CENTRE | Resuscitation Research Centre | NW | Earth | +4 health, +30 res, +10 pct res, Great Doctor 3 | Peter Safar; International Resuscitation Research Center 1979 | Emergency Preservation Unit (same tech) |
| HZ_SOIL_GENESIS (170) | HZ_LICHEN_CRUST_NURSERY | Lichen Crust Nursery | REG | MARTIAN + colony | +8 prod, +20 res, +10 gold, +10 cult, +2 health | biological soil crusts; Xanthoria elegans 18 months outside ISS | Ecopoiesis Test Beds (MAR, col 167) |
| HZ_SOIL_GENESIS (170) | HZ_MARTIAN_SOIL_SURVEY | Martian Soil Survey | NW | MARTIAN + colony | +50 res, +30 gold, +20 cult, +15 prod, GS 2 | Dokuchaev 1883; soil survey | Martian Ecopoiesis Bureau (NW, col 167) |
| HZ_MICROBIAL_ELECTROSYNTHESIS (171) | HZ_ELECTROMETHANOGENESIS_PLANT | Electromethanogenesis Plant | REG | Earth, power | +16 prod, +15 gold, +8 res, air poll. -5 | electromethanogenesis (field from 2008) | Electrosynthesis Cell Hall (same tech; acetate for food, this one methane for storage) |
| HZ_RELATIVISTIC_GEODESY (171) | HZ_HEIGHT_DATUM_OFFICE | Height Datum Office | REG | Earth | +20 gold, +20 res, +2 health, edu 4 | Normaal Amsterdams Peil (Hudde 1683-84) | Optical Clock Network (same tech) |
| HZ_SYNTHETIC_TORPOR (171) | HZ_HIBERNATION_RESEARCH_INSTITUTE | Hibernation Research Institute | NW | CIS + SOL | +4 health, +1 happy, +40 res, +25 gold, Great Doctor 2 | fat-tailed dwarf lemur; bear torpor | Torpor Ward (same tech, CIS+SOL) |
| HZ_WASTE_TRANSMUTATION (173) | HZ_ACTINIDE_PARTITIONING_PLANT | Actinide Partitioning Plant | REG | Earth, power | +15 prod, +15 gold, +15 res | PUREX 1949; TRUEX; DIAMEX | Transmutation Reactor (same tech) |
| SPACEPUNK (176) | HZ_FUSION_PELLET_FACTORY | Fusion Pellet Factory | REG | CIS + SOL | +25 prod, +40 gold, +30 res, +1 happy | Project Daedalus 1973-78 (pellets) | Beam-Fed Smelting Hall (col 176) |
| SPACEPUNK (176) | HZ_PROJECT_DRAGONFLY | Project Dragonfly (study) | WW | CIS + SOL | +165 res, +60 cult, +40 gold, +3 happy, GS 4 | i4is laser-sail probe study 2013-2015 (published proposal) | Heliocentric Power Grid (WW, col 176) |
| HZ_ARTIFICIAL_LUNAR_ATMOSPHERE (177) | HZ_EXOSPHERE_WATCH_STATION | Exosphere Watch Station | REG | LUNAR + lunar base | +70 res, +20 gold, +10 prod | LADEE 2013-14; lunar exosphere | (tech had no building) |
| HZ_ARTIFICIAL_LUNAR_ATMOSPHERE (177) | HZ_LUNAR_AIR_COMMISSION | Lunar Air Commission | NW | LUNAR + lunar base | +40 res, +30 gold, +20 cult, +2 happy | Vondrak 1974 (tech pedia) | - |
| HZ_ATMOSPHERIC_FREEZE_OUT (178) | HZ_DRY_ICE_QUARRY | Dry Ice Quarry | REG | VENUSIAN + Venus colony | +25 prod, +45 gold, +20 res, -5 pct maint. | Birch 1991 freeze-out | Venus Magnesium and Calcium Mine (VEN, col 167) |
| HZ_ATMOSPHERIC_FREEZE_OUT (178) | HZ_CARBON_ICE_BURIAL_AUTHORITY | Carbon Ice Burial Authority | NW | VENUSIAN + Venus colony | +30 prod, +40 gold, +20 res | Birch burial; Bullock and Grinspoon carbonate sink | Venus Shade Directorate (NW, col 169, the shade before this step) |
| HZ_OFF_WORLD_HERITAGE (178) | HZ_SPACECRAFT_CONSERVATION_WORKSHOP | Spacecraft Conservation Workshop | REG | CIS + SOL | +50 cult, +20 gold, +20 res, +5 prod, +2 happy | Udvar-Hazy Center restoration wing 2010 | Landing Site Reserve (same tech) |
| HZ_LOW_ENERGY_TRANSFERS (179) | HZ_SLOW_CARGO_TERMINAL | Slow Cargo Terminal | REG | CIS + SOL | +22 prod, +70 gold, +10 res | Hiten 1991 ballistic capture; CAPSTONE 2022 | Transfer Planning Office (same tech) |
| HZ_ROLLING_STEWARDSHIP (179) | HZ_NUCLEAR_WASTE_FUND_OFFICE | Nuclear Waste Fund Office | REG | Earth | +50 gold, +20 res, +2 health, -10 pct maint. | US Nuclear Waste Fund (1982 Act) | Stewardship Chapter House (same tech) |
| HZ_LUNAR_BIOREPOSITORY (181) | HZ_COLD_TRAP_STATION | Cold Trap Station | REG | LUNAR + lunar base | +25 prod, +50 res, +30 gold | Hermite crater 26 K (LRO 2009) | Lunar Cell Vault (same tech; the vault stores, the station keeps the cold traps and cuts ice) |
| HZ_ENGINEERED_RADIORESISTANCE (183) | HZ_RADIOPROTECTANT_PHARMACY | Radioprotectant Pharmacy | REG | CIS + SOL | +4 health, +1 happy, +30 gold, +30 res, 1 Doctor | amifostine | Radioresistance Clinic (same tech) |
| HZ_PULSAR_TIMESCALE (183) | HZ_PULSAR_CLOCK_TOWER | Pulsar Clock Tower | REG | Earth | +40 res, +30 cult, +20 gold, +2 happy, edu 6 | Gdansk pulsar clock, St. Catherine's 2011 | Pulsar Timing Array (same tech) |
| HZ_DEEP_SPACE_PARALLAX (184) | HZ_ASTROMETRIC_CATALOGUE_OFFICE | Astrometric Catalogue Office | REG | CIS + SOL | +70 res, +10 gold, +10 cult, GS 2 | Hipparcos 1989-93, Gaia 2013-2025 | Parallax Baseline Station (same tech) |
| HZ_RED_DWARF_HABITABILITY (184) | HZ_STELLAR_FLARE_WATCH | Stellar Flare Watch | REG | CIS + SOL | +60 res, +20 gold, +2 health, +1 happy, GS 1 | Proxima Centauri flares; Evryscope | Terminator Climate Laboratory (same tech) |
| HZ_WAIT_CALCULATION (184) | HZ_LONG_TERM_TRUST_OFFICE | Long-Term Trust Office | REG | Earth | +70 gold, +25 res, +25 cult, +1 happy, -5 pct maint. | Benjamin Franklin's 1789 bequest to Boston | Wait Calculation Bureau (NW, same tech) |

Where: each item goes where its technology's own buildings go (techdump.txt): Earth techs Earth; Torpor, Spacepunk,
Off-World Heritage, Low-Energy Transfers, Radioresistance, Parallax, Red Dwarf in orbit (CISLUNAR + SOLAR_SYSTEM, as
Torpor Ward / Landing Site Reserve / Transfer Planning Office / Radioresistance Clinic); Mars / Moon / Venus items
on the named world with the colony core (BUILDING_SPACE_COLONY_MARTIAN / _LUNAR_BASE / _VENUS) in
PrereqInCityBuildings, as Lunar Cell Vault. No food and no property in space (generator asserts it).

Kinds per need-2 row (decision 4.3, one ordinary + one wonder): Nanopunk, Biopunk, Crystalpunk (WW), Cyberpunk,
Solid-State Greenhouse, Soil Genesis, Spacepunk (WW), Artificial Lunar Atmosphere, Atmospheric Freeze-Out.

## 2. Numbers (decision 4.4 - 4.8)

Prices: house rule via cost_r17 (cost check: 0 PRICE lines). Ratings: REG 1/1/1/1, NW 1/0/0/1, WW 2/0/1/2;
iHurryCostModifier 100 Earth / 10000 space; iAsset 4 / 10 / 10 Earth WW, 20 space WW; iConquestProb 75 Earth REG,
66 space REG, NW 0 + bNeverCapture, WW 100 + bNukeImmune. No ObsoleteTech (late buildings, as the live neighbours).
Value tool (value_FS.tsv): 0 flagged. Changes made to pass it: crime -4 / -10 removed from Bug Bounty Office and CERT
(the model values crime at TRA very high: -4 crime = 68.7 per turn, -10 = 139.5, which put CERT above p75); Biological
Parts Registry got +1 health and gold (was DOMINATED by Hanlin Academy); Greenhouse Gas Design Lab +8 culture
(DOMINATED by core Martian Hydroponics Complex, an OVERPOWERED core building at iCost 905); Dry Ice Quarry -5 pct
maintenance (DOMINATED by core Venus Arcology, OVERPOWERED, iCost 5294); Stellar Flare Watch Great Scientist 1
(DOMINATED by core Deep Space Recreated Ecosystem). Space caps of ROUND9_GUIDE 5 kept (validator R11-SPACE: the
Astrometric Catalogue Office was cut from 110 to 90 commerce).
Production share 14 / 27; every works / plant / factory / quarry / depot carries production.

## 3. Sources (cached in _work/src, first line of each file = URL; en.wikipedia unless noted)

Nanofiltration; Nanotoxicology; National_Nanotechnology_Initiative; Genspace; Do_it_yourself_biology;
Registry_of_Standard_Biological_Parts; BioBrick; Rehabilitation_robotics; Synthetic_opal; Opal; Platoon_automobile_;
Hydrothermal_synthesis; Bruno_Taut; Glass_Pavilion; de_Bruno_Taut (de.wikipedia: cycles published 1918 and 1919);
Bug_bounty_program; CERT_Coordination_Center; Computer_emergency_response_team; Terraforming_of_Mars; Aerogel;
Smith_Lever_Act_of_1914; Cooperative_extension_service; L4_microkernel_family; Peter_Safar; Biological_soil_crust;
Xanthoria_elegans; Vasily_Dokuchaev; Soil_survey; Electromethanogenesis; Amsterdam_Ordnance_Datum; Vertical_datum;
Human_hibernation; Nuclear_reprocessing; Project_Daedalus; Initiative_for_Interstellar_Studies; LADEE;
Atmosphere_of_the_Moon; Terraforming_of_Venus; Steven_F_Udvar_Hazy_Center; Hiten_spacecraft_; CAPSTONE_spacecraft_;
Nuclear_Waste_Policy_Act; Hermite_crater_; Amifostine; Pulsar_clock; Hipparcos; Gaia_spacecraft_; Proxima_Centauri;
Evryscope; Benjamin_Franklin_Institute_of_Technology. Facts from the live technology pedias (pack GameText, read
via techdump.txt): Wordsworth / Kerber / Cockell 2019 aerogel 2-3 cm (Solid-State Greenhouse); Vondrak 1974
(Artificial Lunar Atmosphere); Birch 1991, 90 times Earth's air (Atmospheric Freeze-Out); optical clocks feel
height (Relativistic Geodesy).

## 4. Doubts / UNVERIFIED

- Alpine Architecture: the sources give the title, the date of the sketches (1917, en) and publication as a picture
  cycle (1918 / 1919, de), Taut's crystal and glass vision (City Crown, Glass Pavilion) but no page describing the
  plates; "an architecture of glass for the high mountains" is my reading of title + context (UNVERIFIED wording).
  It is a published utopian proposal, not an engineering study; coordinator may judge if it fits 4.3 "real published
  proposal". cost_r17 check prints it WEAK against round 14's wonder_rebalance bar (113 < 180) - that bar cannot be
  met inside the value tool's 1.6 x median cap (160.7 per turn at this price); the value tool (round 17's bar) passes.
- Synthetic Opal Works: "settles silica spheres out of a liquid into ordered layers" describes the method in
  general terms (UNVERIFIED detail; sources give only the sphere lattice and Gilson 1974).
- Community Biology Lab / Biological Parts Registry: the closing sentences on what such a lab or registry does
  (courses, deep-frozen samples, shipping) are generic descriptions, not sourced facts.
- Project Dragonfly (study): the start year 2013, the 2014-2015 student competition and Andromeda feeding
  Breakthrough Starshot (2016) are sourced; a study by a small society is a thin anchor for a World Wonder - chosen
  because Daedalus, Icarus, Hyperion, Lyra, Starshot, Medusa and the Interplanetary Transport Network are taken as
  names, and the Bussard ramjet is shown infeasible on its own page (not sober).
- Alan Bond, Richard Vondrak, Mark Bullock, David Grinspoon, Richard Pethia, Bill Clinton are named in texts as
  authors of published work / public office holders, not as item names.
