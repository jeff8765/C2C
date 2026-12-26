# usage: python c2.py OUTFILE NAME [NAME...]        compact view of named buildings (BUILDING_ prefix optional)
#        python c2.py OUTFILE --rx REGEX [XMIN XMAX] compact view of all live buildings whose Type matches (optionally tech column range)
#        python c2.py OUTFILE --tag REGEX [XMIN XMAX] [CLASS]  compact view of live buildings whose XML matches regex
import json, os, io, re, sys
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
W = os.path.join(S, "staging", "HT", "work")
d = json.load(io.open(os.path.join(W, "entries.json"), encoding='utf-8'))
E, order = d['E'], d['order']
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
B, T = R['buildings'], R['techs']
SKIP = set('Type Description Civilopedia Strategy Help ArtDefineTag MovieDefineTag MapCategoryTypes iCost fVisibilityPriority bForceOverwrite ConstructSound'.split())
SHORT = [('BUILDING_', ''), ('SPECIALIST_', 'SP_'), ('UNITCOMBAT_', 'UC_'), ('PROPERTYSOURCE_CONSTANT', ''), ('PROPERTY_', 'P_'), ('TECH_', 'T_'), ('BONUS_', 'B_'), ('DOMAIN_', 'D_'), ('FLAVOR_', 'F_'), ('TERRAIN_', 'TR_'), ('FEATURE_', 'FE_'), ('PROMOTION_', 'PR_'), ('ADVISOR_', '')]


def sh(s):
    for k, v in SHORT:
        s = s.replace(k, v)
    return s


def flat(el):
    ch = [c for c in el if isinstance(c.tag, str)]
    if not ch:
        return sh((el.text or '').strip())
    return '(' + ' '.join(flat(c) for c in ch) + ')'


def show(out, t):
    b = B.get(t, {})
    tx = T.get(b.get('tech') or '', {}).get('x', -1)
    if t not in E:
        out.write('\n# %s NOT FOUND\n' % t)
        return
    fn, x = E[t][-1]
    el = etree.fromstring(x.encode('utf-8'))
    parts = []
    cm = {}
    for c in el:
        if c.tag in SKIP:
            continue
        if c.tag in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'):
            cm[c.tag] = (c.text or '').strip()
            continue
        parts.append('%s=%s' % (c.tag, flat(c)))
    if cm:
        parts.append('costmods=%s/%s/%s/%s' % (cm.get('iCostSizeModifier'), cm.get('iCostCountModifier'), cm.get('iCostMaterialsModifier'), cm.get('iCostComplexityModifier')))
    out.write('\n# %s [%s x%d %s cost %s live=%s %s] %s\n' % (t.replace('BUILDING_', ''), b.get('cls'), tx, (b.get('tech') or '').replace('TECH_', ''), b.get('cost'), b.get('live'), ','.join(b.get('cats') or []).replace('MAPCATEGORY_', ''), fn.replace('_CIV4BuildingInfos.xml', '')))
    line = '  '
    for p in parts:
        if len(line) + len(p) > 220:
            out.write(line + '\n')
            line = '  '
        line += p + ' ; '
    out.write(line + '\n')


def main(argv):
    out = io.open(os.path.join(W, argv[0]), 'w', encoding='utf-8')
    a = argv[1:]
    n = 0
    if a and a[0] in ('--rx', '--tag'):
        rx = re.compile(a[1])
        xmin = int(a[2]) if len(a) > 2 else -99
        xmax = int(a[3]) if len(a) > 3 else 9999
        cls = a[4] if len(a) > 4 else None
        rows = []
        for t in order:
            b = B.get(t)
            if not b or not b.get('live'):
                continue
            tx = T.get(b.get('tech') or '', {}).get('x', -1)
            if not (xmin <= tx <= xmax):
                continue
            if cls and b.get('cls') != cls:
                continue
            if a[0] == '--rx':
                if not rx.search(t):
                    continue
            elif not rx.search(E[t][-1][1]):
                continue
            rows.append((tx, t))
        rows.sort()
        for tx, t in rows:
            show(out, t)
            n += 1
    else:
        for t in a:
            if not t.startswith('BUILDING_'):
                t = 'BUILDING_' + t
            show(out, t)
            n += 1
    out.close()
    print('wrote', argv[0], n)


main(sys.argv[1:])
