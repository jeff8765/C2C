Proofs for C2C_Sol.py revision 4 (Ice Age option): see ..\CHANGES.md and results\SUMMARY.md.
New here: prove_v4.py, summarize.py, preview.py, run4_py3.py, jobs_dt.txt, jobs_nodt.txt, out4_*, rt_case.py,
rt_check.py, rt_case_data.py, rt_answers_*.txt, run_rt.ps1, stubdata_dt.py, diff_v3_v4.txt; civstub.py and driver.py
carry small marked additions (revision 4 harness). The revision-3 text follows.

Proofs for C2C_Sol.py revision 3
================================

Revision 3 changes only afterGeneration (two guarded HzAtlas calls) and the header comment: diff_v2_v3.txt.
This folder holds the revision-2 harness (unchanged copies of civstub.py, driver.py, host3.py, run_py3.py,
run_py24.ps1, compare_runs.py, stubdata.py, apidata.py, jobs_cross.txt, mgu_copy/) and the revision-3 result:
compare_v2_v3.txt - the 34 jobs of jobs_cross.txt run on revision 3 (in a scratch copy: run_py24.ps1 refuses paths
with an apostrophe) compared with revision 2's stored output (..\..\v2\proofs\out_cross_py3.txt / out_cross_py24.txt).
The emulator's NaturalWonders is a stub that places nothing, so these runs show that revision 3 makes exactly the same
map as revision 2 whenever the deferred Earth placement does not apply (HzAtlas absent, or importable but the natural-
wonder pass not patched). The Earth placement after the climate fix is tested in
HorizonsDev\staging\AY\_work\py_check (stub_test_ay.py section 14). Revision 2's own proofs and results are in
..\..\v2\proofs and still apply to everything but afterGeneration.

The revision-2 text follows.

Proofs for C2C_Sol.py revision 2  (everything here is offline; nothing in the mod or game folders is written)
==============================================================================================================

How the script was run without the game
---------------------------------------
civstub.py     A small emulator of the engine as a map script sees it, written in the common subset of
               Python 2.4 and Python 3.  The parts that matter are ports of the DLL source of the installed
               build (c2c_src/at_2024_09): random numbers, fractals, setPlotTypes, generateTerrain, the DLL's
               default river and lake passes, setPlotType / setTerrainType / setFeatureType / canHaveFeature,
               river crossings, areas, lakes, latitude, startingPlotRange, and CyMap.sPlot's single shared plot.
               The Python-visible classes are strict: a method exists only if the DLL source binds it for that
               class with the same number of arguments (checked against apidata.py at load), enum parameters
               must be enums, ints must be ints, CyRandom.get refuses what does not fit a uint16, an
               uninitialised fractal raises instead of crashing.
               NOT emulated: bonuses, goody huts, start normalisation, graphics, and the AI's found values
               (a simple stand-in keeps the DLL's distance penalty between capitals; see found_value()).
driver.py      Runs the engine's map-generation sequence on the script and writes what came out
               (counts per zone, body, terrain and feature; every "check." line must be 0).
mgu_copy/      Byte-identical copy of the mod's Assets/Python/CvMapGeneratorUtil.py (sha256 b615e40e...8738),
               executed unmodified - the script's Earth terrain, features and placeC2CBonuses() are the real ones.
run_py24.ps1   Host 1: the game's own python24.dll (Python 2.4.1, 32-bit), loaded read-only into PowerShell.
run_py3.py     Host 2: Python 3 (host3.py compiles "/" with Python 2 meaning and converts the Python 2 syntax of
               CvMapGeneratorUtil.py with lib2to3; the map script itself is run as written).
compare_runs.py  Both hosts must produce byte-identical result files for the same jobs.
stubdata.py    XML facts of the INSTALLED mod (terrains, features, bonuses, world sizes, climates, sea levels,
               defines), made by gen_stubdata.py.  stubdata_upstream.py: the same with stock C2C bonus latitudes.
apidata.py     What the DLL source exposes to Python (1,874 methods, 168 enums), made by gen_api.py.

Results
-------
layout_report.txt        Geometry of all 8 world sizes x 3 Earth options, checked with independent arithmetic:
                         every body complete (not clipped, not overlapped), at least one free plot between any
                         two bodies and between a body and the edge, every body inside its own zone, rings
                         closed, small-moon seats, Titan's work area and seas, Mars' caps, start zone.
layout_tables.json       The same numbers, machine readable.
layout_<size>_opt<n>.txt Pictures of the layout (no random content).
out_cross_py24.txt       34 maps generated inside python24.dll: all sizes x all Earth options, plus other
out_cross_py3.txt        climates, sea levels, worst-case start placement.  compare_cross.txt: identical.
stats_report.txt         340 more maps under Python 3 (out_seeds_part1..4.txt: 10 seeds for every size and option
                         with varying climate and sea level, 100 seeds of Standard; every fifth map with all
                         found values zero): minimum and maximum of everything promised.
api_calls.txt            Every engine call the script makes, where the DLL source binds it, argument counts,
                         and whether the name is in the installed DLL.
py24_syntax.txt          Static screen for constructs newer than Python 2.4.
earth_shapes.txt         How Earth's land falls into continents over 20 seeds, with thumbnails.
summary_tables.txt       All per-world-size tables in one place (zones, bodies, terrains, features, rivers, starts).
map_standard_seed1.txt   Pictures of two complete maps as generated inside python24.dll.
map_duel_seed1.txt
v1_under_stub.txt        The original script through the same emulator: stops at the uninitialised fractal.
latitude_upstream.txt    The same script against stock C2C latitude limits (poles at 90).

Re-running
----------
python gen_stubdata.py ; python gen_api.py
python layout_report.py ; python api_report.py
python run_py3.py jobs_cross.txt out_cross_py3.txt
%WINDIR%\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File run_py24.ps1 -Jobs jobs_cross.txt -Out out_cross_py24.txt
python compare_runs.py out_cross_py24.txt out_cross_py3.txt
sh run_seeds.sh ; python stats.py out_seeds_part1.txt out_seeds_part2.txt out_seeds_part3.txt out_seeds_part4.txt
python summary_tables.py

Known limits of the emulation worth knowing when reading the numbers
--------------------------------------------------------------------
* "info.earthFeatureVsFinalTerrain" lines: the shared generator places Earth's water features before
  placeC2CBonuses turns the water into its climate variants, so a few kelp end up on tropical coast and a
  few sea grass on polar coast. That happens on every C2C script built on CvMapGeneratorUtil and is not
  touched here.
* jobs_lat.txt run with stubdata_upstream.py produced latitude_upstream.txt.
