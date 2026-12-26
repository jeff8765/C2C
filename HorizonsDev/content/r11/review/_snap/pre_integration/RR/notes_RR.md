# Batch RR - round 11 "Grandeur", thread "the Gear" (mechanisms and automation)

Author: r11-rr, 2026-11-28. Generator `_work\gen_rr.py` (ONE table; never hand-edit the XML), checker
`_work\verify_rr.py`, fact check `_work\factcheck_RR.md`. Scout page `content\r11\scout\gear.md`.

**Review 2026-11-28 (r11-rev-t5): read `_work/review_RR.md` first - it supersedes the numbers and doubts below.**

## 1. The list (written first; names passed through `tools\names_r11.py --mine RR`)

Technologies (draft rows, `priority` = must; Types and names fixed by the draft):

| tech | era (draft) | content |
|---|---|---|
| TECH_HZ_AUTOMATA (Automata) | Classical | Automaton Workshop; re-home of Hero's Automaton Theatre (QC) |
| TECH_HZ_INGENIOUS_DEVICES (Ingenious Devices) | Medieval | Device Maker's Workshop; WW Elephant Clock |
| TECH_HZ_PROGRAMMABLE_AUTOMATA (Programmable Automata) | Renaissance | Karakuri Workshop; WW Jaquet-Droz Automata |
| TECH_HZ_FEEDBACK_CONTROL (Feedback Control) | Industrial | Governor Works; capstone NW Institution of Mechanical Engineers |
| TECH_HZ_NUMERICAL_CONTROL (Numerical Control) | Atomic | CNC Machine Shop; WW Servomechanisms Laboratory; unit Mobile Machine Shop |
| TECH_HZ_MICROELECTROMECHANICAL_SYSTEMS (Microelectromechanical Systems) | Information | MEMS Foundry; Swarm Robotics Laboratory; WW Kilobot Swarm (both moved here from the dropped Swarm Robotics, review) |
| ~~TECH_HZ_SWARM_ROBOTICS~~ | DROPPED by the final plan (DECISIONS_R11 18) | texts and techs_RR.tsv row removed |
| TECH_HZ_SELF_REPAIRING_MACHINES (Self-Repairing Machines) | Transhuman | space Servicing Depot; space Construction Swarm Yard and unit Orbital Assembly Swarm (moved here, review); the Repair Tender re-home WITHDRAWN (column 162 > 155) |

Items (Type / name / kind / tech / gates / one-line effect) - the generator prints the same table with numbers:

| Type | name | kind | tech | gates | effect |
|---|---|---|---|---|---|
| BUILDING_HZ_AUTOMATON_WORKSHOP | Automaton Workshop | REG Earth | Automata | Bronze or Brass Wares | +1 production, +1 research, +1 culture, education |
| BUILDING_HZ_DEVICE_MAKERS_WORKSHOP | Device Maker's Workshop | REG Earth | Ingenious Devices | Bronze, Brass or Iron Wares | +2 production, +1 research, 1 Engineer slot |
| BUILDING_HZ_ELEPHANT_CLOCK | Elephant Clock | WW | Ingenious Devices | pop 6, Device Maker's Workshop | production, research, culture (doubling), happiness, Great Engineer points, tourism |
| BUILDING_HZ_KARAKURI_WORKSHOP | Karakuri Workshop | REG Earth | Programmable Automata | Automaton Workshop in the city | +1 production, +1 gold, +2 culture, +1 happy, tourism |
| BUILDING_HZ_JAQUET_DROZ_AUTOMATA | Jaquet-Droz Automata | WW | Programmable Automata | pop 8, Automaton Workshop | culture (doubling), gold, happiness, every Karakuri Workshop +1 culture, GE points, tourism |
| BUILDING_HZ_GOVERNOR_WORKS | Governor Works | REG Earth | Feedback Control | Brass Wares; Device Maker's Workshop or Factory | +10 percent production, 1 Engineer slot, air pollution |
| BUILDING_HZ_CAPSTONE_GEAR | Institution of Mechanical Engineers | NW capstone | Feedback Control | 2 Automaton Workshops + 2 Device Maker's Workshops | strengthens both everywhere; research, Engineer slots, GE points, Tradition of the Gear |
| BUILDING_HZ_CNC_MACHINE_SHOP | CNC Machine Shop | REG Earth | Numerical Control | power, Parts; Governor Works or Factory | +3 production, +10 percent production, 1 Engineer slot |
| BUILDING_HZ_SERVOMECHANISMS_LABORATORY | Servomechanisms Laboratory | WW | Numerical Control | pop 12, power, CNC Machine Shop | +15 percent production, research, every CNC Machine Shop +2 research, free Engineer, GE points |
| BUILDING_HZ_MEMS_FOUNDRY | MEMS Foundry | REG Earth | Microelectromechanical Systems | power, Microchips | +4 production, +4 research, 1 Engineer slot |
| BUILDING_HZ_SWARM_ROBOTICS_LABORATORY | Swarm Robotics Laboratory | REG Earth | Swarm Robotics | power; Robotics Lab or Laboratory | +5 production, +6 research, 1 Engineer slot |
| BUILDING_HZ_CONSTRUCTION_SWARM_YARD | Construction Swarm Yard | REG space | Swarm Robotics | a Cislunar or Deep Space Docking Bay | +8 production, +6 research, +3 percent production |
| BUILDING_HZ_KILOBOT_SWARM | Kilobot Swarm | WW Earth | Swarm Robotics | pop 12, power, Swarm Robotics Laboratory | production, research, every Swarm Robotics Laboratory +4 research, GE points |
| BUILDING_HZ_SERVICING_DEPOT | Servicing Depot | REG space | Self-Repairing Machines | a Cislunar or Deep Space Docking Bay | +12 production, +10 gold, -10 percent maintenance, repairs mechanical units |
| UNIT_HZ_MOBILE_MACHINE_SHOP | Mobile Machine Shop | unit (mechanic / repair) | Numerical Control | as Auto Electrician + CNC Machine Shop or Auto Repair Shop | heals mechanical units; Auto Electrician -> this -> Replication Mechanic |
| UNIT_HZ_ORBITAL_ASSEMBLY_SWARM | Orbital Assembly Swarm | unit (space worker) | Swarm Robotics | as Magsail Worker | space worker with a faster work rate |

Re-homes (`rehome_RR.tsv`): BUILDING_HZ_HEROS_AUTOMATON_THEATRE (Ancient Machinery -> Automata), UNIT_HZ_REPAIR_TENDER
(Nanomorphics -> Self-Repairing Machines).

The rest of this file (numbers, decisions, sources) follows below the list and is kept up to date by hand.

## 2. Numbers and decisions

- Prices: house rule (`content\r8\cost_levels_r8.tsv`, rule_REG / rule_NW / rule_WW) at the technology's `cost_col`.
  On 2026-11-28 ~05:00 the plan (`TECH_PLAN_R11.tsv`, 47 round-11 rows) held Automata (x 45, cost_col 40), Ingenious
  Devices (x 58, cc 49) and Programmable Automata (x 67, cc 55); the other five are PROVISIONAL (era middle: Feedback
  Control 67, Numerical Control 79, MEMS 92, Swarm Robotics 105, Self-Repairing Machines 115). Re-run `gen_rr.py`
  once the plan is complete: prices, re-home verdict columns and the "it leads to" sentences follow it.
- Units: cost = the column's `median_unit` (nearest column with units): Mobile Machine Shop 1150 (cc 79), Orbital
  Assembly Swarm 4700 (cc 105).
- Value check (`verify_rr.py`, `tools\wonder_rebalance.py` value()): Elephant Clock 7.11 per 1,000 (Medieval median
  6.71), Jaquet-Droz 7.05 (4.07), Servomechanisms Laboratory 7.05 (5.24), Kilobot Swarm 3.34 (1.64); capstone 37.3
  against 1.5 x 5.63 x 2.86 = 24.2.
- No building obsoletes (so none needs an XR retirement target); the capstone's prerequisites never obsolete.
- Thread lines: Automaton Workshop -> Karakuri Workshop (in the city) and Jaquet-Droz (in the city); Device Maker's
  Workshop -> Elephant Clock, Governor Works (or a Factory) -> CNC Machine Shop (or a Factory) -> Servomechanisms
  Laboratory and Mobile Machine Shop (or an Auto Repair Shop); Swarm Robotics Laboratory -> Kilobot Swarm.
- Space caps (ROUND9_GUIDE 5, checked by hand in `verify_rr.py`; the validator does not know round-9 caps for
  round 11):
  - Construction Swarm Yard (Nanotech ordinary): production 8 of 10, commerce 6 of 40, one percent modifier (+3
    production, cap 3), no food, no per-citizen tag, no happiness / health, ratings 1/1/1/1, iConquestProb 66,
    iHurryCostModifier 10000, categories CISLUNAR + SOLAR_SYSTEM.
  - Servicing Depot (Transhuman ordinary): production 12 of 15, commerce 10 of 60, iMaintenanceModifier -10 (allowed
    -5 / -10 / -15) and no other percent modifier, no food, no per-citizen tag; HealUnitCombatTypes (mechanical units
    +15) is not a capped tag; same shape as above. If the plan moves Swarm Robotics into Transhuman the caps only get
    looser.
- Units: Mobile Machine Shop = UNIT_AUTO_ELECTRICIAN (Atomic, mechanic line) with: PrereqTech Numerical Control,
  iCost 1150, iCombat 34 (between Auto Electrician 30 and Replication Mechanic 40), heal 31/14 mechanical, 16
  aircraft, 11 tech (between the two), PrereqOrBuildings CNC Machine Shop or Auto Repair Shop, UnitUpgrades
  Replication Mechanic (column 112, later than any Atomic cell; nothing upgrades INTO it, so no live unit is hidden),
  own art define (model of the Auto Electrician, own button). Orbital Assembly Swarm = UNIT_MAGSAIL_WORKER with:
  PrereqTech Swarm Robotics, iCost 4700, iWorkRate 650 (Magsail 500, Swarm Rigger 1000 at column 153), Builds and
  SubCombatTypes restated as they are AFTER the module merge entries of BR GO GX NS OT WI (38 builds), the Magsail's
  asteroid-capture Action removed (its Python stays the Magsail's), own Capture and art define (Magsail model). No
  upgrades either way. The UE plan's Swarm Builders (Earth worker) and MS's Repair Tender were not duplicated.
- Re-homes: Hero's Automaton Theatre -> Automata (LATER by 9 columns at the plan's x 45), Repair Tender ->
  Self-Repairing Machines (column unknown until the plan places it; withdraw if after 155). `rehome_check.py` does
  not know round-11 technologies, so both verdicts are manual.
- Techs with an effect: Automata `bGoodyTech:1` (Classical), Swarm Robotics `iWorkerSpeedModifier:10` (2 of 8).

## 3. Doubts, other batches, coordinator

- **Validator state**: last run `ERRORS: 0  WARNINGS: 14` - all 14 are R11-K1 / "iCost not checked" for the five
  technologies the partial plan does not hold yet (DECISIONS 9: accepted until `TECH_PLAN_R11.final`).
  `USE_TRADITION = False` in `gen_rr.py` (DECISIONS 9: the reviewer turns it on once batch NA has staged
  PROMOTION_HZ_TRADITION_GEAR; with it on, the validator reports one "unknown identifier" until then). The capstone's
  Strategy text already names the tradition.
- **Role scan of the one new upgrade edge, by hand** (the round-8 `role_scan.py` reads round-8 batches only):
  Mobile Machine Shop -> Replication Mechanic: both DefaultUnitAI HEALER with the same three healed unit combats
  (the target heals more); no live unit upgrades into the Mobile Machine Shop, so no live unit is hidden; the shop
  itself is hidden only where the Replication Mechanic can be trained (3D Printing, a printing mill, Helicopters and
  Personal Electronics), as the Auto Electrician is today. Orbital Assembly Swarm: no upgrade edges. Neither unit is
  in `UNITS_PLAN_R11.tsv` (DECISIONS 7.5).
- Elephant Clock: round 7's "who owns what" gives clocks to TK; the Elephant Clock is not in the game and is above all
  an automaton device of al-Jazari's book - kept here; the coordinator may move it.
- Programmable Automata leads to Gas Lighting in the plan (a placement arrow), and the Automata arrow comes from
  Waterwheels; the pedia texts do not claim those links.
- Swarm Robotics Laboratory's gate Robotics Lab / Laboratory: their replacement chains were not checked
  (construction-only gate).
- For other batches: a promotion "Autopilot" (Feedback Control, +1 move for aircraft and ships) for NA / NB; a civic
  "Autonomous Maintenance" (Self-Repairing Machines) for ID; a story "The Writer" (three Automaton Workshops before
  the Industrial era) for EA-EC; a Telerobotics unit (Lunokhod-style rover) belongs to the Guild.
- Not verified a second time because the session's web-search budget ran out: see `_work\factcheck_RR.md`
  (items marked VERIFY).

## 4. Sources (one line per item; "memory" = from my own knowledge, VERIFY in the fact check)

- TECH_HZ_AUTOMATA: Hero of Alexandria, On Automaton-Making (Peri automatopoietikes); Vitruvius, De architectura IX.8
  (Ctesibius' clocks); Philo of Byzantium, Pneumatica (the servant); quote Aristotle, Politics I.4, Jowett (1885).
  memory.
- TECH_HZ_INGENIOUS_DEVICES: Banu Musa, Kitab al-Hiyal (c. 850) and their self-playing instrument treatise;
  al-Jazari (1206), trans. Donald R. Hill (Reidel, 1974); Wikipedia "Ismail al-Jazari" (patron Nasir al-Din Mahmud,
  April 1206, Amid / Diyarbakir; searched 2026-11-28); quote Hill via muslimheritage.com (searched).
- TECH_HZ_PROGRAMMABLE_AUTOMATA: Vaucanson (Flute Player 1738, duck 1739, loom 1745); Wikipedia "Jaquet-Droz
  automata" (1768-1774, 40 characters; searched); Hosokawa Hanzo, Karakuri Zui (1796); quote La Mettrie, Man a
  Machine, Bussey (1912). memory except the searched items.
- TECH_HZ_FEEDBACK_CONTROL: Maxwell, "On Governors", Proc. R. Soc. 16 (1868); Otto Mayr, The Origins of Feedback
  Control (MIT Press, 1970) for Watt 1788 and the mill governor; S. Bennett, A History of Control Engineering
  1800-1930 (Minorsky 1922, Black 1927, Nyquist 1932, Sperry 1914). memory.
- TECH_HZ_NUMERICAL_CONTROL: David F. Noble, Forces of Production (1984) and J. Francis Reintjes, Numerical Control:
  Making a New Technology (1991) for Parsons, Stulen, MIT 1949-52, APT; Unimate 1961 (GM, New Jersey); quote Wiener,
  The Human Use of Human Beings (1950). memory.
- TECH_HZ_MICROELECTROMECHANICAL_SYSTEMS: Petersen, Proc. IEEE 70 (5), 1982 (searched, abstract wording confirmed);
  Nathanson et al., IEEE Trans. Electron Devices 14 (1967); Fan, Tai and Muller, Berkeley micromotor (1988);
  Hornbeck, DMD (1987). memory except Petersen.
- TECH_HZ_SWARM_ROBOTICS: Beni and Wang (1989); Swarm-bots (EU, 2001-2005); Rubenstein, Cornejo and Nagpal, Science
  345 (2014) (searched); Werfel, Petersen and Nagpal, Science 343 (2014) (TERMES); Pyeongchang 2018 drone show.
- TECH_HZ_SELF_REPAIRING_MACHINES: White, Sottos et al., Nature 409 (2001) 794-797 (searched, metadata); NASA Hubble
  servicing missions SM1 1993 - SM4 2009; first life-extension docking 2020 (MEV-1); quote English proverb.
- BUILDING_HZ_AUTOMATON_WORKSHOP: Hero, Pneumatica (temple doors, singing birds); Antikythera mechanism (Freeth et
  al., Nature 2006). memory.
- BUILDING_HZ_DEVICE_MAKERS_WORKSHOP: al-Jazari trans. Hill (1974): sand casting in closed moulds, the double-acting
  pump with a slot-rod. memory.
- BUILDING_HZ_ELEPHANT_CLOCK: al-Jazari trans. Hill; Wikipedia "Elephant clock"; Google Arts and Culture / 1001
  Inventions (half-hour cycle, ball, mahout, scribe; searched).
- BUILDING_HZ_KARAKURI_WORKSHOP: Karakuri Zui (1796); Takeda theatre, Osaka (1662); Tanaka Hisashige's dolls. memory.
- BUILDING_HZ_JAQUET_DROZ_AUTOMATA: Wikipedia "Jaquet-Droz automata", swissinfo.ch, Musee d'art et d'histoire
  Neuchatel (bought 1906; 40 characters; searched).
- BUILDING_HZ_GOVERNOR_WORKS: Mayr (1970); Boulton and Watt governors from 1788. memory.
- BUILDING_HZ_CAPSTONE_GEAR: Institution of Mechanical Engineers history (founded 27 January 1847, Birmingham;
  George Stephenson; London 1877; Birdcage Walk 1899). memory, VERIFY.
- BUILDING_HZ_CNC_MACHINE_SHOP: general history of CNC (Reintjes 1991). memory.
- BUILDING_HZ_SERVOMECHANISMS_LABORATORY: MIT Servomechanisms Laboratory (1940, Gordon S. Brown; Hydro-Tel 1952;
  Whirlwind; renamed Electronic Systems Laboratory 1959): Reintjes (1991). memory, VERIFY.
- BUILDING_HZ_MEMS_FOUNDRY: MEMS processes (sacrificial layers, deep reactive-ion etching, Bosch process patents
  1994-1996). memory.
- BUILDING_HZ_SWARM_ROBOTICS_LABORATORY: generic; the Venice lagoon swarm = EU subCULTron (2015-2019). memory.
- BUILDING_HZ_CONSTRUCTION_SWARM_YARD: NASA Ames ARMADAS, Science Robotics (DOI 10.1126/scirobotics.adi2746),
  256-unit-cell assembly (searched, NASA NTRS).
- BUILDING_HZ_KILOBOT_SWARM: Rubenstein et al. 2014 (searched); Rubenstein, Ahler and Nagpal, ICRA 2012 (the
  14-dollar parts cost; memory).
- BUILDING_HZ_SERVICING_DEPOT: Hubble servicing missions; NASA Robotic Refueling Mission on the ISS (2011). memory.
- UNIT_HZ_MOBILE_MACHINE_SHOP: army.mil, "78,000 and counting - deployed mobile parts facilities grind on" (2008) and
  TACOM articles (October 2003, Camp Arifjan Kuwait, Balad, Bagram; computer-controlled tools; searched).
- UNIT_HZ_ORBITAL_ASSEMBLY_SWARM: extrapolation; NASA ARMADAS as above.
- Great-person names: dates from memory (Wikipedia biographies); none of the twelve is in `names_existing_r11.tsv`.
- Review sources (2026-11-28): page-fetch report `content/r11/research/factfetch/fetch_071_a1b4ed1bf4.md` (18 items) and
  pages fetched by the reviewer (en.wikipedia raw text: History of numerical control, John T. Parsons, Whirlwind I, APT
  (programming language), Gordon S. Brown, Kilobot, Swarm robotics, Karakuri puppet, Centrifugal governor, Institution
  of Mechanical Engineers; ja.wikipedia Karakuri zui (1796, Hosokawa Hanzo)). Details in `_work/review_RR.md`.
