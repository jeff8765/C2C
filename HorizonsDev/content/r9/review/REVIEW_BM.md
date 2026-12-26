# Review of batch BM "Wardens" (round 9) - 2026-11-15

**ACCEPTED WITH CHANGES.** Sound batch, honest links, museum-label tone kept. Four buildings repeated a subject
(one inside the batch, three against round-9 batches BQ / BG or the live Replicator Containment Facility) and got new
subjects on their own technologies; city defence halved (decisions 13 and 15); seven facts corrected or removed. All changes went
through `HZ\staging\BM\_work\gen_bm.py`; the checker `verify_bm.py` was changed to follow decision 15 (below).

## Runs

| | before | after |
|---|---|---|
| `validate_r9.py staging\BM` | ERRORS 0, WARNINGS 3 | ERRORS 0, WARNINGS 3 (the two slot moves R9-L1 and R9-BM2 Preparedness - both judged below) |
| `verify_bm.py` | BM CHECK: 0 errors; defense 365, bombard 145 | BM CHECK: 0 errors; defense 176, bombard 74 |
| `names_r9.py --batch BM` | 0 clashes | 0 clashes |

## Changes (old -> new)

Subjects replaced (class, cost, technology and size of effect kept):
* Whipple Bumper Yard (Shielding) -> **Civil Defence Shelters**: Whipple's 1947 bumper and the ISS shields are the
  subject and the facts of BQ's World Wonder "The Great Whipple Shield"; shelters are in the guide's 6.2 list. New
  pedia (Swiss shelter law of 1963), art request. Type `BUILDING_HZ_CIVIL_DEFENCE_SHELTERS`.
* Hardened Command Post (EM Field Shielding) -> **Screened Command Post**: Starfish Prime, solar storms and Cheyenne
  Mountain are told by BG's Pulse-Hardened Keep and Bastion Charter (an EMP-hardened core). New subject: emanation
  screening (TEMPEST, van Eck 1985), still a defence / espionage-defence building. Type
  `BUILDING_HZ_SCREENED_COMMAND_POST`; the Continuity Directorate's requirement and texts follow.
* Replicator Firebreak Ring (Replicator Safeguards) -> **Stray Machine Patrol**: a sterilised band that contains
  runaway replicators is what the live Replicator Containment Facility (round 8, same technology) does, and BQ's
  Asilomar Compact sits there too. New subject: hunting machines that got out (South Georgia rat eradication as the
  real model). Effects +10 def / +2 health / flammability -20 -> +5 def (halved) / +2 health / +1 happiness (a
  firebreak's flammability made no sense for a patrol). Type `BUILDING_HZ_STRAY_MACHINE_PATROL`.
* Breach-Plug Lockers (Nanomorphic Troids) -> **Morphing Rescue Swarm**: shape-changing matter that flows over a
  breach and seals it is this batch's own Puncture Repair Swarm. New subject: rescue in wreckage (CMU snake robot,
  Mexico City 2017). Effects +20 def / +1 health / Preparedness 5 -> +1 happiness / +1 health / Preparedness 5 (the
  defence part went with the halving; a rescue swarm is a readiness building, YP's "medium" class). Type
  `BUILDING_HZ_MORPHING_RESCUE_SWARM`.

Numbers (decisions 13 and 15; Earthguard's +10 in every city kept): every `iDefense` / `iBombardDefense` halved,
halves rounded up - Keyed Armoury 20->10; Thermal Decoy 10/15->5/8; Screened CP 20/10->10/5; Puncture Repair 10->5
(still above 0, so its recovery modifier still works, `CvCity.cpp` 4883-4885); Militia 15->8; Passive Picket 15->8;
Cryogenic Quench 10->5; Shelters 25/20->13/10; Laser Ring 25/20->13/10; Ablative 15/25->8/13; Debris Catalogue
b10->5; Boarding 15->8; Earthguard 40/30->20/15; Sentinel 20->10; Continuity 30->15; Picket Academy 20->10; Tractor
10->5; Annihilation 15->8; Torch Patrol 20/15->10/8. Batch sum defence 365 -> 176, bombard 145 -> 74. Culture
percent: the batch has none (the trim of decision 13 changes nothing here).

Checker (`_work\verify_bm.py`): the per-building defence cap 25 / 50 became 13 / 25 and a batch-sum check (defence
at most 185, bombard at most 75) was added, so that decision 15 stays true when the generator is re-run.

Texts:
* Arrivals Quarantine Dock: Apollo 11/12/14 quarantine removed (BS's Sample Receiving Facility tells it, on the same
  technology); Venice's Lazzaretto of 1423 and the forty days of 1448 instead.
* Acoustic Fire Brigade: "students in Virginia ... with low bass notes" removed (only a student paper found); DARPA
  result restated as reported (2012, speakers on either side of a small fire).
* Automatic Hatch Network: "cables running through the open hatch" -> "cables running into the module" (source wording).
* Puncture Repair Swarm: "epoxy and gauze" -> "first with tape and then with an epoxy sealant".
* Outbreak Isolation Ring: "about seven hundred fell ill" -> "were infected" (712 tested positive; many had no illness).
* Habitat Cipher Bureau: the control-network sentence (the live Quantum-Safe Control Network's subject, same
  technology) replaced by the bureau's own role - code-makers and code-breakers.
* Laser Point-Defence Ring: debris removed from its targets (the live Laser Ablation Station, same technology, is the
  debris laser).
* Bonded Seal Office: the treaty-seal role removed (the live Verification Inspectorate, same technology, seals controls
  for treaties); now customs bonding only, IAEA seals kept as the origin of tamper-proof seals.
* Torch Exclusion Patrol: "sets the lanes" -> "enforces the zones in which no torch may burn" (BE's Guild of Harbour
  Pilots keeps lanes on the same technology).
* Weapons Autonomy Board: "answers to the citizens" -> "to the habitat's council" (BC's Citizens' Jury Hall, same
  technology, is the citizens' body).
* Earthguard Directorate: Chelyabinsk "about twenty metres" -> "about eighteen"; injuries stated as the source has them;
  Strategy "becomes a fortress" -> "is strongly held" (after the halving).
* Continuity Directorate: "a clinic and chambers" -> "a hospital and halls".
* Militia Drill Hall: icon request no longer shows powered exoskeletons (the live Station Mech Bay's subject).
* notes_BM.md (generated head): flammability and defence paragraphs rewritten with what was read; review pointer.

## Judgements asked for

* **Slot moves** - both accepted. Ion Beams -> Machine Ethics (Nanotech 107 -> 106): Ion Beams already gives orbit
  three buildings and its warden subject (an ion-beam debris shepherd) is the live Space Junk Removal; the weapons
  review board follows from Machine Ethics in one sentence. Phasing -> Antimatter Rockets (Stellar 135 -> 132): Phasing
  is phase-shifting through matter, nothing a hard-science warden can follow from; the torch exclusion patrol follows
  from antimatter drives.
* **Preparedness** - correct. The property acts in space cities: `CvCity::checkPropertyBuildings` (CvCity.cpp
  1520-1554) builds a level building when `canConstruct` allows, and `isMapCategory` (CvGameCoreUtils.h 385-397)
  returns true for a building with no map category - YP's five good levels (live in
  `Assets\Modules\Horizons\Horizons_YP_CIV4BuildingInfos.xml`) have none, the two penalty levels are `MAPCATEGORY_EARTH`
  only. The block in the generated XML is YP's exactly: `PROPERTYSOURCE_CONSTANT`, `PROPERTY_HZ_PREPAREDNESS`,
  `iAmountPerTurn` 5 or 10, no `GameObjectType`, one `PropertyManipulators` block shared with crime / disease. Medium on
  three readiness buildings, large on three National Wonders, behind `USE_PREPAREDNESS` - as YP asks.
* **Flammability in space cities** - it acts. `PROPERTY_FLAMMABILITY` (`Assets\XML\GameInfo\CIV4PropertyInfos.xml`)
  has no levels, no decay, no source-drain; its only effect is the seven fire triggers of
  `Assets\XML\Events\CIV4EventTriggerInfos.xml` (`EVENTTRIGGER_CITY_FIRE_LOWEST/LOW/MEDIUM/HIGH/HIGHEST`,
  `_INDUSTRIAL_FIRE`, `_CIGARETTE_SMOKER`; `PrereqMinProperties` 5 to 150), none with a map category or building
  gate - so a fire can strike an orbital city whose flammability is 5 or more. BM's static `Properties` form is the
  right one (433 live uses). Lowering the value below 0 has no further effect.
* **Museum-label tone** - kept throughout; no text explains how to make a weapon or a pathogen. The new Stray Machine
  Patrol says "laid bait", not more.

## Fact checks (claim - source read - verdict)

National Wonders:
* Rescue Coordination Centre: astronauts "envoys of mankind" (OST 1967) - Wikipedia "Outer Space Treaty" (UNOOSA
  summary) - true. Rescue Agreement 1968 - Wikipedia "Rescue Agreement" (open for signature 22 April 1968, in force
  3 December 1968; assistance and return) - true. SAR Convention 1979 - Wikipedia (adopted 27 April 1979; SAR regions,
  rescue coordination centres) - true (Hamburg as place: the convention's usual name; not on the page read).
* Habitat Cipher Bureau: NIST's first post-quantum standards 13 August 2024 (FIPS 203/204/205) - nist.gov release -
  true. Shor 1994 - not re-fetched (standard reference).
* Earthguard Directorate: Chelyabinsk 15 Feb 2013, ~18 m, 1,491 treated, unseen - Wikipedia - CORRECTED (was "about
  twenty metres"). DART 26 Sep 2022, orbit shortened 32-33 min - Wikipedia - true. Spaceguard report 1992 (Morrison) -
  Wikipedia "Spaceguard" - true.
* Continuity Directorate: Greenbrier bunker, ~30 years, revealed 1992 by the Washington Post, closed - Wikipedia
  "Project Greek Island" - CORRECTED ("clinic" -> hospital; build years 1959-62 in the source note). Svalbard vault
  opened 26 Feb 2008 - Wikipedia - true.
* Picket Fleet Academy: US Naval Academy founded 10 Oct 1845, Annapolis - Wikipedia - true.

Ordinary buildings:
* Keyed Armoury: NJ Childproof Handgun law Dec 2002, repealed and replaced July 2019 - Wikipedia "Smart gun" - true.
* Arrivals Quarantine Dock: Ragusa 1377 thirty days; Venice forty days 1448 - Wikipedia "Quarantine" - true;
  Lazzaretto on Santa Maria di Nazareth 1423 - Wikipedia "Lazzaretto Vecchio" - true (new claim).
* Acoustic Fire Brigade: Mir fire Feb 1997, crew in respirators - Wikipedia "Mir" - true (six aboard = the handover
  crews, not stated on the page; kept). DARPA acoustic suppression 2012 - Firehouse/Gizmodo coverage - CORRECTED
  wording; George Mason 2015 - only a student paper found - REMOVED.
* Screened Command Post (new): Bell 131-B2 mixer, TEMPEST; van Eck 1985 - Wikipedia "Tempest (codename)" - true.
* Automatic Hatch Network: Progress M-34 hit Spektr 25 June 1997 in a TORU docking test; cables cut, hatch closed -
  Wikipedia "Mir" - true (wording aligned).
* Puncture Repair Swarm: Soyuz MS-09, 2 mm hole, Aug 2018 - Wikipedia - true; "epoxy and gauze" - CORRECTED (tape, then
  epoxy sealant kit).
* Outbreak Isolation Ring: Diamond Princess, 3,711 aboard, 712 infected, Yokohama, Feb 2020 - Wikipedia - CORRECTED
  ("fell ill" -> infected).
* Cryogenic Quench Brigade: LHC 19 Sep 2008, nine days after first beams, faulty interconnect, helium into the tunnel,
  dozens of magnets - CERN release "CERN releases analysis of LHC incident" (24 dipoles + 5 quadrupoles to repair at
  first count) and Physics World (about six tonnes of helium) - true as worded.
* Civil Defence Shelters (new): Swiss law of 4 Oct 1963, shelter in every new dwelling or a fee; ~9 million places for
  ~8.8 million people - swissinfo / iamexpat reports - true.
* Laser Point-Defence Ring: LaWS on USS Ponce, Persian Gulf, 2014, drones and a boat - Wikipedia "Laser Weapon System" -
  true.
* Debris Catalogue Office: Kessler and Cour-Palais 1978 JGR; ASAT test 11 Jan 2007; collision Feb 2009 - Wikipedia
  "Kessler syndrome" - true.
* Weapons Autonomy Board: DoDD 3000.09 "appropriate levels of human judgment over the use of force" - Wikipedia
  "Lethal autonomous weapon" - true; CCW expert group (established 2016, met from 2017) - true as worded.
* Tractor Rescue Station: Lu and Love, Nature 438 (2005) 177-178 - Wikipedia "Gravity tractor" - true.
* Annihilation Safety Office: ALPHA trapped 38 antihydrogen atoms (Nov 2010) and held some up to 1,000 s (2011) -
  Wikipedia "Antihydrogen" - true.
* Stray Machine Patrol (new): South Georgia baiting 2011-2015, ~1,087 km2, declared rodent-free 8 May 2018 after a dog
  and detector survey - Mongabay / ITV / Irish Times - true.
* Morphing Rescue Swarm (new): CMU snake robot (16 modules, ~2 in, camera head) with the Mexican Red Cross after the
  Sept 2017 Mexico City earthquake; no survivors found - CMU news and SSRR 2018 paper - true.

Not re-checked (author-sourced, unremarkable): Thermal Decoy Field (CMB 2.7 K, flares), Hull Constabulary (OST
Art. VIII, IGA Art. 22), Customs Scanning Hall (2007 Act), Militia Drill Hall, Synthetic Warden Corps (DRC
2012-2015), Ablative Hull Armour (AVCOAT), Boarding Drill Hall (1664), Ordnance Disposal Bay, Sentinel Mote Swarm
(Smart Dust 1997), Bonded Seal Office (TIR 1975), Torch Exclusion Patrol (range safety).

## For the coordinator

1. **Validator gap**: `validate_r9.py` does not flag a `PROPERTYSOURCE_CONSTANT` on `PROPERTY_FLAMMABILITY` (not
   source-drain, no decay: the amount is added EVERY turn without limit - `CvPropertySourceConstant::getSourcePredict`,
   `CvProperties::clearForRecalculate`). BI had two (fixed in the review); BL and BX still have one each. Live: two
   FutureBuildings (FB12 Claytronic Hull Swarm -25, one in FB2 -20) and one in Horizons NV promotions do the same.
2. **Cross-batch duplicates I could only fix on my side**: BQ's Great Whipple Shield and BG's Pulse-Hardened Keep keep
   their subjects; BM now has neither. The BQ / BG reviewers need not change anything for BM's sake.
3. Stray Machine Patrol takes +1 happiness in place of the old flammability; batch happiness 11 -> 13 (inside caps).

## To be seen in the game

* A fire event in an orbital city whose flammability is 5 or more (should happen); BM's static flammability shown in
  the city's property panel.
* Preparedness levels (Watchful and up) appearing in an orbital city with BM's sources.
* Earthguard Directorate: +10 percent defence in Earth cities as well as space cities.
* Unit experience on the seven unit combats (Patrol Corvette, Bombardment Monitor, station infantry, Boarding Marines,
  Police Cutter, Rescue Tender).

## Follow-up (2026-11-15, decision 21)

* Picket Fleet Academy: `iMilitaryProductionModifier` 5 -> `UnitCombatProdModifiers` `UNITCOMBAT_ANTIMATTER_SPACESHIP`
  5 (shape of BX's Fusion Drive Proving Ground; new `ucprod` key in the generator, counted as a percent modifier by
  `verify_bm.py`). The academy trains antimatter-drive warships, so the bonus now reaches them; the military flag
  reaches only the four space infantry kinds. Strategy: "Anti-Matter Spaceships are built a little faster in its
  city" (the unit combat's display name). BM no longer uses `iMilitaryProductionModifier`.
* Runs: `verify_bm.py` BM CHECK: 0 errors; `validate_r9.py staging\BM` ERRORS: 0 WARNINGS: 3 (unchanged).
