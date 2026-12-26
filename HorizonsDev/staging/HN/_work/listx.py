import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, 'cache.json'), encoding='utf-8'))
minx, maxx, cls = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
for t, d in sorted(C.items(), key=lambda kv: (kv[1]['x'], kv[0])):
    if not d['live'] or d['cls'] != cls or not (minx <= d['x'] <= maxx):
        continue
    if d['cats'] != ['MAPCATEGORY_EARTH'] or 'iCost' not in d['tags']:
        continue
    print(d['x'], t.replace('BUILDING_', ''), '|', d['name'], '|', d['tech'], '|', d['tags'].get('ObsoleteTech', ''))
