# JU - "the Lamp-bearer" (round 14, Part I thread; author r14-th5, 2026-12-05/06)

Generator `_work\gen_ju.py` (+ `emit_th5.py`, the writer shared by JE JN JU); own verifier `_work\verify_th5.py JU`;
fetch helpers `_work\fetch.py`, `g.py` (titles fetched through `JN\_work\slowfetch.py`, lists `list1-3.txt`);
fetched source texts in `_work\src\` (first line of each = its URL).
Written: `Modules\Horizons\Horizons_JU_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JU_CIV4GameText.xml`,
`techs_JU.tsv` (batch root, as the model RK), `_work\art_JU.tsv` (17 icons + 3 splashes), `_work\table_ju.md`.

## 1. The list (every name claimed for JU with `names_r14.py --mine JU`; `--batch JU`: 0 clashes)

Technologies (plan rows, unchanged): Trained Nursing (Industrial, col 99, cost_col 70) > Intensive Care (Atomic, col 124,
cost_col 85) > Palliative Care (Atomic, col 125, cost_col 85) > Care Robotics (Nanotech, col 149, cost_col 103).
No technology effect (all four `effects` empty).

| Type | name | kind | tech | iCost | gates | effect | chain |
|---|---|---|---|---|---|---|---|
| BUILDING_HZ_NURSING_SCHOOL | Nursing School | REG | Trained Nursing | 870 | - | +2 health, +1 research, education 2 | replaced by Faculty of Nursing |
| BUILDING_HZ_DEACONESS_HOUSE | Deaconess House | REG | Trained Nursing | 870 | - | +1 health, +1 happy, +2 culture, disease -2 | - |
| BUILDING_HZ_NURSES_HOME | Nurses' Home | REG | Trained Nursing | 870 | - | +2 health, -5 percent maintenance | capstone prerequisite |
| BUILDING_HZ_DISTRICT_NURSES_STATION | District Nurses' Station | REG | Trained Nursing | 870 | - | +1 health per 10 citizens, disease -3 | replaced by Community Health Centre |
| BUILDING_HZ_SCHOOL_NURSES_ROOM | School Nurse's Room | REG | Trained Nursing | 870 | Elementary, High or Holographic School | +1 health, +1 happy, education 3, disease -1 | - |
| BUILDING_HZ_SCUTARI_BARRACK_HOSPITAL | Scutari Barrack Hospital | WW | Trained Nursing | 5220 | pop 9, Nursing School or Faculty of Nursing | +3 health, +1 health in all cities, heal rate +15, Great Doctor 2, disease -4, tourism 2 | - |
| BUILDING_HZ_INTENSIVE_CARE_WARD | Intensive Care Ward | REG | Intensive Care | 1685 | Hospital, Medical Clinic or Healthcare Megacomplex | +3 health, heal rate +10, disease -5 | capstone prerequisite |
| BUILDING_HZ_COMMUNITY_HEALTH_CENTRE | Community Health Centre | REG | Intensive Care | 1685 | District Nurses' Station | +1 health, +1 health per 7 citizens, 1 Doctor slot, disease -6 | from District Nurses' Station |
| BUILDING_HZ_FACULTY_OF_NURSING | Faculty of Nursing | REG | Intensive Care | 1685 | Nursing School | +3 health, +3 research, education 5 | from Nursing School |
| BUILDING_HZ_CAPSTONE_LAMP_BEARER | College of Nursing | NW (capstone) | Intensive Care | 3370 | 2 Nurses' Homes + 2 Intensive Care Wards, `bForceNoPrereqScaling` | every Faculty of Nursing +2 research, every Nursing School +1 research; +2 health, +3 research, education 4 | - |
| BUILDING_HZ_HOSPICE | Hospice | REG | Palliative Care | 1685 | - | +2 happy, +1 health, +1 culture, crime -2 | - |
| BUILDING_HZ_ST_CHRISTOPHERS_HOSPICE | St Christopher's Hospice | WW | Palliative Care | 10110 | pop 10, Hospice | +3 happy, +1 happy in all cities, +4 research, Great Doctor 2, education 4 | - |
| BUILDING_HZ_ASSISTED_LIVING_WING | Assisted Living Wing | REG | Care Robotics | 3665 | power | +3 health, +2 happy | - |

## 2. Numbers and decisions

- Prices: `cost_r14.py check` 13 ok, 0 PRICE / WEAK. Scutari value 37.4 vs Industrial 29.4 (1.27 x); St Christopher's
  69.3 vs Atomic 53.0 (1.31 x); capstone 30.3 vs the own-cost bar 26.5 (1.14 x).
- Capstone, decisions 23 / 25: counting copies the inclusive bar is 1.5 x 5.24 x (3370 + 2 x 870 + 2 x 1685) / 1000 =
  66.7, ratio 0.45. Left for the one capstone pass at the end, as decision 23 says (same for JE 0.44 and JN 0.51).
- Two chains (plan): Nursing School -> Faculty of Nursing, District Nurses' Station -> Community Health Centre, written
  as in JE (`ReplacementBuildings` on the older, the older in the newer's `PrereqOrBuildings`; no `ObsoleteTech`).
  Scutari needs either member of the nursing chain. Live gates name the live successors: Hospital / Medical Clinic ->
  Healthcare Megacomplex (obsolete at Picotechnology), Elementary / High School -> Holographic School (checked
  2026-12-05 in the installed XML). Capstone prerequisites (Nurses' Home, Intensive Care Ward) are never replaced.
- Decision 17: the College of Nursing (1916, registration 1919) sits on Intensive Care (Atomic): same era, stays.
  Wonder dates: Scutari 1854 on an Industrial tech, St Christopher's 1967 on an Atomic tech; both stay.
- Plan effect phrases changed (intent kept): Nursing School "hospitals work better" = +health (no live per-building
  hospital tag); Deaconess House "+religion yield" = +culture and +1 happy; Nurses' Home "cheaper hospitals" = -5
  percent maintenance and +health (`BuildingProductionModifiers` exists in the schema file but is NOT in the
  BuildingInfo element list, so the writer refuses it); District Nurses' Station "+health in a large city" =
  `iHealthPercentPerPopulation` 10; Intensive Care Ward "fewer deaths from plague and war" = disease -5 and faster
  healing of units; Hospice "+stability" = crime -2.
- Live Types used: BUILDING_HOSPITAL, BUILDING_MEDICAL_CLINIC, BUILDING_HEALTHCARE_MEGACOMPLEX,
  BUILDING_ELEMENTARY_SCHOOL, BUILDING_HIGH_SCHOOL, BUILDING_HOLOGRAPHIC_SCHOOL, SPECIALIST_DOCTOR, UNIT_DOCTOR,
  PROPERTY_DISEASE / EDUCATION / TOURISM / CRIME. No other batch's new Type.
- Decision 19 (no living person named): every person named is dead; the living (the 1952 first patient, the 1971
  research fellow, the RIKEN team leader, the coiner of "palliative care") are described, not named.

## 3. Sources (fetched 2026-12-05/06; Wikipedia plain extracts and pages in `_work\src\`)

- Nightingale (Kaiserswerth 1850-51, account 1851; Scutari, 38 nurses + 15 nuns sent 21 Oct 1854; 4,077 deaths first
  winter; Sanitary Commission March 1855; Paget's DNB "42 per cent to 2 per cent", she never claimed credit; Lady with
  the Lamp; Nightingale Fund 29 Nov 1855, 45,000 pounds; school 9 July 1860, first secular; Notes on Nursing 1859;
  Liverpool Workhouse Infirmary 16 May 1865; matrons by 1882; Linda Richards 1870s): en.wikipedia.org/wiki/Florence_Nightingale.
- Selimiye Barracks (1800 Selim III; stone 1825-28 under Mahmud II, four corner towers; British Army hospital; arrival
  4 Nov 1854 "with 37 nurses" - the two articles differ, so no number is given; ~6,000 dead mostly cholera; museum in
  the northern tower): en.wikipedia.org/wiki/Selimiye_Barracks.
- Fliedner (13 Oct 1836, Moravians 1745, vows, infants' school etc.): en.wikipedia.org/wiki/Theodor_Fliedner; Deaconess
  (England, Scandinavia, first four deaconesses to the US): en.wikipedia.org/wiki/Deaconess.
- Nightingale Training School (Wardroper, a year, 20-30 a year, lived in with private rooms and a common room, uniforms,
  matron, "character", 1,907 certified 1860-1903, King's College 1996, Cicely Saunders Institute 2017):
  en.wikipedia.org/wiki/Florence_Nightingale_Faculty_of_Nursing,_Midwifery_and_Palliative_Care.
- District nursing (Rathbone 1858-59, Mary Robinson, 1887 Jubilee Institute, Queen's Nurses, contributions until 1948):
  en.wikipedia.org/wiki/District_nurse; Liverpool Training School and Home for Nurses 1862:
  en.wikipedia.org/wiki/William_Rathbone_VI.
- School nursing (Amy Hughes 1892, Lina Rogers Struthers New York 1902, Boer War 40-60 percent unfit, 1907 acts, three
  inspections): en.wikipedia.org/wiki/School_nursing.
- Copenhagen 1952 (2,722 patients, 316 paralysed, 200 students, 90 -> ~25 percent, ICU 1953 in a student-nurse
  classroom of the Municipal Hospital): en.wikipedia.org/wiki/Bj%C3%B8rn_Aage_Ibsen; triage in Crimea, ratio 2:1 vs
  4-5:1, 20 / 2 percent of beds: en.wikipedia.org/wiki/Intensive_care_unit; Lassen's paper: PubMed 13011944.
- Community health centres (Dawson report 1920, 1939, Woodberry Down Oct 1952, Harlow, Mount Carmel 1926, US scope):
  en.wikipedia.org/wiki/Community_health_center.
- Nutting (b. 1858 Quebec, first Johns Hopkins class 1889 of 17, Teachers College 1907, first nurse with a university
  chair, chairman 1910, History of Nursing 1907-12): en.wikipedia.org/wiki/Mary_Adelaide_Nutting.
- RCN (27 Mar 1916, 34 members, Swift and Stanley, the five objectives, 13,047 members 1919, most GNC seats, charter
  1928, trade union): en.wikipedia.org/wiki/Royal_College_of_Nursing; Nurses Registration Act 1919 (Fenwick's
  campaign, first register under the GNC): en.wikipedia.org/wiki/Nurses_Registration_Act_1919.
- Saunders (nurse 1940-44, social worker 1947, doctor 1957, Tasma 1948 and the 500 pounds window, St Joseph's 7 years,
  1967 first purpose-built hospice, total pain, "home from home"): en.wikipedia.org/wiki/Cicely_Saunders;
  St Christopher's (home care project, Florence Wald, 1971 research on morphine): en.wikipedia.org/wiki/St_Christopher%27s_Hospice;
  Palliative care (palliare, 1974 term, WHO wording): en.wikipedia.org/wiki/Palliative_care; Hospice (Malta 1065,
  Garnier 1843, Dublin 1879, St Joseph's 1905, Wald 1969 / New Haven 1974): en.wikipedia.org/wiki/Hospice.
- Care robotics: RIKEN press release 23 Feb 2015 (lifting robots 2009, 2011, 2015 at 140 kg vs 230 kg, lifting 40
  times a day, none yet deployed): riken.jp/en/news_pubs/research_news/pr/2015/20150223_2/; fetching robot for the
  elderly, therapy seal, workforce: en.wikipedia.org/wiki/Japanese_robotics; stroke coaching, falls, loneliness:
  en.wikipedia.org/wiki/Socially_assistive_robot. Assisted living (private apartments, ADLs, ~31,000 US facilities,
  2010 report 54 percent aged 85+): en.wikipedia.org/wiki/Assisted_living.

## 4. Quotations (techs_JU.tsv column quote_source)

| tech | quotation | check |
|---|---|---|
| Trained Nursing | "And what nursing has to do in either case, is to put the patient in the best condition for nature to act upon him." - Nightingale 1859 | verbatim in Gutenberg ebook 12439 |
| Intensive Care | "A preliminary report on the 1952 epidemic of poliomyelitis in Copenhagen with special reference to the treatment of acute respiratory insufficiency." - Lassen, The Lancet 1953 | document epigraph (decision 27); title from PubMed 13011944 |
| Palliative Care | "I esteem it the office of a physician not only to restore health, but to mitigate pain and dolors... when it may serve to make a fair and easy passage." - Bacon 1605 | review r14-rev-t4: replaces the second-hand Saunders line; verbatim in Gutenberg ebook 5500 |
| Care Robotics | "The Robots will wash the feet of the beggar and prepare a bed for him in his house." - Capek, R.U.R. 1920, tr. Selver and Playfair | review r14-rev-t4: replaces the second-hand Asimov line; verbatim in Gutenberg ebook 59112 |

## 5. Checks (last run 2026-12-06)

- `validate_r14.py ...\staging\JU`: ERRORS 0, WARNINGS 0.
- `cost_r14.py check ...\staging\JU`: 13 ok, 0 PRICE / WEAK; 1 CAPSTONE-LOW flag (decision 23 - see section 2).
- `names_r14.py --batch JU`: 0 clashes.
- `verify_th5.py JU`: 13 buildings, 4 techs, 0 findings.

## 6. Doubts / for the coordinator

- The capstone inclusive-bar ratios (JE 0.44, JN 0.51, JU 0.45 counting copies) are left for the capstone pass.
- The Saunders and Asimov quotations are second-hand (above).
- `iHealRateChange` on the Intensive Care Ward and Scutari is not valued by the model; it is a flavour extra.
