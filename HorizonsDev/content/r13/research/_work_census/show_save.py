import json
import sys

d = json.load(open(sys.argv[1]))
for k, v in d['game'].items():
    if isinstance(v, (dict, list)):
        print(k, 'ct', v.get('ct') if isinstance(v, dict) else '', 'len', len(v['v']) if isinstance(v, dict) else len(v))
    else:
        print(k, v)
print('--- teams')
for i, t in enumerate(d['teams']):
    ht = t.get('m_pabHasTech')
    keys = sorted(t)
    print(i, t.get('m_eID'), 'alive', t.get('m_bAlive'), 'has', (ht['ct'], sum(ht['v']), len(ht['v'])) if ht else None, keys if i == 0 else '')
print('--- players')
for i, p in enumerate(d['players']):
    if i < 3:
        print(sorted(p))
    print(i, p.get('m_eID'), p.get('m_szName'), 'team', p.get('m_eTeamType'), 'civ', p.get('m_eCivilizationType'), 'cities', p.get('m_iNumCities'), 'pop', p.get('m_iTotalPopulation'), 'era', p.get('m_eCurrentEra'))
