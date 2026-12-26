# Batch UD - unit lines of the Atomic and Information eras (round 11 "Grandeur", author r11-ud, 2026-11-28)

Plan: the 25 rows `batch` = UD of `content\r11\units\UNITS_PLAN_R11.tsv`. Generator `_work\gen_ud.py` (one table).
Status 2026-11-28: COMPLETE - 25 units, 27 merge entries, 25 art defines, 75 texts, 25 icon requests. Checks in section 6.

## 1. The list (every name checked with `tools\names_r11.py --mine UD ...`: all 25 free, exit 0)

| slot | Type | name | tech (live col) | clone | from (merge / own) | to | one-line effect |
|---|---|---|---|---|---|---|---|
| UD01 | UNIT_HZ_MOBILE_SURGICAL_HOSPITAL | Mobile Surgical Hospital | TECH_MODERN_HEALTH_CARE (94) | UNIT_AMBULANCE_II | Ambulance (WWII) (merge) | Forward Surgical Team | ground healer between the WWII ambulance and the FST, carries 2 |
| UD02 | UNIT_HZ_FORWARD_SURGICAL_TEAM | Forward Surgical Team | TECH_HZ_MEDICAL_IMAGING (109) | UNIT_AMBULANCE_II | MASH (own) | Medevac Dropship, Medical Lab Technician | second ground healer step |
| UD03 | UNIT_HZ_BODY_ARMORED_INFANTRY | Body-Armored Infantry | TECH_COMPOSITES (101) | UNIT_MODERN_INFANTRY | Modern Infantry, Mountain Infantry (merge) | Networked Infantry | rifle line between Modern and Networked Infantry |
| UD04 | UNIT_HZ_ANTI_MATERIEL_SNIPERS | Anti-Materiel Snipers | TECH_STEALTH (106) | UNIT_MSNIPER | Modern Sniper (merge) | High Tech Sniper | sniper step, bonus against light vehicles and helicopters |
| UD05 | UNIT_HZ_COMBAT_CONTROLLERS | Combat Controllers | TECH_HZ_SATELLITE_NAVIGATION (106) | UNIT_SPECIAL_FORCES | Special Forces (merge) | Special Infantry, **High Tech Sniper** (added, section 3) | special-forces step, longer drop range |
| UD06 | UNIT_HZ_GRENADE_LAUNCHER_TEAM | Grenade Launcher Team | TECH_MODERN_WARFARE (98) | UNIT_MODERN_MACHINE_GUN | Modern Machine Gun (merge) | Unmanned Machine Gun | defensive support weapon step |
| UD07 | UNIT_HZ_THERMOBARIC_ROCKET_TEAM | Thermobaric Rocket Team | TECH_INFORMATION_LIFESTYLE (105) | UNIT_MODERN_FLAMETHROWER | Modern Flamethrower (merge) | Plasmathrower | flame line step, collateral damage |
| UD08 | UNIT_HZ_LOITERING_MUNITION_TEAM | Loitering Munition Team | TECH_UNMANNED_AIR_VEHICLES (108) | UNIT_AT_INFANTRY | Anti-Tank (merge) | Special Infantry | anti-armour step |
| UD09 | UNIT_HZ_MOBILE_POINT_DEFENCE | Mobile Point Defence | TECH_HZ_MISSILE_DEFENSE (111) | UNIT_MOBILE_SAM | Mobile SAM (merge) | ACV SAM | air-defence step, interception 60 |
| UD10 | UNIT_HZ_MINE_PROTECTED_VEHICLE | Mine-Protected Vehicle | TECH_COMMUNICATION_NETWORKS (108) | UNIT_MECHANIZED_INFANTRY | Modern APC (merge) | Hi-Tech APC | APC step, carries 3 |
| UD11 | UNIT_HZ_AIR_CUSHION_ASSAULT_CRAFT | Air-Cushion Assault Craft | TECH_HZ_SMART_FABRICS (111) | UNIT_MODERN_HOVERCRAFT | Modern Hovercraft (merge) | Hi-Tech Hovercraft | hovercraft step, carries 4 |
| UD12 | UNIT_HZ_DRONE_RECON_TEAM | Drone Reconnaissance Team | TECH_UNMANNED_AIR_VEHICLES (108) | UNIT_HZ_LONG_RANGE_PATROL | Long-Range Patrol, Motorcycle (merge) | Unmanned Trike | recon step |
| UD13 | UNIT_HZ_AVIONICS_TECHNICIANS | Avionics Technicians | TECH_FLASH_MEMORY (110) | UNIT_ASTRONAUTIC_TECHNICIAN | Astronautic Technician (merge; its first target) | **Service Droid** (plan: Replication Mechanic - changed, section 3) | aircraft / spacecraft repair step |
| UD14 | UNIT_HZ_CLOSE_PROTECTION_DETAIL | Close Protection Detail | TECH_HZ_CIVIL_DEFENSE (100) | UNIT_MODERN_IMP_GUARD | Modern Imperial Guard (merge) | Exoskeleton Guard | guard step (palace city) |
| UD15 | UNIT_HZ_EXOSKELETON_GUARD | Exoskeleton Guard | TECH_POWERED_EXOSKELETON (118) | UNIT_MODERN_IMP_GUARD | Close Protection Detail (own) | Robotic Imperial Guard | second guard step |
| UD16 | UNIT_HZ_CASE_OFFICERS | Case Officers | TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY (99) | UNIT_SPECIAL_AGENT | Special Agent (merge) | Cyber Operative | spy step (human players only) |
| UD17 | UNIT_HZ_RACKETEERS | Racketeers | TECH_DERIVATIVES (110) | UNIT_STREET_GANG | Robber, Street Gang, Biker Gang (merge) | Darknet Syndicate, Technarchist | criminal step, carries 2 |
| UD18 | UNIT_HZ_COMBAT_ENGINEER_VEHICLE | Combat Engineer Vehicle | TECH_HZ_EARTHQUAKE_ENGINEERING (97) | UNIT_BULLDOZER | Bulldozer (merge) | Robotic Work Crew | armoured clearing worker |
| UD19 | UNIT_HZ_ANTI_POACHING_RANGERS | Anti-Poaching Rangers | TECH_HZ_REWILDING (108) | UNIT_HZ_WILDLIFE_CAPTURE_TEAM | Wildlife Capture Team (merge; its first target) | - (line end) | hunter line end |
| UD20 | UNIT_HZ_EXPEDITIONARY_MARINES | Expeditionary Marines | TECH_COMMUNICATION_NETWORKS (108) | UNIT_MODERN_MARINE | Modern Marine (merge) | Hi-Tech Marine | marine step (amphibious) |
| UD21 | UNIT_HZ_TILTROTOR_ASSAULT_INFANTRY | Tiltrotor Assault Infantry | TECH_WEARABLE_COMPUTERS (113) | UNIT_MODERN_PARATROOPER | Modern Paratrooper (merge) | Dropship | airborne step, drop range 12 |
| UD22 | UNIT_HZ_AUTOLOADING_HOWITZER | Autoloading Howitzer | TECH_WAR_SIMULATIONS (110) | UNIT_ROCKET_ARTILLERY | Rocket Artillery (merge) | NLOS Cannon | artillery step |
| UD23 | UNIT_HZ_INCIDENT_RESPONSE_TEAM | Incident Response Team | TECH_CYBERWARFARE (109) | UNIT_SOFTWARE_DEVELOPER | Software Developer (merge) | Systems Analyst | IT repair / education step |
| UD24 | UNIT_HZ_TUNNEL_BORING_CREW | Tunnel Boring Crew | TECH_HZ_HIGH_SPEED_RAIL (101) | UNIT_WORKER_MODERN | Modern Era Worker (merge) | Robotic Work Crew | worker step |
| UD25 | UNIT_HZ_POLICE_AIR_SUPPORT_UNIT | Police Air Support Unit | TECH_HZ_E_GOVERNMENT (109) | UNIT_POLICE_HELICOPTER | Police Helicopter (merge) | Police Mech | law-enforcement step |

Counts: 25 units, Atomic 7 (UD01 03 06 14 16 18 24), Information 18. 27 merge entries on 27 live units (3 of them
round-8 pack units: Mountain Infantry, Long-Range Patrol, Wildlife Capture Team), 54 upgrade edges in all.

## 2. How the units were made; every difference from the clone

Each unit is a deep copy of its plan clone AS THE GAME MERGES IT (`_work\live_ud.py`: base entry + later merge entries,
lists united - so the worker clones carry the round-10 builds), then the edits of its table row. `_work\diff_ud.py >
_work\diff_out.txt` lists every top-level tag that differs; the `why` cell of each row (also the XML comment above
each entry) justifies each one. Common to all 25:

- `Type`, `Description`, `Civilopedia`, `Help` = own keys (C2C units have no Strategy); `PrereqTech` = the plan's.
- `TechTypes` of the clone dropped (Special Forces, Modern Flamethrower, Long-Range Patrol had a second tech that
  belongs to their own column).
- `iCombat` per the plan's `strength_note`, moved where the plan's number left the line's strength-per-hammer curve
  between the two neighbours (verify_ud checks it): Anti-Materiel Snipers 95 -> 85, Grenade Launcher 70 -> 62,
  Thermobaric 70 -> 66, Close Protection 80 -> 76, Avionics 32 -> 30, CEV 40 -> 32, Mobile Surgical Hospital 30 -> 27,
  FST 50 -> 46, Loitering 75 -> 76, PASU 70 -> 75, Rangers 40 -> 42, Tiltrotor 75 -> 88 (the Dropship is iCombat 150;
  the plan read its iAirCombat 100). `iPower` scaled with the strength ratio (MD convention).
- `iCost` = the plan's line interpolation; the generator prints for each unit the cost_col of its tech (round-11 plan
  for pack techs, `content\r7\cost_columns.tsv` for core techs) and that column's live unit range (+-3 columns, the
  range rule R8-U6 reads); all 25 inside, `_work\table_ud.tsv`.
- `UnitUpgrades` = own targets; `ObsoleteTech` = the tech of the LATEST target (pack convention says "first"; with two
  targets the latest keeps the unit until both exist - only FST, Racketeers and Combat Controllers have two, and for
  FST and Combat Controllers first = latest anyway); line end (Anti-Poaching Rangers): no ObsoleteTech.
- `UnitMeshGroups` = the clone's block with the own define in group 0 (button); MASH, FST, Rangers, Tunnel Crew have
  their groups rebuilt with one extra live figure (medic, Humvee, park ranger, modern worker).
- Upkeep / asset small steps toward the target's values.
- New role tags (not on the clone): Anti-Materiel Snipers +25 vs wheeled and helicopters; Grenade Launcher +25 vs
  wheeled; Loitering Munition +25 vs helicopters; Expeditionary Marines +40 vs siege; Exoskeleton Guard gate
  BONUS_EXOSKELETONS; PASU iInvestigation 75; Racketeers PrereqOrBuildings = the bases of all three source gangs and
  cargo 2 (the Robber's). Each target has the same or a stronger form of these, except where the role scan marks the
  loss as inherited from the live line.

## 3. Deviations from the plan

1. **Avionics Technicians -> Service Droid (x132), not Replication Mechanic (x112).** The Replication Mechanic heals
   mechanical 33 but aircraft only 17 and spacecraft not at all; as the only target it would hide the Avionics
   Technicians - and through them the Astronautic Technician, whose only target they become - as soon as it is
   trainable, two columns after the Avionics Technicians appear, leaving the game with no real aircraft / spacecraft
   repair unit until x132. The Service Droid (aircraft 37, spacecraft 27, mechanical 37) continues the role; its gates
   (AI core, service bots) are stricter, so the Avionics Technicians stay trainable where it cannot be built.
2. **Combat Controllers keep the clone's second target, High Tech Sniper.** With Special Infantry alone they would be
   hidden at x124 and lose the paradrop role and the drop range (Special Infantry has neither); with both targets
   (exactly the Special Forces' list) they are hidden only when both are available.
3. **Incident Response Team**: no crime reduction (a first draft had one): the Systems Analyst has none, so it would
   have been a role lost on the unit's own edge.
4. Strength numbers as section 2.
5. Mine-Protected Vehicle keeps the clone's combat class TRACKED although the real vehicles are wheeled: changing
   the class would change the promotion lines the APC line qualifies for; the pedia says what it is.
6. Thermobaric Rocket Team keeps the plan's TECH_INFORMATION_LIFESTYLE (the era gateway) and the Air-Cushion Assault
   Craft TECH_HZ_SMART_FABRICS (the skirts of the air cushion are coated fabric) - both the plan's, both pass the scan.

## 4. Upgrade edges: gate check per edge (DECISIONS_R11 7.4)

Columns live (round-11 grid in brackets, `content\r11\weave\grid_after.tsv`). "Same gates" = the target needs exactly
the source's resources and buildings, so the source is hidden exactly when the target appears (a normal upgrade).
A target with extra gates hides its source later or never (never earlier). Simulation: `_work\role_scan_ud.py`.

Own edges (new unit -> target):
- UNIT_HZ_MOBILE_SURGICAL_HOSPITAL -> UNIT_HZ_FORWARD_SURGICAL_TEAM: x109 (124) vs x94 (105); same gates (pharmaceuticals, vehicles and fuel, hospital / megacomplex); verdict OK, normal upgrade.
- UNIT_HZ_FORWARD_SURGICAL_TEAM -> UNIT_MEDEVAC_DROPSHIP: x132 (147); target adds helicopters, eight medical goods, rejuvenation tank + skyroad station; verdict OK (hidden only when both targets are available; the cargo role is kept by this target).
- UNIT_HZ_FORWARD_SURGICAL_TEAM -> UNIT_MEDICAL_LAB_TECH: x124 (139); target needs biopolymers + personal electronics and a medical megatower level / megacomplex instead of the vehicle goods; verdict OK (second target).
- UNIT_HZ_BODY_ARMORED_INFANTRY -> UNIT_HZ_NETWORKED_INFANTRY: x108 (123); target adds computers; verdict OK (hidden later where no computers).
- UNIT_HZ_ANTI_MATERIEL_SNIPERS -> UNIT_HTSNIPER: x130 (145); target needs bionic suits + orbital targets instead of firearms / ammunition / firing range; verdict OK.
- UNIT_HZ_COMBAT_CONTROLLERS -> UNIT_SPECIAL_INFANTRY: x124 (139); target has no gates at all; verdict OK only together with the second target (section 3.2).
- UNIT_HZ_COMBAT_CONTROLLERS -> UNIT_HTSNIPER: x130 (145); bionic suits + orbital targets; verdict OK (the clone's own edge).
- UNIT_HZ_GRENADE_LAUNCHER_TEAM -> UNIT_UNMANNED_MACHINE_GUN: x119 (134); target adds computers; verdict OK.
- UNIT_HZ_THERMOBARIC_ROCKET_TEAM -> UNIT_PLASMA_THROWER: x125 (140); plasma generators instead of chemicals / petroleum; verdict OK (the clone's own edge).
- UNIT_HZ_LOITERING_MUNITION_TEAM -> UNIT_SPECIAL_INFANTRY: x124 (139); no gates; verdict OK - hidden at x124 exactly like its source Anti-Tank today.
- UNIT_HZ_MOBILE_POINT_DEFENCE -> UNIT_ACVSAM: x119 (134); target adds an ammunition factory / workshop / military-industrial complex; verdict OK.
- UNIT_HZ_MINE_PROTECTED_VEHICLE -> UNIT_FUTURE_APC: x119 (134); target needs automobiles + fuel (this unit none, as its clone); verdict OK.
- UNIT_HZ_AIR_CUSHION_ASSAULT_CRAFT -> UNIT_HITECH_HOVERCRAFT: x132 (147); titanium wares instead of aluminium wares; verdict OK.
- UNIT_HZ_DRONE_RECON_TEAM -> UNIT_UNMANNED_TRIKE: x119 (134); tyres instead of automobiles; verdict OK.
- UNIT_HZ_AVIONICS_TECHNICIANS -> UNIT_SERVICE_DROID: x132 (147); service bots, replicators etc., AI core; verdict OK (section 3.1).
- UNIT_HZ_CLOSE_PROTECTION_DETAIL -> UNIT_HZ_EXOSKELETON_GUARD: x118 (133); adds exoskeletons (palace + ammunition alike); verdict OK.
- UNIT_HZ_EXOSKELETON_GUARD -> UNIT_ROBOT_IMP_GUARD: x132 (147); nanotubes instead of ammunition / exoskeletons, palace alike; verdict OK.
- UNIT_HZ_CASE_OFFICERS -> UNIT_HZ_CYBER_OPERATIVE: x109 (124); same gate (intelligence agency); verdict OK, normal upgrade.
- UNIT_HZ_RACKETEERS -> UNIT_HZ_DARKNET_SYNDICATE: x124 (139); cellphones, data storage, personal electronics, black hat hideout; verdict OK (cargo loss inherited: every live gang loses it at the Technarchist).
- UNIT_HZ_RACKETEERS -> UNIT_TECHNARCHIST: x142 (157); organic computers; verdict OK (the clone's own edge).
- UNIT_HZ_COMBAT_ENGINEER_VEHICLE -> UNIT_HZ_ROBOTIC_WORK_CREW: x116 (131); no gates; verdict OK (BUILD_PATH is not on the target - the Bulldozer loses it at the Clones today, and the Bulldozer stays trainable until the Clones).
- UNIT_HZ_EXPEDITIONARY_MARINES -> UNIT_HITECH_MARINE: x118 (133); nanotubes; verdict OK.
- UNIT_HZ_TILTROTOR_ASSAULT_INFANTRY -> UNIT_DROPSHIP: x132 (147); helicopters + fuel; verdict OK.
- UNIT_HZ_AUTOLOADING_HOWITZER -> UNIT_NLOS_CANNON: x118 (133); same gates; verdict OK, normal upgrade.
- UNIT_HZ_INCIDENT_RESPONSE_TEAM -> UNIT_SYSTEMS_ANALYST: x132 (147); neuroimplants + AI core; verdict OK.
- UNIT_HZ_TUNNEL_BORING_CREW -> UNIT_HZ_ROBOTIC_WORK_CREW: x116 (131); no gates; verdict OK (4 cold-climate / solar builds of round 10 missing on the target: the live Modern Era Worker -> Robotic Work Crew edge loses the same).
- UNIT_HZ_POLICE_AIR_SUPPORT_UNIT -> UNIT_POLICE_MECH: x120 (135); target needs mechs and a police precinct (this unit: helicopter goods and a police station or precinct); verdict OK.

Merge edges (live unit -> new unit; every source keeps its old targets, so it is hidden no earlier than today):
- UNIT_AMBULANCE_II -> UNIT_HZ_MOBILE_SURGICAL_HOSPITAL: x94 (105); same gates; hidden x132 before and after; verdict OK.
- UNIT_ASTRONAUTIC_TECHNICIAN -> UNIT_HZ_AVIONICS_TECHNICIANS: x110 (125); same gates; a line end that gets its first target: hidden from x110 where the Avionics Technicians can be trained, which carry every role stronger; verdict OK.
- UNIT_AT_INFANTRY -> UNIT_HZ_LOITERING_MUNITION_TEAM: x108 (123); same gates; hidden x124 before and after; verdict OK.
- UNIT_BIKER_GANG -> UNIT_HZ_RACKETEERS: x110 (125); target needs any of four gang bases (incl. this one's motorcycle club); hidden x142 before and after; verdict OK.
- UNIT_BULLDOZER -> UNIT_HZ_COMBAT_ENGINEER_VEHICLE: x97 (108); same gates; hidden x126 before and after; verdict OK.
- UNIT_HZ_LONG_RANGE_PATROL -> UNIT_HZ_DRONE_RECON_TEAM: x108 (123); same gates; hidden x119 before and after; verdict OK.
- UNIT_HZ_MOUNTAIN_INFANTRY -> UNIT_HZ_BODY_ARMORED_INFANTRY: x101 (112); same gates; hidden x92 before, x101 after (LATER: it gains a second target); verdict OK.
- UNIT_HZ_WILDLIFE_CAPTURE_TEAM -> UNIT_HZ_ANTI_POACHING_RANGERS: x108 (123); same gate (pharmaceuticals); a line end that gets its first target, hidden from x108 where the Rangers (every role kept) can be trained; verdict OK.
- UNIT_MECHANIZED_INFANTRY -> UNIT_HZ_MINE_PROTECTED_VEHICLE: x108 (123); same (no) gates; hidden x119 before and after; verdict OK.
- UNIT_MOBILE_SAM -> UNIT_HZ_MOBILE_POINT_DEFENCE: x111 (126); same gates; hidden x119 before and after; verdict OK.
- UNIT_MODERN_FLAMETHROWER -> UNIT_HZ_THERMOBARIC_ROCKET_TEAM: x105 (120); same gates; hidden x125 before and after; verdict OK.
- UNIT_MODERN_HOVERCRAFT -> UNIT_HZ_AIR_CUSHION_ASSAULT_CRAFT: x111 (126); same gates; hidden x132 before and after; verdict OK.
- UNIT_MODERN_IMP_GUARD -> UNIT_HZ_CLOSE_PROTECTION_DETAIL: x100 (111); same gates; hidden x132 before and after; verdict OK.
- UNIT_MODERN_INFANTRY -> UNIT_HZ_BODY_ARMORED_INFANTRY: x101 (112); same gates; hidden x129 before and after; verdict OK.
- UNIT_MODERN_MACHINE_GUN -> UNIT_HZ_GRENADE_LAUNCHER_TEAM: x98 (109); same gate; hidden x119 before and after; verdict OK.
- UNIT_MODERN_MARINE -> UNIT_HZ_EXPEDITIONARY_MARINES: x108 (123); same gates; hidden x118 before and after; verdict OK.
- UNIT_MODERN_PARATROOPER -> UNIT_HZ_TILTROTOR_ASSAULT_INFANTRY: x113 (128); same gates; hidden x132 before and after; verdict OK.
- UNIT_MOTORCYCLE -> UNIT_HZ_DRONE_RECON_TEAM: x108 (123); target needs automobiles where the motorcycle needs tyres; hidden x119 before and after; verdict OK.
- UNIT_MSNIPER -> UNIT_HZ_ANTI_MATERIEL_SNIPERS: x106 (121); same gates; hidden x130 before and after; verdict OK.
- UNIT_POLICE_HELICOPTER -> UNIT_HZ_POLICE_AIR_SUPPORT_UNIT: x109 (124); same gates; hidden x120 before and after; verdict OK.
- UNIT_ROBBER -> UNIT_HZ_RACKETEERS: x110 (125); target accepts this one's pawn shop; hidden x142 before and after; verdict OK.
- UNIT_ROCKET_ARTILLERY -> UNIT_HZ_AUTOLOADING_HOWITZER: x110 (125); same gates; hidden x124 before and after; verdict OK.
- UNIT_SOFTWARE_DEVELOPER -> UNIT_HZ_INCIDENT_RESPONSE_TEAM: x109 (124); same gates; hidden x109 (by the Hacker) before and after in the column model - in a real city the developer is now hidden only where the Hacker (black hat hideout) AND the response team are both trainable, so later than today; verdict OK.
- UNIT_SPECIAL_AGENT -> UNIT_HZ_CASE_OFFICERS: x99 (110); same gate; hidden x109 before and after; verdict OK.
- UNIT_SPECIAL_FORCES -> UNIT_HZ_COMBAT_CONTROLLERS: x106 (121); same gates; hidden x130 before and after; verdict OK.
- UNIT_STREET_GANG -> UNIT_HZ_RACKETEERS: x110 (125); target accepts this one's meth lab / conglomerate; hidden x142 before and after; verdict OK.
- UNIT_WORKER_MODERN -> UNIT_HZ_TUNNEL_BORING_CREW: x101 (112); same (no) gates; hidden x126 before and after; verdict OK.

Role scan (`python _work\role_scan_ud.py`, staged XML, both grids): `RESULT: 54 edges, 0 with a role lost, 0 not later,
0 hidden-line faults` (4 losses marked inherited from the live line, 2 covered by the unit's other target - listed in
`_work\role_scan_out.txt`).

## 5. Sources (by slot; every date and name in the pedia texts)

Web checks this session (search results, 2026-11-28): Wikipedia "Mobile Army Surgical Hospital", army.mil "Army's last
MASH becomes a CSH" (16 Oct 2006), globalsecurity.org; Wikipedia "Forward surgical teams", Britannica "Forward Surgical
Team", AAOS Now 2020, Mil Med 2012 abstract; Wikipedia "Personnel Armor System for Ground Troops", Smithsonian
"How the Military Helmet Evolved", National Academies 2014 helmet report; Wikipedia "United States Air Force Combat
Control Team", AFSOC Special Tactics chronology, Marion "Brothers in Berets" (Air University Press); Wikipedia "Mk 19
grenade launcher"; Wikipedia "M202 FLASH", "RPO-A Shmel"; Wikipedia "IAI Harpy", "AeroVironment Switchblade",
AeroVironment 2020 use case; Wikipedia "2K22 Tunguska". The session's web-search budget ran out after these; the rest
is from established reference knowledge and is listed for the second-source check in `_work\factcheck_UD.md`.

- UD01 MASH devised at the end of WWII (Wikipedia: first units August 1945), Korea 1950-53, 60 beds expanded to 200 (search), helicopter evacuation, 212th: Pakistan earthquake Oct 2005, conversion to a combat support hospital 16 Oct 2006 (army.mil).
- UD02 FST 1990s (AAOS: initial configuration 1997), about 20 people, 4 surgeons, 2 tables, up to 30 operations, working within 1-1.5 h (Britannica, ICU Management 2006), first wide use Afghanistan / Iraq (Mil Med 2012), successor Forward Resuscitative and Surgical Team (army.mil).
- UD03 Kwolek 1965 (Smithsonian), Kevlar sold from the early 1970s, PASGT first Kevlar helmet / vest, first used Grenada 1983 (Wikipedia PASGT), ceramic plate inserts (ISAPO / Interceptor, Wikipedia / Britannica).
- UD04 Mauser anti-tank rifle 1918, 13 mm; 12.7 mm semi-automatic rifles of the 1980s; US Marines in the Gulf War 1991 (reference knowledge - factcheck list).
- UD05 CCTs formed 1953 from the pathfinders (AFSOC chronology, Marion); first in Afghanistan 2001 with SF teams and the Northern Alliance, laser designators (SOFLAM); "some 85 percent of the air strikes ... called in by" combat controllers (Rumsfeld, quoted in the search result) - the text says "most".
- UD06 Mk 19: Navy riverine weapon, production units in Vietnam early 1968 (Wikipedia); AGS-17 early 1970s, Afghanistan 1980s (reference knowledge).
- UD07 US Army stopped man-portable flamethrowers in 1978, M202 four-tube incendiary launcher (Wikipedia M202 / National Interest); RPO Rys 1975, based on Soviet study of the M202; RPO-A thermobaric (Wikipedia RPO-A).
- UD08 Harpy first tested 1989, anti-radar (Wikipedia IAI Harpy); man-portable loitering munitions fielded to US forces in Afghanistan 2012 (AeroVironment 2020, Wikipedia Switchblade).
- UD09 2K22 Tunguska officially accepted 8 September 1982, two twin 30 mm cannon, 8 missiles, own radars (Wikipedia).
- UD10 V-hull mine-protected vehicles of Rhodesia and South Africa in the 1970s, Buffel, Casspir; MRAP programme from 2007 (reference knowledge - factcheck list).
- UD11 SR.N1 Channel crossing 25 July 1959 (Cockerell); LCAC mid-1980s, about 60 t / a main battle tank, 40+ knots; Zubr class 1988, largest military hovercraft, three tanks (reference knowledge - factcheck list).
- UD12 RQ-11 Raven, early 2000s, about 2 kg, hand-launched, deep-stall landing, EO / IR camera, about 1 h (reference knowledge - factcheck list).
- UD13 MIL-STD-1553 published 1973 by the USAF, F-16 among the first (reference knowledge - factcheck list).
- UD14 Secret Service founded 1865 against counterfeiting, full-time presidential protection after McKinley 1901, Kennedy 22 Nov 1963, Warren Commission criticism (reference knowledge - factcheck list).
- UD15 DARPA exoskeleton programme 2001 (Exoskeletons for Human Performance Augmentation), Berkeley BLEEX 2004 (reference knowledge - factcheck list).
- UD16 Penkovsky, GRU colonel run by MI6 and CIA 1961-62, arrested Oct 1962, executed 1963 (reference knowledge - factcheck list).
- UD17 RICO 1970 (Organized Crime Control Act), used against the New York families from the 1980s; Money Laundering Control Act 1986; FATF founded 1989 by the G7 (reference knowledge - factcheck list).
- UD18 Centurion AVRE 1960s, M728 CEV 1960s with dozer blade, A-frame crane, 165 mm demolition gun (reference knowledge - factcheck list).
- UD19 African elephants halved 1979-1989 to about 600,000; Kenya burned 12 t of ivory July 1989; CITES ban voted October 1989 (reference knowledge - factcheck list).
- UD20 MEU about 2,200 marines and sailors, three amphibious ships, about 15 days of supplies (reference knowledge - factcheck list).
- UD21 1st Cavalry Division (Airmobile) Vietnam 1965; V-22 in Marine service 2007, about 24 troops (reference knowledge; V-22 dates also in round 8's MD notes).
- UD22 PzH 2000 in service 1998, 3 rounds in about 10 s; Archer deliveries from 2016; multiple-round simultaneous impact (reference knowledge - factcheck list).
- UD23 Morris worm 2 Nov 1988, about a tenth of connected computers; DARPA-funded CERT at Carnegie Mellon, November 1988 (reference knowledge - factcheck list). The author of the worm is living - not named.
- UD24 Brunel's Thames Tunnel 1825-1843; Channel Tunnel boring from 1988, eleven machines, service tunnels met 1 Dec 1990, opened 1994; Gotthard Base Tunnel about 57 km, opened June 2016 (reference knowledge - factcheck list).
- UD25 NYPD aviation unit 1929; National Police Air Service (England and Wales) 2012 (reference knowledge - factcheck list).

## 6. Checks (last run 2026-11-28)

- `python tools\names_r11.py --batch UD`: `batch UD: 0 clash(es)`.
- `python tools\validate_r11.py staging\UD`: `ERRORS: 0  WARNINGS: 0` (R11-CUT exemptions X4 = merge entries that only
  add an upgrade edge).
- `python _work\verify_ud.py`: last line in the hand-back; its two warnings are the two plan deviations of section 3.
- `python _work\role_scan_ud.py`: 54 edges, 0 role lost, 0 not later, 0 hiding faults.
- `_work\factcheck_UD.md`: second-source status per claim.

## 7. Unsure / for others

- Art: every unit reuses a live model (no re-skins). Six use their clone's own model (Body-Armored Infantry,
  Anti-Materiel Snipers, Grenade Launcher, Expeditionary Marines, Tiltrotor Assault Infantry, ACAC - re-scaled), so the
  painted buttons are the visible difference there. Culture-unit models used as donors: Jordanian Royal Special Forces
  (Combat Controllers), Tanzanian Serengeti Ranger (Anti-Poaching Rangers).
- Batch WN (improvements / builds) and any later worker merge: give new builds to UD's Combat Engineer Vehicle and
  Tunnel Boring Crew too (they are full copies, not merges).
- Promotions (NA / NB; units notes ideas 12 "Field Surgery" and 16 "Close Air Support"): the two surgical units and
  the Combat Controllers are natural holders.
