# Batch UE - review (r11-rev-u2, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`. `content\r11\TECH_PLAN_R11.final` did NOT exist during this review; columns are
on `content\r11\weave\grid_after.tsv` (5:23). Section 6 says what to re-run after the plan.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `validate_r11.py staging\UE` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 18 (R11-F4: WN's six land builds on three workers, change 3 - expected) |
| `names_r11.py --batch UE` | 0 clashes | 0 clashes |
| `_work\verify_ue.py` | 0 errors, 1 warning (Space Guard Cutter cost, accepted in the notes) | the same |
| `_work\role_scan_ue.py` | 32 edges, 0 faults (no window test) | 31 edges, 0 faults, **0 windows under 8 columns** |

A plain re-run of `gen_ue.py` before any change gave byte-identical XML. PROVISIONAL: Swarm Builders (TECH_HZ_SWARM_ROBOTICS
not in the plan), Outer-Planet Expedition Ship (TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS not in the plan); the Space Guard
Cutter's preferred TECH_HZ_SPACEPOWER_DOCTRINE (x162) is not between its neighbours (144 / 161), live tech kept.

## 2. Changes (through `gen_ue.py`, `role_scan_ue.py`, `verify_ue.py`)

1. **8-column rule.** New units on the current grid: Nanomedic 9, Coilgun Battery 15, Swarm Builders 8, Utility Fog Crew
   15 (after the change below), Space Guard Cutter 13, Station Defence Troops 19, Vacuum Assault Infantry 10,
   Outer-Planet Expedition Ship 12; the rest are line ends. Live line ends that get their FIRST target here (a unit that
   becomes hidden): Droid Helicopter 12, High Tech Sniper 9, Quadruped Scout 12, Shockwave APC 19, EMP SAM Infantry 11,
   Walker Artillery 9, Nanite Spy 14, Sentinel 12, Lunar / Martian / Venus / Planetary / Titan Infantry 27 / 21 / 21 /
   14 / 11 - and two that failed:
   - **Levitation Artillery** x148 would be hidden at x154 by the Coilgun Battery (6 columns): the merge edge is
     WITHDRAWN (`drop_from`; it stays a line end as today; the Walker Artillery edge stays). With that source gone the
     Coilgun Battery was 1.06 x the Walker's strength per hammer, above the batch's 1.05 rule: cost 5600 -> 5700.
   - **Android Servitor** x149 would be hidden at x156 by the Utility Fog Crew (7): the Utility Fog Crew is re-timed from
     TECH_HZ_PROGRAMMABLE_MATTER x156 to the live TECH_ANIMAMATERIALS x158 (enabled, Transhuman; "animate materials" is
     the same idea): Servitor 9, Utility Fog Crew 15 before the Nanofactory Crew x173.
   The preference rule now also demands an 8-column window (`MIN_WINDOW`), and `role_scan_ue.py` prints `WINDOW n < 8`
   and counts them in RESULT.
2. **Facts** (section 4): Birkeland's patent and demonstration years removed (not confirmable), Kolm / O'Neill "In
   1977" -> "In the second half of the 1970s" (page: prototype 1976, academic year 1976-77), Jefferson Lab "about 14 kW
   in 2006" -> "more than 14 kilowatts" (no year on the page), THEL "a Katyusha in June 2000 ... more in later tests" ->
   "28 Katyusha rockets and five artillery shells in tests ... in 2000 and 2001" (page), XM30 "renamed in 2023" ->
   "later designated" (no year on the page), The High Frontier "of 1976" -> no year (page: 1977; copies are dated 1976),
   Smart Dust's last sentence made soberer ("reports the movement of people and vehicles"). Coilgun pedia trimmed to
   157 words.
3. **WN builds**: Swarm Builders, Utility Fog Crew and Nanofactory Crew (full copies of BUILD_FARM carriers) now carry
   WN's six land builds, as WN's notes ask. Validator R11-F4 x 18: **UE and WN must be installed and removed together**.

## 3. Garrisons, armour edges, gate check

**The five body garrisons** (their first upgrade): Lunar (LUNAR, Lunar Manufacturing Plant), Martian (MARTIAN, Martian
Electronics Factory), Venus (VENUSIAN, Venus colony), Planetary (SOLAR_SYSTEM, no building) and Titan Infantry (TITANIC,
Titan base) -> Habitat Defence Corps (LUNAR MARTIAN VENUSIAN JOVIAN SOLAR_SYSTEM TITANIC, no building gate, TECH_COLONY_
ARCOLOGY x168). Read against the XML: the corps' category list covers each source's category, it has no gate a source
lacks, the same `DOMAIN_LAND`, no impassable terrain, `DefaultUnitAI` CITY_DEFENSE with every source UnitAI (role scan),
strength 180 against 90-140. So in every body city the corps is trainable exactly where the garrison is hidden: no city
is left without a defender. Cislunar Infantry -> Station Defence Troops: both `DOMAIN_IMMOBILE` CITY_DEFENSE; the
target accepts the Cislunar Factory the source needs (or a Deep Space Maglev) - hidden x172 as before.

**Four merge-only armour edges** (Plasma Armor -> Dreadnought Armor accepted by decision 10, Stealth Armor, Droid Tank,
Heavy Levitation Tank -> Dreadnought): all four keep their live Diamondoid Tank target, hidden x170 before and after;
Plasma -> Dreadnought read: identical gates (tanks, petroleum or biofuel, aluminium).

Gate check by hand (live merged XML vs staged): the six garrison edges above, Sentinel -> Planetary Constabulary
(identical gates incl. Police Precinct, Earth; the crime manipulators -50 / -32, investigation 200 and all five UnitAIs
kept - the anti-crime role does not vanish), Nanite Spy -> Verification Inspectors (identical, nanobots; target adds
space categories), Android Servitor -> Utility Fog Crew (identical). The author's gate lines (notes 6) agree.

## 4. Facts (every UE fact was from the author's memory)

The two lines marked CHECK and the weakest LIKELY lines were fetched (factfetch report 64, Wikipedia):
| claim | page says | action |
|---|---|---|
| Birkeland patent 1901, arc demonstration 1903 (CHECK) | no patent year, no demonstration year; the short-circuit arc and the Eyde meeting a week later confirmed | years removed |
| Jefferson Lab FEL about 14 kW in 2006 (CHECK) | "over 14 kW", no year | year removed |
| Madey 1971, first oscillation 1977 | 1971 confirmed; 1977 only as the reference title "First Operation of a Free-Electron Laser" | kept |
| THEL first Katyusha 6 June 2000 | "In 2000 and 2001 THEL shot down 28 Katyusha artillery rockets and five artillery shells"; discontinued 2005 | rewritten to the page |
| Iron Beam trials April 2022 | confirmed (drones, rockets, mortar bombs, anti-tank missiles) | kept |
| OMFV late 2010s, XM30 2023 | OMFV October 2018 confirmed; no XM30 year | "later designated" |
| Kolm / O'Neill mass driver 1977; High Frontier 1976 | prototype 1976 (1976-77 academic year); book 1977 | both softened |
| Perdix: 103 drones, three F/A-18, China Lake, October 2016, announced 9 January 2017 | confirmed | kept |
The rest (Feynman 1959, Doxil 1995, Freitas 1998 / 1999, Pister 1997, Great Duck Island 2002, TERMES 2014, Hall 1993,
Toffoli and Margolus 1991, Drexler 1986 / 1992, Phoenix 2003, Freitas and Merkle 2004, NWMP 1873 / RCMP 1920, ICPC Vienna
1923, IAEA 1957, NPT 1970, INF 1987, CWC 1997 / Nobel 2013, BMP-1 1960s, Bradley 1981, Berdan 1861, EXACTO 2015, revenue
cutters 1790, Kessler 1978, UN guidelines 2007, Iridium-Kosmos 2009, Ames / Stanford 1975 and SP-413 1977, Outer Space
Treaty Art. IV, Antarctic Treaty 1959, Deep Freeze 1955-56, Apollo 11, LRV 1971, pressurized rover 2008, HOPE 2003) are
standard and agree with my reference knowledge. Future units read soberly: each future unit is presented as the step
beyond a named real programme or proposal; no FTL, no aliens. Living public scientists are named only for their
published proposals (allowed by PRIMER 5).

## 5. Bench test items (merge entries into EARLIER PACK units)

Each restates only `FormationType FORMATION_TYPE_DEFAULT`; none of the four has `CivilizationNames`, `ExtraHoverText`,
`iAttackCombatModifier` or `iDefenseCombatModifier`.
- B9 `UNIT_HZ_QUADRUPED_SCOUT` (MD) gains Smart Dust Sensor Cloud (first target).
- B10 `UNIT_HZ_ROBOTIC_WORK_CREW` (MD) gains Swarm Builders (keeps Android Servitor).
- B11 `UNIT_HZ_ORBITAL_SURVEYOR` (MS) gains Outer-Planet Expedition Ship (keeps Recon Probe).
- B12 `UNIT_HZ_TITAN_INFANTRY` (UN) gains Habitat Defence Corps (first target) - check a Titan city can still train a
  defender after Colony Arcology (the corps).
- B13 the six WN land builds on the three UE workers (with WN installed).

## 6. Open / to re-run after `TECH_PLAN_R11.final`

- Re-run `gen_ue.py`, `diff_ue.py`, `role_scan_ue.py` (RESULT must keep `0 windows under 8 columns`), `verify_ue.py`,
  the validator and `names_r11.py`. Tightest windows today: Swarm Builders 8 (Automated Robotics x141 -> Android Servitor
  x149), High Tech Sniper 9, Walker Artillery 9, Android Servitor 9, Nanomedic 9.
- Coordinator: UE <-> WN install coupling; the planner's `plan_rows.py` row for Plasma Armor (author's note 8.5) and for
  the withdrawn Levitation Artillery edge.
