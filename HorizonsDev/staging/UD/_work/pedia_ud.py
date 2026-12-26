# -*- coding: utf-8 -*-
"""READ-ONLY: print the live pedia text (English) of units, to avoid duplicating a subject.
python pedia_ud.py UNIT_A UNIT_B ..."""
import glob, os, re, sys
from live_ud import load, ln, kids, MOD

U = load('UnitInfo')
TXT = {}
for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*GameText*.xml'), recursive=True):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', s, re.S):
        TXT.setdefault(m.group(1).strip(), m.group(2))
for t in sys.argv[1:]:
    e = U.get(t)
    key = None
    if e is not None:
        for c in kids(e):
            if ln(c) == 'Civilopedia':
                key = (c.text or '').strip()
    print('=== %s (%s)' % (t, key))
    print(re.sub(r'\s+', ' ', TXT.get(key, '(none)'))[:1500])
