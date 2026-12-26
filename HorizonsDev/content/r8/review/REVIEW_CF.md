ACCEPTED WITH FIXES (fixes applied by the reviewer, 2026-11-15 09:25)

# Review of batch CF "the Flask" (chemistry) - reviewer r8-rev-threads-2

Read: `gen_cf.py` (table), the generated XML and texts (all 7 technologies, all 15 buildings), `notes_CF.md`,
`rehome_CF.tsv`; every building against four live buildings of its cost column (`_work\r8-rev-threads-2\peers_CF.txt`),
every bonus's `TechCityTrade` (`bonus_check.py`), the re-homes' dependants in the live XML, the engine's bonus gate
(`CvCity::getNumBonuses`, CvCity.cpp 13163: a bonus counts 0 before its TechCityTrade). Snapshot before any change:
`_work\r8-rev-threads-2\before\CF\`.

Final runs: `gen_cf.py` -> 15 buildings; `verify_cf.py` -> 0 problems; `validate_r8.py staging\CF` -> ERRORS 0
WARNINGS 0; `names_r8.py --batch CF` -> 0 clashes.

## Findings

1. FIX (applied) - plan sync. The final plan moved Petrochemicals to the Industrial era (column 85 -> 70, now
   Oil Drilling -> Petrochemicals -> Plastics), Mineral Acids 48 -> 49, Periodic Law 69 -> 70. Re-run re-priced Aqua
   Fortis Works 368 -> 380, Radiochemistry Laboratory 830 -> 870, Chemical Society 1660 -> 1740, Steam Cracker
   1685 -> 870, Jurong Island 10110 -> 5220.
2. FIX (applied) - `TECH_HZ_PETROCHEMICALS` pedia and strategy still said it "leads to 3D Printing" (the checker
   passed only because "Plastics made in this way" contains the word). Now: "...made the mass production of
   Plastics possible" / "it leads to Plastics".
3. FIX (applied) - `BUILDING_HZ_STEAM_CRACKER` gives BONUS_PLASTIC, which trades from TECH_PLASTICS (column 74): after
   the era move it does nothing until the very next technology. Kept (Plastic is the one output that matters: 29 live
   buildings need it, no Earth producer before column 102 except the auto-built provider; Synthetic Rubber, the
   alternative that trades at 66, has 3 users). Its strategy text and the tech's strategy now say "once Plastics is
   known"; `verify_cf.py` accepts exactly this pair with a comment pointing here.
4. FIX (applied) - `TECH_HZ_MINERAL_ACIDS` pedia: "The furnaces and distilling skill of Crucible Steel and
   Distillation made the acids" named the old arrow source and claimed a link to crucible steel that is not history
   (DECISIONS 6). Now "The distilling skill of the alchemists made the acids ...".
5. FIX (applied) - `BUILDING_HZ_PNEUMATIC_INSTITUTION` (health +3, disease -10) had a continuous `iPrereqPopulation 6`:
   one-time gate instead (`ConstructCondition` Greater ATTRIBUTE_POPULATION 5; round-7 finding 9).
6. FIX (applied) - `BUILDING_HZ_RADIOCHEMISTRY_LABORATORY` (ordinary, column 70) gave +5 percent research; no live
   ordinary Earth building between columns 35 and 105 gives more than +1 (the round-7 rule, finding 2, applied to the
   Research Seminar at 62). Now +1 percent and +6 research (was +4). The Molecular Shuttle Laboratory keeps its
   +5 percent: at column 107 live ordinary buildings give the same (Photonic Backbone 109, Unified Field Institute 111).
7. NOTE - capstone `BUILDING_HZ_CAPSTONE_FLASK` "Chemical Society" (the historical London society, 1841-1980):
   no ObsoleteTech, `bNeverCapture`, tradition block before `MapCategoryTypes`, nothing in the thread obsoletes. Per
   city +6 (Aqua Fortis 1+1, Alkali 1+1, Radiochemistry +2) - the top of what round 7 kept; the Alkali Inspectorate adds
   +1 gold per Alkali Works. Accepted.
8. NOTE - Jurong Island (built 1995-2009) now stands on an Industrial technology; column 70 already holds Disneyland
   (1955) and Chilehaus (1924), so accepted.
9. NOTE - re-homes: Perfume Maker 36 -> 31 (earlier, safe). Periodic Table of Elements 56 -> 70 (LATER by 14): no live
   building, unit or Python file names it - nothing is stranded; it keeps its live cost 2970. Two strategy texts assume
   both re-homes ("the Perfume Maker now comes with it", "the Periodic Table of Elements now waits for it"): if the
   round-8 tool rejects one, its sentence must go.
10. NOTE - quotations checked: Proverbs 27:9 (KJV), Agricola De Re Metallica X (Hoover), the Alkali Act 1863 long
   title, Davy 1800 on nitrous oxide, Mendeleev's first statement of the law (Faraday Lecture 1889), Burton's patent
   title (decided), Feynman 1959. Spot-checked facts (Roebuck 1746, Leblanc 1791, Priestley August 1774, Lavoisier
   8 May 1794, Mendeleev 6 March 1869, gallium 1875 / germanium 1886, Hahn-Strassmann December 1938, Fawcett and Gibson
   1933, Nobel 2016): correct.
11. NOTE - space buildings (Mechanosynthesis Bay CISLUNAR + SOLAR_SYSTEM, Light-Driven Motor Works all seven space
   categories): flat yields only, `iHurryCostModifier 10000`, house cost; modest beside live peers.
