import json, os, sys
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
bi = R['kinds']['BuildingInfo']
out = []
for p, n in sorted(bi['paths'].items()):
    out.append('%s:%d' % (p, n))
print('  '.join(out))
