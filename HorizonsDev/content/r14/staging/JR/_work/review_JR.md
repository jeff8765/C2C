# Review of batch JR (the Ambulance) - r14-rev-t4, 2026-12-06

Generator backup before the review: `_work\gen_jr.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before: `ERRORS: 0  WARNINGS: 0`, 0 clashes, 0 PRICE / WEAK, 1 CAPSTONE-LOW (inclusive 0.60); verify_jr 0 FAIL (one NOTE:
  Larrey re-homed).
- After: the same.

## 2. Against the plan
- Techs = the 4 plan rows (Blood Banking 122, Paramedicine 124, Trauma Systems 125, Emergency Preservation 170); the
  generator refuses a mismatch.
- Larrey's Flying Ambulances (1792-93) re-homed to the live TECH_BATTLEFIELD_MEDICINE (decision 12): checked - that tech
  exists and hosts the Field Hospital, which goes obsolete into the Healthcare Megacomplex at Picotechnology; the gate
  names both. Agreed.
- Royal Flying Doctor Service -> Freedom House Ambulance Service: checked - `BUILDING_HZ_AERIAL_MEDICAL_SERVICE` (round 11
  batch PG) is installed with that subject. The reviewer agrees with the substitution; the coordinator must still accept
  it (plan change). Freedom House closed in 1975 - not a living organisation.
- Capstone "National Blood Service" is a kind of institution (Britain's 1946 service as the example; the name itself is a
  defunct body's) on Paramedicine, Atomic: decision 26, stays.

## 3. Facts (fetched by the reviewer)
- Confirmed: Freedom House 50,000 deaths (NAS 1966), 25 recruits, almost 5,800 calls, curriculum adopted 1975, "Miami,
  Los Angeles ... would all follow"; Pantridge 1965, 3 kg by 1968; Rous-Turner about 4 weeks; NBTS 1946 the first
  national service; Birmingham Accident Hospital 1941; Cook County 16 March 1966; MIEMSS early 1970s, 1986 study 2.5 x,
  165 centres by 1985; 999 on 30 June 1937 after the Wimpole Street fire (five women, 1935); air ambulance 1917, 45
  minutes; EPR-CAT start 2016-10, terminated, completion 2025-11-21, slow enrolment.
- FIXED: Percy Lane Oliver was not "secretary of the British Red Cross" but honorary secretary of its Camberwell division
  (Wikipedia "Percy Lane Oliver"); the pedia now says so.
- No living person named (Freedom House founders and EPR investigators unnamed; Safar, Caroline, Cowley, Pantridge dead).
  Freedom House told soberly (who it served, who staffed it, why it closed) without taking sides.

## 4. Quotes
- Blood Banking: Rous and Turner 1916 - VERIFIED verbatim in the paper's abstract (J Exp Med 23 (2), PMC2125399 full
  text); quote_source updated.
- Paramedicine: the 1966 NAS report title - VERIFIED in the NCBI Bookshelf record (NBK222962); document epigraph.
- Trauma Systems: Cowley's golden-hour saying was undated and known only through hospital web pages. REPLACED by Walt
  Whitman, The Wound-Dresser (Drum-Taps, 1865), verbatim in Leaves of Grass 1891-92 (Gutenberg 1322): "Bearing the
  bandages, water and sponge, / Straight and swift to my wounded I go..." (the pedia still tells the golden hour).
- Emergency Preservation: the trial record's brief summary - re-checked verbatim in the ClinicalTrials.gov API; a
  document epigraph, kept.

## 5. Engine sense, balance
- Chains Blood Bank -> Regional Transfusion Centre, Casualty Department -> Trauma Centre by `ReplacementBuildings` only;
  no ObsoleteTech (decision 26 met); each successor holds all of the predecessor's effects. Hospital-line gates list the
  Megacomplex too. Capstone prerequisites (Donor Hall, Plasma Plant) never replaced.
- `iWarWearinessModifier` on Larrey (-25) and the Trauma Centre (-10) is city-local; `iHealRateChange` is flavour. No
  food; Earth only (the Transhuman Emergency Preservation Unit is an Earth hospital - no space rules apply). Wonders
  1.23 / 1.04 x their bars. Capstone strength not touched.

## 6. Art
- 20 rows, silhouettes distinct; no red crosses, no Star of Life, no flags. FIXED: the capstone's "seal-like plaque with a
  red drop over clasped hands" (reads as a blood-service logo) became a wire rack of glass blood bottles.

## Open
- Coordinator: accept the Freedom House substitution for the plan's Royal Flying Doctor Service.
- Capstone counting-copies ratio - the capstone pass.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_jr.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, `verify_jr.py` 0 FAIL.

- Ratio: 3370 + 2 x 1685 + 2 x 1685 = 10110, bar 79.5: ratio 0.40 -> 1.07 (value 32.0 -> 85.2).
- Changed: Blood Donor Hall +1 -> +3 gold, Plasma Fractionation Plant +1 -> +4 gold, Regional Transfusion Centre +1 -> +3 gold and new +1 research, new: Trauma Centre +2 gold; health +2 -> +3; Great Doctor points and preparedness unchanged.
