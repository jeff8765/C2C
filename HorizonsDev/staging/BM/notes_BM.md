# Batch BM "Wardens" - notes (round 9 "Firmament")

Author: r9-bm, 2026-11-15. Everything below the line "Table" is written by `_work\gen_bm.py` from its one table;
this head is a string in the same generator. Files:

| file | what |
|---|---|
| `Modules\Horizons\Horizons_BM_CIV4BuildingInfos.xml` | 33 buildings: 28 ordinary, 5 National Wonders |
| `XML\GameText\Modules\Horizons\Horizons_BM_CIV4GameText.xml` | 99 texts (name, pedia, strategy) |
| `art_BM.tsv` | 33 icons, 5 splashes (one per National Wonder) |
| `_work\gen_bm.py` | the table and the writer |
| `_work\verify_bm.py` | this batch's own rules (slots, quotas, caps, texts) - run after the generator |

## Design

What keeps half a million people in a hull alive and unconquered. Main outputs, as guide 6.2 asks: city defence
(`iDefense`, `iBombardDefense`, `iLineOfSight`, `iAdjacentDamagePercent`, defence recovery), espionage and espionage
defence, crime and disease sources (`PropertyManipulators`, constant sources), flammability (the static `Properties`
form that the live Deep Space Shielding and round 8's buildings use), unit experience, Civil Warden and Investigator
slots, and Preparedness. Little else: four buildings give some gold (customs, fines), one +5 production (salvage), one
National Wonder +20 culture. No food, no per-citizen effect, no research.

* **Categories**: every building lists exactly `MAPCATEGORY_CISLUNAR` and `MAPCATEGORY_SOLAR_SYSTEM` (guide 2); no
  terrain or feature gates.
* **Costs**: `rule_REG` / `rule_NW` of `content\r8\cost_levels_r8.tsv` at the technology's `cost_col` from
  `SLOTS_R9.tsv` (read through `tools_wip\hz_r9.py`), exactly; for the two moved slots the cost column of the
  technology the building now sits on.
* **Experience** (guide 6.2: at most 3 per building, at most eight buildings): 7 buildings, each one unit combat. The
  combats are the main combat types of the live units an orbital city can train (scan of every `*UnitInfos*.xml` under
  `Assets`, 2026-11-15): `UNITCOMBAT_NUCLEAR_SPACESHIP` (Patrol Corvette, Escort Frigate, Strike Carrier, Attack Ship,
  Orbital / Torch Interceptor ...), `_ANTIMATTER_SPACESHIP` (Bombardment Monitor, the flagships), `_ROBOT` (Cislunar /
  Deep Space / Planetary Infantry, Swarm Guardian), `_HITECH` (Boarding Marines - unlocked by Nanoshielding, the
  technology of the Boarding Drill Hall - and Void Marines), `_LAW_ENFORCEMENT` (Police / Constabulary Cutter),
  `_HEALTH_CARE` (Rescue Tender, Fleet Hospital Ship). The engine adds the city's free experience of the unit's MAIN
  combat type and of each sub-combat (`engine\c2c\Sources\CvCity.cpp :: getProductionExperience` 3231-3242); most
  space units carry no sub-combats, so the main type is what counts.
* **Preparedness** (round 8's `PROPERTY_HZ_PREPAREDNESS`, block of `staging\YP\preparedness_block.md`): YP's notes say
  the property acts in space cities - its five good levels carry no map category and YP made three space source
  buildings (YP notes, "Space" and decision 4) - so it is used, on exactly six buildings: medium 5 on the Automatic
  Hatch Network, the Debris Catalogue Office and the Morphing Rescue Swarm (buildings whose main purpose is disaster
  readiness), large 10 on three National Wonders (Rescue Coordination Centre, Earthguard Directorate, Continuity
  Directorate). Behind the generator switch `USE_PREPAREDNESS` (off together with YP).
* **Defence recovery** (`iBuildingDefenseRecoverySpeedModifier`) only works on a building that also has `iDefense`
  (`CvCity.cpp` 4883-4885) - both buildings that carry it have.
* **`iAllCityDefense`** (Earthguard Directorate, 10) is applied to the PLAYER: every city of the empire, Earth's
  included (`CvPlayer.cpp` 7558 `changeCityDefenseModifier`) - the guide's "planetary-defence stations that also guard
  Earth". Live National Wonder precedent: `NationalWonders_CIV4BuildingInfos.xml` 1236 (10).
* **Percent modifiers**: no ordinary building has an economic one; two National Wonders have one each (Cipher Bureau
  +5 percent espionage, Picket Fleet Academy +5 percent production of Anti-Matter Spaceships - `UnitCombatProdModifiers` since the review,
  decision 21; NW cap 8). Defence recovery (two
  ordinary buildings, 25 and 15) and all-city defence (one National Wonder) are defence, not economy modifiers; the
  validator agrees (no R9-E6 / R9-E16 finding on them). An `iNukeModifier` -20 on the Annihilation Safety Office was
  taken out after the validator's R9-E16 warning (percent above 3).
* **Requirements** inside the batch: Habitat Cipher Bureau needs a Customs Scanning Hall, Earthguard Directorate a
  Debris Catalogue Office, Continuity Directorate a Screened Command Post, Picket Fleet Academy a Laser Point-Defence
  Ring, each in the same city and each unlocked no later than the wonder. Nothing references another round-9 batch
  or makes a round-9 building a requirement of anything live.

## Doubts and open points

* `PROPERTY_FLAMMABILITY` in space cities - READ by the reviewer (2026-11-15): the property has no levels, no
  decay and no map category (`Assets\XML\GameInfo\CIV4PropertyInfos.xml`); it acts only through the seven city-fire
  event triggers of `Assets\XML\Events\CIV4EventTriggerInfos.xml` (`EVENTTRIGGER_CITY_FIRE_LOWEST` ... `_HIGHEST`,
  `_INDUSTRIAL_FIRE`, `_CIGARETTE_SMOKER`: `PrereqMinProperties` flammability 5 / 25 / 50 / 100 / 150, no map
  category, no building or terrain gate), so a fire can strike an orbital city whenever its flammability is 5 or
  more. The static `Properties` form used here is right for this property: a `PROPERTYSOURCE_CONSTANT` would add its
  amount EVERY turn without limit, since flammability is not a source-drain property (`CvPropertySource.cpp`
  `CvPropertySourceConstant::getSourcePredict`; `CvProperties.cpp` `clearForRecalculate` keeps only source-drain
  values). Lowering it below 0 does nothing more. The six flammability lines are a side effect; nothing depends on
  them.
* Two buildings (Ablative Hull Armour, Passive Sensor Picket) are extrapolations; their pedias are kept in the
  60-110 word band and claim no history beyond what is sourced.
* The Earthguard Directorate's all-city defence also reaches Earth cities - intended (guide 6.2, decision 15), but
  it is the one effect of the batch that leaves its own city.
* City defence was halved in the review (decisions 13 and 15): +365 percent / bombard +145 as staged, now +171 /
  +74 (`verify_bm.py` prints the sums and holds them at or below 185 / 75).

## Validation (2026-11-15)

* `validate_r9.py staging\BM`: `ERRORS: 0  WARNINGS: 3` - the two slot moves (R9-L1, legal, reasons below) and
  R9-BM2 (Preparedness on six buildings; YP's notes say it acts in space - see Design).
* `_work\verify_bm.py`: `BM CHECK: 0 errors`. `names_r9.py --batch BM`: 0 clashes.
* Fixed after the first validator run: FLAVOR_HAPPY does not exist (now GROWTH); the nuke modifier was removed;
  five Strategy texts cut to two sentences.

## Review (2026-11-15)

Reviewed through this generator; the full record is `content\r9\review\REVIEW_BM.md`. Four subjects replaced on
their own technologies (Whipple Bumper Yard -> Civil Defence Shelters, Hardened Command Post -> Screened Command
Post, Replicator Firebreak Ring -> Stray Machine Patrol, Breach-Plug Lockers -> Morphing Rescue Swarm), city defence
halved, several facts corrected. The validation lines above are the author's; the review's own runs are in the
review file.

## For a later round

* A space police / customs UNIT line (round 8's research found none for crime in space beyond the two cutters) and a
  promotion line for space hulls - not this round's scope (decision 1).

## Slot moves (guide 4)

| slot technology | building now on | reason |
|---|---|---|
| TECH_ION_BEAMS (cost column 107) | TECH_HZ_MACHINE_ETHICS (cost column 106) | Ion Beams already gives orbital cities three buildings (Cislunar Ion Cannon, Cislunar Space Junk Removal, Zeus Cannon); its one honest warden subject, an ion-beam shepherd for debris, is the live Space Junk Removal. Moved to Machine Ethics (cost column 106, cis_n 0): the review of autonomous weapons is a defence subject that orbit lacks. |
| TECH_PHASING (cost column 135) | TECH_ANTIMATTER_ROCKETS (cost column 132) | Phasing (a "fill" slot) is phase-shifting through matter - nothing a hard-science warden service can honestly follow from. Moved to Antimatter Rockets (cost column 132, cis_n 1): the exclusion lanes that keep a torch drive's exhaust off a habitat. |

## Table

| Type | name | class | technology (slot) | era | cost | effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_KEYED_ARMOURY | Keyed Armoury | REG | TECH_BIOMETRIC_WARFARE | Nanotech | 3245 | +10 percent defence; crime -15 a turn |
| BUILDING_HZ_THERMAL_DECOY_FIELD | Thermal Decoy Field | REG | TECH_INVISIBILITY | Nanotech | 3245 | +5 percent defence, +8 bombard defence, +5 espionage defence |
| BUILDING_HZ_ARRIVALS_QUARANTINE_DOCK | Arrivals Quarantine Dock | REG | TECH_PROTOTYPED_PATHOGENS | Nanotech | 3245 | +1 health, +10 espionage; disease -20 a turn |
| BUILDING_HZ_HULL_CONSTABULARY | Hull Constabulary | REG | TECH_ELECTRIC_ARC_WEAPONRY | Nanotech | 3385 | crime -25 a turn; law-enforcement units trained here +2 experience; 1 Civil Warden slot |
| BUILDING_HZ_CUSTOMS_SCANNING_HALL | Customs Scanning Hall | REG | TECH_MASS_SURVEILLANCE | Nanotech | 3385 | +10 gold, +15 espionage, +10 espionage defence; crime -10 a turn |
| BUILDING_HZ_ACOUSTIC_FIRE_BRIGADE | Acoustic Fire Brigade | REG | TECH_ACOUSTIC_WEAPONRY | Nanotech | 3525 | +1 happiness, +1 health; flammability -20 |
| BUILDING_HZ_SCREENED_COMMAND_POST | Screened Command Post | REG | TECH_ELECTROMAGNETIC_FIELD_SHIELDING | Nanotech | 3805 | +10 percent defence, +5 bombard defence, +15 espionage defence |
| BUILDING_HZ_AUTOMATIC_HATCH_NETWORK | Automatic Hatch Network | REG | TECH_NANOELECTRONICS | Nanotech | 3805 | +1 health; Preparedness +5 a turn; flammability -10 |
| BUILDING_HZ_PUNCTURE_REPAIR_SWARM | Puncture Repair Swarm | REG | TECH_NANOROBOTICS | Nanotech | 3975 | +5 percent defence, damaged defences recover 25 percent faster; +1 health |
| BUILDING_HZ_MILITIA_DRILL_HALL | Militia Drill Hall | REG | TECH_WARMACHINES | Nanotech | 3975 | +8 percent defence; robot units (station infantry, guardians) trained here +3 experience |
| BUILDING_HZ_WEAPONS_AUTONOMY_BOARD | Weapons Autonomy Board | REG | TECH_HZ_MACHINE_ETHICS (slot TECH_ION_BEAMS) | Nanotech | 4145 | +2 happiness, +10 espionage, +5 espionage defence |
| BUILDING_HZ_RESCUE_COORDINATION_CENTRE | Rescue Coordination Centre | NW | TECH_ORBITAL_FLIGHT | Nanotech | 8970 | National Wonder: +2 happiness, +2 health; Preparedness +10 a turn; 2 Civil Warden slots; rescue and hospital ships trained here +2 experience |
| BUILDING_HZ_PASSIVE_SENSOR_PICKET | Passive Sensor Picket | REG | TECH_CLOAKING | Nanotech | 4655 | +8 percent defence, +1 sight, +10 espionage, +10 espionage defence |
| BUILDING_HZ_OUTBREAK_ISOLATION_RING | Outbreak Isolation Ring | REG | TECH_DYSTOPIA_PATHOGENS | Nanotech | 4655 | +2 health; disease -30 a turn |
| BUILDING_HZ_HABITAT_CIPHER_BUREAU | Habitat Cipher Bureau | NW | TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY | Nanotech | 9310 | National Wonder: +40 espionage, +5 percent espionage, +30 espionage defence, 2 Investigator slots; needs a Customs Scanning Hall |
| BUILDING_HZ_CRYOGENIC_QUENCH_BRIGADE | Cryogenic Quench Brigade | REG | TECH_FROST_BEAMS | Transhuman | 5255 | +5 percent defence, +1 happiness; flammability -25 |
| BUILDING_HZ_CIVIL_DEFENCE_SHELTERS | Civil Defence Shelters | REG | TECH_SHIELDING | Transhuman | 5905 | +13 percent defence, +10 bombard defence |
| BUILDING_HZ_SYNTHETIC_WARDEN_CORPS | Synthetic Warden Corps | REG | TECH_SAPIENTROIDS | Transhuman | 6155 | crime -20 a turn; robot units trained here +2 experience; 1 Civil Warden slot |
| BUILDING_HZ_LASER_POINT_DEFENCE_RING | Laser Point-Defence Ring | REG | TECH_HZ_DIRECTED_ENERGY_DEFLECTION | Transhuman | 6655 | +13 percent defence, +10 bombard defence; enemy units next to the city take 10 percent damage each turn |
| BUILDING_HZ_ABLATIVE_HULL_ARMOUR | Ablative Hull Armour | REG | TECH_THERMAL_NEGATION | Transhuman | 6655 | +8 percent defence, +13 bombard defence; flammability -10 |
| BUILDING_HZ_DEBRIS_CATALOGUE_OFFICE | Debris Catalogue Office | REG | TECH_HZ_ORBITAL_DEBRIS_REMEDIATION | Transhuman | 6905 | +5 bombard defence, +1 sight, +10 espionage; Preparedness +5 a turn |
| BUILDING_HZ_BOARDING_DRILL_HALL | Boarding Drill Hall | REG | TECH_NANOSHIELDING | Transhuman | 6905 | +8 percent defence; marines (high-tech units) trained here +3 experience |
| BUILDING_HZ_EARTHGUARD_DIRECTORATE | Earthguard Directorate | NW | TECH_PLANETARY_DEFENSES | Transhuman | 13810 | National Wonder: +20 percent defence, +15 bombard defence; +10 percent defence in every city of the empire, Earth included; Preparedness +10 a turn; nuclear-drive warships trained here +3 experience; needs a Debris Catalogue Office |
| BUILDING_HZ_ORDNANCE_DISPOSAL_BAY | Ordnance Disposal Bay | REG | TECH_NANO_DISASSEMBLY | Transhuman | 7205 | +5 production, +1 happiness; crime -10 a turn; flammability -15 |
| BUILDING_HZ_SENTINEL_MOTE_SWARM | Sentinel Mote Swarm | REG | TECH_NANOTROIDS | Transhuman | 7805 | +10 percent defence, +1 sight, +15 espionage defence; damaged defences recover 15 percent faster |
| BUILDING_HZ_STRAY_MACHINE_PATROL | Stray Machine Patrol | REG | TECH_HZ_REPLICATOR_SAFEGUARDS | Stellar | 8755 | +5 percent defence, +2 health, +1 happiness |
| BUILDING_HZ_BONDED_SEAL_OFFICE | Bonded Seal Office | REG | TECH_HZ_VERIFICATION_REGIMES | Stellar | 8755 | +25 gold, +25 espionage, +10 espionage defence; crime -15 a turn |
| BUILDING_HZ_MORPHING_RESCUE_SWARM | Morphing Rescue Swarm | REG | TECH_NANOMORPHIC_TROIDS | Stellar | 9805 | +1 happiness, +1 health; Preparedness +5 a turn |
| BUILDING_HZ_CONTINUITY_DIRECTORATE | Continuity Directorate | NW | TECH_HZ_EXISTENTIAL_SECURITY | Stellar | 20310 | National Wonder: +15 percent defence, +40 espionage, +20 espionage defence, +2 happiness, +2 health; Preparedness +10 a turn; 2 Civil Warden slots; needs a Screened Command Post |
| BUILDING_HZ_PICKET_FLEET_ACADEMY | Picket Fleet Academy | NW | TECH_WEAPONIZED_DISINTEGRATION | Stellar | 20310 | National Wonder: +10 percent defence, +20 culture; antimatter-drive warships (Anti-Matter Spaceships) built 5 percent faster and trained with +3 experience here; needs a Laser Point-Defence Ring |
| BUILDING_HZ_TRACTOR_RESCUE_STATION | Tractor Rescue Station | REG | TECH_WEAPONIZED_GRAVITY_FIELDS | Stellar | 11355 | +5 percent defence, +2 happiness, +2 health |
| BUILDING_HZ_ANNIHILATION_SAFETY_OFFICE | Annihilation Safety Office | REG | TECH_WEAPONIZED_ANTIMATTER | Stellar | 11755 | +8 percent defence, +20 espionage, +10 espionage defence; flammability -25 |
| BUILDING_HZ_TORCH_EXCLUSION_PATROL | Torch Exclusion Patrol | REG | TECH_ANTIMATTER_ROCKETS (slot TECH_PHASING) | Stellar | 11355 | +10 percent defence, +8 bombard defence, +15 gold; crime -10 a turn |

## Sources of the historical claims in the pedia texts

* **Keyed Armoury**: New Jersey Childproof Handgun Law, signed December 2002 (N.J. Stat. 2C:58-2.2 ff.); replaced in 2019 - Wikipedia "Smart gun", section New Jersey.
* **Thermal Decoy Field**: Cosmic microwave background temperature 2.725 K - NASA WMAP pages. Infrared countermeasure flares in use from the Vietnam War era - Wikipedia "Flare (countermeasure)".
* **Arrivals Quarantine Dock**: Ragusa document of 1377 (trentine, thirty days); Venetian Senate prolonged the wait to 40 days in 1448 - Wikipedia "Quarantine", History (read 2026-11-15). Island of Santa Maria di Nazareth made a quarantine station and plague hospital in 1423 (full operation January 1424) - Wikipedia "Lazzaretto Vecchio" (read 2026-11-15). (Review: the Apollo quarantine of the first version is told by BS's Sample Receiving Facility on the same technology.)
* **Hull Constabulary**: Outer Space Treaty 1967, Article VIII (jurisdiction and control over a registered object) - UNOOSA text. ISS Intergovernmental Agreement of 29 January 1998, Article 22 (criminal jurisdiction) - NASA / ESA text.
* **Customs Scanning Hall**: Implementing Recommendations of the 9/11 Commission Act of 2007, section 1701: 100 percent scanning of US-bound containers by July 2012; extended repeatedly - US GAO reports; Wikipedia "Container Security Initiative".
* **Acoustic Fire Brigade**: Mir fire of 23 February 1997 (lithium perchlorate oxygen candle), six people aboard - Wikipedia "Mir", Mishaps; NASA Shuttle-Mir history. Flame Extinguishment Experiment (FLEX) on the ISS, from 2009 - NASA Glenn. DARPA Instant Fire Suppression programme (from 2008), Phase II results released 2012: two speakers on either side of a small fire put it out; the acoustic field thins the flame boundary layer - Firehouse / Gizmodo coverage of the DARPA release (search 2026-11-15). (Review: the George Mason student extinguisher of 2015 was removed - only a student paper could be found.)
* **Screened Command Post**: Bell System 131-B2 mixer, a teleprinter cipher device supplied to the US military in the Second World War, found to radiate recoverable plaintext; origin of TEMPEST (emanation security) - Wikipedia "Tempest (codename)" (read 2026-11-15). W. van Eck, "Electromagnetic radiation from video display units: an eavesdropping risk?", Computers and Security 4 (1985): first unclassified analysis, display rebuilt with cheap equipment including a television set - same page.
* **Automatic Hatch Network**: Progress M-34 collision with Spektr, 25 June 1997; crew cut cables to close the hatch - Wikipedia "Mir", Mishaps; NASA Shuttle-Mir history.
* **Puncture Repair Swarm**: ISS air leak traced to a 2 mm hole in the orbital module of Soyuz MS-09, August 2018; Kapton tape first, then an epoxy-sealant repair kit - Wikipedia "Soyuz MS-09" (read 2026-11-15; the first version's "gauze" is not in the source).
* **Militia Drill Hall**: Swiss militia principle (Federal Constitution of 1999, Article 58) - Swiss Armed Forces; Wikipedia "Swiss Armed Forces".
* **Weapons Autonomy Board**: US DoD Directive 3000.09 "Autonomy in Weapon Systems", 21 November 2012 ("appropriate levels of human judgment over the use of force") - DoD issuances. CCW Group of Governmental Experts on lethal autonomous weapons systems, first session November 2017, Geneva - UNODA.
* **Rescue Coordination Centre**: Outer Space Treaty 1967, Article V (astronauts as envoys of mankind) - UNOOSA. Agreement on the Rescue of Astronauts, the Return of Astronauts and the Return of Objects Launched into Outer Space, 22 April 1968 - UNOOSA. International Convention on Maritime Search and Rescue, Hamburg, 27 April 1979 (SAR regions, rescue coordination centres) - IMO.
* **Passive Sensor Picket**: no historical claim (extrapolated text).
* **Outbreak Isolation Ring**: Diamond Princess quarantine at Yokohama, February 2020, 3,711 aboard, 712 infected - Wikipedia "COVID-19 pandemic on Diamond Princess".
* **Habitat Cipher Bureau**: P. W. Shor, "Algorithms for quantum computation: discrete logarithms and factoring", FOCS 1994. NIST FIPS 203, 204 and 205, published 13 August 2024 - NIST news release.
* **Cryogenic Quench Brigade**: LHC incident of 19 September 2008 (first beams 10 September), faulty bus connection between two magnets, helium released into the tunnel, up to 24 dipoles and 5 quadrupoles to repair - CERN "CERN releases analysis of LHC incident" (read 2026-11-15); about six tonnes of helium lost - Physics World; beams again November 2009.
* **Civil Defence Shelters**: Swiss Federal Law of 4 October 1963 on civil protection constructions: a shelter in every new dwelling, or a replacement fee; about 9 million shelter places for about 8.8 million people - swissinfo.ch and iamexpat.ch reports (search 2026-11-15).
* **Synthetic Warden Corps**: DARPA Robotics Challenge, 2012-2015, prompted by Fukushima Daiichi (March 2011) - DARPA programme pages.
* **Laser Point-Defence Ring**: Laser Weapon System (LaWS) aboard USS Ponce, deployed 2014, tested against drones and small boats - US Navy / Office of Naval Research releases.
* **Ablative Hull Armour**: Apollo command module heat shield of AVCOAT ablative resin - NASA history pages.
* **Debris Catalogue Office**: D. J. Kessler and B. G. Cour-Palais, "Collision frequency of artificial satellites: the creation of a debris belt", Journal of Geophysical Research 83 (1978). Chinese anti-satellite test on Fengyun-1C, 11 January 2007 - Wikipedia "2007 Chinese anti-satellite missile test". Iridium 33 / Kosmos-2251 collision, 10 February 2009 - Wikipedia "2009 satellite collision".
* **Boarding Drill Hall**: Duke of York and Albany's Maritime Regiment of Foot, raised 28 October 1664 - Royal Navy / Wikipedia "Royal Marines".
* **Earthguard Directorate**: Chelyabinsk superbolide, 15 February 2013, about 18 m (NASA earlier 17-20 m), 1,491 people sought medical treatment, mostly from broken glass, undetected before entry - Wikipedia "Chelyabinsk meteor" (read 2026-11-15). D. Morrison (ed.), "The Spaceguard Survey: Report of the NASA International Near-Earth-Object Detection Workshop", 1992. DART impact on Dimorphos, 26 September 2022, orbit shortened by about 32 minutes - NASA.
* **Ordnance Disposal Bay**: Unexploded Second World War bombs still found in Germany (for example the evacuation of about 60,000 people in Frankfurt, September 2017) - Wikipedia "Unexploded ordnance", Germany.
* **Sentinel Mote Swarm**: "Smart Dust" project, University of California, Berkeley, from 1997 (DARPA funded) - Berkeley EECS pages.
* **Stray Machine Patrol**: South Georgia rodent eradication: bait dropped by helicopters 2011-2015 over about 1,087 square kilometres; monitoring with three sniffer dogs and over 4,600 detection devices; declared rodent-free on 8 May 2018, the first time since humans arrived over 200 years earlier - Mongabay, ITV, Irish Times reports (search 2026-11-15).
* **Bonded Seal Office**: Customs Convention on the International Transport of Goods under Cover of TIR Carnets, Geneva, 14 November 1975 (replacing the TIR Convention of 1959) - UNECE. IAEA safeguards seals (metal and electronic seals, tamper indication) - IAEA safeguards pages.
* **Morphing Rescue Swarm**: Carnegie Mellon Biorobotics Lab snake robot (16 modules, about two inches across, camera in the head) deployed with the Mexican Red Cross after the Mexico City earthquake of September 2017; first use in a real disaster; no survivors found - CMU news release and Robotics Institute paper "Snake Robot Urban Search After the 2017 Mexico City Earthquake" (SSRR 2018) (search 2026-11-15).
* **Continuity Directorate**: Greenbrier bunker (Project Greek Island), built about 1959-1962, sleeping quarters, a hospital and two auditoriums for the House and Senate, stocked for about 30 years, revealed by The Washington Post in 1992 and decommissioned - Wikipedia "Project Greek Island" (read 2026-11-15). Svalbard Global Seed Vault, opened 26 February 2008 - Norwegian government pages.
* **Picket Fleet Academy**: United States Naval Academy, Annapolis, founded 10 October 1845 - USNA history.
* **Tractor Rescue Station**: E. T. Lu and S. G. Love, "Gravitational tractor for towing asteroids", Nature 438 (2005), 177-178.
* **Annihilation Safety Office**: Mass-energy: 2 g annihilated = 1.8e14 J, about 43 kt TNT; Hiroshima about 15 kt - Wikipedia "Antimatter", "Atomic bombings of Hiroshima and Nagasaki". ALPHA collaboration, "Trapped antihydrogen", Nature 468 (2010) - 38 atoms; "Confinement of antihydrogen for 1,000 seconds", Nature Physics 7 (2011).
* **Torch Exclusion Patrol**: Range safety officers and flight termination systems on launch ranges since the 1950s - Wikipedia "Range safety".
