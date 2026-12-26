# Batch JR - "the Ambulance" (round 14 thread: emergency medicine and blood) - notes

Author r14-th7, 2026-12-05. Generator `_work\gen_jr.py` (+ `emit_jr.py`, the NX emitter), own checks `_work\verify_jr.py`.
Plan: section JR of `content\r14\CONTENT_PLAN_R14.md`, rows JR of `plan\techs_r14.tsv` / `plan\thread_buildings_r14.tsv`.
Names claimed for JR with `names_r14.py --mine JR`; `--batch JR`: 0 clashes. Validator `ERRORS: 0  WARNINGS: 0`;
`cost_r14.py check`: 0 PRICE / WEAK; `verify_jr.py`: 0 FAIL.

## 1. The list

| # | technology (era, column, cost_col) | items |
|---|---|---|
| 1 | TECH_HZ_BLOOD_BANKING Blood Banking (Atomic, 122, 85) | REG Blood Bank, Blood Donor Hall, Plasma Fractionation Plant, Casualty Department |
| 2 | TECH_HZ_PARAMEDICINE Paramedicine (Atomic, 124, 85) | REG Ambulance Dispatch Centre, Paramedic School, Air Rescue Base, Regional Transfusion Centre; WW Freedom House Ambulance Service; capstone NW National Blood Service (BUILDING_HZ_CAPSTONE_AMBULANCE) |
| 3 | TECH_HZ_TRAUMA_SYSTEMS Trauma Systems (Atomic, 125, 85) | REG Trauma Centre |
| 4 | TECH_HZ_EMERGENCY_PRESERVATION Emergency Preservation (Transhuman, 170, 121) | REG Emergency Preservation Unit |
| - | TECH_BATTLEFIELD_MEDICINE (live, Renaissance, column 64) | WW Larrey's Flying Ambulances (re-homed, decision 12) |

| building | effect | gates | chain |
|---|---|---|---|
| Blood Bank | +3 health, heal +5 | Hospital line | replaced by Regional Transfusion Centre |
| Blood Donor Hall | +1 health, +1 happy, +1 culture | - | capstone prerequisite, never replaced |
| Plasma Fractionation Plant | +1 production, +4 gold, +2 health, water pollution 1 | power, Hospital line | capstone prerequisite, never replaced |
| Casualty Department | +3 health, preparedness 3 | Hospital line | replaced by Trauma Centre |
| Ambulance Dispatch Centre | +2 health, preparedness 3, disease -2 | power | - |
| Paramedic School | +1 health, heal +10, Doctor slot, education 3, preparedness 2 | Hospital line | - (Freedom House gate) |
| Air Rescue Base | +2 health, +1 happy, preparedness 4 | power | - |
| Regional Transfusion Centre | +5 health, +2 gold, heal +5, preparedness 2 | Hospital line | replaces Blood Bank |
| Trauma Centre | +5 health, -10 percent war weariness, Doctor slot, preparedness 5 | Hospital line | replaces Casualty Department |
| Emergency Preservation Unit | +5 health, heal +10, Doctor slot, Great Doctor 1, preparedness 6 | power, Hospital line | - |
| Larrey's Flying Ambulances (WW) | -25 percent war weariness, heal +10, +2 health, +2 culture, Great Doctor 2, preparedness 4 | pop 5, Field Hospital (or Healthcare Megacomplex) | - |
| Freedom House Ambulance Service (WW) | +5 health, +2 happy, +3 gold, +4 culture, 2 Doctor slots, Great Doctor 3, preparedness 10 | pop 10, Paramedic School | - |
| National Blood Service (capstone) | Donor Hall / Plasma Plant / Transfusion Centre +1 gold each, +2 health, Great Doctor 2, preparedness 5 | 2 Blood Donor Halls + 2 Plasma Fractionation Plants, bForceNoPrereqScaling | - |

"Hospital line" = PrereqOrBuildings BUILDING_HOSPITAL, BUILDING_MEDICAL_CLINIC, BUILDING_HEALTHCARE_MEGACOMPLEX (the first two
are replaced by the Megacomplex at Picotechnology in `Regular_CIV4BuildingInfos.xml`, so the list names the successor too).
Larrey's gate is BUILDING_FIELD_HOSPITAL + its replacement BUILDING_HEALTHCARE_MEGACOMPLEX (same file).

## 2. Decisions

- **Royal Flying Doctor Service is already in the game.** Batch PG (round 11) has `BUILDING_HZ_AERIAL_MEDICAL_SERVICE`, a
  National Wonder at TECH_AVIATION whose subject is Flynn's Flying Doctor Service (1928). A second building of the same subject
  would duplicate it, so the plan's WW `BUILDING_HZ_ROYAL_FLYING_DOCTOR_SERVICE` is NOT staged (claim released) and replaced by
  **`BUILDING_HZ_FREEDOM_HOUSE_AMBULANCE_SERVICE` "Freedom House Ambulance Service"** (Pittsburgh 1967-1975, the first
  paramedic service of its kind; same technology Paramedicine, same role). `verify_jr.py` lists it in EXCUSED / SUBSTITUTE.
  **Coordinator: accept the substitution or name another subject.**
- **Larrey re-homed (decision 12).** The flying ambulances date from 1792-1793 (Renaissance era in this game: Constitution 1787,
  Semaphore 1792), more than one era before Blood Banking (Atomic). Re-homed to the live TECH_BATTLEFIELD_MEDICINE (Renaissance,
  column 64, enabled, not bGlobal; hosts Field Hospital, Pharmacy, NW Sacra Infermeria and no World Wonder), priced there by
  `cost_r14.py` (2640). It still belongs to the thread JR.
- **Chains** by `ReplacementBuildings` only, no `ObsoleteTech`; each successor holds at least all of its predecessor's
  effects (Regional Transfusion Centre >= Blood Bank; Trauma Centre >= Casualty Department). The capstone's prerequisites are
  never replaced.
- **No empire-wide strong effect.** The capstone's reach is `GlobalBuildingExtraCommerces` on its own thread's buildings (+1
  gold), the round 11 capstone form; no global health. War weariness -25 percent on Larrey is city-local.
- **Plan wording**: the plan says Yudin's blood bank "Leningrad 1932"; the sources say the Sklifosovsky Institute, Moscow, 1930
  - the text follows the sources.
- **Emergency Preservation** is a real technique tried in a terminated trial (NCT01042015, stopped 2025 for slow enrolment);
  the tech pedia says so plainly and calls the routine version an assumption of the game.

## 3. Numbers

Atomic cost_col 85: REG 1685, NW 3370, WW 10110, WW target 5.24 x 10.11 = 53.0. Freedom House 55.2 (1.04 x).
Battlefield Medicine (cost_col 53): WW 2640, target 4.07 x 2.64 = 10.7; Larrey 13.2 (1.23 x).
Capstone 1.5 x 5.24 x 3370 = 26.5 (prerequisites are ordinary buildings): National Blood Service 32.0 (1.21 x).
Transhuman cost_col 121: REG 7505 (Emergency Preservation Unit, values in line with Transhuman REG health 3-10).

## 4. Sources (fetched 2026-12-05; Wikipedia via the MediaWiki API plain extract, copies in the author's scratchpad)

| claim | source |
|---|---|
| Landsteiner blood groups 1901 (1900 agglutination), Nobel 1930 | en.wikipedia.org "Karl Landsteiner" |
| Hustin 27 March 1914 citrate, Agote November 1914; Rous and Turner citrate-glucose February 1916 (cells about four weeks); Rous quote on Landsteiner; Oswald Robertson 1917 stored blood; Percy Lane Oliver 1921 first donor service, almost 500 patients by 1925; Yudin 1930 Sklifosovsky Institute Moscow; Duran-Jorda Barcelona 1936, fled to Britain 1938, Janet Vaughan, Hammersmith; Fantus Cook County 1937 "blood bank"; Blood for Britain August 1940, New York hospitals; National Blood Transfusion Service 1946, first national service; Cohn fractionation, albumin; plastic bag 1950 (Walter) | en.wikipedia.org "Blood bank", "Blood transfusion" |
| Blood Banking tech quote ("...the cells remain intact for about 4 weeks") | Rous and Turner 1916 as quoted in "Blood bank" (original JEM paper not seen) |
| Ambulances by police or funeral homes; NAS report 1966 "Accidental Death and Disability: The Neglected Disease of Modern Society", up to 50,000 deaths a year; Freedom House founded 1967, Hill District, staffed entirely by African Americans, 25 recruits, Falk Fund (Phil Hallen), War on Poverty, Safar course 32 weeks / 300 hours, Nancy Caroline medical director, almost 5,800 calls and 4,600 patients first year, federal curriculum 1975, Flaherty's cuts, closed 15 October 1975 | en.wikipedia.org "Freedom House Ambulance Service" |
| Pantridge, Belfast, portable defibrillator in an ambulance 1965, 3 kg by 1968 | en.wikipedia.org "Frank Pantridge" |
| Safar 1924-2003, CPR, ABC of Resuscitation 1957 | en.wikipedia.org "Peter Safar" |
| Larrey 1766-1842, Army of the Rhine 1792, flying ambulances, Metz 1793, triage by seriousness regardless of rank or nationality, Egypt 1798, Imperial Guard | en.wikipedia.org "Dominique Jean Larrey" |
| Cowley, Shock Trauma Center (1966), golden hour, quote, MIEMSS early 1970s first statewide EMS, helicopters, 1986 study 2.5 x, 165 trauma centres by 1985 | en.wikipedia.org "R Adams Cowley", "Golden hour (medicine)" |
| Birmingham Accident Hospital 1941 first trauma centre; Cook County shock trauma unit 16 March 1966 | en.wikipedia.org "Trauma center" |
| Air ambulance: 1917 Camel Corps flight 45 minutes; helicopters Korea 1950-1953, hospital ships | en.wikipedia.org "Air medical services" (title "Air ambulance") |
| 999 announced London 30 June 1937 after a 1935 fire in which five women died | search results 2026-12-05 (history.co.uk, london.gov.uk, en.wikipedia.org "999 (emergency telephone number)") |
| EPR: ice-cold saline into the aorta, about 10 C, cardiac arrest from bleeding; trial start October 2016, terminated, completion 21 November 2025, reason slow enrolment; tech quote verbatim | clinicaltrials.gov API record NCT01042015; Safar Center dog experiments 2005 in en.wikipedia.org "Suspended animation" |

## 5. Doubts / for the coordinator

- The RFDS substitution above (decision for the coordinator).
- The Paramedicine "quote" is the title of the 1966 NAS report, used as an epigraph (genuine words of a primary document, not a
  person's saying); the Emergency Preservation quote is the trial record's summary - same kind. If epigraphs of this kind are
  not wanted, both need a personal quote instead.
- Cowley's golden-hour quote is undated (cited from the hospital's own pages); the Rous / Turner quote is second-hand
  (decision 20: the reviewer checks it against the 1916 paper or replaces it).
  Review r14-rev-t4 (2026-12-06): Rous / Turner verified verbatim in the paper's abstract (PMC2125399); the NAS title
  verified (NCBI Bookshelf NBK222962); the EPR summary re-checked in the registry API; Cowley REPLACED by Whitman, The
  Wound-Dresser (Gutenberg 1322). See `_work\review_JR.md`.
- Capstone below the inclusive bar of DECISIONS_R14 23/25 (counting copies 0.40): left for the one capstone pass.
- No living person is named (decision 19): Freedom House's founders and the EPR trial's investigators are left unnamed.
