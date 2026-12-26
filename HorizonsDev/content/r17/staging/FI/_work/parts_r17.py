# -*- coding: ascii -*-
"""Read-only: value parts (audit model, via content\\r17\\tools\\value_r17.py) of every staged building of a folder.
    python -B parts_r17.py <staging folder> [TYPE_SUBSTRING]"""
import os
import sys

sys.dont_write_bytecode = True
R17 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, os.path.join(R17, 'tools'))
import value_r17 as V  # noqa: E402

g = V.live()[0]
pat = sys.argv[2] if len(sys.argv) > 2 else ''
for t, tg, src in V.staged_entries(sys.argv[1]):
    if pat not in t:
        continue
    r = V.score(g, t, tg, src)
    ps = sorted(r['parts'].items(), key=lambda x: -abs(x[1]))
    print('%-44s %6.2f  %s' % (t[12:], r['v'], ', '.join('%s %.2f' % (k, v) for k, v in ps)))
