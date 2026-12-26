import json, sys, collections
R = json.load(open(r'tools/hz_refs.json', encoding='utf-8'))
print('top keys:', list(R.keys()))
for k, v in R.items():
    if isinstance(v, dict):
        print(k, 'dict', len(v), list(v.items())[:2])
    elif isinstance(v, list):
        print(k, 'list', len(v), v[:3])
    else:
        print(k, type(v), v)
print('kinds:', list(R['kinds'].keys()))
bk = R['kinds']['BuildingInfo']
print('BuildingInfo keys', list(bk.keys()))
print('n paths', len(bk['paths']))
# eras of techs
eras = collections.Counter((t.get('era'), t['enabled']) for t in R['techs'].values())
print(sorted(eras.items(), key=lambda kv: str(kv)))
