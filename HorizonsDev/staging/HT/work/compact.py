# usage: python compact.py OUTFILE CLASS XMIN XMAX [REGEX_ON_TYPE]
# prints every live building of the class whose tech column is in range, with its effect tags compacted on few lines
import json, os, io, re, sys
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
W = os.path.join(S, "staging", "HT", "work")
d = json.load(io.open(os.path.join(W, "entries.json"), encoding='utf-8'))
E, order = d['E'], d['order']
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
B, T = R['buildings'], R['techs']
SKIP = set('Type Description Civilopedia Strategy Help Advisor ArtDefineTag MovieDefineTag MapCategoryTypes iCost iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier fVisibilityPriority iMaxGlobalInstances iMaxPlayerInstances bForceOverwrite ConstructSound'.split())
SHORT = {'BUILDING_': '', 'SPECIALIST_': 'SP_', 'UNITCOMBAT_': 'UC_', 'PROPERTY_': 'P_', 'PROPERTYSOURCE_CONSTANT': '', 'TECH_': 'T_', 'BONUS_': 'B_', 'DOMAIN_': 'D_', 'FLAVOR_': 'F_', 'TERRAIN_': 'TR_', 'FEATURE_': 'FE_', 'PROMOTION_': 'PR_'}


def sh(s):
    for k, v in SHORT.items():
        s = s.replace(k, v)
    return s


def flat(el):
    ch = [c for c in el if isinstance(c.tag, str)]
    if not ch:
        return sh((el.text or '').strip())
    return '(' + ' '.join(flat(c) for c in ch) + ')'


def main(argv):
    outp, cls, xmin, xmax = argv[0], argv[1], int(argv[2]), int(argv[3])
    rx = re.compile(argv[4]) if len(argv) > 4 else None
    out = io.open(os.path.join(W, outp), 'w', encoding='utf-8')
    rows = []
    for t in order:
        b = B.get(t)
        if not b or not b.get('live') or b.get('cls') != cls:
            continue
        tx = T.get(b.get('tech') or '', {}).get('x', -1)
        if not (xmin <= tx <= xmax):
            continue
        if rx and not rx.search(t):
            continue
        if b.get('cats') != ['MAPCATEGORY_EARTH']:
            continue
        rows.append((tx, t, b))
    rows.sort()
    for tx, t, b in rows:
        fn, x = E[t][-1]
        el = etree.fromstring(x.encode('utf-8'))
        parts = []
        for c in el:
            if c.tag in SKIP:
                continue
            parts.append('%s=%s' % (c.tag, flat(c)))
        out.write('\n# %s [x%d %s cost %s]\n' % (t.replace('BUILDING_', ''), tx, (b.get('tech') or '').replace('TECH_', ''), b.get('cost')))
        line = '  '
        for p in parts:
            if len(line) + len(p) > 230:
                out.write(line + '\n')
                line = '  '
            line += p + ' ; '
        out.write(line + '\n')
    out.close()
    print('wrote', outp, len(rows))


main(sys.argv[1:])
