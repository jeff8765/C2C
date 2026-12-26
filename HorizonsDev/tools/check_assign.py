import json, csv, collections, sys, os
R = json.load(open(os.path.join(os.path.dirname(__file__), 'hz_refs.json'), encoding='utf-8'))
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8'), delimiter='\t'))
names = set(R['names']); types = set(R['types'])
cb = dict((int(k), v) for k, v in R['cost_base'].items())
bad = 0
seen_t, seen_n = set(), set()
cnt = collections.Counter()
for r in rows:
    t = R['techs'].get(r['tech'])
    msg = []
    if t is None: msg.append('UNKNOWN TECH')
    elif not t['enabled']: msg.append('DISABLED TECH')
    if r['type'] in types or r['type'] in seen_t: msg.append('TYPE EXISTS')
    if r['name'].lower() in names or r['name'].lower() in seen_n: msg.append('NAME EXISTS')
    seen_t.add(r['type']); seen_n.add(r['name'].lower())
    cnt[(r['batch'], r['class'])] += 1
    if msg:
        bad += 1
        print(r['type'], r['tech'], msg)
    else:
        mult = {'WW': 6, 'NW': 2, 'REG': 1}[r['class']]
        r['cost'] = cb[t['x']] * mult; r['x'] = t['x']; r['era'] = t['era']
print('rows', len(rows), 'bad', bad)
for k in sorted(cnt): print(k, cnt[k])
if not bad:
    out = sys.argv[1].replace('.tsv', '_costed.tsv')
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['batch', 'class', 'type', 'name', 'tech', 'gridX', 'era', 'iCost', 'art_hint'])
        for r in rows:
            w.writerow([r['batch'], r['class'], r['type'], r['name'], r['tech'], r['x'], r['era'], r['cost'], r['art_hint']])
    print('wrote', out)
