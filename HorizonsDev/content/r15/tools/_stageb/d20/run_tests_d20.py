"""Decision 20: run LV's and LO's checks under the game's python24.dll and under Python 3.11 (r14-tools, 2026-12-06).
Writes the py24 outputs where the authors keep them (out_py24.txt / out_review_py24.txt) and the Python 3 outputs into
this folder; removes every .pyc the runs leave under the staging tree.
    python -B run_tests_d20.py"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
ST = os.path.join(R15, 'staging')
PS = r'C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
RUNS = [('LV', 'test_lv.py', 'out_py24.txt'), ('LV', 'test_lv_review.py', 'out_review_py24.txt'),
        ('LO', 'wrap_lo.py', 'out_py24.txt'), ('LO', 'wrap_lo_review.py', 'out_review_py24.txt')]


def tally(path):
    lines = open(path, encoding='latin-1').read().splitlines()
    p = sum(1 for l in lines if l.startswith('PASS'))
    f = [l for l in lines if l.startswith('FAIL')]
    return p, f


def pycs():
    out = []
    for dp, dns, fns in os.walk(ST):
        out += [os.path.join(dp, f) for f in fns if f.endswith('.pyc')]
        for d in dns:
            if d == '__pycache__':
                out.append(os.path.join(dp, d))
    return out


before = set(pycs())
bad = 0
for b, script, out in RUNS:
    d = os.path.join(ST, b)
    qc = os.path.join(d, '_work', 'py_check')
    o = os.path.join(qc, out)
    r = subprocess.run([PS, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(qc, 'run_py24.ps1'),
                        '-Script', os.path.join(qc, script), '-Dir', d, '-Out', o], capture_output=True, text=True)
    p, f = tally(o)
    bad += len(f) + (r.returncode != 0) + (p == 0)
    print('py24 %s %-18s exit %d  PASS %d  FAIL %d %s' % (b, script, r.returncode, p, len(f), (r.stderr or '')[-200:].strip()))
    for l in f:
        print('    ' + l[:220])
    # Python 3.11: the scripts take (dir, out) as argv when HZ_DIR is not given
    o3 = os.path.join(HERE, 'py3_%s_%s.txt' % (b, script[:-3]))
    r = subprocess.run([sys.executable, '-B', os.path.join(qc, script), d, o3], capture_output=True, text=True, cwd=qc)
    if os.path.isfile(o3):
        p, f = tally(o3)
    else:
        p, f = 0, ['no output: ' + (r.stderr or r.stdout)[-300:]]
    bad += len(f) + (p == 0)
    print('py3  %s %-18s exit %d  PASS %d  FAIL %d' % (b, script, r.returncode, p, len(f)))
    for l in f:
        print('    ' + l[:300])
new = [x for x in pycs() if x not in before]
for x in new:
    if os.path.isdir(x):
        import shutil
        shutil.rmtree(x)
    else:
        os.remove(x)
print('removed %d new .pyc / __pycache__; left: %d' % (len(new), len(pycs())))
print('RESULT', 'ALL GREEN' if not bad else 'FAILURES %d' % bad)
