ACCEPTED WITH FIXES (fixes applied by the reviewer, 2026-11-15 09:45; overlap cut 10:05)

# Review of batch CM "the Mine" (mining and geology) - reviewer r8-rev-threads-2

Read: `gen_cm.py` (table), the generated XML, the technology texts and the wonder / capstone pedias, `notes_CM.md`,
`rehome_CM.tsv`; every building against live buildings of its cost column (`_work\r8-rev-threads-2\peers_CM.txt`),
live never-obsolete production modifiers at columns 55-90, every bonus's `TechCityTrade`, the re-homes' dependants
in the live XML and Python, `CvCity::processBuilding` (CvCity.cpp 5121: a building's `BuildingProductionModifiers`
act on its own city). Snapshot before any change: `_work\r8-rev-threads-2\before\CM\`.

Final runs: `gen_cm.py` -> 14 buildings; `verify_cm.py` -> 0 problems; `validate_r8.py staging\CM` -> ERRORS 0
WARNINGS 0; `names_r8.py --batch CM` -> 0 clashes.

## Findings

1. FIX (applied) - plan sync: no cost changed (the final plan kept CM's columns), but Oil Drilling now leads to
   Petrochemicals and Open-Pit Mining, no longer to Plastics. `TECH_HZ_OIL_DRILLING` pedia ends "...the raw material
   of Petrochemicals." and its strategy "Petrochemicals and Open-Pit Mining follow." The pedia still claims no link to
   its arrow source Motorsports (DECISIONS list: correct as written).
2. FIX (applied) - `BUILDING_HZ_SWARM_FEEDSTOCK_YARD` (coordinator's question): `GlobalBuildingProductionModifiers`
   +10 percent on Swarm Collector Stations per yard, with no cap, on an ORDINARY building that any deep-space colony in
   the inner system may build (TERRAIN_INNER_SOLAR_SYSTEM covers near-Earth and belt space). Ten yards = +100 percent
   on a 15,000-hammer building that pays +2,000 research and counts for the Dyson victory; no live or round-7 ordinary
   building has an empire-wide effect, and live wonders give +10 (Mir, Skylab). Now `BuildingProductionModifiers`
   +25 percent for the Swarm Collector Station of its own city (bounded; the yard and the collector both need an
   inner-system colony). Summary, pedia's last sentence, strategy, hint and the Mercury Disassembly strategy rewritten
   to match.
3. FIX (applied) - never-obsolete production percent: `BUILDING_HZ_FLOTATION_MILL` +10 -> +5 and
   `BUILDING_HZ_PIPELINE_PUMPING_STATION` +10 (while the city has Oil) -> +5. Round 7 brought every such side
   building to 5 (Coke Ovens, Dynamo Works, Factory Time Clock, Mica, Inland Dry Port, Radio Time Station); with the
   Drainage Adit's 5 a mining town would otherwise gain +25 percent that never obsoletes. Summaries changed; the
   strategy texts name no number.
4. NOTE - `BUILDING_HZ_AMALGAMATION_PATIO` needing Silver Ore AND Cinnabar Ore (coordinator's question): accepted.
   Both are trade-network bonuses (not vicinity), the game has no other mercury bonus, the patio process is
   impossible without mercury, and nothing else depends on the patio except the Valenciana Mine wonder, for which a
   double resource gate is normal.
5. NOTE - Mercury Disassembly text (coordinator's question): the quotation is Dyson's own paper (Science 131, 1960);
   the 800-years figure and the disassembly of a Jupiter are Dyson's; Armstrong and Sandberg (Acta Astronautica 2013)
   is the primary paper of the Mercury plan, and "a task measured in decades" is a safe reading of it; Mercury's data
   are standard. Accepted.
6. NOTE - re-homes, all LATER: Oil Derrick 65 -> 70 and Mint of Potosi 52 -> 53 pass the acceptance rule of
   DECISIONS_R8 (09:10); the Deep Sea Mine (+11, not a World Wonder) is REFUSED by it and stays on Unmanned Naval
   Vehicles - no CM text says it moves (the Nodule Processing Plant only needs one; 89 lies before 98). No
   live building, unit, event or Python file names any of them; the Deep Sea Mine's replacement (Ocean Administration,
   115) and obsolescence (125) stay after 98, the Derrick's replacement and obsolescence after 70. Nothing stranded.
7. NOTE - capstone `BUILDING_HZ_CAPSTONE_MINE` "Royal School of Mines": rules of guide 4.3 met (no ObsoleteTech,
   `bNeverCapture`, tradition block before `MapCategoryTypes`, Drainage Adit and Flotation Mill never obsolete);
   +4 per city through its two buildings. Space buildings: SOLAR_SYSTEM with Mercury / near-Sun terrain and the
   deep-space colony core, `iHurryCostModifier 10000`, flat yields only.
8. NOTE - spot-checked: Drake 27 August 1859 at 69.5 feet, Spindletop 1901, Van Sykle's Pithole pipeline 1865
   (spelling as Wikipedia), Jackling / Bingham 1906, Broken Hill flotation 1905, Cullinan split 1908, Valenciana
   1760-1768 and UNESCO 1988, Upper Harz figures, Royal School of Mines 1851 / 1863 / 1907. Quotations (Diodorus III.12,
   Agricola VI, Cervantes II.71, Marco Polo I.3, Hoover 1909, UNCLOS art. 136, Dyson 1960) are genuine.
9. FIX (applied, 10:05) - story overlap (`OVERLAPS_R8.md`, story ZE `E05_DRAKES_FOLLY`):
   `TXT_KEY_BUILDING_HZ_DRAKE_WELL_PEDIA` no longer tells the "Colonel" title, the salt driller and the drive pipe,
   the date and depth of the strike, or Drake's ruin and annuity. It now tells the well itself: the 1855 report on
   rock oil as lamp oil, the Seneca Oil Company of 1858, drilling with a steam engine under a derrick, oil in August
   1859 (one clause), twelve to twenty barrels a day, the Oil Creek rush, the museum with its replica and the
   landmark (152 words; the checker's 90-160 holds). The Oil Drilling tech pedia's clause on Drake stays.
