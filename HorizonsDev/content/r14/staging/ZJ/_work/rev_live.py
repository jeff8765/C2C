# reviewer helper (r14-rev-f): print the installed Horizons text (pedia) of live buildings, by Type suffix.
#   python rev_live.py THAMES_MARINE_POLICE_OFFICE YORK_RETREAT ...   (BUILDING_HZ_ prefix implied)
import glob, io, os, re, sys

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *(['..'] * 6)))
G = os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')
want = ['TXT_KEY_BUILDING_HZ_%s_PEDIA' % k for k in sys.argv[1:]]
for f in glob.glob(os.path.join(G, '*.xml')):
    s = io.open(f, encoding='utf-8', errors='replace').read()
    for w in want:
        m = re.search(r'<Tag>%s</Tag>\s*<English>(.*?)</English>' % w, s, re.S)
        if m:
            print('## %s (%s)\n   %s\n' % (w[18:-6], os.path.basename(f), m.group(1).strip()[:900]))
