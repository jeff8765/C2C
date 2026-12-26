# Batch NF - "the Long Flight" (round 14 thread: space medicine) - notes

Author `r14-th8`, 2026-12-05. Generator `_work\gen_nf.py` (THE table) + `_work\emit_r14t.py` (writer and own checks,
identical copy in NF NH NK). Outputs: `Modules\Horizons\Horizons_NF_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_NF_CIV4GameText.xml`, `techs_NF.tsv`, `_work\art_NF.tsv` (4 tech icons, 13 building
icons, 3 splashes). Sources saved under `_work\src` (`src_tools.py`, `fetch.py`).

Checks (2026-12-05): `gen_nf.py` own checks 0 failures; `cost_r14.py check` 0 PRICE / WEAK; `validate_r14.py` ERRORS 0
WARNINGS 0; `names_r14.py --batch NF` 0 clashes (all 13 names claimed for NF).

## 1. The list

| # | technology (era, column, cost_col) | items |
|---|---|---|
| 1 | TECH_HZ_AVIATION_MEDICINE (Atomic, 111, 81) | REG Altitude Chamber, Flight Surgeon's Office, Human Centrifuge, Ejection Test Track; WW Johnsville Centrifuge |
| 2 | TECH_HZ_SPACE_MEDICINE (Atomic, 112, 81) | REG Flight Medicine Clinic, Bed Rest Facility, Isolation Study Module, Space Radiation Laboratory; WW Institute of Biomedical Problems; capstone NW Institute of Aerospace Medicine |
| 3 | TECH_HZ_SYNTHETIC_TORPOR (Transhuman, 171, 122) | REG Torpor Ward (space) |
| 4 | TECH_HZ_ENGINEERED_RADIORESISTANCE (Stellar, 183, 132) | REG Radioresistance Clinic (space) |

| Type | name | kind | iCost | effect | gates |
|---|---|---|---|---|---|
| BUILDING_HZ_ALTITUDE_CHAMBER | Altitude Chamber | REG | 1410 | +2 research, air units +3 XP, education 2 | - |
| BUILDING_HZ_FLIGHT_SURGEONS_OFFICE | Flight Surgeon's Office | REG | 1410 | +1 health, heal rate +5, +1 research; ReplacementBuildings = Flight Medicine Clinic | - |
| BUILDING_HZ_HUMAN_CENTRIFUGE | Human Centrifuge | REG | 1410 | +3 research, air units +2 XP, education 2 | power |
| BUILDING_HZ_EJECTION_TEST_TRACK | Ejection Test Track | REG | 1410 | +2 production, +3 research, education 2 | - |
| BUILDING_HZ_JOHNSVILLE_CENTRIFUGE | Johnsville Centrifuge | WW | 8460 | +6 prod, +14 research, +10 pct research, air +4 XP, every Human Centrifuge +2 research, GS 3, education 8, tourism 2 | power, pop 10, Human Centrifuge in city |
| BUILDING_HZ_FLIGHT_MEDICINE_CLINIC | Flight Medicine Clinic | REG | 1410 | +2 health, heal rate +10, +2 research, 1 Doctor | - (upgrades from Flight Surgeon's Office) |
| BUILDING_HZ_BED_REST_FACILITY | Bed Rest Facility | REG | 1410 | +4 research, +1 health, education 2 | - |
| BUILDING_HZ_ISOLATION_STUDY_MODULE | Isolation Study Module | REG | 1410 | +3 research, +1 culture, +1 happiness | - |
| BUILDING_HZ_SPACE_RADIATION_LABORATORY | Space Radiation Laboratory | REG | 1410 | +5 research, +1 health, education 3 | power |
| BUILDING_HZ_INSTITUTE_OF_BIOMEDICAL_PROBLEMS | Institute of Biomedical Problems | WW | 8460 | +15 research, +10 pct research, +2 health, Bed Rest / Isolation +1 research each, GS 3, education 8 | pop 10, Bed Rest Facility in city |
| BUILDING_HZ_CAPSTONE_LONG_FLIGHT | Institute of Aerospace Medicine | NW (capstone) | 2820 | Altitude Chamber, Flight Medicine Clinic, Space Radiation Lab +1 research each; +3 research, GS 1, education 6 | 2 Altitude Chambers + 2 Bed Rest Facilities (PrereqAmountBuildings, bForceNoPrereqScaling 1) |
| BUILDING_HZ_TORPOR_WARD | Torpor Ward | REG space | 7805 | +3 health, +1 happy, +10 gold, +15 research, -5 pct maintenance, 1 Doctor | CISLUNAR + SOLAR_SYSTEM |
| BUILDING_HZ_RADIORESISTANCE_CLINIC | Radioresistance Clinic | REG space | 11355 | +4 health, +1 happy, +15 gold, +25 research, 1 Doctor | CISLUNAR + SOLAR_SYSTEM |

Counts: 10 ordinary (2 space), 2 World Wonders, 1 capstone; 4 technologies (texts + quotes in `techs_NF.tsv` and the
GameText file).

## 2. Decisions

- **Chain.** Flight Surgeon's Office -> Flight Medicine Clinic by `ReplacementBuildings` on the old building (the core
  form, e.g. BUILDING_GLASSBLOWERS_WORKSHOP), no `ObsoleteTech`: an obsolete tech one column later would retire the office
  at once and hand out free clinics. Nothing requires the office, so no `PrereqOrBuildings` list is needed.
- **Capstone** on Space Medicine, gated on 2 Altitude Chambers + 2 Bed Rest Facilities: both never obsolete and are never
  replaced. Strength by the capstone rule: value 26.9 against 1.5 x 5.24 x 2820 / 1000 = 22.2 (1.21 x; the remainder is
  the smallest step the extra-commerce lines allow). No tradition promotion, no Python.
- **Wonders** stay on their thread technologies: Johnsville (1950) and the Institute of Biomedical Problems (1963) are
  Atomic, the era of their technologies (decision 12 does not apply). Strength 52.7 and 54.5 against the era median 44.3
  (1.19 x and 1.23 x, under the 1.6 x cap); both local effects only (no empire-wide line, so no precedent needed).
- **Space buildings** (Torpor Ward, Radioresistance Clinic): orbital categories CISLUNAR + SOLAR_SYSTEM, round 9's caps
  (ROUND9_GUIDE 5): no food (the plan's "-food need" of the Torpor Ward became health, upkeep and research), no percent
  health (the plan's "+health %" of the clinic became flat health; a per-citizen health line is forbidden there).
- **Plan effects changed:** "cheaper crewed spacecraft" (Flight Medicine Clinic) and "stations more stable" (Isolation
  Study Module) have no honest tag without naming units or space buildings of other batches - dropped, replaced by health
  / doctor slot and culture / happiness. "Fewer pilots lost" (Ejection Test Track) is not modelled; research and
  production stand for it. The Space Radiation Laboratory is an Earth building (Atomic: no space cities yet).
- **Names**: all as the plan. "Institute of Biomedical Problems" is a living state research institute (Russian Academy of
  Sciences), not a company or brand - treated like the Louvre / Guggenheim ruling of decision 9. For the coordinator.
- Strughold is named in the Space Medicine pedia only with his record (decision: true history, museum-label tone).
- No living private person is named as a proposer: the torpor study is "a study for the NASA Innovative Advanced Concepts
  programme"; the Dsup team is "a team of Japanese researchers" / "Hashimoto and colleagues" (author line of a paper).

## 3. Numbers

Prices from `cost_r14.py` (house rule at cost_col: Atomic 81 -> 1410 / 2820 / 8460; Transhuman 122 -> 7805; Stellar 132
-> 11355). Ordinary Atomic magnitudes after live staged neighbours at the same price (CC Radiosonde Station: +4 research,
air XP 2; CP Research Ethics Committee: +4 research, +1 health; CL Electron Microscope Suite: doctor slot, +1 health).
`iHealRateChange` 5 / 10 as live core buildings (Palace Garden 5, Artificial Life building 10).

## 4. Space buildings and the round-9 caps

| building | era | commerce (cap) | production (cap) | happy + health (cap) | specialists | percent |
|---|---|---|---|---|---|---|
| Torpor Ward | Transhuman | 25 (60) | 0 (15) | 4 (5) | 1 | maintenance -5 |
| Radioresistance Clinic | Stellar | 40 (90) | 0 (25) | 5 (5) | 1 | none |

## 5. Sources (fetched 2026-12-05; files in `_work\src`)

- Aviation medicine, first year of WWI 90 percent of accidents human failure, Air Service Medical Research Laboratory opened
  19 January 1918 at Hazelhurst Field, Mineola, small decompression chamber, Lyster Chief Surgeon 6 Sept 1917, school
  moved and became USAFSAM: Wikipedia "United States Air Force School of Aerospace Medicine" (raw wikitext,
  `src\United_States_Air_Force_School_of_Aerospace_Medicine_wiki`); "Aviation medicine" (`src\Aviation_medicine.txt`).
- Flight surgeon term 1918, Lyster and Isaac H. Jones, "Care of the Flier" unit June 1918, entry standards, log flight
  hours: Wikipedia "Flight surgeon" (`src\Flight_surgeon.txt`).
- g-suit: Franks team, Banting and Best Institute, University of Toronto 1941, water-filled bladders, first used 1942 by
  807 Squadron Fleet Air Arm: Wikipedia "G-suit".
- Altitude chamber purpose, hypoxia symptoms differ per person: Wikipedia "Hypobaric chamber". (The listed symptoms
  tingling / narrowing vision / cheerfulness are textbook hypoxia signs, not from that page - UNVERIFIED wording.)
- Stapp: 29th and last ride, Holloman AFB, 10 December 1954, 632 mph, 46.2 g, highest known voluntary; flight surgeon;
  lent to the highway safety agency (NHTSA) 1967; Stapp's Law wording: Wikipedia "John Stapp".
- Johnsville: completed by July 1950 in a giant round building, 50-foot arm, steel gondola, world's largest centrifuge,
  X-15 then Mercury (Glenn, Schirra), "rite of passage" for Mercury / Gemini / Apollo, ceased government operation 1996
  (base closure): Smithsonian Air & Space "The G Machine" (`src\airspace_g_machine_html`); X-15, Mercury, Gemini,
  Apollo, early Shuttle: coldwarhistory.org "Dynamic Flight Simulator" (`src\coldwar_dfs_html`); 42 g maximum, later
  six-degree-of-freedom simulation, building refurbished as museum / offices / theatre: Wikipedia "Naval Air Warfare
  Center Warminster" (`src\NAWC_Warminster.wiki`). Armstrong and the chimpanzee runs were dropped (not on a fetched page).
- Space medicine: Strughold coined the term 1948, director of the Department of Space Medicine at SAM Randolph AFB 1949,
  Dachau documents, library renamed; 1951 monkey and mice on an Aerobee; Laika 3 November 1957, Sputnik 2: Wikipedia
  "Space medicine", "Hubertus Strughold".
- Polyakov: 437 days on Mir 1994-1995 (Soyuz TM-18 / TM-20), longest single stay, "We can fly to Mars.", trained at the
  Institute of Medical and Biological Problems, Yegorov first physician in space (Voskhod 1, 1964): Wikipedia "Valeri
  Polyakov".
- Institute of Biomedical Problems founded 1963, Moscow, Russian Academy of Sciences, medical and biological support of
  crewed flights, MARS-500, SIRIUS: Wikipedia "Institute of Biomedical Problems".
- MARS-500 2007-2011, three crews, final stage 3 June 2010 - 4 November 2011, 520 days, six men (3 Russian, French,
  Italian, Chinese), communication delay up to 25 minutes: Wikipedia "MARS-500".
- Bed rest physiology, head-down tilt simulates spaceflight: Wikipedia "Bed rest".
- NSRL: Brookhaven, DOE + NASA JSC, heavy ions, operational summer 2003, one third of DNA hit per year in deep space:
  Wikipedia "NASA Space Radiation Laboratory".
- Torpor study: NASA NIAC "Torpor Inducing Transfer Habitat for Human Stasis to Mars", Phase I 2013-2014 (grant
  NNX13AP82G), habitat 5-7 t for 4-6 crew instead of 20-50 t, therapeutic hypothermia by 5-10 F, Phase II selected 2016:
  nasa.gov NIAC study pages and NTRS 20180008683 (via web search results).
- Dsup: Hashimoto et al. 2016, Nature Communications 7:12808, Ramazzottius varieornatus, DNA damage from X-rays -40 percent
  in human cultured cells; quote = last sentence of the abstract: Europe PMC PMID 27649274
  (`src\epmc_EXT_ID_27649274_AND_SRC_MED.txt`); tardigrades bear about 1,000 x the radiation of other animals: Wikipedia
  "Dsup".
- Macbeth quote: Wikiquote "Macbeth", Act II scene 2 (`src\wq_Macbeth.wiki`).

## 6. Doubts / for the coordinator

- Aviation Medicine quote (Stapp's Law): the wording is the one Wikipedia gives, credited to Stapp from the sled project;
  no dated primary print was fetched (Wikiquote was rate-limited). If a reviewer wants a primary-sourced quote, replace
  it in `gen_nf.py` with an epigraph from a primary document.
- Torpor study: the fetched NASA page (`src\nasa_torpor_html`) confirms the habitat docked at a node with the landing
  craft and "5-7 mt (for a crew of 4-6), compared to 20-50 mt"; the 2016 Phase II date is from the NIAC listing found by
  web search only.
- Living institute as a wonder name (IBMP): see section 2.
