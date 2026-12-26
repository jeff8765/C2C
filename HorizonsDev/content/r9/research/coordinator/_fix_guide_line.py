# one-off: repair the line of ROUND9_GUIDE.md that a shell escape damaged (tab and carriage return inside paths)
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'ROUND9_GUIDE.md'))
s = io.open(P, encoding='utf-8', newline='').read()
lines = s.split('\n')
BS = chr(92)
n = 0
for i, l in enumerate(lines):
    if l.lstrip().startswith('(the sums:') and 'slots_check_r9.py' in l:
        lines[i] = ('  (the sums: `R9' + BS + 'tools_wip' + BS + 'slots_check_r9.py` section 5 against `R9' + BS +
                    'research' + BS + 'coordinator' + BS + 'live_sums_r9.py`).')
        n += 1
io.open(P, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
print('lines repaired:', n)
for i, l in enumerate(lines):
    if '\t' in l or '\r' in l:
        print('still odd:', i + 1, repr(l[:80]))
