ACCEPTED WITH FIXES (fixes applied by the reviewer, 2026-11-15 09:10)

# Review of batch CV "the Wing" (flight) - reviewer r8-rev-threads-2

Read: `gen_cv.py` (the whole table), the generated XML, `notes_CV.md`, `techs_CV.tsv`, `rehome_CV.tsv`; every
building against the live buildings of its cost column (`_work\r8-rev-threads-2\peers_CV.txt`), every bonus's
`TechCityTrade` (`bonus_check.py`), the four re-homes' dependants in the live XML. Snapshot before any change:
`_work\r8-rev-threads-2\before\CV\`.

Final runs (after the plan of 08:50 and my change): `gen_cv.py` -> 14 buildings; `verify_cv.py` -> 0 problems;
`validate_r8.py staging\CV` -> ERRORS 0 WARNINGS 0; `names_r8.py --batch CV` -> 0 clashes.

## Findings

1. FIX (applied) - plan sync. The final plan moved Aerodynamics to the Renaissance (cost column 70 -> 60) and Kites
   48 -> 42. Re-running the generator re-priced Wind Tunnel and Gliding Club 870 -> 580, Lilienthal's Flying Hill
   5220 -> 3480, Kite Maker's Workshop 368 -> 300. No text names an era or an arrow source, so no text changed.
2. FIX (applied) - `BUILDING_HZ_TEMPELHOF_AIRPORT` keeps 20 percent food (`iFoodKept`) behind a continuous
   `iPrereqPopulation 12`: a starving city below 12 would switch it off. Replaced by the one-time gate the pack uses
   (`ConstructCondition` Greater ATTRIBUTE_POPULATION 11 = size 12 while it is built; round-7 review finding 9).
3. NOTE - Gliding Club now arrives in the Renaissance (Aerodynamics moved): its +2 experience for aircraft does
   nothing until Flight. Harmless; the club pays its way with happiness, culture and tourism (Tattoo Parlor at the
   same column: +1 happy, +3 culture, +1 gold, -1 health).
4. NOTE - Kite Maker's Workshop: of its three alternative inputs, Paper trades only from TECH_PAPER (column 46 > 42);
   Silk Fibers (26) and Cloth (3) work at once, so the OR list is always satisfiable.
5. NOTE - capstone `BUILDING_HZ_CAPSTONE_WING`: no ObsoleteTech, `bNeverCapture`, tradition block immediately before
   `MapCategoryTypes`, both required buildings never obsolete; +2 research per Wind Tunnel and +2 gold per Control
   Tower = 4 per city, inside what round 7 kept (3-6). Voyage station 1 can use it in any later era.
6. NOTE - space buildings (Orbital Propellant Depot, Robotic Assembly Bay, Canadarm, Cycler Taxi Port): map categories
   as OH / OW write them (CISLUNAR, or CISLUNAR + SOLAR_SYSTEM), `iHurryCostModifier 10000`, house cost. Per-citizen
   effects in a 300-450 city: Canadarm +60-90 production (not multiplied by modifiers), Taxi Port +30-45 gold - far
   below the habitat district lines (+1 to +6 per citizen) and live cislunar peers (Biofactory +50 production
   +200 gold). Modest, as rule 8 asks.
7. NOTE - re-homes (proposals; the round-8 tool decides): The Aldrin Cyclers (108 -> 112, LATER) and the Mars Cycler
   (111 -> 112, LATER; Cycler Orbits itself requires Planetary Trade) are named by no other live building, unit or
   Python file - nothing is stranded. The Mars Cycler is defined twice (core `zEarthBuildings` and P2K with
   `bForceOverwrite`): the apply tool must move the P2K entry (the one that wins). Cycler Berth (126 -> 112) and
   Cislunar Truss Yards (113 -> 109) move EARLIER; OP's building that lists the Truss Yards in an OR list only gains.
8. NOTE - quotations: Cayley (On Aerial Navigation, 1809), the Chicago Convention preamble, the Federal Aviation Act
   long title, Nixon (5 January 1972), Reagan (State of the Union 1984), Tsiolkovsky (his Kaluga epitaph), Mozi 49
   (Gongshu Zi's wooden bird) - all genuine and correctly attributed. Spot-checked dates (Pequet 1911, AT and T
   25 August 1919, Grand Canyon collision 1956, Tempelhof's Easter Parade 1,383 flights, Canadarm STS-2, Zarya
   20 November 1998, Falcon 9 21 December 2015, Lilienthal 9 August 1896): correct.
9. NOTE - names: Croydon and Tempelhof are closed historical airports; "Royal Aeronautical Society" is a royal
   society of long standing (DECISIONS 2); "Canadarm" decided by the coordinator.
