# Batch UE (round 11 "Grandeur") - unit lines of the Nanotech, Transhuman and Stellar eras

Author r11-ue, 2026-11-28. Plan: `content\r11\units\UNITS_PLAN_R11.tsv` rows `batch` = UE (18 slots) + the four
merge-only edges of `units\_work\plan_rows.py` `MERGE_ONLY` (all four assigned to UE, none to another batch), with
`UNITS_BRIEF_NOTES_R11.md`, `LINES_R11.md` and DECISIONS_R11 7. Generator `_work\gen_ue.py` (ONE table: every name,
number and text); XML is never edited by hand. All 18 slots are written; none dropped. One merge-only edge was
re-pointed (section 2).

Files: `Modules\Horizons\Horizons_UE_CIV4UnitInfos.xml` (18 units), `Horizons_UE_CIV4ArtDefines_Unit.xml` (18 defines),
`zDepend_Horizons_UE_CIV4UnitInfos.xml` (24 merge entries: 20 upgrade edges from live units into UE units + 4 edges
between live armour units), `XML\GameText\Modules\Horizons\Horizons_UE_CIV4GameText.xml` (40 keys: 18 names, 18
pedias, 4 Help), `art_UE.tsv` (18 icons). Tools in `_work` (copied from batch UR and renamed): `livexml_ue.py` (live
units as the game merges them), `cols_ue.py` (one technology grid), `gen_ue.py`, `diff_ue.py` -> `diff_ue.txt`,
`role_scan_ue.py` -> `role_scan_ue.txt`, `verify_ue.py`, `peek_ue.py` / `peek2_ue.py` / `colprobe_ue.py` (read-only
probes), `units_UE.tsv` (generated summary), `factcheck_UE.md`.

## 1. The list (names through `tools\names_r11.py --mine UE ...`: exit 0, all 18 free; `--batch UE`: 0 clashes)

Columns are on the ROUND-11 grid (`content\r11\weave\grid_after.tsv`; the plan's `tech_col` is the live grid, about
15-19 columns lower here). Era = era of the technology.

| slot | Type | name | role | technology (x, r11 grid) | upgrades from -> to | s / cost |
|---|---|---|---|---|---|---|
| UE01 | UNIT_HZ_NANOMEDIC_TEAM | Nanomedic Team | medic (Nanotech) | TECH_HZ_NANOMEDICINE (146) | Medical Lab Technician -> Suspended Animation Team | 85 / 3600 |
| UE02 | UNIT_HZ_COILGUN_BATTERY | Coilgun Battery | siege (Transhuman) | TECH_HYPERMAGNETICS (154) | Walker Artillery, Levitation Artillery -> Free-Electron Laser Battery | 190 / 5600 |
| UE03 | UNIT_HZ_FREE_ELECTRON_LASER_BATTERY | Free-Electron Laser Battery | siege, line end (Stellar) | TECH_HZ_INTERPLANETARY_POWER_BEAMING (171) | Coilgun Battery -> - | 240 / 9000 |
| UE04 | UNIT_HZ_LASER_POINT_DEFENCE | Laser Point-Defence Battery | air defence infantry (Transhuman) | TECH_OPTRONICS (156) | EMP SAM Infantry -> - | 190 / 5800 |
| UE05 | UNIT_HZ_ASSAULT_DRONE_SWARM | Assault Drone Swarm | rotary-wing class (Transhuman) | TECH_ADVANCED_WARMACHINES (159) | Droid Helicopter -> - | 190 / 6000 |
| UE06 | UNIT_HZ_SMART_DUST_CLOUD | Smart Dust Sensor Cloud | land recon (Transhuman) | TECH_SMART_DUST (155) | Quadruped Scout -> - | 100 / 4500 |
| UE07 | UNIT_HZ_SWARM_BUILDERS | Swarm Builders | worker (Nanotech) | TECH_AUTOMATED_ROBOTICS (141), PROVISIONAL (prefers TECH_HZ_SWARM_ROBOTICS, not in the plan yet) | Robotic Work Crew -> Android Servitor | - / 2800 |
| UE08 | UNIT_HZ_UTILITY_FOG_CREW | Utility Fog Crew | worker (Transhuman) | TECH_HZ_PROGRAMMABLE_MATTER (156) | Android Servitor -> Nanofactory Crew | - / 4500 |
| UE09 | UNIT_HZ_NANOFACTORY_CREW | Nanofactory Crew | worker, line end (Stellar) | TECH_MOLECULAR_ASSEMBLY (175) | Utility Fog Crew -> - | - / 7000 |
| UE10 | UNIT_HZ_PLANETARY_CONSTABULARY | Planetary Constabulary | law enforcement (Stellar) | TECH_HZ_INTERPLANETARY_FEDERALISM (173) | Sentinel -> - | 260 / 9000 |
| UE11 | UNIT_HZ_VERIFICATION_INSPECTORS | Verification Inspectors | spy, human-only (Stellar) | TECH_HZ_VERIFICATION_REGIMES (171) | Nanite Spy -> - | - / 6000 |
| UE12 | UNIT_HZ_AUTONOMOUS_INFANTRY_CARRIER | Autonomous Infantry Carrier | APC (Transhuman) | TECH_NANOSHIELDING (161) | Shockwave APC -> - | 180 / 6000 |
| UE13 | UNIT_HZ_COILGUN_MARKSMEN | Coilgun Marksmen | sniper (Transhuman) | TECH_HYPERMAGNETICS (154) | High Tech Sniper -> - | 185 / **5700** |
| UE14 | UNIT_HZ_SPACE_GUARD_CUTTER | Space Guard Cutter | space warship (Nanotech) | TECH_ORBITAL_FLIGHT (148), PROVISIONAL (prefers TECH_HZ_SPACEPOWER_DOCTRINE) | Cislunar Invasion Force -> Patrol Corvette | 135 / 4800 |
| UE15 | UNIT_HZ_STATION_DEFENCE_TROOPS | Station Defence Troops | orbital garrison, immobile (Transhuman) | TECH_DEEP_SPACE_COLONIES (153) | Cislunar Infantry -> Swarm Guardian | 140 / 5000 |
| UE16 | UNIT_HZ_HABITAT_DEFENCE_CORPS | Habitat Defence Corps | body garrison (Stellar) | TECH_COLONY_ARCOLOGY (170) | Lunar, Martian, Venus, Planetary, Titan Infantry -> - | 180 / 6000 |
| UE17 | UNIT_HZ_VACUUM_ASSAULT_INFANTRY | Vacuum Assault Infantry | space marines (Nanotech) | TECH_HZ_PRESSURIZED_ROVERS (151) | - -> Boarding Marines | 130 / **5000** |
| UE18 | UNIT_HZ_OUTER_PLANET_EXPEDITION_SHIP | Outer-Planet Expedition Ship | space recon (Transhuman) | TECH_HZ_INTERSTELLAR_PRECURSORS (162), PROVISIONAL (prefers TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS) | Orbital Surveyor -> Recon Probe | 45 / 3800 |

Counts by era: Nanotech 4 (UE01, UE07, UE14, UE17), Transhuman 9 (UE02, 04, 05, 06, 08, 12, 13, 15, 18), Stellar 5
(UE03, 09, 10, 11, 16). Earth 12, space 5 (UE14-18), Earth + all space 1 (UE11). Military 13, civilian 5 (medic, three
workers, inspectors). All technologies are live (core or pack) at r11 column 141 or later: the cut-off is no issue.
The three "prefers" slots stay on their live technology (DECISIONS_R11 7.2): none of the three draft technologies is
in `TECH_PLAN_R11.tsv` yet; the generator re-tests at every run (strictly between the neighbours' columns) and says
which it used.

## 2. Merge-only edges (plan_rows.MERGE_ONLY, owner UE) - what I did

| plan | staged | why |
|---|---|---|
| Plasma Armor (x134) -> Stealth Armor (x143) | **Plasma Armor -> Dreadnought Armor (x159)** | Stealth Armor is WEAKER than Plasma Armor (s140 c3800 against s170 c2865): the plan's edge would sell a downgrade for gold, and the AI would never take it (`CvUnitAI::AI_upgrade`, CvUnitAI.cpp 778-820, upgrades only when the target's `AI_unitValue` for the unit's role is at least the current one). Dreadnought Armor (s240) is the first stronger tank after Plasma Armor and shortens its wait for the Diamondoid Tank (x172) as the plan intended. |
| Stealth Armor (x143) -> Dreadnought Armor (x159) | as planned | |
| Droid Tank (x147) -> Dreadnought Armor | as planned | loses the Droid Tank's COUNTER role, but the edge is OPTIONAL: the Droid Tank keeps its live target (Diamondoid Tank), so it is hidden at x172 as before (role scan "optional upgrade, source not hidden earlier"). |
| Heavy Levitation Tank (x148) -> Dreadnought Armor | as planned | |

All four sources keep their live target UNIT_HZ_DIAMONDOID_TANK (lists unite); hiding unchanged (x172 before and
after). Dreadnought Armor lists UNITAI_ATTACK, the default of all four sources, so the AI can take the edges.

## 3. Method, numbers, and every difference from the clone (`_work\diff_ue.txt` prints them)

Each unit = deep copy of the plan's `clone` AS MERGED IN THE GAME (`livexml_ue.py`: core, then MLF module folders in
order, files alphabetically; later same-Type entries merged, lists united). Common edits on all 18: Type;
Description / Civilopedia keys; the clone's `Help` dropped (6 clones had one) and an own Help on 4 units (section 5);
`MapCategoryTypes` = the plan's list exactly; `UnitUpgrades` = the plan's `upgrades_to` (none for line ends);
`ObsoleteTech` = the technology of the first upgrade target (pack convention), dropped on line ends; `PrereqTech`;
`iCost`, `iCombat`; `iPower` scaled by new / old strength; `Capture` pointing at the clone re-pointed at the new unit
(the two Android-clone workers); `UnitMeshGroups` = the art donor's groups with group 0's early art = the unit's own
define (button; Middle / Late tags of group 0 dropped). Clone `TechTypes` kept (all earlier than the main tech).
Sub-combats, UnitAIs, gates, upkeep, XP values, promotions: the clone's, except:

- **Nanomedic Team**: healing 38/21 people and 33/15 animals, `iNumHealSupport` 15, disease `PropertyManipulators` the
  mean of its two neighbours (city -45) - all between Medical Lab Technician (35/18, 31/13, 14, -40) and Suspended
  Animation Team (42/24, 36/18, 16, -50).
- **Coilgun Battery**: `iBombardRate` 20 -> 25. **Free-Electron Laser Battery**: `iBombardRate` 30.
- **Laser Point-Defence Battery**: `iInterceptionProbability` 70 -> 80.
- **Assault Drone Swarm**: `iMoves` 6 -> 7.
- **Smart Dust Sensor Cloud**: `iMoves` 4 -> 5; `BonusType` SERVICE_BOTS -> MICROCHIPS (sensor motes, not robots).
- **Swarm Builders / Utility Fog Crew / Nanofactory Crew**: `iWorkRate` 460 / 600 / 750 (Robotic Work Crew 425,
  Android Servitor 500). Builds as their clones (incl. the GL / GS / WI merges).
- **Planetary Constabulary**: `bFliesToMove` of the Sentinel dropped - the DLL reads it (CvUnitInfo.cpp 4534) but no
  other live unit uses it, and `validate_r11` (hz_validate MINCOUNT 2) refuses a tag path with one live use. The
  constabulary moves as ordinary ground police.
- **Verification Inspectors**: map categories Earth + the seven space categories (plan). Hurry modifier as the Nanite
  Spy (none), because it is also an Earth unit.
- **Autonomous Infantry Carrier**: `iCargo` 5 -> 6.
- **Space Guard Cutter**: `iMoves` 12 -> 10; map categories CISLUNAR + SOLAR_SYSTEM (plan; the Corvette clone also has
  JOVIAN).
- **Station Defence Troops**: the Cislunar Infantry's `PrereqAndBuildings` Cislunar Factory replaced by
  `PrereqOrBuildings` Cislunar Factory OR Deep Space Maglev (the Deep Space Infantry's gate), because the plan puts it
  in SOLAR_SYSTEM cities too and the Cislunar Factory is CISLUNAR-only. Immobile, defensive only (clone).
- **Habitat Defence Corps**: categories LUNAR MARTIAN VENUSIAN JOVIAN SOLAR_SYSTEM TITANIC (plan); no building gate
  (as the Planetary Infantry clone), so it is trainable in every settled body's city - the five old garrisons are
  hidden there from x170, each replaced by it (CITY_DEFENSE kept).
- **Vacuum Assault Infantry**: `iMoves` 6 -> 5; categories CISLUNAR LUNAR MARTIAN (plan); yards as the Boarding
  Marines (its Martian gate is the Spaceport, x154: on Mars it is trainable from there).
- **Outer-Planet Expedition Ship**: `iMoves` 20 -> 22; categories CISLUNAR SOLAR_SYSTEM JOVIAN (plan).

**Numbers.** Strength and cost are the plan's `strength_note` values (bands of brief notes 3) except two costs raised
so that no unit has more strength per hammer than 1.05 x its best line neighbour (`verify_ue.py`; the rule of the
lead's brief and ENGINE_FACTS_R8_UNITS 10.2):

| unit | plan | staged | why |
|---|---|---|---|
| Coilgun Marksmen | s185 c5500 | s185 c5700 | 0.0336 per hammer = 1.064 x the High Tech Sniper (0.0316); now 1.03 x |
| Vacuum Assault Infantry | s130 c4500 | s130 c5000 | 0.0289 = 1.16 x its target the Boarding Marines (0.0250); now 1.04 x |

One accepted warning: the Space Guard Cutter (c4800) is not dearer than its source the Cislunar Invasion Force (c4850);
its target the Patrol Corvette also costs 4850, so no cost between them exists - the plan's 4800 is kept.
Guide 4.2 ("units: the column's median unit cost"): `units_UE.tsv` column `median_cost` = median of live generic units
of the same domain and the same world (Earth / space) near the technology's live column. Combat units sit at
0.9-1.2 x of it; the Stellar Earth median (12,550) is pulled up by a few very dear units, so the FEL Battery (9,000),
Constabulary (9,000) and Inspectors (6,000) follow the brief notes' band (Stellar land 9,100-9,800) instead; workers
are below, as live workers are.

Art: every define is a copy of the donor's live define (the plan's `art_donor` = the clone everywhere), new Type,
Button `Art/Interface/Buttons/Horizons/hz_<name>.dds` and `fScale` = donor x factor (0.8-1.25, per unit in
`gen_ue.py`, result in `units_UE.tsv`). No re-skins. Station Defence Troops and Habitat Defence Corps share the
Autom Infantry model with their sources at another scale (1.1 / 1.2).

## 4. Sources (every historical claim of the pedias; independent re-check in `_work\factcheck_UE.md`)

The session's web-search allowance was used up and this author may not start helper agents, so NO page was fetched:
every line below is "from memory" (standard reference facts) and is listed for the reviewer in the fact check.

- `UNIT_HZ_NANOMEDIC_TEAM`: R. P. Feynman, "There's Plenty of Room at the Bottom", APS meeting, Caltech, 29 December
  1959 (the "swallow the surgeon" idea credited to Albert R. Hibbs); Doxil (liposomal doxorubicin) FDA approval
  November 1995, liposomes about 100 nm; lipid-nanoparticle mRNA vaccines 2020; R. A. Freitas Jr., "Exploratory design
  in medical nanotechnology: a mechanical artificial red cell" (1998, the respirocyte); Freitas, Nanomedicine, Vol. I:
  Basic Capabilities (Landes Bioscience, 1999).
- `UNIT_HZ_COILGUN_BATTERY`: Kristian Birkeland's electromagnetic gun, Norwegian patent 1901, failed demonstration with
  an arc in 1903, the Birkeland-Eyde nitrogen process with Sam Eyde from 1903; Henry Kolm and Gerard K. O'Neill, Mass
  Driver 1 model, MIT, 1977.
- `UNIT_HZ_FREE_ELECTRON_LASER_BATTERY`: J. M. J. Madey, "Stimulated emission of bremsstrahlung in a periodic magnetic
  field", J. Appl. Phys. 1971; first FEL oscillator at Stanford 1977 (Deacon, Elias, Madey et al.); Jefferson Lab FEL
  14.2 kW in 2006; US Navy (ONR) programme toward a megawatt-class FEL.
- `UNIT_HZ_LASER_POINT_DEFENCE`: THEL / Nautilus (US-Israeli deuterium fluoride laser), first Katyusha intercepted at
  White Sands 6 June 2000, later rockets and shells, project ended about 2005; Iron Beam trial results announced by
  the Israeli Ministry of Defense, April 2022 (drones, rockets, mortars).
- `UNIT_HZ_ASSAULT_DRONE_SWARM`: Perdix demonstration, China Lake, October 2016, 103 drones from three F/A-18F, DoD /
  Strategic Capabilities Office release of 9 January 2017; DARPA OFFSET announced 2017 (swarms of hundreds of robots, 250 as I remember).
- `UNIT_HZ_SMART_DUST_CLOUD`: K. S. J. Pister, J. M. Kahn, B. E. Boser, Smart Dust project, UC Berkeley, DARPA, from
  1997 (cubic-millimetre target); TinyOS (Berkeley, about 2000); Great Duck Island habitat monitoring (Mainwaring et
  al. 2002, Leach's storm petrel burrows).
- `UNIT_HZ_SWARM_BUILDERS`: J. Werfel, K. Petersen, R. Nagpal, "Designing collective behavior in a termite-inspired
  robot construction team", Science 343 (14 February 2014).
- `UNIT_HZ_UTILITY_FOG_CREW`: J. Storrs Hall, utility fog (1993; printed in Crandall, ed., Nanotechnology: Molecular
  Speculations on Global Abundance, MIT Press 1996): foglets of about 10 micrometres with twelve arms; T. Toffoli and
  N. Margolus, "Programmable matter: concepts and realization", Physica D 1991; claytronics, Carnegie Mellon
  University (Goldstein, Mowry), 2000s.
- `UNIT_HZ_NANOFACTORY_CREW`: K. E. Drexler, Engines of Creation (1986), Nanosystems (1992); C. Phoenix, "Design of a
  Primitive Nanofactory", Journal of Evolution and Technology (2003); R. A. Freitas and R. C. Merkle, Kinematic
  Self-Replicating Machines (2004); the Drexler-Smalley exchange (Chemical and Engineering News, 2003) for "disputed".
- `UNIT_HZ_PLANETARY_CONSTABULARY`: North-West Mounted Police founded 1873, Royal Canadian Mounted Police 1920,
  provincial contract policing; International Criminal Police Commission, Vienna 1923 (Interpol); Outer Space Treaty
  1967, Article VI. The unit itself is an extrapolation (stated as such).
- `UNIT_HZ_VERIFICATION_INSPECTORS`: IAEA statute in force 29 July 1957; NPT in force 5 March 1970 (Article III
  safeguards); INF Treaty signed 8 December 1987, inspections of eliminations; CWC in force 29 April 1997, OPCW in The
  Hague, challenge inspections; Nobel Peace Prize 2013 to the OPCW.
- `UNIT_HZ_AUTONOMOUS_INFANTRY_CARRIER`: BMP-1 in service 1966; M2 Bradley 1981; US Army Optionally Manned Fighting
  Vehicle programme from the late 2010s (2018 as I remember), renamed XM30 Mechanized Infantry Combat Vehicle in 2023.
- `UNIT_HZ_COILGUN_MARKSMEN`: Hiram Berdan's 1st and 2nd United States Sharpshooters, 1861, shooting test for
  recruits; DARPA EXACTO guided .50-calibre round, live-fire video of April 2015 (novice shooter).
- `UNIT_HZ_SPACE_GUARD_CUTTER`: Act of 4 August 1790 (ten revenue cutters, Treasury); D. J. Kessler and B. G.
  Cour-Palais, "Collision frequency of artificial satellites" (J. Geophys. Res., 1978); UN COPUOS Space Debris
  Mitigation Guidelines endorsed by General Assembly resolution 62/217 (December 2007); Iridium 33 / Kosmos 2251
  collision 10 February 2009 over Siberia.
- `UNIT_HZ_STATION_DEFENCE_TROOPS`: 1975 NASA Ames / Stanford summer study (ten weeks), report Space Settlements: A
  Design Study, NASA SP-413 (1977), Stanford torus about 1.8 km, 10,000 people; G. K. O'Neill, "The Colonization of
  Space", Physics Today, September 1974; The High Frontier (1976).
- `UNIT_HZ_HABITAT_DEFENCE_CORPS`: Outer Space Treaty 1967, Article IV; Antarctic Treaty signed 1 December 1959,
  Article I; Operation Deep Freeze I, 1955-56.
- `UNIT_HZ_VACUUM_ASSAULT_INFANTRY`: Apollo 11 EVA 20 July 1969, A7L suit, PLSS, liquid cooling garment; Lunar Roving
  Vehicle on Apollo 15-17 (1971-1972); NASA Lunar Electric Rover / Small Pressurized Rover, Desert RATS field tests in
  Arizona from 2008, suit ports.
- `UNIT_HZ_OUTER_PLANET_EXPEDITION_SHIP`: NASA "Revolutionary Concepts for Human Outer Planet Exploration (HOPE)",
  2003 (Callisto base, teleoperation of Europa explorers, nuclear electric / fusion propulsion); Pioneer 10 at Jupiter
  December 1973; Voyager 1 and 2 (1979 at Jupiter); Galileo in orbit from December 1995.

## 5. Help texts (4)

Verification Inspectors (human-only spy, as the Nanite Spy: `UNITAI_SPY` never passes `AI_unitValue`'s capability
step, ENGINE_FACTS_R8_UNITS 10.1), Station Defence Troops (immobile, its two gates), Habitat Defence Corps (which
garrisons upgrade into it), Vacuum Assault Infantry (where it is trained, its upgrade).

## 6. Gates of every new upgrade edge (DECISIONS_R11 7.4; `_work\role_scan_ue.txt` lists all 32 edges)

26 edges: the target has no gate the source lacks. 6 edges: the target needs something the source does not; there the
source simply stays trainable longer (later or never hidden), never earlier - acceptable in each case:
- Cislunar Infantry -> Station Defence Troops: Cislunar Factory OR Deep Space Maglev (the source needs the Cislunar
  Factory itself, so in a cislunar city nothing extra).
- Swarm Builders -> Android Servitor: Android Factory or Nanotech Complex (the live Robotic Work Crew -> Android
  Servitor edge has the same).
- Quadruped Scout -> Smart Dust Sensor Cloud: microchips (the scout needs service robots).
- Cislunar Invasion Force -> Space Guard Cutter: Cislunar Drydock or Deep Space Docking Bay (the Invader needs the
  Drydock itself; the live Invader -> Patrol Corvette edge has the same pair).
- Walker Artillery -> Coilgun Battery: titanium wares (the Walker needs microchips + aluminium or nanotubes).
- Droid Tank -> Dreadnought Armor: aluminium wares (optional edge, section 2).
The reverse (a source with gates its target lacks, which hides it where it could not before): the five body
garrisons each need a body building; the Habitat Defence Corps needs none, so they are hidden from x170 in every city
of their body - intended, the corps replaces them there. Every edge's target lists the source's default UnitAI
(`verify_ue.py`), so AI units can upgrade.

## 7. Checks (last run 2026-11-28)

- `python tools\names_r11.py --batch UE`: 18 entries, 0 clashes.
- `python tools\validate_r11.py staging\UE`: `ERRORS: 0  WARNINGS: 0` (24 R11-CUT exemptions X4: merge entries that
  only add an upgrade edge).
- `python _work\role_scan_ue.py`: `RESULT: 32 edges, 0 with a role lost, 0 with a target not later, 0 hidden-line
  faults`; 1 optional edge (Droid Tank -> Dreadnought would lose COUNTER; the tank keeps its Diamondoid target and is
  not hidden earlier). Fifteen live line ends get their first target (Droid Helicopter, High Tech Sniper, Quadruped
  Scout, Levitation and Walker Artillery, EMP SAM Infantry, Shockwave APC, Android Servitor, Nanite Spy, Sentinel, and
  the five body garrisons) - each target keeps the source's roles. Plasma / Stealth / Droid / Heavy Levitation tanks,
  Cislunar Infantry, Invasion Force, Orbital Surveyor, Robotic Work Crew, Medical Lab Technician: hidden as before.
- `python _work\verify_ue.py`: `VERIFY UE: 0 errors, 1 warnings` (the Cutter's cost, section 3).
- `content\r8\review\_work\r8-rev-units\schema_order.py staging\UE`: art defines and merge file 0; the unit file
  reports the same classes as batch UR / installed MC (live tag order of the clones; the DLL reads tags by name).

## 8. Open / unsure

1. **Columns.** The generator compares on `weave\grid_after.tsv` (`cols_ue.py`); re-run `gen_ue.py` and
   `role_scan_ue.py` if the architect's layout changes. The three PROVISIONAL slots (Swarm Builders, Space Guard
   Cutter, Outer-Planet Expedition Ship) move to their draft technology automatically if it enters the plan strictly
   between their neighbours.
2. Facts: all from memory (section 4); the weakest are listed in `_work\factcheck_UE.md`.
3. Merge entries into PACK units (Quadruped Scout, Robotic Work Crew MD; Orbital Surveyor MS; Titan Infantry UN) follow
   UR's precedent (zDepend_Horizons_UE sorts after the batches that define them) - UNVERIFIED in game, as for UR.
4. The Habitat Defence Corps (s180, mobile) is a line end while the Swarm Guardian (x174, s200, immobile) also covers
   the bodies: an edge between them would change the domain (role scan "domain lost"), so none was added (plan).
5. The plan's Plasma Armor -> Stealth Armor edge was re-pointed (section 2) - the coordinator may want the planner's
   `plan_rows.py` row changed to match.

## 9. For other batches

- NA / NB promotions: "Vacuum Training" (brief notes idea 27) for Station Defence Troops, Habitat Defence Corps and
  Vacuum Assault Infantry; "Planetary Protection" (28) for the Nanomedic Team and the Verification Inspectors;
  "Autonomy / Machine Ethics" (26) for the drone swarm, the infantry carrier and the swarm builders.
- JB projects: "Space Debris Removal" or a "Space Traffic Authority" (the Cutter's text) as a world project.
