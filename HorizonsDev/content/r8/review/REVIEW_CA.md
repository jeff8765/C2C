ACCEPTED (after fixes, 2026-11-15 10:15) - fixes applied by the reviewer through `staging\CA\_work\gen_ca.py`

# Review of batch CA "the Arena" (round 8) - reviewer r8-rev-threads-1

After the changes: `gen_ca.py` -> 15 buildings (NW 2, REG 9, WW 4), 5 re-homes; `verify_ca.py` -> 0 problems;
`validate_r8.py staging\CA` -> ERRORS 0 WARNINGS 0; `names_r8.py --batch CA` -> 0 clashes. The generator was first
re-run against the final plan.

## Findings

1. FIX (applied) - plan sync: the final plan draws Electronic Games from Guided Weapons and the checker failed. The
   pedia now says Tennis for Two was computed by "a small analog computer, a kind of machine then used to work out the
   flight of shells and Guided Weapons" (true of the 1950s analog computers; no claim about the tree's arrow).
2. FIX (applied) - continuous population gates on wonders whose happiness reaches other cities (round-7 review
   finding 9; `CvCity::checkBuildings` CvCity.cpp 20623-20634 switches the building off, and with it the empire-wide
   `BuildingHappinessChanges`): `BUILDING_HZ_GREAT_BALL_COURT` (5), `BUILDING_HZ_JOCKEY_CLUB` (6) and
   `BUILDING_HZ_TENNIS_FOR_TWO` (10) now use the one-time `ConstructCondition` Greater ATTRIBUTE_POPULATION (helper
   `pop_once`). NOTE: Visconti-Sforza Tarot (6) and the Panathenaic Stadium (10) keep `iPrereqPopulation`.
3. FIX (applied) - re-home texts brought to the final plan's columns: Animal Race Track 55 -> 55, Video Game Arcade
   81 -> 85 (the old text said Electronic Games follows 3D Modelling), Electronic Gaming League 82 -> 85, RoboCup
   102 -> 106; AlphaGo Match 91 -> 90 is earlier. Dependants as the author lists them; all remain proposals.
4. NOTE - quotations checked: RoboCup's objective (robocup.org: "official rules of FIFA" - as staged); Odyssey VI
   (Butler), Johnson in Boswell's Hebrides journal, Defoe's Tour (1724), the FA's 1863 law 10, Shannon 1950,
   Higinbotham as quoted by Brookhaven - sources recorded in `notes_CA.md`, wording as I know it. The Stanford
   tournament date 18 October 1972 matches Wikipedia's Spacewar! page.
5. NOTE - facts spot-checked (Paso de la Amada, El Manati, the 1314 London ban, Su E and 868, Florence 1377,
   Cardano, Newmarket 1622 / 1671, Racing Calendar 1727, Stud Book 1791, FA 26 October 1863, Sorbonne 23 June
   1894, Athens 6 April 1896 and Spyridon Louis, Averoff, Ziller, the Morgan-Bergamo pack's 35 / 26 / 13 cards,
   Sheffield FC 1857, Deep Blue 1997, AlphaGo 2016, RoboCup Nagoya 1997, DARPA 2004 / 2005, SPHERES, Lunabotics
   2010) - consistent with what I know.
6. NOTE - play: capstone (Olympic Congress) pays 4 per city with both buildings (no value 2); no commerce percent on
   an ordinary Earth building; the Regolith Robot Arena's +5 percent production is a space building. The Great Ball
   Court (stone) and the Panathenaic Stadium (marble) keep a continuous `Bonus` gate, as some live buildings do;
   both resources are common - accepted.
7. NOTE - names and subjects: "The Jockey Club" is a living body, but one of long standing (1750) under royal charter
   - kept under DECISIONS_R8 item 2 (the coordinator may rename it like the Olympic Congress). The Great Ball Court
   stands at the same site as the live Chichen Itza wonder but is a different structure and subject (the ball game) -
   accepted. Ownership: board and card games, racecourses, stadiums and the Olympic revival are CA's (guide 4.6;
   themes G02, G19, G20, G70); Athlete slots on three buildings, the Panathenaic Stadium's two free Athletes kept by
   the coordinator.

8. FIX (applied, 2026-11-15, coordinator's order from `OVERLAPS_R8.md`) - `TXT_KEY_BUILDING_HZ_TENNIS_FOR_TWO_PEDIA`
   retold story ZD E06 (the visitors' day, the queue, the three weeks, no patent). Rewritten around the machine and
   its legacy: the analog computer and the oscilloscope's side view, the controllers, the 1959 Moon and Jupiter
   gravity, its dismantling and rediscovery; the visitors' day is one clause without the queue. Within the checker's
   90-160 words;
   `verify_ca.py` 0 problems, `validate_r8.py` 0 / 0 after the regeneration.

`notes_CA.md` predates these changes; this file is the record.
