import json
R = json.load(open('tools/hz_refs.json', encoding='utf-8'))
P = R['kinds']['BuildingInfo']['paths']
top = sorted((k, v) for k, v in P.items() if '/' not in k)
print(len(P), 'paths;', len(top), 'top-level')
line = []
for k, v in top:
    line.append('%s:%d' % (k, v))
print('  '.join(line))
