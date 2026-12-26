# -*- coding: utf-8 -*-
"""probe.py - quick lookups in tools/hz_refs.json for batch QH (techs, buildings by name pattern).
Usage: python probe.py keys | tech REGEX | bld REGEX [xlo xhi [CLS]] | era ERA
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
cmd = sys.argv[1]
if cmd == 'keys':
    for k, v in R.items():
        print(k, type(v).__name__, len(v) if hasattr(v, '__len__') else '')
    sys.exit()
pat = re.compile(sys.argv[2]) if len(sys.argv) > 2 else re.compile('.')
techs = R['techs']
if cmd == 'tech':
    rows = [(v.get('x'), t, v.get('era'), v.get('enabled'), v.get('desc')) for t, v in techs.items() if pat.search(t)]
    for x, t, e, en, d in sorted(rows, key=lambda r: (r[0] or 0)):
        print('%4s %-45s %-22s %-30s %s' % (x, t, e, d, '' if en else 'DISABLED'))
elif cmd == 'bld':
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else -1
    hi = int(sys.argv[4]) if len(sys.argv) > 4 else 999
    cls = sys.argv[5] if len(sys.argv) > 5 else None
    B = R['buildings']
    rows = []
    for b, v in B.items():
        if not pat.search(b):
            continue
        tx = techs.get(v.get('tech'), {}).get('x')
        tx = tx if tx is not None else 0
        if not (lo <= tx <= hi):
            continue
        if cls and v.get('cls') != cls:
            continue
        if not v.get('live'):
            continue
        rows.append((tx, b, v))
    for tx, b, v in sorted(rows, key=lambda r: r[0]):
        print('%4s %-46s %-4s %-28s %-6s %s' % (tx, b, v.get('cls'), v.get('tech'), v.get('cost'), v.get('name')))
elif cmd == 'era':
    rows = [(v.get('x'), t) for t, v in techs.items() if v.get('era') == sys.argv[2] and v.get('enabled')]
    for x, t in sorted(rows):
        print('%4s %s' % (x, t))
