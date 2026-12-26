# show.py TYPE [TYPE...] : compact dump from cache (any file), with name/class/tech
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, 'cache.json'), encoding='utf-8'))
SKIP = set(['Description', 'Civilopedia', 'Strategy', 'Help', 'MapCategoryTypes', 'iConquestProb', 'ArtDefineTag', 'MovieDefineTag', 'fVisibilityPriority', 'bForceOverwrite', 'ConstructSound'])
for t in sys.argv[1:]:
    if not t.startswith('BUILDING_'):
        t = 'BUILDING_' + t
    d = C.get(t)
    if d is None:
        print('!! not found', t)
        continue
    print('### %s "%s" [%s x%s %s %s %s]' % (t, d['name'], d['cls'], d['x'], d['tech'], 'LIVE' if d['live'] else 'DEAD', d['file']))
    line = []
    for k, v in d['tags'].items():
        if k in SKIP or k == 'PrereqTech':
            continue
        line.append(v)
    # group short scalar tags on shared lines
    buf = ''
    for v in line:
        if len(v) > 70:
            if buf:
                print('  ' + buf); buf = ''
            print('  ' + v)
        else:
            if len(buf) + len(v) > 150:
                print('  ' + buf); buf = ''
            buf = (buf + ' | ' + v) if buf else v
    if buf:
        print('  ' + buf)
