# Round 11 - the live upgrade graph by role, and its gaps (units planner, 2026-11-28)

Table: `unit_lines_live.tsv` (656 rows: role, line, step, Type, name, tech, column, era, strength, cost, next unit,
its column, the gap, every upgrade target, origin). Read-only; nothing in the game was changed.

## Method

- Loader `_work\live_units.py`: the file order of `tools\build_names_r7.py` (core XML, then the MLF-enabled module
  folders in listed order), the XML parser drops comments, a later entry with the same Type is a sparse merge whose
  LISTS are united with the earlier ones (as `CopyNonDefaultsFromVector`), `bForceOverwrite` replaces. Result: 2,235
  unit Types, 20 dead (disabled tech / TECH_DUMMY), 545 without a tech, 1,670 on live techs - the census numbers.
- Tags as the DLL reads them (`CvUnitInfo.cpp`): `UnitUpgrades` (4192), `SupersedingUnits` (4191, skipped by the
  hiding test), `PrereqTech` (4215) and `TechTypes` (4218); a unit's column = the highest of its techs.
- Generic units only (719): iCost > 0, a live tech, not a culture or culture-region unit, hero or animal.
- Roles (`_work\roles.py`) from Combat + DefaultUnitAI + domain + map category; space = no MAPCATEGORY_EARTH.
  Lines are walked from each root along the lowest-column successor inside the role ("=> joins" marks a line that
  runs into another). Gaps counted from column 25 on (decision 3). Full chains and every 15+ edge:
  `_work\lines_summary.txt`.

## The gaps (columns 25+; "stretch" = columns without any new unit of the role)

| role | live line (column, strength) | gap / end | planned |
|---|---|---|---|
| foot gunpowder | Modern Infantry 92 s50 -> Exoskeleton 118 s90 (Networked 108 is not its target) | 26-37 | UD Body-Armored Infantry |
| airborne | Modern Paratrooper 98 -> Dropship 132 | 34 | UD Tiltrotor Assault |
| marines | none before Marine 89; Modern Marine 101 -> Hi-Tech Marine 118 | role missing 1-88 | UB Epibatai, UC Sea Soldiers + Naval Brigade, UD Expeditionary |
| special forces / snipers | Special Forces / Modern Sniper 96 -> HT Sniper 130 | 34 | UD Combat Controllers, Anti-Materiel Snipers, UE Coilgun Marksmen |
| machine gun | Modern MG 92 -> Unmanned MG 119, ends 119 | 27 | UC Maxim, UD Grenade Launcher Team |
| flame | Ancient Flamethrower 48 -> Flame Pioneers 74; Modern Flamethrower 99 -> Plasmathrower 125 | 26 / 26 | UC Petardiers, UD Thermobaric Rocket Team |
| anti-armour / air defence | Anti-Tank 101 -> Special Inf 124; Mobile SAM 100 -> ACV SAM 119; EMP SAM ends 130 | 23 / 19 | UD Loitering Munition, Point Defence, UE Laser Point-Defence |
| siege | ends 133 (Levitation Artillery), Rocket Art 101 -> NLOS 118 | tail 31 | UD Autoloading Howitzer, UE Coilgun Battery, FEL Battery |
| APC / hovercraft / rotary | Modern APC 101 -> Hi-Tech APC 119; Modern Hovercraft 98 -> 132; helicopters end 132 | 18 / 34 / tail 32 | UD MRAP, Air-Cushion Craft, UE APC, Drone Swarm |
| armour | Stealth Armor 128 / Droid 132 / Lev 133 / Plasma 119 -> Diamondoid 153 | 20-34 | 4 merge-only edges into Dreadnought Armor 144 / Stealth Armor |
| recon | Long-Range Patrol 90 / Motorcycle 79 -> Unmanned Trike 119; ends 128 | 29-40 / tail 36 | UB Khabir, UD Drone Recon Team, UE Smart Dust |
| imperial guard | Ren 61 -> Modern 87 -> Robotic 132 | 26 / 45 | UC Palace Guard, UD Close Protection, Exoskeleton Guard |
| spy | Spy 29 -> Intelligencer 58; Agent 71 -> Special Agent 89 -> Cyber Op 109; ends 140 | 29 / 18 / 20 | UB Frumentarii + Barid, UC Secret Service, UD Case Officers, UE Inspectors |
| law | Patrols 37 -> Guard 53; Police Helicopter 94 -> Police Mech 120; ends 144 | 16 / 26 | UB Vigiles, UD Police Air Support, UE Planetary Constabulary |
| criminal / ruffian | Bandit Rider 30 -> Highwayman 58; Thug 76 -> Street Gang 101; Robber 88 -> Technarchist 142 | 28 / 25 / 54 | UB Reivers, UC Bootleggers, UD Racketeers |
| medic / vet / repair | Ambulance II 90 -> Medevac Dropship 132; Vet 30 -> Field Vet 59 -> Med Vet 76 (ends); Gear Mechanic 52 -> Machinist 73; Astronautic Tech 98 ends | 42 / 29+17 / 21 | UD MASH + FST, UB Hippiatroi + Horse Leeches, UC Vet Surgeons, Millwrights, UD Avionics, UE Nanomedics |
| workers | Worker 19 -> Industrial 75 (only specialists between); Modern 90 -> Robotic 116; Bulldozer 79 -> Clones 126; Earth workers end 134 | 56 / 26 / 47 | UB Corvee, UC Steam Shovel, UD CEV + Tunnel Boring, UE Swarm Builders, Utility Fog, Nanofactory |
| hunters | Market Hunters 72 -> Wildlife Capture 95, ends 95 | 23 / tail 69 | UB Falconers, UC Safari, UD Anti-Poaching |
| thrown / melee | Axeman 30 -> Heavy Axeman 51; Maceman 30 -> Flailman 46; Javelineer 24 -> Skirmisher 40 -> Musketman 61; Arsonist 25 -> Grenadier 64 -> Modern Gren 87 | 16-39 | UB Velites, Korynephoroi, Legionary, Huscarls, Almogavars, Fire-Pot Throwers, UC Rifle Grenadiers |
| early gunpowder / siege | Rocketeer 40 -> Hand Cannon 48; Siege Ram 40 -> Bombard 57; rocket class 48-89 empty | 17 / 41 | UB Fire Lancers, Thunderclap Trebuchet, UC Rocket Troop |
| navy | Battleship 94 -> Fusion BB 144 (50); Modern Carrier 98 -> Fusion Carrier 140 (42); LST 92 -> Fusion Transport 124 (32); Nuclear Sub 100 -> Fusion Sub 128; Torpedo Boat 74 -> Stealth Destroyer 106; Outrigger 14 -> Longship 47; Privateer 61 -> Assault Ship 88; naval support ends 92, explorers end 72, destroyers / subs / transports end 120-128 | | UR 20 ships |
| air | Stealth Bomber 108 -> Orbital Bomber 133; Stealth Fighter 106 -> Hypersonic 125; missiles end 119; air recon ends 108; UAV 108 no upgrade; bombers end 142 | | UR 12 aircraft / missiles |
| space | five body garrisons (Lunar 126 ... Titan 142) never upgrade; Cislunar Infantry 125 -> Swarm Guardian 155; Invasion Force 129 -> Patrol Corvette 146; Orbital Surveyor 141 -> Recon Probe 157 | | UE Habitat Defence Corps, Station Defence, Space Guard Cutter, Vacuum Assault, Outer-Planet Ship |

Lines that end early by design and stay so: melee (67) and archers (87) run into the gun line, mounted (88) into
armour and helicopters, nukes have no upgrades. Not touched: settlers, traders, missionaries, entertainers' troupes
(QP), great people. Dense, with no gap worth a unit: Classical-Renaissance mounted (50 generic units in those three
eras) and Classical / Renaissance siege (21).
