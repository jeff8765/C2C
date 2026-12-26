# -*- coding: utf-8 -*-
"""Puts perf_view.js (the Performance view of the catalogue page, with its measured numbers) into template.html,
replacing everything between the "performance" and the "notes" section markers.  Run before assemble_page.py."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = '/* ---------- performance ---------- */'
B = '/* ---------- notes ---------- */'
t = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8', newline='').read()
v = io.open(os.path.join(HERE, 'perf_view.js'), encoding='utf-8').read()
nl = '\r\n' if '\r\n' in t else '\n'
v = v.replace('\r\n', '\n').rstrip('\n') + '\n\n'
assert v.startswith(A) and t.count(A) == 1 and t.count(B) == 1, (t.count(A), t.count(B))
i, j = t.index(A), t.index(B)
new = t[:i] + v.replace('\n', nl) + t[j:]
if new != t:
    io.open(os.path.join(HERE, 'template.html'), 'w', encoding='utf-8', newline='').write(new)
    print('template.html: performance view replaced (%d -> %d characters)' % (j - i, len(v)))
else:
    print('template.html: performance view already up to date')
