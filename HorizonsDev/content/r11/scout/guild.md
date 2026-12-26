# Domain `guild` - the Guild (crafts and the organisation of work)

Scout: `r11-scout-work`, 2026-11-28. Rows: `scout\candidates_r11-scout-work.tsv` (domain `guild`, 12 rows). Grid: the LIVE
tech files (core + `Horizons_TX`) joined with `research\save_techs.tsv` (columns as the game has them). Cut-off used:
"nothing before column 30"; decision 3 (column 24) re-read at the end - every candidate of all six domains sits at
column 31 or later and no re-home touches a technology at column 24 or earlier, so nothing moved.

## What exists (enabled; column)

| tech | era | col | what it holds (work content) |
|---|---|---|---|
| Specialization | Ancient | 29 | Work Ethic tradition, Specialized civic |
| Guilds / Spinning Wheel (r7) | Medieval | 49-50 | Guild Hall, Apprentice Workshop, civics Guilds / Apprenticeship; Clothier's House |
| Replaceable Parts / Industrial Lifestyle | Ren.-Ind. | 67-70 | Cottage Industry, Textile Mill; gateway pedia names "the factory system" |
| Jacquard Loom (r7) / Machine Tools / Assembly Line | Industrial | 72-74 | Maudslay's Workshop, Machinist, Factory + 40 product factories |
| Marxism / Labor Unions / Management | Industrial | 75-79 | Labor Union, Welfare Office, Crime (Child Labor); Business School |
| Industrialism / Manufacturing / Robotics | Atomic | 86-101 | Union Hiring Hall, Manufacturing Plant, Robotics Lab |
| Disaster / Automated / Personal Robots, Androids | Info-Nano | 120-134 | Lights Out Manufacturing, Autonomous Station Crew |
| (civics) | | | Universal Basic Income (Distributed Ledgers 111), Post-Scarcity (Utopia Destiny 139), Remote Work |

**Searched**: guild, craft, apprentice, artisan, factor, industr, union, labo(u)r, worker, manag, taylor, assembly,
automat, robot, safety, putting, cottage, manufact, workshop, income, wage, welfare, insur, numeric, teleop, remote.

## Candidates in historical order

1. **Collegia** (Classical, A) - Roman collegia and Indian shreni, the classical craft associations that the medieval
   guilds re-founded. from Specialization (+Currency); to Guilds.
2. **Arsenal Production** (Medieval, B) - the Venetian Arsenal (from 1104) built galleys from stored standard parts;
   to Naval Cannon, Replaceable Parts. The Venetian Arsenal WW can move here from Gunpowder.
3. **Putting-Out System** (Renaissance, A) - merchant-organised home industry (Florence, Flanders, West Country,
   Lyon silk): proto-industrialisation. from Spinning Wheel (+Banking); to Jacquard Loom, Industrial Lifestyle.
4. **Factory System** (Renaissance, A) - Derby silk mill 1721, Soho 1766, Cromford 1771, New Lanark 1786. from
   Replaceable Parts (+Waterwheels); to Assembly Line, Labor Unions.
5. **Factory Acts** (Industrial, B) - the 1833 Act, inspectors, factory schools; Chadwick links it to sanitation.
   from Emancipation (+Statistics); to Modern Sanitation, Compulsory Education.
6. **Scientific Management** (Industrial, A) - Taylor (1880s-1911), the Gilbreths, Gastev's institute (1920). from
   Machine Tools (+Statistics); to Management, Industrialism.
7. **Social Insurance** (Industrial, C) - Bismarck 1883-89, National Insurance 1911, Social Security 1935. from
   Labor Unions (+Statistics); to Modern Health Care, Human Rights.
8. **Occupational Safety** (Atomic, B) - Ramazzini 1700, ILO 1919, Alice Hamilton, the radium dial painters and the
   1941 radium limit. from Labor Unions (+International Organizations); to Nuclear Power, Modern Health Care.
9. **Numerical Control** (Atomic, A) - Parsons and MIT 1952, APT, the road to Unimate (1961) and CAD/CAM. from Early
   Computing (+Machine Tools); to Robotics, 3D Modelling.
10. **Collaborative Robots** (Information, C) - Colgate and Peshkin's cobots (1996), Robonaut 2 on the ISS (2011).
    from Robotics; to Powered Exoskeleton, Personal Robots.
11. **Telerobotics** (Nanotech, A) - Lunokhod from Simferopol (1970), Kontur-2 (2015), crews tele-operating lunar
    machines. from Disaster Robots (+Lunar Bases); to Lunar Manufacturing, In-Space Assembly.
12. **Basic Income** (Nanotech, B) - Paine 1797, Alaska dividend 1982, Finland 2017-18: work after automation. from
    Automated Robotics; to Utopia Destiny, Knowledge Mercantilism.

## The thread I would pick (8)

Collegia - Arsenal Production - Putting-Out System - Factory System - Scientific Management - Occupational Safety -
Numerical Control - Telerobotics (Basic Income as the 9th, to end on "what work becomes"). Six eras. Why: the tree
jumps from Specialization (29) to Guilds (49) and then to machine techs; the *institutions* of work - association,
state works, merchant home industry, mill, stopwatch, safety law, programmable machine - are missing, and each has a
mandatory `to` in the core tree.

**In space:** Telerobotics is the payoff - an orbital megacity of 300+ citizens runs lunar mines, asteroid works and
truss yards through tele-operated crews (Teleoperation Centre: production from worked space tiles; Telerobotic Work
Crew: builds space improvements without risking colonists). Basic Income gives such a city happiness per citizen
where automation buildings stand; Occupational Safety's clinic doubles as radiation medicine for habitat crews.

## Besides buildings

* **Units / promotions**: Fabri Fire Brigade (collegia as firemen), Arsenalotti (guard and fire crew), Mill Hands and
  Factory Inspector (specialist-like), Telerobotic Work Crew (space worker); workers' line "Hard Hat".
* **Civics** (Workforce): Putting-Out (production from cottages, less happiness), Factory Discipline; Social
  Insurance (Welfare: health per city, upkeep); Basic Income can take the existing civic.
* **Event / project**: "Ten Hours Movement" chain (unhappiness until Factory Acts); project "International Labour
  Conference" (Geneva 1919) at Occupational Safety.

## Doubts

* **Cross-scout duplicates** (same Type found independently): `TECH_HZ_NUMERICAL_CONTROL` and `TECH_HZ_TELEROBOTICS`
  are also in `candidates_r11-scout-science.tsv` (domain `gear`; their Telerobotics is Atomic, manipulators ->
  Planetary Exploration; mine is the Nanotech space-work step). Social Insurance overlaps `TECH_HZ_WELFARE_STATE`
  (scout-life, domain `alms`, same `to`s). The coordinator keeps one of each.
* **Factory System** era: 1721-1786 fits the Renaissance end (Atmospheric Engine 66; Industrial is full). Arsenal
  Production touches Harbor (shipyards). Cobots -> Personal Robots is not compelling (C). Lean production dropped.
