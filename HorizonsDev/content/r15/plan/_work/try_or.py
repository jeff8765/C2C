# try_or.py - dry-run helper: try OR sources / cells for one row of r15_rows.py, print the violations of each try
import re, subprocess, sys, os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wv', 'r14x', 'weave')
p = os.path.join(W, 'r15_rows.py')
name = sys.argv[1]
tries = sys.argv[2:]          # each: slot,row,OR name
orig = open(p, encoding='utf-8').read()
try:
    for t in tries:
        slot, row, orn = t.split(',', 2)
        out = []
        for ln in orig.splitlines():
            f = ln.split('|')
            if len(f) == 9 and f[1] == name:
                f[3], f[4], f[5] = slot, row, orn
                ln = '|'.join(f)
            out.append(ln)
        open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        r = ''
        for cmd in ('build', 'layout', 'check'):
            r = subprocess.run([sys.executable, 'techweave.py', cmd], cwd=W, capture_output=True, text=True).stdout
            if cmd == 'build' and ' 0 problems' not in r:
                break
        v = [l for l in r.splitlines() if 'VIOLATION' in l or 'violations' in l or 'problem' in l.lower()]
        print('==', t)
        for l in v:
            print('   ', l[:230])
finally:
    open(p, 'w', encoding='utf-8').write(orig)
