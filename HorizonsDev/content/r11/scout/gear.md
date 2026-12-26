# Thread `gear` - the Gear (mechanisms and automation)

Scout: `r11-scout-science`, 2026-11-28. Rows: `scout\candidates_r11-scout-science.tsv` (domain `gear`, 12 rows).
Sources and tools as in `net.md`; every row lies after column 30. Kept apart from the Engine (power), the Hour
(clocks) and the Mind (thinking machines).

## What exists (enabled; era, column)

| tech | era | col | what it holds (pedia) |
|---|---|---|---|
| Pulley / Gears | Ancient | 24 / 30 | Antikythera Mechanism on Gears |
| Ancient Machinery / Machinery / Waterwheels | Classical | 36-43 | simple machines; Hero's Automaton Theatre (36) |
| Invention / Clockworks / Clockpunk | Medieval | 51-54 | clocks, Gear Mechanic unit; Clockpunk is a genre tech |
| Replaceable Parts | Renaissance | 67 | interchangeable parts (guns) |
| Steam Power / Jacquard Loom / Machine Tools / Assembly Line | Industrial | 71-74 | Wilkinson's borer; Ford |
| Gyrocompass / Mechanical Computation | Industrial | 79 / 80 | Sperry Gyroscope Works |
| Manufacturing / Robotics | Atomic | 92 / 101 | generic; computer factory automation |
| 3D Printing / Micromechanics | Information | 112 / 118 | RepRap; Micromechanics = composite materials, not MEMS |
| Powered Exoskeleton / Military / Disaster Robots | Information | 118-120 | |
| Automated Robotics / Nanorobotics / Droids / Androids / Personal Robots | Nanotech | 126-134 | |
| Cybernetics / In-Space Assembly | Nanotech | 134 / 135 | Wiener's science of control; Canadarm |
| Smart Dust / Self-Replicating Machines / Swarm Orchestration | Trans-Stellar | 140-153 | MEMS motes; von Neumann; Dyson swarm |

**Searched**: gear, automat, robot, mechan, machin, lathe, cybern, control, servo, feedback, pneumat, hydraul, crane,
tool, assembl, manufact, droid, replicat, swarm, exoskel, precision; names Hero, Ctesibius, Jazari, Vaucanson,
Jaquet-Droz, Lunokhod, Canadarm, Unimate. Missing: self-acting devices, programmable mechanisms before the punched
card, control engineering, programmed machine tools, remote hands, MEMS, soft and swarm robots, self-repair.

## Candidates in historical order

1. **Automata** (Classical, B) - Ctesibius, Philo (c. 250 BCE), Hero's theatre (1st c. CE). from Gears + Plumbing; to
   Machinery.
2. **Ingenious Devices** (Medieval, A) - Banu Musa (c. 850), al-Jazari (1206): crank, camshaft, programmable drum.
   from Machinery + Waterwheels; to Clockworks.
3. **Programmable Automata** (Renaissance, A) - Vaucanson (1737-45), Jaquet-Droz Writer (1774), karakuri. from
   Clockworks + Pendulum Clock; to Jacquard Loom.
4. **Hydraulic Machinery** (Industrial, B) - Bramah (1795), Armstrong (1846-51), London mains (1883), Tower Bridge.
   from Steam Power; to Elevators, Civil Engineering.
5. **Feedback Control** (Industrial, A) - Watt's governor (1788), Maxwell (1868), Minorsky (1922), Black (1927). from
   Steam Power + Calculus; to Robotics, Cybernetics.
6. **Numerical Control** (Atomic, A) - Parsons (1949), MIT (1952), APT, CNC. from Machine Tools + Early Computing; to
   Robotics, 3D Printing. **Also proposed by r11-scout-work (guild).**
7. **Telerobotics** (Atomic, A) - Argonne manipulators (1949), Lunokhod (1970), Canadarm (1981). from Electronics +
   Fission; to Planetary Exploration, Disaster Robots. **Same name in r11-scout-work (guild, Nanotech there).**
8. **Microelectromechanical Systems** (Information, A) - 1967, Petersen (1982), micromirrors (1987), airbag sensors.
   from Semiconductors + Photolithography; to Smart Dust, Nanorobotics.
9. **Lights-Out Factories** (Information, C) - unattended robot plants (2001). from Robotics + Machine Learning; to
   Lunar Manufacturing. Close to Automated Robotics.
10. **Soft Robotics** (Nanotech, B) - McKibben muscle (1950s), octobot (2016), soft exosuits. from Biomaterials +
    Robotics; to Bionics, Androids.
11. **Swarm Robotics** (Nanotech, A) - Swarm-bots (2001-05), Kilobots (2014), TERMES. from Droids + Machine
    Learning; to Swarm Orchestration, Smart Dust.
12. **Self-Repairing Machines** (Transhuman, A) - self-healing polymers (2001), Hubble servicing (1993-2009), satellite
    life extension (2020). from In-Space Assembly + Nanorobotics; to Self-Replicating Machines.

## The thread I would pick (8)

Automata - Ingenious Devices - Programmable Automata - Feedback Control - Numerical Control - Microelectromechanical
Systems - Swarm Robotics - Self-Repairing Machines. Seven eras on "how a machine knows what to do": cams and pegged
drums, programmable cylinders, self-correction, numbers, machines too small to see, machines without a leader,
machines that mend themselves (the step before self-replication, which today has no mechanical parent). If Numerical
Control goes to the guild thread, Telerobotics (Atomic, 1949-81) takes its place here.

**In space:** Telerobotics and Self-Repairing Machines cut orbital-city maintenance (a Servicing Depot: less
maintenance per citizen, repairs ships in orbit); Swarm Robotics builds space improvements faster; MEMS sensor
buildings raise orbital health and production.

## Besides buildings

* **Units:** a robot-worker line without food upkeep - Machinist (CNC, speeds workshops), Rover (telerobot explorer,
  enters dangerous plots), Swarm Builder (works in groups), Repair Tender (heals ships and stations); a Classical
  Mechanikos engineer.
* **Promotions / civics:** Autopilot (+movement) from Feedback Control; Workforce civic "Autonomous Maintenance".
* **Wonders / quests:** al-Jazari's Elephant and Castle Clocks, Jaquet-Droz automata, Tower Bridge, a Unimate Line
  wonder; a quest "the Writer" (three Automaton Cabinets before the Industrial era).

## Doubts

* Numerical Control and Telerobotics collide with `candidates_r11-scout-work.tsv` (guild): the coordinator must give
  each to one thread (my checker reports them as warnings). Lights-Out Factories may be judged a duplicate.
