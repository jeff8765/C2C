# Batch MD (round 8 "Crescendo") - sixteen Earth units, Information to Stellar, the late-game home guard

Author: r8-md, 2026-11-14. Guide section 6, row MD; facts `content\r8\ENGINE_FACTS_R8_UNITS.md` (2.3, 2.4, 3, 10, 11.1).

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_MD_CIV4UnitInfos.xml` | the 16 new units (generated) |
| `Modules\Horizons\zDepend_Horizons_MD_CIV4UnitInfos.xml` | 21 sparse merge entries: upgrade edges from live units INTO the MD units, plus Spy -> Intelligencer (guide 6) |
| `Modules\Horizons\Horizons_MD_CIV4ArtDefines_Unit.xml` | 16 art defines, each a copy of a live define (new Type, Button, sometimes fScale) |
| `XML\GameText\Modules\Horizons\Horizons_MD_CIV4GameText.xml` | 48 keys: name, `_PEDIA`, `_HELP` per unit |
| `art_MD.tsv` | 16 `icon` rows (header `id kind subject brief`) |
| `_work\gen_md.py` | THE table (every name, number, text) + writer. `python gen_md.py` |
| `_work\verify_md.py` | the batch rules (below). `python verify_md.py` |
| `_work\diff_md.py` -> `diff_out.txt` | every tag in which a unit differs from its clone source |
| `_work\live.py`, `arts.py`, `names.py` | read-only survey helpers (live units / art defines / name collisions) |
| `_work\table_md.tsv` | summary written by the generator |

Results of the last runs: `hz_validate.py staging\MD` -> **ERRORS: 0 WARNINGS: 0**; `verify_md.py` -> **MD CHECK: 16 units,
21 merge entries, 16 art defines; 0 errors, 0 warnings**; `content8	ools_wipalidate_r8.py staging\MD` -> **ERRORS: 0 WARNINGS: 0** (2026-11-15, after review findings 6-8 and the coordinator's role rule).

verify_md.py checks: 16 units; Types new; MapCategoryTypes exactly EARTH; PrereqTech / TechTypes live and enabled
(`tech_tree_r8.tsv`), column >= 95; cost within 75-125 percent of the column level (`cost_levels_r8.tsv` rule_REG);
every gate bonus already gates a live unit at or before the unit's column; ObsoleteTech = tech of an upgrade target and
later than the unit; UnitAIs present, human-only roles said in the help; mesh group 0 = own define, button path; texts
ASCII, no `% < > & --`, pedia 90-170 words, name collides with nothing in `names_existing_r8.tsv`; upgrade targets exist,
are not dead, are later and not weaker; merge entries hold only Type / UnitUpgrades / FormationType DEFAULT / the four
lost tags (verbatim from the live unit), point forward, never at a non-MD unit except the Intelligencer, no duplicates;
Spy -> Intelligencer present; every MD unit has a way in; an art row per unit; **section 3b: no merge edge may lose a role
the source unit has** (interception, cargo and cargo kinds, investigation, heal support and healed combats, drop range,
bombard, collateral, air range, air combat, property effects) - coordinator's rule of 2026-11-15, because a city cannot
train a unit while all its upgrade targets are available (`CvCity::canTrain`, `SRC\CvCity.cpp` 2301; `allUpgradesAvailable`
2026ff recurses), so a lossy only-target edge removes the source unit and everything that chains into it. Section 3c
applies the same comparison to the MD units' own upgrades; two accepted notes there (ordinary obsolescence of a new step,
identical to the live pattern): Active Protection Tank -> Stealth Armor loses interception 25 (live Thermobaric -> Stealth
Armor loses 10), Darknet Syndicate -> Technarchist loses the Hacker's heal 1 (live Hacker -> Technarchist loses it too).

## The units

Costs are at the column's unit level (rule_REG of `cost_levels_r8.tsv` at the tech's iGridX), civilians and recon a bit
below, as their live neighbours are. Strength / cost sit between the line neighbours. All techs are LIVE (no round-8
technology, none of the 119 disabled ones).

| unit | era, tech (x) | role | clone | str / cost | from (live, by merge) | upgrades to | model reused |
|---|---|---|---|---|---|---|---|
| Active Protection Tank | Inf, Machine Learning (102) | tracked armour | Heavy Armor (Thermobaric Tank) | 130 / 2300; Thermobaric 120/2008 x98, Electric Tank 140/2505 x105, Stealth Armor 140/3800 x115 | Thermobaric Tank | Stealth Armor | Leopard 2A5 (`ART_DEF_UNIT_MODERN_ARMOR_DENMARK`, art-style only) |
| Cyber Operative | Inf, Cyberwarfare (98) | spy (human-only) | Special Agent | - / 2005; Special Agent 811 x81, Nanite Spy 4092 x125 | Special Agent | Deep-Cover Officer | Great Spy (modern) |
| Deep-Cover Officer | Nan, Mass Surveillance (112) | spy (human-only) | Special Agent | - / 3385 | (Cyber Operative) | Nanite Spy | Special Agent |
| Darknet Syndicate | Nan, Ubiquitous Computing (111) | criminal (infiltrator) | Hacker | 95 / 3245; Street Gang 70/1430 x93, Hacker 50/2005 x98, Technarchist 150/5000 x127 | Hacker | Technarchist | Hacker x2 |
| Drone Patrol | Nan, Skyroads (119) | police | Police Mech | 185 / 4315; Police Mech 150/3580 x109, Sentinel 220/7000 x129 | Police Mech | Sentinel | Recon Drone (fScale 0.16) + 2 Riot Police |
| Tiltrotor Medevac | Inf, Personalized Health (106) | air healer | Modern Medevac Helicopter | 75 / 2625; Modern Medevac 60/1330 x90, Medevac Dropship 90/3900 x119 | Modern Medevac | Medevac Dropship | Drone Helicopter (HLH) |
| Robotic Work Crew | Inf, Autonomous Vehicles (105) | worker | Modern Era Worker | work 425 / 2000; Modern 350/848 x82, Clones 475/2800 x113, Android 500/3500 x121 | Modern Era Worker | Android Servitor | Mechanic + Bulldozer |
| Quadruped Scout | Nan, Biomimetics (115) | recon | Unmanned Trike | 85 / 3300; Trike 50/2150 x108, ACV 80/2865 x108 | Unmanned Trike, ACV | none (recon ends) | Scout Droid (fScale 0.7) |
| Swarm Command Fighter | Tra, Frictionless Flight (128) | fighter | Orbital Fighter | air 215 / 5540; Orbital Fighter 180/4000 x120 | Orbital Fighter | Directed-Energy Interceptor | spacefighter_y (fScale 0.52) |
| Boost-Glide Bomber | Tra, Shielding (127) | bomber | Orbital Bomber | air 180 / 6440; Orbital Bomber 150/4900 x120 | Orbital Bomber | none | SR-71 (fScale 0.5) |
| Suspended Animation Team | Tra, Cryonics (125) | healer | Medical Lab Technician | 100 / 4900; Lab Tech 70/2600 x111, Medevac Dropship 90/3900 x119 | Medical Lab Technician | none | Great Doctor (female modern scientist) + Lab Tech |
| Planetary Guard | Ste, Atomic Scale Engineering (138) | home guard foot (city defence) | Special Infantry | 280 / 8800; Super Soldier 220/5250 x124, Anthroid 230/5500 x128, Sentinel 220/7000 x129 | Super Soldier | none | Powered Exoskeleton Infantry (fScale 0.46) x3 |
| Diamondoid Tank | Ste, Atomic Scale Engineering (138) | home guard armour | Dreadnought Armor | 290 / 9100; Dreadnought 240/6400 x129 | Dreadnought Armor, Heavy Levitation Tank, Stealth Armor, Plasma Armor, Droid Tank | none | Hi-Tech Hovercraft gtank (fScale 0.5) |
| Self-Repairing War Robot | Ste, Nanomorphic Troids (140) | home guard robot (city attack) | Hi-Tech Robot | 340 / 9800; Hi-Tech Robot 290/8300 x131, Assault Mech 220/7700 x129 | Hi-Tech Robot, Assault Mech | none | Siege Droid (fScale 0.9) |
| Directed-Energy Interceptor | Ste, Fusion Spacecraft (138) | home guard air | Orbital Fighter | air 260 / 8200 | (Swarm Command Fighter) | none | Orbital Fighter spacefighter_w (fScale 0.55) |
| Arsenal Ship | Ste, Molecular Assembly (141) | home guard sea | Fusion Battleship | 185 / 10500; Fusion Battleship 150/7700 x129 | Fusion Battleship | none | Unmanned Destroyer (fScale 0.65) |

Gaps of ENGINE_FACTS 2.4 covered: 20 (Information tank), 6 (two spy steps + merge Spy -> Intelligencer), 7 (criminal),
9 (police), 8 (Information healer AND a Transhuman healer: none existed after x119), 10 (Information worker), 5
(Transhuman fighter + bomber), 14 (Nanotech recon after x108), 3 (Stellar home guard: foot, armour, robot, air, sea).

## Every difference from the clone source (full list: `_work\diff_out.txt`)

Common to all 16: Type, Description / Civilopedia (own keys), Help added (own `_HELP`; C2C units carry no Strategy),
PrereqTech, iCost, strength, iPower scaled with strength (except Drone Patrol: police power stays low as on its clone),
mesh group 0 re-pointed at the own art define (clone's speeds kept), UnitUpgrades as in the table.

* **Active Protection Tank**: interception 10 -> 25 - the live missiles are air units (Guided Missile, Precision Attack
  Missile), so a higher interception chance is the closest live tag to a system that shoots down incoming missiles.
* **Cyber Operative**: + bStealPlans; upkeep 1000 -> 3000 (Special Agent 1000, Nanite Spy 10000; I did not trace the spy
  upkeep formula, interpolation as UA's Intelligencer); espionage points 500 -> 1000. Keeps the Intelligence Agency gate,
  the national limit 5 and +20 percent instance cost of the Special Agent.
* **Deep-Cover Officer**: + bStealPlans, bSabotage; moves 2 -> 3; upkeep 6000; espionage points 1000.
* **Darknet Syndicate**: moves 1 -> 2; crime +90/+45 -> +95/+48 (Technarchist +100/+50); combat mods vs AI / hi-tech /
  assault mech 400/300/300 -> 250/200/200 (Technarchist 100); espionage 5000 -> 7000; trade 250 -> 280; insidiousness
  150 -> 175. Keeps Black Hat Hideout gate and ObsoleteTech Comprehensive Cybernetics (= Technarchist's tech).
* **Drone Patrol**: BonusType Mechs -> Unmanned Aircrafts (Recon Drone x97 uses it); moves 4 -> 5; crime -45/-28 ->
  -48/-30; investigation 150 -> 175; capture 35 -> 38; culture garrison 20 -> 22; asset 21 -> 22; power 80 -> 85.
* **Tiltrotor Medevac**: moves 4 -> 5; drop range 10 -> 15; heal 33+16 / 29+12 -> 35+18 / 31+13; heal support 13 -> 14;
  disease -37/-22 -> -41/-25; withdrawal 25 -> 28; upkeep 12 -> 13; asset 15 -> 18.
* **Robotic Work Crew**: work rate 350 -> 425; moves 2 -> 3; upkeep 5 -> 6; upgrade Clones -> Android Servitor (Clones
  need a cloning laboratory, the Android Servitor does not). ObsoleteTech Personal Robots kept (= Android's tech). Builds
  unchanged (67).
* **Quadruped Scout**: BonusType Tires -> Service Bots, PrereqBonuses (petroleum / biofuel) dropped (Scout Droid's gate);
  SubCombat WHEELED removed, MOTILITY_RIDING -> MOTILITY_UNMANNED; moves 5 -> 4; + bCanMoveImpassable; upkeep 2 -> 3.
* **Swarm Command Fighter**: air range 30 -> 36, evasion 60 -> 65.
* **Boost-Glide Bomber**: air range 50 -> 80, bomb rate 35 -> 40, evasion 50 -> 55, upkeep 16 -> 18.
* **Suspended Animation Team**: moves 1 -> 2; heal 35+18 / 31+13 -> 42+24 / 36+18 (Medevac Dropship 37+20 / 33+15); heal
  support 14 -> 16; disease -40/-24 -> -50/-32; upkeep 13 -> 16; asset 18 -> 22.
* **Planetary Guard**: + iCityDefense 25 (Anthroid's); interception 25 -> 30; upkeep 1 -> 11 (Anthroid 11); clone's
  upgrades (Sentinel, Super Soldier) removed - it is an end of line.
* **Diamondoid Tank**: bombard 40 -> 45.
* **Self-Repairing War Robot**: FreePromotions + PROMOTION_NANOIDS (live, +10 self-heal, robots qualify). The unit tag
  `iSelfHealModifier` is read by the DLL and counted (`CvUnit::getSelfHealModifierTotal`, `SRC\CvUnit.cpp` 35357-35359;
  read `CvUnitInfo.cpp` 4513) but no live unit uses it, so the validator refuses it - the promotion does the same job.
  Interception 0 -> 20 and bombard 0 -> 20: the Assault Mech's values, since the robot becomes its only upgrade (role rule).
* **Directed-Energy Interceptor**: air range 30 -> 40, evasion 60 -> 70, upkeep 21.
* **Arsenal Ship**: bombard 35 -> 45; collateral 80/80/8 units -> 90/90/10; upkeep 3 -> 4.

## Merge entries (zDepend_Horizons_MD_CIV4UnitInfos.xml)

21 entries, each `Type` + `UnitUpgrades` (one or two new targets; `CopyNonDefaultsFromVector` unites the lists, so every
live upgrade stays) + `FormationType` FORMATION_TYPE_DEFAULT (keeps the live value) + `CivilizationNames` /
`ExtraHoverText` / `iAttackCombatModifier` / `iDefenseCombatModifier` verbatim where the live unit has them (one tag in
the file). Pattern of batch OT (installed, RUN) and ENGINE_FACTS_R8_UNITS 3.2 trap 1. Several targets already have merge
entries of round 7 (TX / TY re-homes); merges stack. Targets: Spy (-> Intelligencer, the guide's edge), Special Agent,
Hacker, Police Mech, Modern Medevac Helicopter, Modern Era Worker, Unmanned Trike, ACV, Orbital Fighter, Orbital Bomber,
Medical Lab Technician, Thermobaric Tank, Super Soldier, Dreadnought Armor, Heavy Levitation Tank, Stealth Armor, Plasma
Armor, Droid Tank, Hi-Tech Robot, Assault Mech, Fusion Battleship.

Edges dropped by the review of 2026-11-15 and the coordinator's role rule (each would have removed a live unit or role):
Sentinel -> Planetary Guard (all Earth police from x138), Shockwave APC -> Planetary Guard (cargo 5), EMP SAM Infantry ->
Planetary Guard (interception 70), Tesla Infantry -> Planetary Guard (collateral 110), Fusion Cruiser / Fusion Destroyer
-> Arsenal Ship (interception, missile cargo), Medevac Dropship -> Suspended Animation Team (cargo 2, drop range 20),
Top Secret Agent -> Cyber Operative (drop range 10), Street Gang -> Darknet Syndicate (cargo 1). The Sentinel, Medevac
Dropship, EMP SAM Infantry, Shockwave APC, Tesla Infantry, Fusion Cruiser / Destroyer and Top Secret Agent stay ends of
their lines; the Street Gang keeps its live upgrade to the Technarchist.

## AI

Military units keep their clone's UnitAIs (ATTACK / CITY_DEFENSE / COUNTER / ATTACK_SEA ...; air: DEFENSE_AIR /
CARRIER_AIR, ATTACK_AIR), healers HEALER + PROPERTY_CONTROL (positive property value), police PROPERTY_CONTROL /
INVESTIGATOR, worker WORKER, scout EXPLORE / ESCORT, criminal INFILTRATOR (bBlendIntoCity kept). **The two spies are
human-only** (UNITAI_SPY never passes `AI_unitValue` step 4, facts 10.1) - said in their help, as for every live spy. All
units are on the strength / cost curve of their neighbours, so none should be over-built (facts 10.2).

## Sources of the texts (fetched 2026-11-14)

* Active protection: Drozd developed 1977-78, ~250 naval infantry T-55 upgraded 1981-82 (T-55AD), "considered the
  world's first operational active protection system" - https://en.wikipedia.org/wiki/Drozd ; Trophy declared operational
  August 2009, 1 March 2011 Merkava Mk 4 near Gaza defeated a missile, first operational success - https://en.wikipedia.org/wiki/Trophy_(countermeasure) ;
  general mechanism - https://en.wikipedia.org/wiki/Active_protection_system
* Stuxnet uncovered 17 June 2010, PLCs of Natanz centrifuges, first malware that spies on and subverts industrial
  systems - https://en.wikipedia.org/wiki/Stuxnet ; US Cyber Command ordered 23 June 2009, initial operational
  capability 21 May 2010 - https://en.wikipedia.org/wiki/United_States_Cyber_Command
* Rudolf Abel = William August Fisher, arrested New York 21 June 1957, exchanged Glienicke Bridge (West Berlin -
  Potsdam) 10 February 1962 - https://en.wikipedia.org/wiki/Rudolf_Abel ; Illegals Program: ten arrested 27 June 2010,
  deported 9 July 2010, exchanged in Vienna for four prisoners - https://en.wikipedia.org/wiki/Illegals_Program ;
  Malaysia first biometric passports 1998 - https://en.wikipedia.org/wiki/Biometric_passport
* Onion routing at the US Naval Research Laboratory mid-1990s, Tor alpha 20 September 2002 -
  https://en.wikipedia.org/wiki/Tor_(network) ; Silk Road launched February 2011 on Tor, shut by the FBI October 2013 -
  https://en.wikipedia.org/wiki/Silk_Road_(marketplace) ; WannaCry 12 May 2017, Europol ~200,000 computers in 150
  countries, NHS disruption - https://en.wikipedia.org/wiki/WannaCry_ransomware_attack
* Chula Vista Drone as First Responder from 22 October 2018, 20,000+ missions by 2024 -
  https://chulavistaca.gov/departments/police-department/programs/uas-drone-program (and the city's 2024 advisory as
  reported in the search results of the same day)
* V-22 first flight 19 March 1989, USMC service 2007, casualty evacuation over Iraq / Afghanistan and the golden hour -
  https://en.wikipedia.org/wiki/Bell_Boeing_V-22_Osprey ; golden hour promoted by R Adams Cowley, University of Maryland
  Shock Trauma Center, window disputed - https://en.wikipedia.org/wiki/Golden_hour_(medicine)
* West Angelas trials of autonomous haul trucks 2008; Yandicoogina and Nammuldi first mines to move all ore with
  driverless trucks 2015 - https://www.riotinto.com/en/operations/anz/western-australia/west-angelas and
  https://www.riotinto.com/en/news/releases/2018/automated-truck-expansion-pilbara (search results). GPS machine control
  "from the 1990s": general statement, kept vague on purpose.
* BigDog begun 2005, DARPA-funded, ~340 lb (about 150 kg) payload, ended December 2013 (too noisy) -
  https://en.wikipedia.org/wiki/BigDog ; LS3 used by Marines at RIMPAC July 2014, shelved late 2015 (noise) -
  https://en.wikipedia.org/wiki/Legged_Squad_Support_System
* Perdix: October 2016, China Lake, 103 drones from three F/A-18 Super Hornets (flare canisters) -
  https://en.wikipedia.org/wiki/Perdix_(drone)
* Silbervogel: Saenger and Bredt's report August 1944, never beyond mock-up - https://en.wikipedia.org/wiki/Silbervogel ;
  X-20 Dyna-Soar 24 October 1957 - 10 December 1963 - https://en.wikipedia.org/wiki/Boeing_X-20_Dyna-Soar
* EPR: cooling to about 10 C with cold saline, about an hour; Safar and colleagues, Pittsburgh, 1980s; human trial
  launched Pittsburgh April 2014, continued in Baltimore, November 2019 report -
  https://en.wikipedia.org/wiki/Emergency_Preservation_and_Resuscitation
* Hardiman: General Electric 1965-1971, 750 lb (340 kg), never powered with a person inside -
  https://en.wikipedia.org/wiki/Hardiman ; TALOS presented May 2013 by SOCOM, ended 2019, power the main obstacle -
  https://en.wikipedia.org/wiki/Tactical_Assault_Light_Operator_Suit
* Synthetic diamond: GE reproducible synthesis 16 December 1954; CVD research from the 1950s (USSR, US), intensive since
  the early 1980s; diamond highest thermal conductivity of any known solid - https://en.wikipedia.org/wiki/Synthetic_diamond ;
  Feynman's lecture 29 December 1959, APS meeting at Caltech - https://en.wikipedia.org/wiki/There%27s_Plenty_of_Room_at_the_Bottom
* Self-healing polymer: White et al., "Autonomic healing of polymer composites", Nature 409, 794-797, 15 February 2001,
  University of Illinois; ~100 micrometre capsules - https://www.nature.com/articles/35057232 (and the Illinois / ScienceDaily
  releases of February 2001). "Soft robots that seal cuts in their own skins": general statement of later research,
  no specific claim.
* Airborne Laser YAL-1: 747-400F, megawatt-class COIL; destroyed a boosting liquid-fuel missile 11 February 2010 off
  central California (Point Mugu); cancelled December 2011; Gates: a laser "20 to 30 times more powerful" would be
  needed for standoff; chemical fuel for about 20 shots, refuelling required landing - https://en.wikipedia.org/wiki/Boeing_YAL-1
* Arsenal ship: proposed by Vice Admiral Joseph Metcalf mid-1980s, revived by the Navy 1996, up to 500 vertical launch
  tubes, DARPA funded contractors, Congress removed funding 1998 - https://en.wikipedia.org/wiki/Arsenal_ship
* Programmable matter (not named in a text, background of the Planetary Guard): Toffoli and Margolus 1991, claytronics
  2002 - https://en.wikipedia.org/wiki/Claytronics

No quotations are used. Named people are all dead (Fisher/Abel, Cowley, Safar, Saenger, Bredt, Feynman, Metcalf) or
not named. Brands appear only inside texts as historical facts (Boeing 747, F/A-18, Merkava, General Electric), never
as item names. Future units (Planetary Guard, Diamondoid Tank, Self-Repairing War Robot, Directed-Energy Interceptor,
Arsenal Ship's last sentence) are told as sober extrapolations of the real programmes named.

## Unsure / for the reviewer and the coordinator

1. **Stellar technologies fit loosely** - the live Stellar techs are mostly not military; I chose Atomic Scale
   Engineering (x138: guard, tank), Fusion Spacecraft (x138: interceptor, compact power), Nanomorphic Troids (x140:
   robot), Molecular Assembly (x141: arsenal ship makes its munitions). Three units share x138.
2. **Upgrade edges after the review (2026-11-15):** findings 6-8 of `content8eview\REVIEW_MD.md` applied in full
   with the coordinator's rule (see Merge entries). Earlier note kept for the record: AI units keep their UnitAI when they
   upgrade (`CvUnitAI::AI_upgrade`, `SRC\CvUnitAI.cpp` 778-837, test 810-812) - true, but it does not protect a line from
   being hidden by `CvCity::canTrain` 2301, which is why the Sentinel edge went.
3. **Information police for MC's Detective Squad (x90):** the MD police unit is the Drone Patrol, x119 (Nanotech); the live
   Information police step is the SWAT Team x95.
4. **Interception 25 on the Active Protection Tank** (see above) - a judgement call.
5. **Spy upkeeps** 3000 / 6000 interpolated between 1000 and 10000.
6. **Art**: no tiltrotor, boost-glider or legged-robot model exists; the define reuses a heavy-lift drone helicopter,
   the SR-71 and the Scout Droid mech. The buttons (art_MD.tsv) show the real shape.
7. **Wishes for other batches** (not done, by the brief): NT's home-guard veteran line could qualify on the combats of
   the five Stellar units (HITECH, DREADNOUGHT, ROBOT, ORBITAL_AIRCRAFT, NUCLEAR_SHIPS). If MS ships a space healer /
   police cutter, the Suspended Animation Team / Drone Patrol stay Earth-only and need no edge into them.
8. **Old games**: the player's Transhuman game gets the eleven pre-Stellar units at once; nothing is taken away (merge
   entries only add upgrade targets). Removal: delete the four XML files; a save that already holds an MD unit then
   needs tombstone entries (facts 3.2 trap 10).
9. Validator: nothing about round-8 kinds was needed (only UnitInfo, art defines, text).
