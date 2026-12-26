# -*- coding: utf-8 -*-
"""Puts r8_views.js (the round-8 views of the catalogue page: Crescendo, Destinies, Promotions, Faith and society, Animals and
cultures, and the round-8 parts of the Units and Tiles views) into template.html, replacing everything between the
"crescendo (round 8)" and "end of round 8" markers.  Run before assemble_page.py (as splice_perf.py)."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = '/* ---------- crescendo (round 8) ---------- */'
B = '/* ---------- end of round 8 ---------- */'
t = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8', newline='').read()
v = io.open(os.path.join(HERE, 'r8_views.js'), encoding='utf-8').read()
nl = '\r\n' if '\r\n' in t else '\n'
v = v.replace('\r\n', '\n').rstrip('\n')
assert v.startswith(A) and v.endswith(B) and t.count(A) == 1 and t.count(B) == 1, (t.count(A), t.count(B))
assert '</script' not in v.lower(), 'the view code must not close the script element'
i, j = t.index(A), t.index(B) + len(B)
new = t[:i] + v.replace('\n', nl) + t[j:]
if new != t:
    io.open(os.path.join(HERE, 'template.html'), 'w', encoding='utf-8', newline='').write(new)
    print('template.html: round-8 views replaced (%d -> %d characters)' % (j - i, len(v)))
else:
    print('template.html: round-8 views already up to date')
