import json, csv, collections
R = json.load(open('tools/hz_refs.json', encoding='utf-8'))
T = R['techs']
rows = list(csv.DictReader(open('survey/tech_coverage.tsv', encoding='utf-8'), delimiter='\t'))
cov = dict((r['Type'], r) for r in rows)
eras = collections.Counter(t['era'] for t in T.values())
print(eras)
print('in refs not in coverage:', len([t for t in T if t not in cov]), ' disabled in refs:', sum(1 for t in T.values() if not t['enabled']))
for era in ('C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC'):
    print('=====', era)
    lst = sorted([(t['x'], t['y'], k) for k, t in T.items() if t['era'] == era and t['enabled']])
    for x, y, k in lst:
        c = cov.get(k, {})
        print('%3d %3d  %-44s %-38s tot=%s space=%s' % (x, y, k, T[k]['desc'], c.get('n_live_buildings_total', '?'), c.get('n_space_only_buildable', '?')))
    dis = sorted([(t['x'], k) for k, t in T.items() if t['era'] == era and not t['enabled']])
    print('  disabled:', ', '.join('%s(%d)' % (k, x) for x, k in dis))
