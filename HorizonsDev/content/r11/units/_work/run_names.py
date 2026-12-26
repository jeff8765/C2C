# -*- coding: utf-8 -*-
"""Run tools\\names_r11.py on every planned Type="name" pair -> names_check.txt (exit code recorded)."""
import io, os, subprocess, sys
from plan_rows import ROWS
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
args = [sys.executable, os.path.join(HZ, 'tools', 'names_r11.py')]
for r in ROWS:
    args.append('UNIT_HZ_%s=%s' % (r[1], r[2]))
p = subprocess.run(args, capture_output=True, text=True, cwd=HZ)
io.open(os.path.join(HERE, 'names_check.txt'), 'w', encoding='utf-8').write(p.stdout + '\n' + p.stderr + '\nEXIT %d\n' % p.returncode)
print('exit', p.returncode, 'lines', len(p.stdout.splitlines()))
