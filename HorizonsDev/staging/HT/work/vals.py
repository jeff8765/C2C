# usage: python vals.py OUTFILE TAG [TAG...]   -> for each simple or block tag, list live buildings using it: name[class x cost]=value, sorted by tech column
import json, os, io, re, sys
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
W = os.path.join(S, "staging", "HT", "work")
d = json.load(io.open(os.path.join(W, "entries.json"), encoding='utf-8'))
E, order = d['E'], d['order']
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
B, T = R['buildings'], R['techs']
SHORT = [('BUILDING_', ''), ('SPECIALIST_', 'SP_'), ('UNITCOMBAT_', 'UC_'), ('PROPERTYSOURCE_CONSTANT', ''), ('PROPERTY_', 'P_'), ('TECH_', 'T_'), ('BONUS_', 'B_'), ('DOMAIN_', 'D_'), ('TERRAIN_', 'TR_'), ('PROMOTION_', 'PR_')]


def sh(s):
    for k, v in SHORT:
        s = s.replace(k, v)
    return s


def flat(el):
    ch = [c for c in el if isinstance(c.tag, str)]
    if not ch:
        return sh((el.text or '').strip())
    return '(' + ' '.join(flat(c) for c in ch) + ')'


argv = sys.argv[1:]
out = io.open(os.path.join(W, argv[0]), 'w', encoding='utf-8')
for tag in argv[1:]:
    rows = []
    for t in order:
        b = B.get(t)
        if not b or not b.get('live'):
            continue
        x = E[t][-1][1]
        if '<%s>' % tag not in x:
            continue
        el = etree.fromstring(x.encode('utf-8'))
        c = el.find(tag)
        if c is None:
            continue
        tx = T.get(b.get('tech') or '', {}).get('x', -1)
        rows.append((tx, '%s[%s x%s]=%s' % (t.replace('BUILDING_', ''), b.get('cls'), tx, flat(c))))
    rows.sort()
    out.write('\n== %s (%d live)\n' % (tag, len(rows)))
    # show those nearest the atomic era first but keep all if short
    if len(rows) > 60:
        near = [r for r in rows if 60 <= r[0] <= 95]
        out.write('   (showing %d with tech column 60-95)\n' % len(near))
        rows = near
    line = '  '
    for tx, s in rows:
        if len(line) + len(s) > 230:
            out.write(line + '\n')
            line = '  '
        line += s + ' ; '
    out.write(line + '\n')
out.close()
print('ok')
