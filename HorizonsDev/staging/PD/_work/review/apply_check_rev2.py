# -*- coding: utf-8 -*-
"""One-off: bring pd_check.py in line with revision 2 of the texts (line-range and exact-match edits; aborts on a missing anchor)."""
import io, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, '..', 'pd_check.py')
s = io.open(PATH, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    if s.count(old) != count:
        raise SystemExit('anchor found %d times:\n%s' % (s.count(old), old[:160]))
    s = s.replace(old, new)


def block(a_marker, b_marker, new):
    global s
    a = s.index(a_marker)
    b = s.index(b_marker, a)
    s = s[:a] + new + s[b:]


# ---- which map script
rep("SOL_SCRIPT = open(os.path.join(M.MOD, 'PrivateMaps', 'C2C_Sol.py'), encoding='utf-8', errors='replace').read()\n",
    '''# the map page describes the script that SHIPS: the one staged for installation if there is one, else the rebuilt script
# still in the map workshop, else the live file
SOL_CANDIDATES = [os.path.join(S, 'final', 'PrivateMaps', 'C2C_Sol.py'), os.path.join(S, 'mapfix', 'v2', 'C2C_Sol.py'),
                  os.path.join(M.MOD, 'PrivateMaps', 'C2C_Sol.py')]
SOL_PATH = [p for p in SOL_CANDIDATES if os.path.isfile(p)][0]
SOL_SCRIPT = open(SOL_PATH, encoding='utf-8', errors='replace').read()
PROJ = load([os.path.join(M.XML, 'GameInfo', 'CIV4ProjectInfo.xml')], 'ProjectInfo')
CULT = load([os.path.join(M.XML, 'GameInfo', 'CIV4CultureLevelInfo.xml')], 'CultureLevelInfo')
MISS = load([os.path.join(P2K, 'P2K_CIV4MissionInfos.xml')], 'MissionInfo')
''')

# ---- scaling: text now says five / three at every world size (true once tools/integrate.py install has run)
block("chk(co.get('bForceNoPrereqScaling') in (None, '0'), 'Coordinator prereq counts scale with world size')",
      "ce = bld('CISLUNAR_ECONOMY')",
      '''

def scaled(n, mod):
    return n * (100 + mod) // 100 if mod > 0 else (n * 100 // (100 - mod) if mod < 0 else n)


mods = dict((t.replace('WORLDSIZE_', ''), int(e.get('iBuildingPrereqModifier') or 0)) for t, e in WORLD.items())
unpatched = [max(1, scaled(5, mods[w])) for w in ('DUEL', 'TINY', 'SMALL', 'STANDARD', 'LARGE', 'HUGE', 'GIANT', 'GIGANTIC')]
_integ = os.path.join(S, 'tools', 'integrate.py')
_integ_src = open(_integ, encoding='utf-8').read() if os.path.isfile(_integ) else ''
for bt in ('BUILDING_DYSON_SWARM_COORDINATOR', 'BUILDING_SOLAR_DYSON_SPHERE'):
    done = BYT[bt]['e'].get('bForceNoPrereqScaling') == '1'
    planned = ("('%s'," % bt) in _integ_src and '<bForceNoPrereqScaling>1</bForceNoPrereqScaling>' in _integ_src
    chk(done or planned, '%s: cylinder count is the same at every world size (installed: %s; planned by tools/integrate.py: %s)' % (bt, done, planned))
    NOTES.append('%s bForceNoPrereqScaling in the live XML: %s; applied by the Horizons installer: %s. Without it the Coordinator would need %s cylinders (Duel..Gigantic).'
                 % (bt, done, planned, unpatched))
''')

# ---- terrain names in the script (v2 writes them as plain strings)
rep("""SCRIPT_TERR = sorted(set(re.findall(r'T\\("(TERRAIN_[A-Z_]+)"\\)', SOL_SCRIPT)))""",
    """SCRIPT_TERR = sorted(t for t in set(re.findall(r'"(TERRAIN_[A-Z_]+)"', SOL_SCRIPT))
                     if t in TERR and os.path.basename(TERR[t].defined_in) == 'P2K_CIV4TerrainInfos.xml')""")
rep("chk(len(SCRIPT_TERR) >= 30, 'map script names its terrains (%d)' % len(SCRIPT_TERR))",
    "chk(len(SCRIPT_TERR) >= 30, 'map script names its space terrains (%d)' % len(SCRIPT_TERR))")

# ---- the map section
block("# ---- the map script (live file)", "scripts = [f for f in os.listdir(os.path.join(M.MOD, 'PrivateMaps')) if f.endswith('.py')]",
      '''# ---- the map script (the one that ships, see SOL_PATH)
NOTES.append('map page checked against %s' % SOL_PATH)
import math
chk(re.search(r'def isAdvancedMap\\(\\):\\s*return 1', SOL_SCRIPT), 'Sol is an advanced map script')
chk(re.search(r'def getWrapX\\(\\):\\s*return False', SOL_SCRIPT) and re.search(r'def getWrapY\\(\\):\\s*return False', SOL_SCRIPT), 'Sol map does not wrap')
chk(re.search(r'def isClimateMap\\(\\):\\s*return 1', SOL_SCRIPT) and re.search(r'def isSeaLevelMap\\(\\):\\s*return 1', SOL_SCRIPT), 'climate and sea level apply')
chk('"Earth size (space gets the rest)"' in SOL_SCRIPT and all(x in SOL_SCRIPT for x in ('"Standard Earth"', '"Large Earth"', '"Small Earth"')), 'custom option names')
GRIDS = re.findall(r'(?:WORLDSIZE_([A-Z]+)|\\b([67])):\\s*\\((\\d+), (\\d+)\\)', SOL_SCRIPT)
chk(len(GRIDS) == 8 and all(a == b for _, _, a, b in GRIDS), 'eight square grids (%d found)' % len(GRIDS))


def const(name):
    mm = re.search(r'^%s = ([-\\d.]+)' % name, SOL_SCRIPT, re.M)
    chk(mm is not None, 'map script constant %s' % name)
    return float(mm.group(1)) if mm else 0.0


def compass8(a):
    return ['E', 'NE', 'N', 'NW', 'W', 'SW', 'S', 'SE'][int(((a % 360.0) + 22.5) // 45) % 8]


ANG = {'MOON': const('MOON_ANGLE'), 'SUN': const('SUN_ANGLE')}
for nm, a in re.findall(r'\\("(MERCURY|VENUS|MARS)",\\s*([\\d.]+),', SOL_SCRIPT):
    ANG[nm] = float(a)
RINGED = {}
for nm, a, ring in re.findall(r'\\("(JUPITER|SATURN|URANUS|NEPTUNE)",\\s*([\\d.]+),\\s*[\\d.]+,\\s*[\\d.]+,\\s*[\\d.]+,\\s*(True|False),', SOL_SCRIPT):
    ANG[nm] = float(a)
    RINGED[nm] = ring == 'True'
eq(dict((k, compass8(v)) for k, v in ANG.items()),
   {'MOON': 'NE', 'SUN': 'W', 'MERCURY': 'W', 'VENUS': 'S', 'MARS': 'E', 'JUPITER': 'NW', 'SATURN': 'SE', 'URANUS': 'SW', 'NEPTUNE': 'NE'},
   'compass bearings of the bodies')
chk(all(abs((ANG.get(g, 0.0) % 90.0) - 45.0) < 0.01 for g in ('JUPITER', 'SATURN', 'URANUS', 'NEPTUNE')), 'the four giants sit on the diagonals (corners)')
eq(RINGED, {'JUPITER': False, 'SATURN': True, 'URANUS': True, 'NEPTUNE': False}, 'which giants have a ring')
MOONS = collections.defaultdict(set)
for mn, pl in re.findall(r'\\("([A-Z]+)",\\s*"(JUPITER|SATURN|URANUS|NEPTUNE)",', SOL_SCRIPT):
    MOONS[pl].add(mn)
eq(dict(MOONS), {'JUPITER': set(['IO', 'EUROPA', 'GANYMEDE', 'CALLISTO']), 'SATURN': set(['TITAN', 'ENCELADUS']), 'URANUS': set(['UMBRIEL']),
                 'NEPTUNE': set(['TRITON'])}, 'moons of each giant')
chk('K_ORBIT: "TERRAIN_ORBIT"' in SOL_SCRIPT, 'a ring of orbit terrain')
chk('MOON_ANGLE * pi / 180.0' in SOL_SCRIPT and 'fMid = (self.rOrbit + self.rCis) / 2.0' in SOL_SCRIPT, 'the Moon rides in the cislunar ring')
for ft in ('FEATURE_ASTEROIDS', 'FEATURE_PLANETARY_RING', 'FEATURE_SMALL_MOON', 'FEATURE_OORT_CLOUD', 'FEATURE_SEDNOID', 'FEATURE_CRATER_SMALL',
           'FEATURE_CRATER_MEDIUM', 'FEATURE_CRATER_LARGE'):
    chk('"%s"' % ft in SOL_SCRIPT, 'the script places %s' % ft)
chk('geo.kindPlots[K_NEA]' in SOL_SCRIPT and 'geo.kindPlots[K_BELT]' in SOL_SCRIPT, 'near-Earth asteroids and an asteroid belt')
chk('"TERRAIN_ASTEROID_SURFACE"' in SOL_SCRIPT and 'MIN_ASTEROID_SURFACE' in SOL_SCRIPT, 'asteroid plots a city can stand on')
eq(TERR['TERRAIN_ASTEROID_SURFACE'].get('bFound'), '1', 'a city can be founded on asteroid surface')
chk('"TERRAIN_KUIPER_BELT_OBJECT"' in SOL_SCRIPT and 'MIN_KBO_PAIRS' in SOL_SCRIPT, 'Kuiper belt objects')
chk('def addLakes' in SOL_SCRIPT and 'if geo.kind[i] == K_EARTH:' in SOL_SCRIPT and 'for i in geo.earthPlots:' in SOL_SCRIPT, 'rivers and lakes on Earth only')
chk('for i in geo.startPlots:' in SOL_SCRIPT and 'def findStartingPlot' in SOL_SCRIPT, 'all starts on Earth')
chk('MOON_MIX' in SOL_SCRIPT and 'VENUS_MIX' in SOL_SCRIPT and 'MARS_MIX' in SOL_SCRIPT and 'pickSome(lPlots, len(lPlots), self.mapRand' in SOL_SCRIPT,
    'the terrain mix of the Moon, Venus and Mars is shuffled by the map RNG')
chk('self.mapRand.get(100, "Sol moon")' not in SOL_SCRIPT, 'moons are no longer dice rolls')
# Earth disc of a Standard-Earth map against an ordinary map of the same world size
ratios = []
for ws, num, a, b in GRIDS:
    key = 'WORLDSIZE_' + ws if ws else {'6': 'WORLDSIZE_GIANT', '7': 'WORLDSIZE_GIGANTIC'}[num]
    W = 4 * int(a)
    rx = W / 2.0
    fSun = max(const('SUN_RADIUS'), const('SUN_MIN_PLOTS') / rx)
    fMoon = max(const('MOON_RADIUS'), const('MOON_MIN_PLOTS') / rx)
    fOrbit = max(const('ORBIT_SHARE'), const('ORBIT_PLOTS') / rx)
    fCis = 2.0 * fMoon + 2.0 * const('CIS_PAD_PLOTS') / rx
    fEdge = (W / 2.0 - 0.5 - const('EDGE_PAD_PLOTS')) / rx
    rEarth = fEdge - 2.0 * fSun - const('BODY_PAD_PLOTS') / rx - fCis - fOrbit
    disc = math.pi * (rEarth * rx) ** 2
    normal = 16 * int(WORLD[key].get('iGridWidth')) * int(WORLD[key].get('iGridHeight'))
    ratios.append(round(disc / normal, 3))
chk(len(ratios) == 8 and all(0.9 <= r <= 1.1 for r in ratios), 'Standard Earth disc is about as big as an ordinary map of the same world size (ratios %s)' % ratios)
''')

# ---- new facts
rep("# ================================================================== report\n", '''# ---- revision 2 additions
# Space Race is still a live victory, an era earlier
ss = [(t, e) for t, e in PROJ.items() if e.get('VictoryPrereq') == 'VICTORY_SPACE_RACE' and e.get('bSpaceship') == '1']
chk(len(ss) >= 5, 'spaceship parts exist (%d)' % len(ss))
for t, e in ss:
    tp = e.get('TechPrereq')
    chk(tp in techs and techs[tp]['enabled'] and era(tp) == 'TRANSHUMAN', '%s is live on a Transhuman tech (%s)' % (t, tp))
chk('VICTORY_SPACE_RACE' in VICT, 'Space Race victory exists')
eq(M.english(m, 'TXT_KEY_VICTORY_SPACE_RACE'), 'Space Race', 'Space Race name')
# wonder slots
eq([CULT[c].get('iMaxWorldWonders') for c in ('CULTURELEVEL_NONE', 'CULTURELEVEL_POOR', 'CULTURELEVEL_FLEDGLING', 'CULTURELEVEL_DEVELOPING', 'CULTURELEVEL_REFINED')],
   ['1', '1', '2', '2', '4'], 'World Wonder slots by culture level')
eq((M.english(m, CULT['CULTURELEVEL_FLEDGLING'].get('Description')), M.english(m, CULT['CULTURELEVEL_REFINED'].get('Description'))), ('Fledgling', 'Refined'), 'culture level names')
chk(all(int(CULT[c].get('iMaxNationalWonders')) >= 2 for c in CULT) and int(CULT['CULTURELEVEL_NONE'].get('iMaxNationalWonders')) < int(CULT['CULTURELEVEL_REFINED'].get('iMaxNationalWonders')),
    'National Wonder slots also grow with culture level')
eq(M.english(m, 'TXT_KEY_GAMEOPTION_NO_WONDER_LIMIT'), 'Disable - Wonder Limits', 'game option name')
for t in ('SOLAR_DYSON_SPHERE', 'SOLAR_MATRIOSHKA_BRAIN', 'DYSON_SWARM_COORDINATOR'):
    e_ = BYT['BUILDING_' + t]['e']
    chk(cls_of(e_) == 'WW' and e_.get('bNoLimit') in (None, '0'), '%s is a World Wonder that counts against the city limit' % t)
# founding
eq(M.english(m, MISS['MISSION_PLANET_LAND'].get('Description')), 'Land', 'name of the founding mission button')
for u in ('UNIT_CISLUNARSETTLER', 'UNIT_LUNARSETTLER', 'UNIT_PLANETARYSETTLER', 'UNIT_ONEILLSETTLER'):
    chk('MISSION_PLANET_LAND' in etree.tostring(S_[u].el('Actions'), encoding='unicode') and S_[u].get('bFound') in (None, '0'), u + ' founds through the Land mission only')
for u in ('UNIT_MARSSETTLER', 'UNIT_VENUS_SETTLER'):
    chk(S_[u].get('bFound') == '1' and S_[u].el('Actions') is None, u + ' uses the ordinary found command')
# Cislunar Economy asks for more than colonies
chk(len(amount(ce)) >= 6 and any(cats(BYT[b]['e']) == ['EARTH'] for b in amount(ce)) and any(cats(BYT[b]['e']) == ['LUNAR'] for b in amount(ce)), 'Cislunar Economy also needs Earth and lunar buildings')
# deep space: two kinds of building
for t in ('FB4_MERCURY_PHOTOVOLTAIC_BARRENS', 'MERCURY_COLONY', 'MERCURY_ANTIMATTER_FACTORY', 'FB4_RUBBLE_PILE_SWARM_MINERS', 'ASTEROID_EPITAXY_FACTORY',
          'JOVIAN_MAGNETOSPHERE_POWER_PLANT', 'JOVIAN_CORE_PROBE', 'FB6_BELT_LOGISTICS_DIRECTORATE'):
    eq(cats(BYT['BUILDING_' + t]['e']), ['SOLAR_SYSTEM'], t + ' is a Solar System building')
jov = [r for r in rows if r['live'] and r['cats'] == ['MAPCATEGORY_JOVIAN']]
gated = sum(1 for r in jov if terr_gate(r['e']))
chk(len(jov) >= 15 and gated * 2 > len(jov), 'most Jovian-list buildings also ask for a terrain (%d of %d)' % (gated, len(jov)))
eq(terr_gate(BYT['BUILDING_FB6_JOVIAN_VOLATILES_CONSORTIUM']['e']), [], 'Jovian Volatiles Consortium has no terrain gate')
# outer system
chk('BUILDING_FB5_SUNWARD_RELAY_MAST' in lst(BYT['BUILDING_FB5_LONG_BASELINE_ARRAY']['e'], 'PrereqInCityBuildings'), 'Long-Baseline Array needs a Sunward Relay Mast')
chk(set(['TERRAIN_URANUS', 'TERRAIN_NEPTUNE']) <= set(imp_terrains(IMPS['IMPROVEMENT_JOVIAN_SCOOP'])) and
    set(['TERRAIN_URANUS', 'TERRAIN_NEPTUNE']) <= set(terr_gate(BYT['BUILDING_FB5_AEROSTAT_ANCHORAGE']['e'])), 'Uranus and Neptune count as gas giants')
for t, need in (('URANUS_HELIUM_3_MINE', 'TERRAIN_URANUS'), ('NEPTUNE_WIND_TURBINE', 'TERRAIN_NEPTUNE'), ('TRITON_COLONY', 'TERRAIN_TRITON')):
    chk(need in terr_gate(bld(t)), '%s needs %s' % (t, need))
# swarm: what a Deep Space Solar Array accepts
chk(set(['TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE', 'TERRAIN_JUPITER', 'TERRAIN_SATURN', 'TERRAIN_URANUS', 'TERRAIN_NEPTUNE']) <= allt,
    'a Deep Space Solar Array accepts planets and asteroids as well as open space')

# ================================================================== report
''')

io.open(PATH, 'w', encoding='utf-8', newline='\n').write(s)
print('pd_check.py patched')
