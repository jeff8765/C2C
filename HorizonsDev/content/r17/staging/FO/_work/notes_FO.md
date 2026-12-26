# Batch FO (round 17 "Mosaic", Information, columns 129-144) - notes of r17-a5

Generator: `_work\gen_fo.py` (ONE table; writer `_work\emit_r17.py`, identical copy of FI's). Checks: `_work\verify_fo.py`,
`_work\parts_r17.py` (value parts, read only). Neighbour dump: `..\FI\_work\neigh_FO.txt`. Sources: `_work\src\`.

22 plan rows, need 23, staged 23: ordinary 17, NW 1, WW 5 (wonders 6 of 23 = 26 percent). Production in 15 of 17
ordinary. No item obsoletes (no ObsoleteTech). No religion / civic / corporation / bonus gate; one coastal gate
(Subsea Vehicle Yard). No GlobalBuildingExtraCommerces, no empire-wide effect, no unmodelled tag. Texts name no living
person (inventors still alive are described, not named).

## The list (plan tech (col) | Type | name | kind | gates | effect | real anchor)  v/k = value per 1,000 iCost

1. HZ_SCANNING_PROBE_MICROSCOPY (129) | HZ_NANOFABRICATION_CLEANROOM | Nanofabrication Cleanroom | ORD | - | +5 prod +10 pct, +4 research | Whitfield cleanroom 1960; STM 1981 | 11.71
2. HZ_PROOF_ASSISTANTS (130) | HZ_FLYSPECK_PROJECT | Flyspeck Project | WW | - | research 25 +15 pct, scientist, GS 4, education 30 | formal proof of the Kepler conjecture 2014 (journal 2017) | 6.42
3. HZ_REWILDING (130) | HZ_EUROPEAN_GREEN_BELT | European Green Belt | WW | - | +3 health, +2 happy, culture 8, gold 1, Great Statesman 2, tourism 8, air poll -4 | Green Belt along the Iron Curtain (IUCN from 2003) | 6.63
4. UNMANNED_AIR_VEHICLES (130) | HZ_REMOTE_PILOT_SCHOOL | Remote Pilot School | ORD | - | +4 prod, +5 XP / +20 pct air, instructor | RPAS crew training | 7.38
5. FLASH_MEMORY (132) | HZ_FLIGHT_RECORDER_LABORATORY | Flight Recorder Laboratory | ORD | - | +8 research, +2 prod, +10 pct air, education 6 | flight recorders (Warren 1953-58) | 7.40
6. GENETIC_BIOCHEMISTRY (132) | HZ_PROTEIN_ENGINEERING_LABORATORY | Protein Engineering Laboratory | ORD | - | +5 research, +2 prod +5 pct, +1 health | rational design / directed evolution | 8.67
7. NEURAL_NETWORKS (134) | HZ_HUMAN_BRAIN_PROJECT | Human Brain Project | WW | - | research 26 +10 pct, 2 scientists 1 doctor, +2 health, GS 4, education 25 | EU flagship 2013-2023 | 6.37
8. HZ_LIVESTOCK_GENOMICS (135) | HZ_NATIONAL_ANIMAL_GENE_BANK | National Animal Gene Bank | NW | - | +8 food, +2 prod, research 14, +2 health, GS 2, education 8 | national livestock cryobanks (Hungarian Grey cattle) | 10.65
9. HZ_COLOUR_MANAGEMENT (136) | HZ_DIGITAL_PRINT_WORKS | Digital Print Works | ORD | - | +4 prod +10 pct, +4 gold, +3 culture, water poll 1 | digital / inkjet printing | 8.92
10. DIRECT_MERCHANDISING (137) | HZ_PARCEL_SORTING_HUB | Parcel Sorting Hub | ORD | - | +8 gold, +1 route, +15 pct route yield, +4 prod, air poll 1 | express parcel hubs | 7.44
11. MICROWAVE_WEAPONRY (137) | HZ_DIRECTED_ENERGY_TEST_RANGE | Directed Energy Test Range | ORD | - | +6 prod, +5 research, +10 pct military prod, +2 XP land/air | directed-energy weapon ranges | 7.53
12. LUNAR_BASES (138) | HZ_LUNAR_SIMULANT_LABORATORY | Lunar Simulant Laboratory | ORD | - | +4 prod +10 pct, +6 research, education 4 | JSC-1 simulant 1994 | 10.07
13. PERSONALIZED_HEALTH (139) | HZ_PRECISION_MEDICINE_CLINIC | Precision Medicine Clinic | ORD | - | +3 health, +4 research, doctor | personalised medicine, pharmacogenomics (FDA table 2020) | 8.19
14. RAILGUN (139) | HZ_PULSED_POWER_WORKS | Pulsed Power Works | ORD | - | +5 prod +10 pct, +3 research, +10 pct military prod, air poll 1 | pulsed power; Z machine 1996 | 8.84
15. MICROMECHANICS (140) | HZ_COMPOSITE_TESTING_LABORATORY | Composite Testing Laboratory | ORD | - | +5 prod +10 pct, +4 research, +10 pct air | nanoindentation; 787 / A350 composites | 8.47
16. COILGUN (141) | HZ_ELECTROMAGNETIC_CATAPULT_WORKS | Electromagnetic Catapult Works | ORD | - | +6 prod +10 pct, +15 pct sea / +10 pct air, +3 XP air, air poll 1 | EMALS (USS Gerald R. Ford) | 8.56
17. BRAIN_MACHINE_INTERFACE (142) | HZ_NEUROPROSTHETICS_CLINIC | Neuroprosthetics Clinic | ORD | - | +3 health, +2 happy, +5 research, doctor | cochlear implant 1957 onward | 12.23
18. GENESIS_BIOLOGY (142) | HZ_DNA_BARCODING_LABORATORY | DNA Barcoding Laboratory | ORD | - | +10 research +5 pct, +1 health, +1 gold/food/prod, education 6 | DNA barcoding (2003) | 8.54
19. GENESIS_BIOLOGY (142) | HZ_OPEN_TREE_OF_LIFE | Open Tree of Life | WW | - | research 35 +10 pct, culture 8, GS 4, education 30, tourism 6 | Open Tree of Life draft, Sept 2015 | 6.43
20. HZ_GENOME_EDITING (142) | HZ_CROP_EDITING_STATION | Crop Editing Station | ORD | - | +5 food +10 pct, +2 prod, +4 research, +1 health | CRISPR 2012; edited tomato Japan 2020 | 9.11
21. HZ_NETWORK_CENTRIC_WARFARE (142) | HZ_LIVE_VIRTUAL_TRAINING_RANGE | Live Virtual Training Range | ORD | - | +5 XP land / +3 air, 2 instructors, +6 prod, +5 research | LVC training; Fort Irwin NTC | 7.71
22. HZ_OCEAN_FLOOR_MINING (142) | HZ_SUBSEA_VEHICLE_YARD | Subsea Vehicle Yard | ORD | coastal | +5 prod +10 pct, +1 food, +3 gold, +2 research, +15 pct sea, water poll 1 | ROV / AUV (POODLE 1953, SPURV 1957) | 8.22
23. HZ_ANALOG_MISSIONS (144) | HZ_MARS_500 | Mars-500 | WW | - | research 30, culture 8, +2 happy, +2 health, GS 4, education 20, tourism 4 | MARS-500, 520 days 2010-11, IBMP Moscow | 6.41

Targets (core_baseline, INF): ordinary 6.43-13.01, NW 9.06-19.69, WW 4.19-6.70. Value tool: 23 scored, 0 flagged.
Cost check: 0 PRICE / WEAK. Names: 0 clashes. Validator: ERRORS 0 WARNINGS 0. verify_fo: faults 0.

## Live neighbours (audit / value tool, v/k per 1,000 audit cost)
Probe Microscopy Suite 6.33 (ours builds, it observes); Formal Proof Library 6.80; Reintroduction Centre 28.30;
Factory (Unmanned Aircrafts) (ours trains crews); Factory (Flash Memory Devices); Fertility Clinic 23.11; Neuroscience
Center 33.40; Genomic Breeding Centre 4.99 (ours stores breeds, it breeds them); Colour Proofing House 4.78;
Crowdfunding Platform 2.83; Active Denial System 6.33 (ours is the range, not the weapon); NW Space Studies Institute;
WW Global Vipassana Pagoda; Railgun Battery 42.55; 4D Printing Studio 3.79; Coilgun Proving Ground 6.63 (ours makes
launchers for ships and aircraft); Factory (Neuroimplants); Genetica shops 1.9 / 1.5 and WW Species Recovery Center
2.0 (weak, special); Gene Therapy Clinic 29.88; Joint Operations Centre 4.62; Nodule Processing Plant 5.49; Analog
Habitat 5.11. Each ordinary stands beside these; none replaces or is replaced (no PrereqOrBuildings).

## Sources (fetched to `_work\src`, en.wikipedia.org)
Cleanroom; Scanning_tunneling_microscope; Kepler_conjecture; European_Green_Belt; Unmanned_aerial_vehicle;
Flight_recorder; Protein_engineering; Human_Brain_Project; Cryoconservation_of_animal_genetic_resources; Gene_bank;
Digital_printing; Inkjet_printing; Package_delivery; Directed-energy_weapon; Lunar_regolith_simulant;
Personalized_medicine; Pharmacogenomics; Pulsed_power; Z_Pulsed_Power_Facility; Nanoindentation; Composite_material;
Electromagnetic_Aircraft_Launch_System; Neuroprosthetics; Cochlear_implant; DNA_barcoding; Open_Tree_of_Life;
Tree_of_Life_Web_Project; CRISPR_gene_editing; Genome_editing; Live,_virtual,_and_constructive;
Fort_Irwin_National_Training_Center; Remotely_operated_underwater_vehicle; Autonomous_underwater_vehicle; MARS-500.

## Doubts / for the coordinator
- Open Tree of Life: the Wikipedia page is short (about 1,100 characters); the pedia leans on it and on the Tree of
  Life Web Project page. A database as World Wonder is a "work", dated 2015; coordinator may prefer it as NW.
- Mars-500 and the Flyspeck proof are feats/works of 2010-2014; Flyspeck's place is "worldwide" (team spread out).
- Parcel Sorting Hub pedia gives Chinese parcel volumes (2011, 2017, 2024) from Package_delivery; no company named.
- Flight Recorder Laboratory is tied to Flash Memory by theme (a recorder's memory); the source does not say recorders
  use flash memory, so the pedia does not claim it.
- National Animal Gene Bank: "place" is generic (a national capital); the Hungarian Grey numbers come from the
  cryoconservation page, which credits the recovery to a government effort using cryoconservation.
- WWs sit near the 1.6 x cap (6.37-6.63 vs 6.70) - INF peers are few; a later re-pricing could tip them over.
- Art: buttons for all 23, splash for the 5 WW in `_work\art_FO.tsv`; no NW splash.
