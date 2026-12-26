# -*- coding: utf-8 -*-
"""READ-ONLY: look up display names / Types in names_existing_r8.tsv and in the other staged batches (substring, case-insensitive).
python names.py "Name one" "Name two" ..."""
import os, sys, glob, re
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
rows = open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()
staged = []
for p in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'MD' + os.sep in p:
        continue
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>([^<]+)</Tag>\s*<English>([^<]*)</English>', s):
        if not m.group(1).endswith(('_PEDIA', '_HELP', '_STRATEGY', '_QUOTE')):
            staged.append('%s\t%s\t%s' % (os.path.relpath(p, HZ), m.group(1), m.group(2)))
for q in sys.argv[1:]:
    ql = q.lower()
    hit = [r for r in rows if ql in r.lower()] + ['STAGED ' + r for r in staged if ql in r.lower()]
    print('== %s: %d' % (q, len(hit)))
    for h in hit[:12]:
        print('   ' + h[:160])
