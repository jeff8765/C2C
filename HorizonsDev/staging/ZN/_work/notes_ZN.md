# Batch ZN - round 14 "Cavalcade", Part II infill F6 (r14-infill-a, 2026-12-05)

16 ordinary buildings on thin LIVE pack technologies, columns 150-166 (Nanotech, Transhuman): 5 on Earth, 11 in space
(`MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`, ratings 1/1/1/1, hurry 10000, conquest 66, round-9 caps of
`content\ROUND9_GUIDE.md` 5). Plan rows: code F6 of `plan\infill_r14.tsv`. Files:
`Modules\Horizons\Horizons_ZN_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_ZN_CIV4GameText.xml`,
`_work\art_ZN.tsv`, all from `_work\gen_zn.py` (writer `_work\emit_infill.py`). Checks: `validate_r14.py` ERRORS 0
WARNINGS 0; `cost_r14.py check` 0 lines; `names_r14.py --batch ZN` 0 clashes; `_work\verify_infill.py ZN` 0 FAIL.

## 1. The list

| Type | name | tech (col, price) | map | gates | effects |
|---|---|---|---|---|---|
| BUILDING_HZ_KEY_MANAGEMENT_VAULT | Key Management Vault | POST_QUANTUM_CRYPTOGRAPHY (150, 4655) | Earth | power | +6 espionage -2 gold, espionage defence 10, crime -5 |
| BUILDING_HZ_ANCIENT_DNA_CLEAN_LAB | Ancient DNA Clean Lab | ANCIENT_DNA (151, 4655) | Earth | University | +4 research +2 culture, education 6 |
| BUILDING_HZ_SEDIMENT_CORE_DNA_STORE | Sediment Core DNA Store | ANCIENT_DNA (151, 4655) | Earth | power | +5 research, education 4 |
| BUILDING_HZ_REMOTE_SURGERY_THEATRE | Remote Surgery Theatre | TELEROBOTICS (151, 4655) | Earth | Hospital line + power | +3 health -3 gold, disease -8 |
| BUILDING_HZ_GENE_DRIVE_MONITORING_STATION | Gene Drive Monitoring Station | GENE_DRIVES (165, 7805) | Earth | - | +2 health +4 research, disease -15 |
| BUILDING_HZ_COMMUNITY_LAND_TRUST | Community Land Trust | COMMONS_GOVERNANCE (150, 4655) | space | - | +2 happy +8 gold, crime -10 |
| BUILDING_HZ_ZERO_BOIL_OFF_TANK_FARM | Zero Boil-Off Tank Farm | ORBITAL_REFUELING (150, 4655) | space | - | +6 prod +8 gold |
| BUILDING_HZ_LANDING_BEACON_ARRAY | Landing Beacon Array | LUNAR_LANDING_FIELDS (151, 4655) | space | - | +4 prod +10 gold, preparedness 10 |
| BUILDING_HZ_HABITAT_MOCKUP_HALL | Habitat Mock-up Hall | SPACE_SETTLEMENT_DESIGN (165, 7805) | space | - | +1 happy +6 prod +8 research |
| BUILDING_HZ_RADIATION_SHIELDING_TEST_CELL | Radiation Shielding Test Cell | SPACE_SETTLEMENT_DESIGN (165, 7805) | space | - | +3 health +10 research |
| BUILDING_HZ_DIGITAL_CONTINUITY_OFFICE | Digital Continuity Office | DIGITAL_STATEHOOD (165, 7805) | space | - | +8 gold +4 espionage, maintenance -5 percent, espionage defence 10 |
| BUILDING_HZ_FUTURE_GENERATIONS_OFFICE | Future Generations Office | INTERGENERATIONAL_REPRESENTATION (165, 7805) | space | - | +2 happy +10 culture, air pollution -15 |
| BUILDING_HZ_LOW_GRAVITY_PAEDIATRIC_CLINIC | Low-Gravity Paediatric Clinic | SPACEBORN_CHILDHOOD (166, 7805) | space | - | +3 health +1 happy +4 research, education 12 |
| BUILDING_HZ_GENETIC_DIVERSITY_REGISTRY | Genetic Diversity Registry | FOUNDER_POPULATIONS (166, 7805) | space | - | +3 health +10 research |
| BUILDING_HZ_BIOMINING_LEACH_HEAP | Biomining Leach Heap | EXTREMOPHILE_ENGINEERING (166, 7805) | space | - | +8 prod +8 gold, water pollution 5 |
| BUILDING_HZ_SPIRULINA_BIOREACTOR | Spirulina Bioreactor | HABITAT_AQUACULTURE (166, 7805) | space | - | +3 health +6 research, air pollution -10 |

No chains (the F6 rows name none). No building of ZN is required by anything.

## 2. Earth or space - how chosen

By the live neighbours' MapCategoryTypes (hz_refs_r14.json `cats`): Earth where the tech's own neighbour is Earth
(Security Operations Center, Forensic Identification Lab, Containment Insectary); space where all neighbours are space.
Exception: Remote Surgery Theatre is Earth although both Telerobotics neighbours are space - its subject (telesurgery
from a city hospital) and its Hospital gate are Earth things. Biomining Leach Heap is space (neighbours space; the plan
cites the ISS experiment).

## 3. Numbers and neighbours (`ZI\_work\nb6.txt`)

Prices 4655 (cols 150-151) / 7805 (cols 165-166) = REG at cost_col. Space caps (Nanotech / Transhuman): commerce 40 /
60, production 10 / 15, happy + health 4 / 5, one percent modifier of at most 3 (none used; maintenance -5 as
the guide's ordinary value), no food, no per-citizen effects - all held. Live neighbours: Security Operations Center
{-5 0 0 8} espionage defence 15 warden; Harbour Commons Board happy 1 gold 20 maintenance -5 crime -10; Propellant
Transfer Bay prod 6 {14 6}; Forensic Identification Lab happy 1 {0 5} crime -10; Teleoperation Deck prod 8 {4 6}
engineer; Lander Berth prod 3 {14 4} merchant; Habitat Planning Office {0 5 10} engineer; Containment Insectary health 2
{0 6} disease -25; State Data Exchange prod 4 {10 12 0 8}; Generations Chamber health 2 {20} maintenance -5 air -15;
Habitat Gamete Bank health 3 {0 8}; Settler Exchange health 3 happy 2 {8 0 10}; Regolith Bioreactor health 3 prod 6
{0 12}; Habitat Fish Deck health 4 happy 1 {15}. Every ZN building is at or below its neighbours.

## 4. Changes against the plan / doubts

- Spirulina Bioreactor: plan "space-city food" - no food in space (round-9 rule); health, research, air cleaning.
- Low-Gravity Paediatric Clinic, Genetic Diversity Registry, Community Land Trust: plan "growth" - no growth-rate or
  food effect in space (round-9 "Food: none"); health / happiness instead.
- Remote Surgery Theatre: the lead surgeon (living) is not named; the text says "a team of French surgeons".
- Community Land Trust: the founders of New Communities (one died 2022, one 1969) are not named either.
- Zero Boil-Off Tank Farm: no page on "zero boil-off" exists; the text uses the boil-off problem from the
  propellant-depot page only and claims no flown system. A named launch-vehicle (a brand) was left out.
- Landing Beacon Array: no source on lunar landing beacons; the text tells the Earth instrument landing system and
  says only that beacons "do the same". BioRock: the experiment is cited by its paper title on the Biomining page;
  the BioRock name and 2019 date (plan) are not claimed.
- Pedias of space buildings: 60-110 words (writer's check), Earth 90-160.

## 5. Sources (fetched 2026-12-05; copies in `ZN\_work\src\`; en.wikipedia.org/wiki/...)

Key_management (lifecycle, symmetric exchange, diplomatic bag); Hardware_security_module (definition, tamper evidence /
resistance / response, FIPS 140 four levels). Ancient_DNA (1984 Berkeley quagga 150 years, antediluvian claims,
dinosaur contamination, criteria, 2009 cheaper, 2010 genomes). Environmental_DNA (sources, sedaDNA, coring, Greenland
2 million years, Nature 7 Dec 2022). Lindbergh_operation (7 Sep 2001, New York to Strasbourg, 68-year-old,
cholecystectomy, 45 minutes, robotic arms, fibre link, first, name). Gene_drive (50 percent, CRISPR-Cas9 copy,
mosquitoes malaria dengue zika, invasive species, spread across species). Community_land_trust (ground leases,
balance, New Communities 1969 Albany Georgia). Orbital_propellant_depot (LH2 / LOX, boil-off, days of delay, weeks to
months, tonnes). Instrument_landing_system (localizer, glideslope, 1920s-1940s). Space_Vehicle_Mockup_Facility (Building
9 JSC, 1:1 ISS modules, fidelity, training, door and cranes). Spaceflight_radiation_carcinogenesis (GCR protons + HZE,
SPE, distance / time / shielding, launch mass). Data_embassy (2007 attacks, paperless, continuity, 20 June 2017
Estonia-Luxembourg, servers under home jurisdiction). Well-being_of_Future_Generations_(Wales)_Act_2015 (29 April 2015,
seven goals, duties, Part 3 commissioner, panel); Future_Generations_Commissioner_for_Wales (independent). Effect_of_
spaceflight_on_the_human_body (muscle atrophy, osteopenia, fluid shift, proprioception, immune, vision). Founder_effect
(definition, Mayr 1942, drift, inbreeding); Minimum_viable_population (no unique definition, chance). Biomining
(bioleaching, slow cheap, copper gold low-grade, waste, ISS rare-earth experiment paper, space biomining conceptual).
Spirulina_(dietary_supplement) (Aztecs, Lake Texcoco, tecuitlatl, space missions); MELiSSA (ESA, 1989, closed loop,
compartment 4 Arthrospira platensis and higher plants).

Reviewed 2026-12-05 by r14-rev-f: see review_ZN.md (four space items made add-ons of their live same-tech buildings: Zero Boil-Off Tank Farm, Digital Continuity Office, Future Generations Office, Genetic Diversity Registry).

