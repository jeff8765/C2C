"""tech_hydro.tsv: water / earth-moving / engineering / climate techs + what earthworks content each unlocks."""
import csv
import os
from collections import defaultdict

W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r12\research"
C = os.path.join(W, '_work_census')
rd = lambda p: list(csv.DictReader(open(p), delimiter='\t'))
T = dict((r['type'], r) for r in rd(os.path.join(C, 'out', 'save_techs_r12.tsv')))
KEEP = '''IRRIGATION HZ_TERRACE_FARMING PLUMBING HYDRAULIC_MINING CONSTRUCTION CONCRETE HZ_QANATS CANAL_SYSTEMS WATERPROOF_CONCRETE
SANITATION WATERWHEELS ENGINEERING SURVEYING HZ_MINE_DRAINAGE HZ_CANAL_LOCKS EXPLOSIVES GEOLOGY STEAM_POWER HZ_OCEANOGRAPHY
AGRICULTURAL_ENGINEERING MODERN_SANITATION CIVIL_ENGINEERING HYDROELECTRICITY HZ_GREEN_REVOLUTION ECOLOGY HZ_EARTHQUAKE_ENGINEERING
CLIMATE_MODELS HZ_OFFSHORE_ENGINEERING HZ_COASTAL_ENGINEERING ECOLOGICAL_ENGINEERING INDUSTRIAL_ECOLOGY MARINE_ARCHITECTURE
HZ_SOLAR_GEOENGINEERING HZ_EXPLOSIVE_EXCAVATION MEGASTRUCTURE_ENGINEERING GAIA_ECOLOGY WEATHER_CONTROL HZ_PLANETARY_CLIMATE_ENGINEERING
PLANETARY_MEGASTRUCTURES PARATERRAFORMING PLANETARY_TERRAFORMING HZ_PLANETARY_SUNSHADES LUNAR_TERRAFORMING PLANET_ENGINEERING
JOVIAN_TERRAFORMING GALACTIC_ENGINEERING GALACTIC_ECOLOGY'''.split()
why = defaultdict(set)
unl = defaultdict(list)
for k in KEEP:
    why['TECH_' + k].add('topic')
for r in rd(os.path.join(W, 'earthworks_buildings.tsv')):
    if r['tech'] and r['status'] != 'dead':
        unl[r['tech']].append('%s [%s, %s]' % (r['name'], r['category'].split(' ')[0], r['kind'][0]))
for r in rd(os.path.join(C, 'cen', 'improvements_r12.tsv')):
    if r['status'] == 'live' and r['tech'] and (r['theme'] and any(x in r['theme'] for x in ('water', 'terrace', 'reclaim')) or 'River' in r['needs']):
        unl[r['tech']].append('%s [improvement]' % (r['name'] or r['type']))
for r in rd(os.path.join(C, 'cen', 'builds_r12.tsv')):
    if r['status'] == 'live' and r['tech'] and (r['changes'] or r['kind'] == 'other'):
        nm = __import__('re').sub(r'\[\\?LINK[^\]]*\]', '', r['name'] or r['type'])
        unl[r['tech']].append('%s [build%s]' % (nm, ': ' + r['changes'] if r['changes'] else ''))
for t in unl:
    why[t].add('unlocks')
rows = []
for t in why:
    if t not in T:
        continue
    v = T[t]
    rows.append((int(v['col']), t, v['name'], v['era'], v['disabled'], 'HZ' if v['hz'] == '1' else '', ','.join(sorted(why[t])), '; '.join(unl.get(t, []))))
rows.sort()
with open(os.path.join(W, 'tech_hydro.tsv'), 'w', newline='\n') as f:
    f.write('col\ttype\tname\tera\tdisabled\tpack\twhy\tunlocks (earthworks buildings, water/terrace/reclaim improvements, terrain/feature builds)\n')
    for r in rows:
        f.write('\t'.join(str(x) for x in r) + '\n')
print(len(rows))
for r in rows:
    print('%3d %-40s %-12s %s %s | %s' % (r[0], r[1], r[3], r[4], r[6], r[7][:150]))
