# Round 8 bench owner: classify the B1 "not buildable" lines of a tapestry_buildings.py run with round 8's lists.
import re, sys, os, collections
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
run = sys.argv[1]
rows = {}
for line in open(os.path.join(B, 'scenarios', 'r8_lists.tsv'), encoding='latin-1'):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'B':
        d = dict(kv.split('=', 1) for kv in p[3].split(';') if '=' in kv) if len(p) > 3 else {}
        rows[p[1]] = (p[2], d)
NEVER = re.compile(r'(_MARKER|SPEAKER|CHARTER|OPEN_SKIES|LONG_PEACE|FILTERS_|LESSON_|PREPAREDNESS_|KEPT_SUN|FLEET_AWAY|LANDFALL|LONG_CONVERSATION|GREEN_MARS$|LIVING_WORLDS|GARDENERS_COVENANT|CHRONICLE_CRAFTS|CHRONICLE_WONDERS|POSSESSION_FOR_ALL_TIME|_HZ_HQ_|HANSEATIC_DIET|OOST_INDISCH)')
cls = collections.defaultdict(list)
for line in open(os.path.join(B, 'out', run, 'bench.log'), encoding='latin-1'):
    m = re.match(r'R7 FAIL B1 (\S+) \[(\w+)\] is NOT buildable(.*)', line)
    if not m:
        continue
    ty = 'BUILDING_HZ_' + m.group(1)
    b, d = rows.get(ty, ('?', {}))
    other = d.get('other', '')
    if NEVER.search(ty) or d.get('cost') in ('-1', '0'):
        k = 'never buildable by design (marker / reward / lesson / level / HQ, cost %s)' % d.get('cost')
    elif 'PrereqReligion' in other or 'ReligionType' in other:
        k = 'needs a religion (not set up)'
    elif 'PrereqCorporation' in other:
        k = 'needs a corporation (not set up)'
    elif 'bPrereqPower' in other:
        k = 'needs power (other)'
    elif 'PrereqOrTerrain' in other or 'PrereqOrFeature' in other or 'PrereqOrImprovement' in other:
        k = 'terrain / feature / improvement requirement (not set up)'
    else:
        k = 'OTHER - to look at'
    cls[k].append('%s[%s]%s' % (m.group(1), b, (' other=' + other) if other else ''))
for k, v in sorted(cls.items(), key=lambda x: -len(x[1])):
    print('%3d  %s' % (len(v), k))
    if k.startswith('OTHER') or k.startswith('terrain') or k.startswith('needs power'):
        for x in v:
            print('       ', x)
