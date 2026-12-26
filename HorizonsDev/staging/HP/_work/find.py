# usage: python find.py TAGNAME [maxresults] [--era-max X] -> live buildings using a top-level tag, with compact value; sorted by tech gridX
import sys, os, pickle, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import brief
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
db = brief.load()
tag = sys.argv[1]
mx = int(sys.argv[2]) if len(sys.argv) > 2 else 40
xmax = int(sys.argv[3]) if len(sys.argv) > 3 else 999
rows = []
for t, (f, kids) in db.items():
    d = dict((k[0], k) for k in kids)
    if tag not in d:
        continue
    b = R['buildings'].get(t)
    if not b or not b.get('live'):
        continue
    tech = b.get('tech')
    x = R['techs'].get(tech, {}).get('x', 999) if tech else 999
    if x > xmax:
        continue
    rows.append((x, t, b.get('cls'), tech, brief.flat(d[tag])))
rows.sort()
print(len(rows), 'live buildings use', tag)
for r in rows[:mx]:
    print('x%s %s [%s] %s :: %s' % (r[0], r[1].replace('BUILDING_', ''), r[2], (r[3] or '').replace('TECH_', ''), r[4][:400]))
