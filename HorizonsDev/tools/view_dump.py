# -*- coding: utf-8 -*-
"""Print the game's own help text for items of a help dump (bench ctl:dump=...), symbols decoded.

    python tools/view_dump.py <dump.tsv> [type fragment ...]
"""
import io, re, sys
rows = [l.rstrip('\n').split('\t') for l in io.open(sys.argv[1], encoding='utf-8')]
sym = {}
for r in rows:
    if r[0] == 'symbol' and len(r) >= 3:
        sym[int(r[1])] = r[2]
want = [a.upper() for a in sys.argv[2:]]


def clean(t):
    out = []
    for ch in t:
        o = ord(ch)
        if o in sym:
            out.append('[' + sym[o].replace('_CHAR', '').replace('YIELD_', '').replace('COMMERCE_', '').replace('PROPERTY_', '').replace('BONUS_', '').lower() + ']')
        elif o < 128:
            out.append(ch)
        else:
            out.append('?')
    return re.sub(r'<[^>]+>', '', ''.join(out))


for r in rows:
    if len(r) >= 4 and r[0] != 'symbol' and (not want or any(w in r[1] for w in want)):
        sys.stdout.write('== %s | %s | %s\n   %s\n' % (r[0], r[1], r[2].encode('ascii', 'replace').decode(), clean(r[3]).replace('\n', '\n   ')))
