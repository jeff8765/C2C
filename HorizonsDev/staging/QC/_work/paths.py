# Show live BuildingInfo tag paths (with use counts) matching a substring - the validator's "used at least twice" list.
import os, sys, json
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
kind = 'BuildingInfo'
if len(sys.argv) > 2 and sys.argv[1] == '-k':
    kind = sys.argv[2]
    sys.argv = sys.argv[:1] + sys.argv[3:]
P = R['kinds'][kind]['paths']
pats = [a.lower() for a in sys.argv[1:]]
for p, n in sorted(P.items()):
    if not pats or any(x in p.lower() for x in pats):
        print('%6s  %s' % (n, p))
