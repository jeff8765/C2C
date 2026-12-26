# -*- coding: utf-8 -*-
"""One-off corrections to notes_PD.md after the pack was installed (run from _work\review): python fix_notes.py"""
import io, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'notes_PD.md')
s = io.open(p, encoding='utf-8').read()
n = [0]


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
    n[0] += 1


rep("""Author: author-PD. State: revision 3 (2026-11-10, built 22:5x). Nothing was run in the game; every statement was read in the
mod's XML, in the map script that ships, or in the DLL source, and is re-read by a checker that can be re-run at any time.""",
    """Author: author-PD. State: revision 3, built 2026-11-10 22:51 and installed into the mod by the coordinator a few minutes
later (the three installed files are byte-identical to the ones here). Nothing was run in the game; every statement was read
in the mod's XML, in the map script that ships, or in the DLL source, and is re-read by a checker that can be re-run at any
time.""")
rep("""| `_work\\pd_check.py` | re-verifies links, markup, word counts and about 250 groups of facts against the live XML, the map script and the DLL source |""",
    """| `_work\\pd_check.py` | re-verifies links, markup and word counts and re-reads every quoted fact from the live XML, the map script and the DLL source (2,568 assertions) |""")
rep("""    python pd_check.py      (last run: assertions passed: 2568   FAILED: 0; 256 links)""",
    """    python pd_check.py      (last run, against the mod with the pack installed: assertions passed: 2568   FAILED: 0; 256 links)""")
rep("""from Duel to Gigantic for the Coordinator). The statement becomes true when `tools\\integrate.py install` adds
   `bForceNoPrereqScaling` to BUILDING_DYSON_SWARM_COORDINATOR and BUILDING_SOLAR_DYSON_SPHERE (`SCALING_FIXES`). The checker
   accepts either the tag in the XML or that entry in `integrate.py`.""",
    """from Duel to Gigantic for the Coordinator) in the XML as it was before the pack. `tools\\integrate.py install` adds
   `bForceNoPrereqScaling` to BUILDING_DYSON_SWARM_COORDINATOR and BUILDING_SOLAR_DYSON_SPHERE (`SCALING_FIXES`); the tag is in
   the installed XML now, and an uninstall removes it again (and the guide with it). The checker accepts either the tag in
   the XML or that entry in `integrate.py`.""")
rep("""`final\\PrivateMaps\\C2C_Sol.py` (byte-identical to `mapfix\\v2\\C2C_Sol.py` of 22:23). The script installed in the mod today
   is the older, defective one. If a different script ships, those texts must be rewritten.""",
    """`final\\PrivateMaps\\C2C_Sol.py` (byte-identical to `mapfix\\v2\\C2C_Sol.py` of 22:23 and to the script now installed in
   `PrivateMaps`). If that script is changed or replaced, those texts must be re-checked.""")
rep("""- No food, no production: P2K-T, `Yields` of all 34 space terrains the map script uses are 0 food and 0 production.""",
    """- No food, no production: P2K-T, `Yields` of all 37 space terrains the map script names are 0 food and 0 production.""")
rep("""`TechYieldChanges`, `TechHappinessChanges` and `TechHealthChanges`. Gold: Lunar Base -1000, the others -10 to -50, Deep
  Space none ("most cores"). Martian core `iHealth` -30. More than 40 live buildings require a core in the city.""",
    """`TechYieldChanges`, `TechHappinessChanges` and `TechHealthChanges`. Gold: Lunar Base -1000, Martian and Venus -50,
  Cislunar -20, Titan Base -10, Deep Space none ("most cores"). Martian core `iHealth` -30. 114 live buildings require a
  core in the city.""")
rep("""- Hurry: `iHurryCostModifier` 10000 on more than 95 percent of buildable space-only buildings and on all six settlers;
  ordinary Earth buildings carry 0 or 100, so the ratio is 101 or 50.5 ("dozens of times ... up to a hundred").""",
    """- Hurry: `iHurryCostModifier` 10000 on 652 of the 666 buildable space-only buildings (pack installed) and on all six
  settlers; most Earth buildings carry 100 or nothing, so the ratio is 50.5 or 101 ("dozens of times ... up to a hundred").""")
rep("""  ASTEROID_EPITAXY_FACTORY (asteroid surface); JOVIAN_MAGNETOSPHERE_POWER_PLANT, JOVIAN_CORE_PROBE (Jupiter; World Wonders);
  FB6_BELT_LOGISTICS_DIRECTORATE (National Wonder).""",
    """  ASTEROID_EPITAXY_FACTORY (asteroid surface); JOVIAN_MAGNETOSPHERE_POWER_PLANT, JOVIAN_CORE_PROBE (Jupiter; World Wonders).
  FB6_BELT_LOGISTICS_DIRECTORATE is a SOLAR_SYSTEM National Wonder without a terrain gate; the page lists it under the Belt
  by theme and claims no requirement for it.""")
rep("""gate). More than half of all live JOVIAN-only buildings have a terrain gate.""",
    """gate). 15 of the 23 live JOVIAN-only buildings have a terrain gate ("most of them").""")
rep("""- Who can join: the Cislunar, Martian and Venus arrays are ordinary buildings that need only the core; the Deep Space
  arrays gate on open space, planets and asteroid surface (not on Io, Ganymede, Callisto or Enceladus alone, hence "nearly
  all"); the only LUNAR entry is the World Wonder; no TITANIC entry.""",
    """- Who can join: CISLUNAR_SOLAR_ARRAY has no prerequisite beyond a cislunar city; MARTIAN_SOLAR_ARRAY and VENUS_SOLAR_ARRAY
  need only the core. The three Deep Space arrays need the core and, between them, any open-space terrain, Mercury, asteroid
  surface, a giant planet, Europa or a Kuiper belt object in the work area - not the other moons alone, hence "nearly
  all". The only LUNAR entry is the World Wonder; there is no TITANIC entry.""")
rep("""map of the same world size: 0.98 to 1.00 (recomputed from the script constants and WORLD grid sizes).""",
    """map of the same world size: 0.98 to 1.00 for the eight sizes (recomputed from the script constants and WORLD grid sizes).""")
rep("""5. **World Wonder slots** can lock the Coordinator out of the Sphere city (three World Wonders must share it or its
   neighbours' slots).""",
    """5. **World Wonder slots** can lock the Coordinator out of the Sphere city: that city must hold the Sphere and the
   Coordinator, so it needs two World Wonder slots (culture level Fledgling or better), three if the Brain is built there.""")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
bad = [c for c in s if ord(c) > 127]
print('notes fixes applied:', n[0], '| chars:', len(s), 'lines:', s.count('\n'), 'non-ascii:', len(bad))
