# -*- coding: utf-8 -*-
"""Read-only survey helper for batch QP: training-gate candidates (entertainment buildings) as the live XML defines them.
Prints tech, obsolete tech, cost, map categories, the buildings that REPLACE each candidate (its <ReplacementBuildings>,
CvCity.cpp:14323 - a replaced building is disabled and fails an in-city unit gate), and continuous requirements."""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')
CAND = sys.argv[1:] or '''MUSIC_HUT DANCE_HUT FIRE_PIT STORYTELLER DANCE_HALL PUPPET_THEATER CARNIVAL TAVERN HIPPODROME
THEATRE DRAMA_SCHOOL ODEON BARDIC_CIRCLE MUSIC_SCHOOL FESTIVAL COLOSSEUM ORGAN_HALL OPERA_HOUSE MUSIC_FACTORY MOVIE_THEATRE
RED_CURTAINS_THEATRE JAZZ_CLUB NIGHT_CLUB RECORDING_STUDIO MAJOR_LEAGUE_STADIUM FAIRGROUNDS VIRTUAL_REALITY_THEATER
HOLOGRAPHIC_THEATER FB6_HOLOGRAPHIC_AMPHITHEATRE FB6_ZERO_G_GAMES_ARENA CISLUNAR_SPORTS_ARENA FB6_SENSORIUM_GALLERY
NANOMORPHIC_AMPHITHEATER HOLODECK VIP_CLUB COMEDY_CLUB KARAOKE_CLUB'''.split()
CAND = ['BUILDING_' + c if not c.startswith('BUILDING_') else c for c in CAND]

files = []
for base in (os.path.join(A, 'XML', 'Buildings'), os.path.join(A, 'Modules')):
    for r, d, fs in os.walk(base):
        for f in fs:
            if f.lower().endswith('buildinginfos.xml'):
                files.append(os.path.join(r, f))
defs = {}
replaced_by = {}
for p in files:
    t = io.open(p, encoding='latin-1').read()
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    for m in re.finditer(r'<BuildingInfo>(.*?)</BuildingInfo>', t, re.S):
        b = m.group(1)
        ty = re.search(r'<Type>\s*(.*?)\s*</Type>', b)
        if not ty:
            continue
        ty = ty.group(1)
        if ty in CAND:
            defs.setdefault(ty, []).append((os.path.relpath(p, A), b))
for ty in CAND:
    if ty not in defs:
        print('%-40s NOT FOUND' % ty)
        continue
    for rel, b in defs[ty]:
        g = lambda k: (re.search(r'<%s>\s*(.*?)\s*</%s>' % (k, k), b, re.S) or [None, ''])[1]
        rep = re.search(r'<ReplacementBuildings>(.*?)</ReplacementBuildings>', b, re.S)
        reps = re.findall(r'<BuildingType>\s*(.*?)\s*</BuildingType>', rep.group(1)) if rep else []
        cats = re.findall(r'<MapCategoryType>\s*(.*?)\s*</MapCategoryType>', b)
        cont = [k for k in ('Bonus', 'PrereqBonuses', 'bPrereqPower', 'bFreshWater', 'PrereqVicinityBonus', 'PrereqRawVicinityBonus', 'iPrereqPopulation', 'ConstructCondition', 'PrereqInCityBuildings', 'PrereqOrBuildings') if re.search(r'<%s>' % k, b)]
        print('%-40s %-28s obs=%-28s cost=%-6s %s' % (ty, g('PrereqTech'), g('ObsoleteTech') or '-', g('iCost'), rel))
        print('      cats=%s  replaced_by=%s  gates=%s  special=%s' % (','.join(c.replace('MAPCATEGORY_', '') for c in cats), ','.join(reps) or '-', ','.join(cont) or '-', g('SpecialBuildingType') or '-'))
