# Batch UR (round 11 "Grandeur") - ships and aircraft of all ages

Author r11-ur, 2026-11-28. Plan: `content\r11\units\UNITS_PLAN_R11.tsv` rows `batch` = UR (32 slots), with
`UNITS_BRIEF_NOTES_R11.md`, `LINES_R11.md` and DECISIONS_R11 7. Generator `_work\gen_ur.py` (ONE table: every name,
number and text); XML is never edited by hand. All 32 planned slots are written; none dropped.

Files: `Modules\Horizons\Horizons_UR_CIV4UnitInfos.xml` (32 units), `Horizons_UR_CIV4ArtDefines_Unit.xml` (32 defines),
`zDepend_Horizons_UR_CIV4UnitInfos.xml` (29 merge entries = upgrade edges from live units),
`XML\GameText\Modules\Horizons\Horizons_UR_CIV4GameText.xml` (64 keys: name + pedia), `art_UR.tsv` (32 icons).
Tools in `_work`: `livexml_ur.py` (live units as the game merges them), `cols_ur.py` (one technology grid),
`gen_ur.py`, `diff_ur.py` -> `diff_ur.txt`, `role_scan_ur.py` -> `role_scan_ur.txt`, `verify_ur.py`, `peek_ur.py`,
`tags_ur.py`, `units_UR.tsv` (generated summary), `factcheck_UR.md`.

## 1. The list (names through `tools\names_r11.py --mine UR ...`: exit 0, all 32 free; `--batch UR`: 0 clashes)

Columns are on the ROUND-11 grid (`content\r11\weave\grid_after.tsv`, the architect's layout; live 1-24 unchanged),
because a round-11 technology's `x_new` cannot be compared with a live column (see 7.1).

| slot | Type | name | kind | technology (x, round-11 grid) | upgrades from -> to |
|---|---|---|---|---|---|
| UR01 | UNIT_HZ_PENTEKONTER | Pentekonter | sea explorer / escort | TECH_SEAFARING (31) | Outrigger -> Longship |
| UR02 | UNIT_HZ_URINATORES | Urinatores | sea worker | **TECH_HZ_ARTIFICIAL_HARBORS (45)**, preferred draft tech adopted (live fallback TECH_WATERPROOF_CONCRETE) | Workboat (Ancient) -> Workboat (Middle Ages) |
| UR03 | UNIT_HZ_WAA_KAULUA | Wa'a Kaulua | sea transport, Lapita culture | TECH_HZ_WIND_ROSE (39) | Lapita Voyaging Canoe -> Caravel |
| UR04 | UNIT_HZ_WOKOU_RAIDERS | Wokou Raiders | sea raider (pirate) | TECH_RUDDER (49) | Dragon Ship Pirate -> Barbary Corsair |
| UR05 | UNIT_HZ_HEAVY_FRIGATE | Heavy Frigate | warship | TECH_SEXTANT (70) | Frigate -> Iron Frigate |
| UR06 | UNIT_HZ_SCREW_SHIP_OF_THE_LINE | Screw Ship of the Line | warship | TECH_SCREW_PROPELLER (80) | Ship of the Line -> Pre-Dreadnought |
| UR07 | UNIT_HZ_COMMERCE_RAIDER | Commerce Raider | sea raider | TECH_STEAM_POWER (79) | Privateer -> Assault Ship |
| UR08 | UNIT_HZ_BUCKET_DREDGER | Bucket Dredger | sea worker | TECH_CIVIL_ENGINEERING (85), PROVISIONAL (prefers TECH_HZ_STEAM_DREDGING, not yet in the plan) | Workboat (Modern) -> Platform Supply Vessel |
| UR09 | UNIT_HZ_DESTROYER_TENDER | Destroyer Tender | naval support, repairs ships | TECH_LOGISTICS (101) | - -> Fleet Replenishment Ship |
| UR10 | UNIT_HZ_FLEET_REPLENISHMENT_SHIP | Fleet Replenishment Ship | naval support | TECH_HZ_SATELLITE_NAVIGATION (121) | Destroyer Tender -> - |
| UR11 | UNIT_HZ_MISSILE_BOAT | Missile Boat | fast attack craft | TECH_GUIDED_WEAPONS (111) | Torpedo Boat, Motor Torpedo Boat -> Stealth Destroyer |
| UR12 | UNIT_HZ_OCEANOGRAPHIC_RESEARCH_SHIP | Oceanographic Research Ship | sea explorer | TECH_HZ_PLATE_TECTONICS (108) | Survey Ship -> Uncrewed Survey Vessel |
| UR13 | UNIT_HZ_UNCREWED_SURVEY_VESSEL | Uncrewed Survey Vessel | sea explorer | TECH_UNMANNED_NAVAL_VEHICLES (124) | Oceanographic Research Ship -> - |
| UR14 | UNIT_HZ_PLATFORM_SUPPLY_VESSEL | Platform Supply Vessel | sea worker | TECH_DEEP_SEA_EXPLORATION (106), PROVISIONAL (prefers TECH_HZ_OFFSHORE_ENGINEERING) | Bucket Dredger -> Constructor Ship |
| UR15 | UNIT_HZ_LANDING_HELICOPTER_DOCK | Landing Helicopter Dock | assault transport | TECH_COMPOSITES (112) | Landing Ship Tank -> Fusion Transport |
| UR16 | UNIT_HZ_MISSILE_BATTLECRUISER | Missile Battlecruiser | capital ship | TECH_HZ_INTEGRATED_AIR_DEFENSE (112) | Modern Battleship -> Railgun Battleship |
| UR17 | UNIT_HZ_RAILGUN_BATTLESHIP | Railgun Battleship | capital ship | TECH_MASS_DRIVER (142) | Missile Battlecruiser -> Fusion Battleship |
| UR18 | UNIT_HZ_CRUISE_MISSILE_SUBMARINE | Cruise Missile Submarine | submarine, missile carrier | TECH_UNMANNED_NAVAL_VEHICLES (124) | Nuclear Submarine, Stealth Submarine -> Fusion Submarine |
| UR19 | UNIT_HZ_EM_LAUNCH_CARRIER | Electromagnetic-Launch Carrier | carrier | TECH_MAGNETIC_LEVITATION (123) | Modern Carrier -> Drone Carrier |
| UR20 | UNIT_HZ_DRONE_CARRIER | Drone Carrier | carrier | TECH_AUTOMATED_ROBOTICS (143) | Electromagnetic-Launch Carrier -> Fusion Carrier |
| UR21 | UNIT_HZ_DIRECTED_ENERGY_DESTROYER | Directed-Energy Destroyer | destroyer, line end | TECH_OPTRONICS (160) | Fusion Destroyer, Unmanned Destroyer -> - |
| UR22 | UNIT_HZ_MOBILE_OFFSHORE_BASE | Mobile Offshore Base | transport, line end | TECH_MEGASTRUCTURE_ENGINEERING (159) | Fusion Transport -> - |
| UR23 | UNIT_HZ_ABYSSAL_SUBMARINE | Abyssal Submarine | submarine, line end | TECH_ABYSS_COLONIZATION (161) | Fusion Submarine -> - |
| UR24 | UNIT_HZ_LOYAL_WINGMAN | Loyal Wingman | fighter | TECH_AUTONOMOUS_VEHICLES (131) | Stealth Fighter, Stealth Interceptor -> Hypersonic Fighter |
| UR25 | UNIT_HZ_LONG_RANGE_STRIKE_BOMBER | Long-Range Strike Bomber | bomber | TECH_METAMATERIALS (131) | Stealth Bomber -> Orbital Bomber |
| UR26 | UNIT_HZ_COMBAT_DRONE | Unmanned Combat Aircraft | bomber | TECH_MILITARY_ROBOTICS (134) | Drone Tactical Bomber -> Boost-Glide Bomber |
| UR27 | UNIT_HZ_HIGH_ALTITUDE_PSEUDO_SATELLITE | High-Altitude Pseudo-Satellite | air recon | TECH_HZ_GRID_STORAGE (129) | Recon Drone -> Scramjet Reconnaissance Drone |
| UR28 | UNIT_HZ_SCRAMJET_RECON_DRONE | Scramjet Reconnaissance Drone | air recon, line end | TECH_HYPERSONIC_FLIGHT (142) | High-Altitude Pseudo-Satellite -> - |
| UR29 | UNIT_HZ_CRUISE_MISSILE | Cruise Missile | missile | TECH_HZ_SATELLITE_NAVIGATION (121) | Guided Missile -> Precision Attack Missile |
| UR30 | UNIT_HZ_HYPERSONIC_GLIDE_MISSILE | Hypersonic Glide Missile | missile, line end | TECH_HYPERSONIC_FLIGHT (142) | Precision Attack Missile -> - |
| UR31 | UNIT_HZ_TRANSATMOSPHERIC_STRIKE_CRAFT | Transatmospheric Strike Craft | bomber, line end | TECH_HZ_LAUNCH_LOOPS (171) | Boost-Glide Bomber -> - |
| UR32 | UNIT_HZ_OFFSHORE_PATROL_VESSEL | Offshore Patrol Vessel | patrol ship, line end | TECH_AQUACULTURE (121) | Coast Guard Cutter -> - |

Counts by era (of the technology): Ancient 1, Classical 2, Medieval 1, Renaissance 1, Industrial 3, Atomic 6,
Information 10, Nanotech 4, Transhuman 3, Stellar 1. Sea 24 (3 sea workers, 2 support ships, 2 explorers,
2 raiders, 3 transports, 2 carriers, 2 submarines + 1, 8 warships), air 8 (1 fighter, 3 bombers incl. the
spaceplane, 2 recon, 2 missiles).

## 2. Method, and every difference from the clone (`_work\diff_ur.txt` prints them; justified here)

Each unit = deep copy of the plan's `clone` AS MERGED IN THE GAME (`livexml_ur.py`: core, then MLF module folders in
order, files alphabetically - FindFirstFile, `CvXMLLoadUtilitySetMod.cpp` 380; later same-Type entries merged, lists
united). Common edits on all 32: Type; Description / Civilopedia keys; the clone's `Help` dropped (7 clones had one;
no UR unit has an Action - the lead's brief: Help only where an Action needs explaining); `MapCategoryTypes` =
`MAPCATEGORY_EARTH` (all clones already had it); `UnitUpgrades` = the plan's `upgrades_to` (none for line ends);
`ObsoleteTech` = the technology of the first upgrade target (pack convention, brief notes 1.4), dropped on line ends;
`PrereqTech` (7.1); `iCost`, `iCombat` / `iAirCombat` per 3; `iPower` scaled by new / old strength; `Capture` pointing
at the clone itself re-pointed at the new unit (workboats, missiles); `UnitMeshGroups` = the art donor's groups with
group 0's early art = the unit's own define (gives the button; Middle / Late tags of group 0 dropped). Clone
`TechTypes` (AND) kept when earlier than the main technology (all were). Per unit, beyond that:

- **Pentekonter**: `PrereqAndBuildings` Canoe Builder -> Shipwright (a plank-built galley; the gate of its target,
  the Longship).
- **Urinatores**: `iWorkRate` 150 -> 175 (between Workboat (Ancient) 150 and Workboat (Middle Ages) 200). Builds as
  the clone (incl. the GW / WI merges).
- **Wa'a Kaulua**: `iMoves` 3 -> 4; `iCargo` 2 + `SpecialCargo SPECIALUNIT_PEOPLE` + `DomainCargo DOMAIN_LAND` (the
  canoe that carried settlers; the clone lists SETTLER_SEA / ASSAULT_SEA without any cargo; Caravel has 1 PEOPLE).
  Keeps the clone's culture gate `BONUS_HZ_LAPITA` and Canoe Builder: it is the Lapita / Polynesian line.
- **Wokou Raiders**: `iMoves` 2 -> 3. Everything else as the Dragon Ship Pirate (pirate role, hidden nationality,
  Smuggler's Shanty, civics).
- **Heavy Frigate**: numbers only.
- **Screw Ship of the Line**: `iMoves` 4 -> 5; resources of its target the Pre-Dreadnought (`BonusType` COAL,
  `PrereqBonuses` STEEL or IRON wares) instead of iron + sulphur.
- **Commerce Raider**: `Combat` STEAM_SHIPS and the Ironclad's sub-combats plus the Privateer's `UNITCOMBAT_PIRATE`
  (brief notes 1.6); `iMoves` 5 -> 6; resources of the Ironclad (COAL + IRON or STEEL wares). Keeps the Privateer's
  hidden nationality, always-hostile, raider AIs, Shipwright and civics gate (its target, the Assault Ship, has the
  same civics).
- **Bucket Dredger**: `iWorkRate` 300 -> 350.
- **Destroyer Tender / Fleet Replenishment Ship**: made REPAIR / SUPPLY ships out of the hospital-ship clone: heals
  naval units only (`HealUnitCombatTypes` NAVAL 20/5 and 25/8; people healing, the disease
  `PropertyManipulators`, `UNITAI_PROPERTY_CONTROL_SEA`, the `UNITCOMBAT_HEALS_PEOPLE` sub-combat and the
  Hospital / Healthcare gate removed); FRS `iNumHealSupport` 5 -> 8, `iMoves` 4 -> 6. Naval Yard, resources and
  TrainCondition kept.
- **Missile Boat**: `iMoves` 6 -> 7 (keeps the MTB's attack bonuses against battleships and on the coast).
- **Oceanographic Research Ship / Uncrewed Survey Vessel**: `Combat` DIESEL_SHIPS (the coal-fired Survey Ship clone is
  STEAM); resources STEEL + PETROLEUM PRODUCTS (as the Coast Guard Cutter) instead of coal + iron.
- **Platform Supply Vessel**: `iWorkRate` 400 (Workboat (Modern) 300, Constructor Ship 500), `iMoves` 5.
- **Landing Helicopter Dock**: `iMoves` 7, `iCargo` 10 (LST 9, Fusion Transport 10).
- **Missile Battlecruiser**: `iMoves` 10, `iInterceptionProbability` 15 (its ship-borne air defence; 15 is the most
  that keeps the scan clean down to the Fusion Battleship, which has none).
- **Railgun Battleship**: `iMoves` 10, `iInterceptionProbability` 15 (role union with its source), `iBombardRate` 30.
- **Cruise Missile Submarine**: `iMoves` 8, `iCargo` 6 missiles (Nuclear 5, Stealth 3, Fusion 5).
- **EM-Launch / Drone Carrier**: `iMoves` 7, `iCargo` 8 / 9 (Modern Carrier 7, Fusion Carrier 10).
- **Directed-Energy Destroyer**: `iInterceptionProbability` 20 -> 40; `UNITAI_MISSILE_CARRIER_SEA` added (role
  union with the Unmanned Destroyer, brief notes 1.2).
- **Mobile Offshore Base**: `iMoves` 10 -> 7, `iCargo` 16.
- **Abyssal Submarine**: numbers only.
- **Loyal Wingman**: `iInterceptionProbability` 55 -> 70 and `UNITAI_ATTACK_AIR` (role union with the Stealth
  Interceptor, 80: the scan allows 15 below), `iAirRange` 18.
- **Long-Range Strike Bomber**: `iAirRange` 34, `iBombRate` 32. **Unmanned Combat Aircraft**: `iAirRange` 18,
  `iBombRate` 25. **Transatmospheric Strike Craft**: `iAirRange` 100, `iBombRate` 45.
- **High-Altitude Pseudo-Satellite**: `iAirRange` 60; the fuel gate (`PrereqBonuses` petroleum or biofuel) removed -
  it is solar-electric. Keeps Unmanned Aircraft, aluminium and the Secret Army Base gate of the Recon Drone.
- **Scramjet Reconnaissance Drone**: `iAirRange` 70; `PROMOTION_SENTRY3` added to the SR-71's Sentry I-II (the Recon
  Drone, its line, has I-III).
- **Install 2026-11-29 (decision 31)**: the engine never gives aircraft free SENTRY promotions (the bench, B2 "UM"),
  so the HAPS and the Scramjet Drone carry NO FreePromotions now (`gen_ur.py` drops the clone's list).
- **Cruise Missile**: `iAirRange` 5, `iBombRate` 24. **Hypersonic Glide Missile**: `iAirRange` 8, `iBombRate` 40.
- **Offshore Patrol Vessel**: `iMoves` 7.

Art: every define is a copy of the donor's live define, new Type, Button `Art/Interface/Buttons/Horizons/hz_<name>.dds`
and `fScale` = donor x factor (0.70 - 1.40; the factor per unit is in `gen_ur.py`, the result in `units_UR.tsv`). No
re-skins (no texture painting needed). The Commerce Raider shows the Ironclad (plan), all others their clone's model.

## 3. Numbers

Strength and cost are the plan's `strength_note` values (gap fillers between their line neighbours; bands of brief
notes 3), except four costs raised so that no unit has more strength per hammer than 1.05 x its best line neighbour
(`verify_ur.py`; ENGINE_FACTS_R8_UNITS 10.2 and the review fix of MC's Motor Torpedo Boat):

| unit | plan | staged | why |
|---|---|---|---|
| Destroyer Tender | s30 c1150 | s30 c1250 | 0.0261 per hammer above the Fleet Replenishment Ship's 0.0237 |
| Uncrewed Survey Vessel | s30 c1700 | s30 c1800 | above its source, the Oceanographic Research Ship |
| Long-Range Strike Bomber | s110 c3000 | s110 c3300 | 0.0367 above both the Stealth Bomber (0.0333) and the Orbital Bomber (0.0306) |
| Offshore Patrol Vessel | s60 c1500 | s60 c1700 | 0.040 above the Coast Guard Cutter (0.036) and the Stealth Destroyer of its column (0.039) |

Guide 4.2 ("units: the column's median unit cost"): the generator prints, per unit, the median cost of the live
generic units of the same domain within two live columns of its technology (`units_UR.tsv` column `median_cost`).
Combat ships sit within 0.7-1.3 x of it; the workers (Urinatores 170 vs 285, Bucket Dredger 650 vs 830, PSV 1100 vs
1420) are below, as live workboats are below the warships they are pooled with. Upkeep, asset, XP values: clone's.

## 4. Sources (every historical claim of the pedias; independent re-check in `_work\factcheck_UR.md`)

- `UNIT_HZ_PENTEKONTER`: Herodotus, Histories 1.163 (Phocaeans, the first long voyages, in pentekonters, not round
  ships; Adriatic, Tyrrhenia, Iberia, Tartessus) and 1.166 (Alalia: 60 Phocaean ships against 60 Carthaginian + 60
  Tyrrhenian, 40 Phocaean ships lost - a "Cadmean victory"); the Periplus of Hanno (Greek text, 60 pentekonters and
  colonists). Date "around 540 BC" for Alalia is the usual modern one (c. 540-535).
- `UNIT_HZ_URINATORES`: Herodotus 8.8 (Scyllias of Scione, best diver, deserts to the Greeks at Artemisium, 480 BC);
  Thucydides 7.25 (divers sawing off the Syracusan stakes, summer 413 BC); Epigraphic Database Heidelberg HD001468
  (Ostia, marble tablet of AD 150-151, dedicated by the "corpus urinatorum Ostiensium" s(ua) p(ecunia), titulature
  of Antoninus Pius trib. pot. XIIII cos. IIII) - web check 2026-11-28. The plan's "CIL VI 1872" is NOT used (unverified).
- `UNIT_HZ_WAA_KAULUA`: settlement of East Polynesia c. AD 1000-1300 (radiocarbon chronology, Wilmshurst et al.,
  PNAS 2011, gives Hawaii and New Zealand in the 13th century - the text says "between about AD 1000 and 1300");
  Hokule'a's 1976 voyage Hawaii - Tahiti navigated by Mau Piailug (d. 2010) - from memory, widely documented.
- `UNIT_HZ_WOKOU_RAIDERS`: Jiajing wokou raids - serious from the 1540s, peak 1555, subsided by 1567; Qi Jiguang's
  campaigns in Zhejiang (Taizhou 1561) and Fujian 1562-63; 1567 legal overseas trade from Yuegang (Haicheng county,
  Fujian) - web check 2026-11-28 (Wikipedia "Jiajing wokou raids", "Qi Jiguang", "Yuegang"; EBSCO research
  starter). Early wokou and Goryeo in the 14th century, mixed Chinese / Japanese / Portuguese crews: standard
  accounts (from memory).
- `UNIT_HZ_HEAVY_FRIGATE`: Naval Act of 1794 (six frigates, three of 44 guns), Joshua Humphreys, USS Constitution
  launched Boston 21 October 1797, defeat of HMS Guerriere 19 August 1812, "Old Ironsides", still in commission
  (US Navy / Naval History and Heritage Command histories; from memory, well documented).
- `UNIT_HZ_SCREW_SHIP_OF_THE_LINE`: Napoleon (Dupuy de Lome, launched 1850, first purpose-built steam ship of the
  line, more than 12 knots on trials), HMS Agamemnon launched 1852, conversions of sailing ships, Crimean War use,
  steamers lashed alongside sailing ships at Sevastopol 17 October 1854, Gloire 1859 and Warrior 1860 (from memory;
  standard naval history, e.g. Lambert, Battleships in Transition).
- `UNIT_HZ_COMMERCE_RAIDER`: CSS Alabama (built Birkenhead, commissioned off the Azores August 1862, Raphael Semmes,
  about 65 prizes, sunk by USS Kearsarge off Cherbourg 19 June 1864, Geneva arbitration 1872); SMS Emden 1914:
  23-25 merchant ships taken or sunk (sources differ - the text says "more than twenty"), Penang 28 October 1914,
  Battle of Cocos 9 November 1914 against HMAS Sydney - web check 2026-11-28 (Royal Australian Navy history page,
  Australian War Memorial).
- `UNIT_HZ_BUCKET_DREDGER`: Borel and Lavalley, contractors of the Suez Canal Company, designed, built and operated
  the dredgers that finished the excavation 1864-1869 after forced labour was stopped; endless chain of scoops,
  chutes; flooding the ground because dredging was cheaper than dry digging - web check 2026-11-28 (Wikipedia
  "Alexandre Lavalley", Borel 1867 "On the steam dredgers employed in the excavation of the isthmus of Suez");
  opening 17 November 1869; Clyde dredging making Glasgow a seaport (round-11 Harbor draft row, standard).
- `UNIT_HZ_DESTROYER_TENDER`: USS Melville (Destroyer Tender No. 2) arrived at Queenstown 22 May 1917 as flotilla
  repair ship - web check 2026-11-28 (NHHC, Wikipedia "USS Melville (AD-2)"); USS Dixie commissioned 1940, Pacific,
  Korea, Vietnam - from memory (DANFS); "last American destroyer tenders withdrawn in the 1990s": Yellowstone class
  1980-1996, Shenandoah (AD-44) decommissioned 3 September 1996 - web check 2026-11-28 (NavSource, FAS, Wikipedia).
- `UNIT_HZ_FLEET_REPLENISHMENT_SHIP`: Pacific fleet train; USS Sacramento (AOE-1) commissioned 14 March 1964; Supply
  class, USNS Supply 1994, four ships (from memory, DANFS / NVR).
- `UNIT_HZ_MISSILE_BOAT`: Project 183R Komar with two P-15 (Styx), over 100 built from 1959; Eilat sunk 21 October
  1967 off Port Said; Battle of Latakia 6-7 October 1973 (from memory, standard).
- `UNIT_HZ_OCEANOGRAPHIC_RESEARCH_SHIP`: Glomar Challenger launched 1968, Deep Sea Drilling Project, Leg 3 Dakar - Rio,
  December 1968 - January 1969, basal sediment age increasing with distance from the ridge axis - web check 2026-11-28
  (TAMU ODP history page, UCSD Leg 3 highlights); retired 1983 (from memory).
- `UNIT_HZ_UNCREWED_SURVEY_VESSEL`: Seabed 2030 launched 2017 (Nippon Foundation - GEBCO), satellite altimetry maps
  (from memory).
- `UNIT_HZ_PLATFORM_SUPPLY_VESSEL`: Ebb Tide designed by Alden J. "Doc" Laborde (d. 2014), 1955-56, forward bridge
  and long open aft deck, first purpose-built; earlier war-surplus craft, fishing boats and shrimp trawlers - web
  check 2026-11-28 (Wikipedia "Ebb Tide (ship)", Offshore magazine); Ekofisk 1969, Forties 1970 (standard).
- `UNIT_HZ_LANDING_HELICOPTER_DOCK`: USS Tarawa (LHA-1) commissioned 1976, USS Wasp (LHD-1) 1989, first LHD (from
  memory, NVR).
- `UNIT_HZ_MISSILE_BATTLECRUISER`: Project 1144 Orlan, Kirov commissioned 30 December 1980, about 252 m, 24,000-28,000 t
  full load (sources differ - text "some 25,000"), 20 P-700 Granit, four ships 1974-1998; Iowa reactivations
  1982-1988 with Tomahawk / Harpoon (from memory).
- `UNIT_HZ_RAILGUN_BATTLESHIP`: ONR railgun 33 MJ shot at Dahlgren on 10 December 2010 (world record) - web check
  2026-11-28 (ONR press release 2010, Guinness); Zumwalt commissioned 2016, integrated power system; programme
  paused at the end of 2021, funding zeroed in the FY2022 request of 28 May 2021 - web check 2026-11-28 (AP / Military
  Times 1 July 2021, Military.com, The War Zone).
- `UNIT_HZ_CRUISE_MISSILE_SUBMARINE`: Regulus boats of the 1950s; Ohio SSGN conversions 2002-2008, 22 tubes x 7
  Tomahawk = 154, two lockout tubes, 66 special forces, USS Ohio back in service 2006 (from memory, US Navy fact file).
- `UNIT_HZ_EM_LAUNCH_CARRIER`: EMALS linear induction motor; USS Gerald R. Ford commissioned 22 July 2017, AAG
  arresting gear; Fujian launched 17 June 2022 with electromagnetic catapults (from memory).
- `UNIT_HZ_DRONE_CARRIER`: X-47B first carrier catapult launch 14 May 2013 (USS George H.W. Bush), first arrested
  landing 10 July 2013 (from memory, US Navy).
- `UNIT_HZ_DIRECTED_ENERGY_DESTROYER`: LaWS (about 30 kW) on USS Ponce 2014; HELIOS (60 kW) on USS Preble 2022 (from
  memory, US Navy).
- `UNIT_HZ_MOBILE_OFFSHORE_BASE`: ONR MOB Science and Technology Program, semi-submersible modules joined into a deck
  up to 6,000 ft / about 2 km for conventional cargo aircraft - web check 2026-11-28 (DTIC ADA398863 final report,
  Wikipedia "Mobile offshore base"); Japanese Mega-Float, 1,000 m long, Tokyo Bay, aircraft tests September 1999 -
  October 2000 - web check 2026-11-28 (MLIT Japan page, Japan Times 6 July 2000).
- `UNIT_HZ_ABYSSAL_SUBMARINE`: Trieste, Piccard and Walsh, 23 January 1960, about 20 minutes on the bottom;
  Fendouzhe 10,909 m on 10 November 2020 (from memory, widely reported).
- `UNIT_HZ_LOYAL_WINGMAN`: XQ-58A first flight 5 March 2019; Australian Loyal Wingman / MQ-28 first flight 27 February
  2021 (from memory).
- `UNIT_HZ_LONG_RANGE_STRIKE_BOMBER`: 21 B-2 built; LRS-B contract October 2015; B-21 Raider named after the Doolittle
  raiders; first flight 10 November 2023 (from memory, USAF).
- `UNIT_HZ_COMBAT_DRONE`: X-45A first flight 22 May 2002, guided bomb drop 2004; X-47B first flight 2011; nEUROn
  first flight 2012 (from memory).
- `UNIT_HZ_HIGH_ALTITUDE_PSEUDO_SATELLITE`: Helios Prototype 96,863 ft on 13 August 2001 (NASA TM "Record High
  Altitude Flight to 96,863 Feet"), span about 75 m, lost 2003; 2022 flight of more than 64 days for the US Army,
  67 days in 2025 - web check 2026-11-28 (NTRS, space.com, AUSA, suasnews).
- `UNIT_HZ_SCRAMJET_RECON_DRONE`: X-43A Mach 9.6 on 16 November 2004; X-51A about 210 s of scramjet power 1 May 2013;
  SR-72 proposal 2013, Mach 6 (from memory).
- `UNIT_HZ_CRUISE_MISSILE`: V-1 1944; Tomahawk in service 1983, 288 fired in the Gulf War 1991; GPS from the Block III
  of 1993 (from memory).
- `UNIT_HZ_HYPERSONIC_GLIDE_MISSILE`: HTV-2 flights 22 April 2010 and 11 August 2011; Avangard in service December
  2019; DF-17 parade October 2019 (from memory).
- `UNIT_HZ_TRANSATMOSPHERIC_STRIKE_CRAFT`: NASP / X-30 announced in the 1986 State of the Union, cancelled 1993;
  SABRE grew from the HOTOL engine work of the 1980s, Skylon revealed 1993 - web check 2026-11-28 (Wikipedia
  "Skylon (spacecraft)", "SABRE (rocket engine)").
- `UNIT_HZ_OFFSHORE_PATROL_VESSEL`: UNCLOS signed Montego Bay 10 December 1982, in force 16 November 1994, EEZ 200 nm;
  Cod Wars 1958-1976 (from memory, UN treaty records).

## 5. Gates of every new upgrade edge (DECISIONS_R11 7.4; `_work\role_scan_ur.txt` lists all 52 edges)

39 edges: the target has no gate the source lacks, so it is "available" wherever the source is. 13 edges: the target
needs something the source does not; there the source simply stays trainable longer (later or never hidden), never
earlier - acceptable in each case:
- Outrigger -> Pentekonter, Wa'a Kaulua -> Caravel: the target needs a Shipwright (the source a Canoe Builder).
- Privateer -> Commerce Raider, Ship of the Line -> Screw Ship of the Line: the target needs coal + iron or steel wares.
- Heavy Frigate -> Iron Frigate: the same pair as the live Frigate -> Iron Frigate edge (iron wares + sulphur, roles
  swapped between BonusType and PrereqBonuses) - not a real extra gate.
- Survey Ship -> Oceanographic Research Ship: steel wares + petroleum products.
- Missile Boat -> Stealth Destroyer: petroleum or uranium (the live MTB -> Stealth Destroyer edge has the same).
- Stealth Submarine -> Cruise Missile Submarine: uranium (the Nuclear Submarine clone's gate).
- Stealth Interceptor -> Loyal Wingman: aluminium wares as BonusType; Loyal Wingman -> Hypersonic Fighter: ammunition
  (live Stealth Fighter -> Hypersonic Fighter has the same).
- HAPS -> Scramjet Recon Drone: aircraft, microchips, petroleum, aluminium (the SR-71 clone's gates; HAPS has none of
  the fuel ones).
- Long-Range Strike Bomber -> Orbital Bomber: aluminium as BonusType (live Stealth Bomber -> Orbital Bomber same).
- Unmanned Combat Aircraft -> Boost-Glide Bomber: aircraft + computers.
The reverse (a source with gates its NEW target lacks) is what hides a source; it happens on Drone -> HAPS (HAPS has no
fuel gate): the Recon Drone, a line end until now, is hidden from x129 where HAPS can be built - intended.

## 6. Checks (last run 2026-11-28)

- `python tools\names_r11.py --batch UR`: 32 entries, 0 clashes.
- `python tools\validate_r11.py staging\UR`: `ERRORS: 0  WARNINGS: 0` (29 R11-CUT exemptions X4: merge entries that
  only add an upgrade edge).
- `python _work\role_scan_ur.py`: `RESULT: 52 edges, 0 with a role lost, 0 with a target not later, 0 hidden-line
  faults`, 6 losses inherited from the live line (the live source already loses the same AI role at the same target:
  Lapita -> Caravel ASSAULT/SETTLER_SEA, Frigate -> Iron Frigate EXPLORE_SEA, Ship of the Line -> Pre-Dreadnought
  SETTLER_SEA, MTB -> Stealth Destroyer PIRATE_SEA, Stealth Fighter -> Hypersonic Fighter ATTACK_AIR, Modern
  Battleship -> Fusion Battleship MISSILE_CARRIER_SEA), 1 optional edge (Torpedo Boat -> Missile Boat would lose
  ASSAULT_SEA, but the Torpedo Boat keeps its live targets and is not hidden earlier). Nine live line ends get their
  first target (Coast Guard Cutter, Recon Drone, Fusion Destroyer, Unmanned Destroyer, Fusion Submarine, Fusion
  Transport, Precision Attack Missile, Drone Tactical Bomber, Boost-Glide Bomber) - each target keeps the source's
  roles.
- `python _work\verify_ur.py`: `VERIFY UR: 0 errors, 0 warnings`.
- `content\r8\review\_work\r8-rev-units\schema_order.py staging\UR`: art defines and merge file 0; the unit file
  reports the same classes as the installed MC batch (live tag order of the clones, `TrainCondition` as a DLL-read
  tag outside the XDR schema) - inherited from live entries that load today, not faults.

## 7. Open / unsure

1. **Columns.** `TECH_PLAN_R11.tsv` now holds 47 round-11 techs and its `x_new` is a NEW grid (279 of 316 pack techs
   moved). The generator therefore compares on `weave\grid_after.tsv` (`cols_ur.py`). If the architect's layout
   changes, re-run `gen_ur.py` (the preferred-tech test is re-done at every run). The units brief notes and plan
   `tech_col` are live columns.
2. Urinatores moved to the Harbor thread's TECH_HZ_ARTIFICIAL_HARBORS (x45, between x22 and x49) per DECISIONS 7.2;
   Bucket Dredger and PSV stay PROVISIONAL on live techs until TECH_HZ_STEAM_DREDGING / TECH_HZ_OFFSHORE_ENGINEERING
   enter the plan.
3. Merge entries into PACK units (Lapita canoe WC, Motor Torpedo Boat and Survey Ship MC, Boost-Glide Bomber MD) have
   no precedent in earlier rounds (all earlier zDepend unit merges name core units). Mechanism is the same
   (`zDepend_Horizons_UR_...` sorts after `Horizons_MC/MD/WC_...` in the folder), so it should work - UNVERIFIED in game.
4. The Destroyer Tender at x101 comes before the Hospital Ship II (live x103 on the new grid); both heal ships; the
   tender is cheaper per heal point but cannot heal people or fight disease.
5. Facts marked "from memory" in 4 are standard reference facts not re-checked on the web; `factcheck_UR.md` lists
   what was checked and corrected.

## 8. For other batches

- NB / NA promotions: "Damage Control" (ships heal at sea) and "Replenishment at Sea" would suit the tender / FRS;
  "Point Defence" for the Missile Battlecruiser / DED; "Electronic Warfare" for Loyal Wingman.
- A project "Seabed 2030" (complete map of the ocean floor) for JB; a "Fleet Train" national wonder for the Harbor
  thread (RO).
