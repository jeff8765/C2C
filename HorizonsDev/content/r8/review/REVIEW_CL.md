ACCEPTED WITH FIXES (fix applied by the reviewer, 2026-11-15 09:55)

# Review of batch CL "the Lens" (optics) - reviewer r8-rev-threads-2

Read: `gen_cl.py` (table), the generated XML, all technology texts and the wonder / capstone / camera pedias,
`notes_CL.md`, `rehome_CL.tsv`; every building against live buildings of its cost column
(`_work\r8-rev-threads-2\peers_CL.txt`), live ordinary Earth research modifiers by column, every bonus's
`TechCityTrade`, the re-home's dependants. Snapshot before the change: `_work\r8-rev-threads-2\before\CL\`.

Final runs (generated against the plan of 08:50; CL's columns did not move): `gen_cl.py` -> 14 buildings;
`verify_cl.py` -> 0 problems; `validate_r8.py staging\CL` -> ERRORS 0 WARNINGS 0; `names_r8.py --batch CL` -> 0
clashes.

## Findings

1. FIX (applied) - `BUILDING_HZ_LASER_GUIDE_STAR_STATION` (ordinary, column 95) gave +10 percent research. Live
   ordinary Earth buildings give at most +5 (Photonic Backbone 109, Unified Field Institute 111, Healthcare
   Megacomplex 122, Deep Sky Survey Nexus 132) and nothing above +2 before column 106. Now +5 percent and +5 research
   (was +3); summary changed, the strategy text names no number. The Very Large Telescope's +3 per station stays.
2. NOTE - capstone `BUILDING_HZ_CAPSTONE_LENS` "Institute of Theoretical and Applied Optics" (the 1917 founding body,
   DECISIONS 2): no ObsoleteTech, `bNeverCapture`, tradition block before `MapCategoryTypes`, both required buildings
   never obsolete; +4 per city. Exo-Earth Imaging (the Voyage's station 1 technology) lies after it, so the capstone
   is always in reach when the station is.
3. NOTE - space buildings (Nulling Interferometer Array, Biosignature Laboratory): CISLUNAR + SOLAR_SYSTEM,
   `iHurryCostModifier 10000`, house cost; the array's 0.15 research per citizen = +45-68 in a 300-450 city, modest.
   The Biosignature Laboratory's education 5 does nothing in space (no property levels there) - harmless.
4. NOTE - re-home (proposal): Starshade Flotilla (round 6, AO) 114 -> 109 is EARLIER; its only dependant is the AO
   story trigger `EVENTTRIGGER_HZ_AO_ALPHA_CEN_A` (BuildingsRequired), which keeps its own technology gate. Safe.
5. NOTE - bonuses: every input trades before its building's column (Bronze / Silver Wares, Glassware, Brass Wares).
6. NOTE - quotations checked: Seneca NQ I.6.5 (Clarke), Newton Opticks I.i Prop. VIII, Comte (Martineau 1853),
   Feynman 1959 ("you just look at the thing" - CF quotes a different sentence of the same talk; acceptable), Moore
   1965, Jane Taylor 1806, Epicurus to Herodotus (Hicks). "Chester Moore Hall" checked: the spelling Wikipedia uses
   today. Spot-checked: Fraunhofer 1814 / 574 lines, Kirchhoff-Bunsen 1859-60, Lockyer 1868, Ruska-Knoll 1931-33,
   Binnig-Rohrer 1981, Intel 4004 2,300 transistors, Babcock 1953, VLT first light May 1998, 2M1207b 2004, Dorpat
   refractor 1824, Draper catalogue 225,300 stars: correct.
