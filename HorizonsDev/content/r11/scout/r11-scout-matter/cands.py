# -*- coding: utf-8 -*-
"""Candidate rows of scout r11-scout-matter. Run: python cands.py
Validates every row against the LIVE tech files and the names registry, then writes
../candidates_r11-scout-matter.tsv. Rows live in rows_*.py (one file per domain)."""
import os, sys, re, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['tt.py', 'noop']
exec(open(os.path.join(HERE, 'tt.py'), encoding='utf-8').read().split("cmd, args = sys.argv[1], sys.argv[2:]")[0])
OUT = os.path.join(os.path.dirname(HERE), 'candidates_r11-scout-matter.tsv')
CUT = int(os.environ.get('CUT', '30'))
ERA = {'ANCIENT': (19, 33), 'CLASSICAL': (34, 44), 'MEDIEVAL': (45, 55), 'RENAISSANCE': (56, 69), 'INDUSTRIAL': (70, 84),
       'ATOMIC': (85, 104), 'INFORMATION': (105, 122), 'NANOTECH': (123, 136), 'TRANSHUMAN': (137, 149), 'STELLAR': (150, 164)}
C = []
def c(*a):
    C.append(a)
for f in sorted(glob.glob(os.path.join(HERE, 'rows_*.py'))):
    exec(open(f, encoding='utf-8').read())

allnames = {}
for f in regrows:
    allnames.setdefault(f[2].strip().lower(), []).append(f[0] + ':' + f[1])
for d in techs.values():
    allnames.setdefault(d['name'].lower(), []).append('tech:' + d['type'])
byn = {}
for d in techs.values():
    if not d['dis']:
        byn.setdefault(d['name'].lower(), d)

def res(n):
    d = byn.get(n.strip().lower())
    if not d:
        raise SystemExit('UNKNOWN or disabled tech: %r' % n)
    return d

def split(s):
    return [x.strip() for x in s.split(';') if x.strip()]

bad = 0
lines = ['\t'.join(['domain', 'type', 'name', 'era', 'from', 'also', 'to', 'note', 'dup_check', 'unlocks', 'rank'])]
seen = set()
for row in C:
    dom, suf, name, era, frm, also, to, note, dup, unl, rank = row
    typ = 'TECH_HZ_' + suf
    errs = []
    if typ in techs or any(f[1] == typ for f in regrows) or typ in seen:
        errs.append('type exists')
    seen.add(typ)
    if name.lower() in allnames:
        errs.append('name exists: %s' % allnames[name.lower()][:3])
    for txt in (name, note, dup, unl):
        if re.search(r'[^\x20-\x7e]', txt) or '%' in txt or re.search(r'[<>&]', txt):
            errs.append('non-ASCII or forbidden char in %r' % txt[:40])
    f = res(frm)
    al = [res(a) for a in split(also)]
    tl = [res(t) for t in split(to)]
    if not (1 <= len(tl) <= 3) or len(al) > 2:
        errs.append('to/also count')
    lo = max([f['x']] + [a['x'] for a in al]) + 1
    hi = min(t['x'] for t in tl) - 1
    elo, ehi = ERA[era]
    plo, phi = max(lo, elo, CUT + 1), min(hi, ehi)
    if phi < plo:
        errs.append('no column: from/also<=%d, to>=%d, era %d-%d, cut %d' % (lo - 1, hi + 1, elo, ehi, CUT))
    if not rank in 'ABC':
        errs.append('rank')
    fmt = lambda d: '%s (%s)' % (d['name'], d['type'])
    print('%-12s %-30s %-11s cols %3d-%3d  %s%s' % (dom, name, era, plo, phi, rank, ('  !! ' + '; '.join(errs)) if errs else ''))
    bad += bool(errs)
    lines.append('\t'.join([dom, typ, name, era, fmt(f), '; '.join(fmt(a) for a in al), '; '.join(fmt(t) for t in tl), note, dup, unl, rank]))
open(OUT, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')
print('%d rows, %d with errors -> %s' % (len(C), bad, OUT))
