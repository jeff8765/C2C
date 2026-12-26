# -*- coding: ascii -*-
"""Read-only helper of batch CP: grep names_existing_r8.tsv for many keywords at once.

    python look_names.py word1 "two words" ...
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
F = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')
rows = [ln.split('\t') for ln in io.open(F, encoding='utf-8').read().splitlines()[1:]]
for k in sys.argv[1:]:
    kl = k.lower()
    hits = [r for r in rows if kl in (r[1] + ' ' + (r[2] if len(r) > 2 else '')).lower()]
    print('== %s (%d)' % (k, len(hits)))
    for r in hits[:10]:
        print('   ' + ' | '.join(r[:8]))
