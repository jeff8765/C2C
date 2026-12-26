"""Query live buildings by Type regex: python bq.py REGEX [--full]
prints Type | name | file | techs (era x, enabled) | cost | limits | map cats | victory | prereq buildings"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inv

rx = re.compile(sys.argv[1])
full = '--full' in sys.argv
techs = json.load(open(os.path.join(HERE, 'techs.json')))['techs']
TX = None
seen = {}
for ty, e, f in inv.entries('CIV4BuildingInfos.xml', 'BuildingInfo'):
    if not rx.search(ty):
        continue
    if TX is None:
        TX = inv.load_texts()
    ts = [inv.txt(e, 'PrereqTech')] + inv.lst(e, 'TechTypes/PrereqTech')
    ts = [t for t in ts if t]
    tinfo = []
    for t in sorted(set(ts)):
        r = techs.get(t)
        if r:
            tinfo.append('%s(%s x%s%s)' % (t.replace('TECH_', ''), r['Era'].replace('C2C_ERA_', '')[:5], r['x'], ' DISABLED' if r['disable'] == '1' else ''))
        else:
            tinfo.append(t + '(?)')
    pre = inv.lst(e, 'PrereqInCityBuildings/BuildingType') + ['%s x%s' % (p.findtext('BuildingType'), p.findtext('iNumBuildingNeeded')) for p in e.findall('PrereqAmountBuildings/PrereqBuilding')] + ['OR:' + x for x in inv.lst(e, 'PrereqOrBuildings/BuildingType')]
    print('%s | %s | %s | %s | cost %s | g%s p%s | %s | vt %s vp %s | pre %s' % (
        ty, TX.get(inv.txt(e, 'Description'), ''), f, ', '.join(tinfo), inv.txt(e, 'iCost'), inv.txt(e, 'iMaxGlobalInstances'),
        inv.txt(e, 'iMaxPlayerInstances'), ','.join(x.replace('MAPCATEGORY_', '') for x in inv.lst(e, 'MapCategoryTypes/MapCategoryType')),
        [(x.findtext('VictoryType'), x.findtext('iThreshold')) for x in e.findall('VictoryThresholds/VictoryThreshold')], inv.txt(e, 'VictoryPrereq'), pre))
    if full:
        h = TX.get(inv.txt(e, 'Help'), '')
        if h:
            print('    HELP:', h[:400].replace('\n', ' '))
