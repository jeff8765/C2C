"""Which buildings are reachable on the Sol map: tech enabled, a Sol map category, and every hard prerequisite building
(in-city AND list, amount list) reachable too (fixpoint). OR lists need one reachable member. Obsolete-waiver ignored.
Prints the capstone buildings with their status, and writes reach.json {Type: reason or 'OK'}."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inv

SOL = set('MAPCATEGORY_' + x for x in 'EARTH CISLUNAR LUNAR MARTIAN VENUSIAN JOVIAN TITANIC SOLAR_SYSTEM'.split())
techs = json.load(open(os.path.join(HERE, 'techs.json')))['techs']
B = {}
for ty, e, f in inv.entries('CIV4BuildingInfos.xml', 'BuildingInfo'):
    d = dict(tech=[inv.txt(e, 'PrereqTech')] + inv.lst(e, 'TechTypes/PrereqTech'),
             cats=inv.lst(e, 'MapCategoryTypes/MapCategoryType'),
             incity=inv.lst(e, 'PrereqInCityBuildings/BuildingType'),
             amount=[p.findtext('BuildingType') for p in e.findall('PrereqAmountBuildings/PrereqBuilding')],
             orb=inv.lst(e, 'PrereqOrBuildings/BuildingType'), cost=inv.txt(e, 'iCost'), force=inv.txt(e, 'bForceOverwrite', '0'))
    d['tech'] = [t for t in d['tech'] if t]
    if ty in B and d['force'] != '1':
        o = B[ty]
        for k in ('tech', 'cats', 'incity', 'amount', 'orb'):
            o[k] = o[k] + [x for x in d[k] if x not in o[k]]
        # a merge entry's PrereqTech replaces the old one
        if inv.txt(e, 'PrereqTech'):
            o['tech'] = [inv.txt(e, 'PrereqTech')] + inv.lst(e, 'TechTypes/PrereqTech')
        if d['cost']:
            o['cost'] = d['cost']
    else:
        B[ty] = d
reason = {}
for ty, d in B.items():
    bad = [t for t in d['tech'] if t not in techs or techs[t]['disable'] == '1']
    if bad:
        reason[ty] = 'tech disabled: ' + ','.join(bad)
    elif d['cats'] and not (set(d['cats']) & SOL):
        reason[ty] = 'no Sol map category'
    elif d['cost'] == '-1':
        reason[ty] = 'event-only (iCost -1)'
changed = True
while changed:
    changed = False
    for ty, d in B.items():
        if ty in reason:
            continue
        hard = [x for x in d['incity'] + d['amount'] if x in B and x in reason and not reason[x].startswith('event-only')]
        if hard:
            reason[ty] = 'needs dead ' + hard[0]
            changed = True
            continue
        if d['orb'] and all((x in reason and not reason[x].startswith('event-only')) or x not in B for x in d['orb']):
            reason[ty] = 'all OR prereqs dead'
            changed = True
json.dump(reason, open(os.path.join(HERE, 'reach.json'), 'w'), indent=0)
if __name__ == '__main__':
    for ty in sys.argv[1:]:
        print(ty, '->', reason.get(ty, 'OK'))
