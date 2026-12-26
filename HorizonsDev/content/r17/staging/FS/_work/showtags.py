"""Read-only: print effect tags (from the balance audit's cache) and audit value of buildings.
python -B showtags.py BUILDING_X ...   or   --near TECH_X (all buildings of that tech)"""
import csv, io, os, pickle, sys
HZ = 'C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev'
g = pickle.load(open(HZ + '/content/audit/balance/_work/cache/game.pickle', 'rb'))
recs = g['recs']
vals = {r['type']: r for r in csv.DictReader(open(HZ + '/content/audit/balance/building_values.tsv', encoding='utf-8'), delimiter='\t')}
SKIP = ('Type', 'Description', 'Civilopedia', 'Strategy', 'Help', 'ArtDefineTag', 'MovieDefineTag', 'Advisor', 'Flavors',
        'fVisibilityPriority', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier',
        'iAsset', 'iConquestProb', 'HotKey', 'iAIWeight', 'bNeverCapture')


def fmt(v):
    if isinstance(v, list):
        return '[' + ' '.join('%s=%s' % (a, fmt(b)) if a not in ('iCommerce', 'iYield', 'BuildingType', 'MapCategoryType') else fmt(b) for a, b in v) + ']'
    return str(v)


args = sys.argv[1:]
types = []
if args and args[0] == '--near':
    for (k, t), r in recs.items():
        if k == 'building' and r['tags'].get('PrereqTech') in args[1:]:
            types.append(t)
else:
    types = args
for t in types:
    r = recs.get(('building', t))
    if not r:
        print(t, 'not found')
        continue
    v = vals.get(t, {})
    print('%s | %s | %s | v/turn %s v/1000 %s | flags %s | %s' % (t, v.get('name'), v.get('class'), v.get('value_per_turn'), v.get('value_per_1000h'), v.get('flags'), v.get('main_tags')))
    print('   ' + '; '.join('%s %s' % (k, fmt(x)) for k, x in r['tags'].items() if k not in SKIP)[:900])
