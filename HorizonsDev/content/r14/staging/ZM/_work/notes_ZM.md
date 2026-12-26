# Batch ZM - round 14 "Cavalcade", Part II infill F5 (Information): 28 ordinary buildings

Author `r14-infill-b`, 2026-12-05. Plan rows: `content\r14\plan\infill_r14.tsv`, batch F5 (DECISIONS_R14 10: F5 = ZM).
Generator `_work\gen_zm.py` (+ `emit_zm.py`, same writer as ZL); verifier `_work\verify_zm.py ZM F5`; neighbour dump
`_work\neigh_F5.txt`; source texts in `..\ZL\_work\src\` (Wikipedia, fetched 2026-12-05 by `ZL\_work\fetch.py` (API) and
`ZL\_work\fetch_raw.py` (index.php?action=raw, used when the API answered 429)). Files:
`Modules\Horizons\Horizons_ZM_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_ZM_CIV4GameText.xml`,
`art_ZM.tsv` (28 button rows).

State: validator `ERRORS: 0  WARNINGS: 0` (alone and together with ZL); `cost_r14.py check` 0 PRICE / WEAK;
`names_r14.py --batch ZM` 0 clashes (all 28 names claimed for ZM); `verify_zm.py ZM F5` 0 errors (28 of 28 plan rows,
three renamed - section 3; all homes live / enabled / not bGlobal / column 122-137).

## 1. The list (every price = house rule at the tech's cost_col, `cost_r14.price('REG', tech)`)

| Type | name | technology (col) | iCost | effect and gates |
|---|---|---|---|---|
| BUILDING_HZ_SAMPLE_CURATION_FACILITY | Sample Curation Facility | TECH_HZ_PLANETARY_QUARANTINE (122) | 1845 | +4 research, +1 health, education 3; needs power and a Physics Lab or Laboratory |
| BUILDING_HZ_SPACECRAFT_STERILIZATION_BAY | Spacecraft Sterilization Bay | TECH_HZ_PLANETARY_QUARANTINE (122) | 1845 | +2 research, +5 percent space production, disease -3; needs power |
| BUILDING_HZ_INTERNET_CAFE | Internet Cafe | TECH_HZ_HYPERTEXT (122) | 1845 | +3 gold, +1 happiness; needs power and a Computer Network or Packet Exchange |
| BUILDING_HZ_PERMANENT_MAGNET_WORKS | Permanent Magnet Works | TECH_HZ_RARE_EARTH_PROCESSING (122) | 1845 | +4 production, air pollution 2; needs power and Rare Earth Minerals |
| BUILDING_HZ_CAPTIVE_BREEDING_CENTRE | Captive Breeding Centre | TECH_HZ_CONSERVATION_BIOLOGY (122) | 1845 | +2 culture, +1 happiness, tourism 2; needs a Ranger Station, Zoo or Zoological Station |
| BUILDING_HZ_OPEN_COURSEWARE_STUDIO | Open Courseware Studio | TECH_HZ_OPEN_KNOWLEDGE (126) | 2105 | +3 research, education 6; needs power and a University |
| BUILDING_HZ_CITIZEN_SCIENCE_HUB | Citizen Science Hub | TECH_HZ_OPEN_KNOWLEDGE (126) | 2105 | +4 research, +1 culture, education 3; needs power and Computers |
| BUILDING_HZ_TECHNICAL_TEXTILE_MILL | Technical Textile Mill | TECH_HZ_SMART_FABRICS (126) | 2105 | +3 production, +2 gold, air pollution 2; needs power and Cloth, Nylon or Kevlar |
| BUILDING_HZ_ANTI_BALLISTIC_MISSILE_BATTERY | Anti-Ballistic Missile Battery | TECH_HZ_MISSILE_DEFENSE (126) | 2105 | -15 percent nuclear damage, -2 gold, preparedness 2; needs power and a Radar Station |
| BUILDING_HZ_GRID_CONTROL_ROOM | Grid Control Room | TECH_HZ_GRID_STORAGE (129) | 2305 | +5 percent production; needs power and Power Lines |
| BUILDING_HZ_FLYWHEEL_STORAGE_HALL | Flywheel Storage Hall | TECH_HZ_GRID_STORAGE (129) | 2305 | +4 production; needs power and Power Lines |
| BUILDING_HZ_PODCAST_STUDIO | Podcast Studio | TECH_HZ_STREAMING_MEDIA (129) | 2305 | +3 culture, +1 happiness; needs power |
| BUILDING_HZ_DATA_TRUST_OFFICE | Data Trust Office | TECH_HZ_DIGITAL_RIGHTS (129) | 2305 | +3 gold, +1 happiness; needs power |
| BUILDING_HZ_NEIGHBOURHOOD_BUDGET_FORUM | Neighbourhood Budget Forum | TECH_HZ_CITIZENS_ASSEMBLIES (133) | 2745 | +1 happiness, -5 percent maintenance |
| BUILDING_HZ_SORTITION_OFFICE | Sortition Office | TECH_HZ_CITIZENS_ASSEMBLIES (133) | 2745 | +2 happiness |
| BUILDING_HZ_MAGNETOMETER_STATION | Magnetometer Station | TECH_HZ_SPACE_WEATHER_FORECASTING (136) | 2985 | +4 research, preparedness 3, education 2 |
| BUILDING_HZ_QUANTUM_KEY_DISTRIBUTION_LINK | Quantum Key Distribution Link | TECH_HZ_QUANTUM_ENTANGLEMENT (136) | 2985 | +3 gold, +10 espionage defence; needs power and Computers |
| BUILDING_HZ_LED_FOUNDRY | LED Foundry | TECH_HZ_SOLID_STATE_LIGHTING (136) | 2985 | +4 production, +1 gold, air pollution 1; needs power and a Factory (Microchips) or an Electronics Manufacturing District |
| BUILDING_HZ_COMMUNITY_WATER_KIOSK | Community Water Kiosk | TECH_HZ_SLUM_UPGRADING (137) | 2985 | +2 health, disease -5 |
| BUILDING_HZ_SELF_HELP_HOUSING_OFFICE | Self-Help Housing Office | TECH_HZ_SLUM_UPGRADING (137) | 2985 | +1 happiness, +2 production, crime -5 |
| BUILDING_HZ_ADULT_DAY_CENTRE | Adult Day Centre | TECH_HZ_GERONTOLOGY (137) | 2985 | +1 health, +1 happiness |
| BUILDING_HZ_CHARGING_HUB | Charging Hub | TECH_HZ_ELECTRIC_VEHICLES (137) | 2985 | +2 gold, air pollution -6; needs power |
| BUILDING_HZ_BATTERY_SWAP_STATION | Battery Swap Station | TECH_HZ_ELECTRIC_VEHICLES (137) | 2985 | +3 gold, air pollution -3; needs power and Electrolytic Cells |
| BUILDING_HZ_ABLATIVE_SHIELD_WORKSHOP | Ablative Shield Workshop | TECH_HZ_THERMAL_PROTECTION (137) | 2985 | +2 production, +2 research, +5 percent space production; needs a Jet Propulsion Laboratory or Rocket Fuel Refinery |
| BUILDING_HZ_PANDEMIC_PREPAREDNESS_OFFICE | Pandemic Preparedness Office | TECH_HZ_EXISTENTIAL_RISK_STUDIES (137) | 2985 | +1 health, disease -10, preparedness 3 |
| BUILDING_HZ_MAXIMUM_CONTAINMENT_LABORATORY | Maximum Containment Laboratory | TECH_HZ_EXISTENTIAL_RISK_STUDIES (137) | 2985 | +4 research, disease -5, education 3; needs power and a Biology Lab or Laboratory |
| BUILDING_HZ_FREIGHT_FORWARDERS_OFFICE | Freight Forwarder's Office | TECH_HZ_SUPPLY_CHAINS (137) | 2985 | +1 trade route, +2 gold |
| BUILDING_HZ_PARCEL_LOCKER_BANK | Parcel Locker Bank | TECH_HZ_SUPPLY_CHAINS (137) | 2985 | +2 gold, +1 happiness; needs power |

## 2. Weight against the live neighbours (`neigh_F5.txt`)

| new | neighbour on the tech (live) | judgement |
|---|---|---|
| Sample Curation Facility 4 research 1 health, education 3 / Sterilization Bay 2 research +5 space production, disease -3 | (none) Rare Earth Separation Plant 3 prod 2 gold 3 research (col 122) | equal |
| Internet Cafe 3 gold 1 happy | Web Publishing House 2 gold 6 culture, education 5 | lighter |
| Permanent Magnet Works 4 prod | Rare Earth Separation Plant 3 prod 2 gold 3 research, -1 health | lighter |
| Captive Breeding Centre 2 culture 1 happy, tourism 2 | Wildlife Corridor 2 culture 1 happy, air -5, tourism 3 | equal |
| Open Courseware Studio 3 research, education 6 / Citizen Science Hub 4 research 1 culture, education 3 | Preprint Server 3 prod 6 research, Great Scientist 1, education 10 | lighter |
| Technical Textile Mill 3 prod 2 gold | Smart Textile Laboratory 3 gold 6 research 1 health, engineer | lighter |
| Anti-Ballistic Missile Battery -15 nuclear damage, -2 gold, preparedness 2 | Missile Warning Radar -15 nuclear damage, sight 2, preparedness 2 | equal (same nuke line, gold upkeep instead of sight) |
| Grid Control Room +5 production percent / Flywheel Storage Hall 4 prod | Battery Storage Farm 5 prod, air -6 | lighter / equal; +5 percent is the Photomask Shop's line |
| Podcast Studio 3 culture 1 happy | Content Delivery Hub 1 happy 5 gold 4 culture + 2 bonus happiness | lighter |
| Data Trust Office 3 gold 1 happy | Data Protection Office 1 happy, +10 espionage defence | equal |
| Neighbourhood Budget Forum 1 happy -5 maintenance / Sortition Office 2 happy | Deliberation Hall 2 happy 3 research 4 culture, crime -10 | lighter |
| Magnetometer Station 4 research, preparedness 3, education 2 | Flare Watch Station +5 health percent per population, preparedness 5 | equal |
| Quantum Key Distribution Link 3 gold, +10 espionage defence | Quantum Optics Lab 8 research 2 espionage, scientist, education 8 | lighter |
| LED Foundry 4 prod 1 gold | LED Street Lighting 1 happy -5 maintenance, crime -12 | equal |
| Community Water Kiosk 2 health, disease -5 / Self-Help Housing Office 1 happy 2 prod, crime -5 | Settlement Upgrading Office 2 happy 2 health 3 prod 3 gold 2 culture, crime / disease -15 | lighter |
| Adult Day Centre 1 health 1 happy | Geriatric Ward 2 health 2 happy 3 research, disease -10 | lighter |
| Charging Hub 2 gold, air -6 / Battery Swap Station 3 gold, air -3 | Electric Bus Depot 1 health 1 happy, air -10 | equal |
| Ablative Shield Workshop 2 prod 2 research +5 space production | Heat Shield Tile Plant 5 prod 7 research, education 4 | lighter |
| Pandemic Preparedness Office 1 health, disease -10, preparedness 3 / Maximum Containment Lab 4 research, disease -5, education 3 | Local Resilience Forum 3 research 1 happy, preparedness 5 | equal |
| Freight Forwarder's Office 1 trade route 2 gold / Parcel Locker Bank 2 gold 1 happy | Distribution Centre 4 prod 6 gold, +15 trade route yield | lighter |

No food or population gifts; every tag city-local with live precedents (`iNukeModifier` 12 live uses,
`iEspionageDefense` 114, `iSpaceProductionModifier` 14, `YieldModifiers`, `iMaintenanceModifier` 226,
`PrereqBonuses` as the Smart Textile Laboratory). No obsolescence lines: the plan names none for F5.

## 3. Changes against the plan rows (for cause)

- **Hackerspace -> Open Courseware Studio** (Open Knowledge): a hackerspace is the same thing as the live core
  Makerspace (`BUILDING_MAKERSPACE`, 3D Printing). OpenCourseWare (MIT, October 2002) is a different face of open
  knowledge; the row's "research; production" became research + education.
- **Arc Jet Facility -> Ablative Shield Workshop** (Thermal Protection Systems): the live World Wonder Arc Jet Complex
  (RK) sits on the same technology. The workshop makes the AVCOAT-type honeycomb shields of Apollo and Orion; research +
  space production as planned.
- **Participatory Budget Office -> Neighbourhood Budget Forum** (Citizens' Assemblies): the live space building
  Participatory Budget Council (BC) has the same subject and nearly the same name.
- Spacecraft Sterilization Bay "space unit production": no space-unit tag at this era; `iSpaceProductionModifier` (the
  spaceship / space-project line of the live Propellant Casting Plant) instead. Same for the Ablative Shield Workshop.
- Anti-Ballistic Missile Battery: the tag is `iNukeModifier` (the live Missile Warning Radar's), gated like the radar on
  `BUILDING_RADAR_STATION`.
- Self-Help Housing Office "growth", Magnetometer "power-grid safety", LED Foundry "less power use": no growth gift (brief),
  no grid-safety or power-use tag; production / preparedness instead.
- Sample Curation Facility: the plan's "NASA astromaterials curation, 1969 on" - the curation office's own page was not
  found (404); the text names only fetched missions (Apollo, Stardust 2006, Hayabusa2 2020) and no office or date of
  founding.
- Self-Help Housing Office: the plan's "1970s sites-and-services" could not be fetched (404); the text describes the
  practice without the term or a date.

## 4. Sources (fetched 2026-12-05; plain text in `..\ZL\_work\src\`)

Wikipedia: Planetary protection (Outer Space Treaty 1967, Viking dry-heat sterilisation, spore limits); Viking program
(launched 1975, bioshield, 40 hours); Stardust (spacecraft) (capsule 15 January 2006, Utah); Hayabusa2 (samples
dropped in southern Australia, 5/6 December 2020); Internet cafe (SFnet July 1991, Ivan Pope 1994, ICA, Cyberia 1
September 1994); Neodymium magnet (1984 GM and Sumitomo, sintered, uses incl. electric vehicles, wind turbines);
Captive breeding (Arabian oryx, Phoenix Zoo 1962, studbooks); OpenCourseWare (MIT and Carnegie Mellon, October 2002);
Citizen science; Galaxy Zoo (2007, 20-30,000 hoped, 900,000 galaxies, 100,000 volunteers, 40 million classifications,
175 days); Technical textile; Anti-ballistic missile (V-2, A-35 / A-135 Moscow, ABM Treaty 1972, Arrow 3 decoys);
Grid energy storage; Flywheel energy storage (carbon fibre, magnetic bearings, 20,000-50,000 rpm, vacuum); Podcast
(Hammersley February 2004, September 2004 adoption); Data cooperative (member control, personal data stores, copies,
counterweight to brokers); Participatory budgeting (Porto Alegre 1989, Workers' Party); Citizens' assembly (random
invitations, British Columbia, Ontario); Sortition (Athens, kleroteria, Switzerland 1640-1837); Magnetometer (Gauss,
Gottingen observatory, 1833); Geomagnetic storm (Quebec 1989); BB84 (Bennett and Brassard 1984); Quantum key
distribution (eavesdropping detection, threshold); Light-emitting diode (1962, phosphor white); Shuji Nakamura (blue
GaN LED 1993, Nobel 2014 with Akasaki and Amano); Water kiosk (four taps, attendant, storage tank, countries listed);
Adult daycare center (respite, transport, support groups); Charging station (AC onboard charger, DC fast); Battery
swapping (1896, Hartford Electric Light Company 1910-1924, three minutes, scooter cabinets); AVCOAT (Avco, Apollo,
honeycomb, Orion); Pandemic prevention (surveillance, vaccine supply without refrigeration); Biosafety level (BSL-1 to
BSL-4, airflow, suits, in-lab sterilisation); Freight forwarder (London innkeepers early 1800s, documents, services);
Parcel locker (KEBA and Deutsche Post, Dortmund and Mainz pilot late 2001, pickup codes, retailer lockers).

## 5. Open

- Button art: 28 icon rows in `art_ZM.tsv` (silhouettes differ: cabinets, ovens, rooms, objects, vehicles).
- Generic descriptions without a fetched source for their method details (no date, place, name or number depends on
  them): grid control room, self-help housing, charging hub, sample curation handling.

Reviewed 2026-12-05 by r14-rev-f: see review_ZM.md (ABM battery, Sortition Office and Charging Hub made add-ons of their live same-function buildings; Self-Help Housing and Sterilization Bay texts corrected).

