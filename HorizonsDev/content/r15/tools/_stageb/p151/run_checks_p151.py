"""Patch 15.1: every changed module's checks under python24.dll (and Python 3.11 where the harness supports it), outputs
into this folder; removes every .pyc / __pycache__ the runs leave under the staging trees (r14-tools, decision 24).
    python -B run_checks_p151.py"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HZ = os.path.dirname(os.path.dirname(R15))
PS = r'C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
LVd = os.path.join(R15, 'staging', 'LV')
LOd = os.path.join(R15, 'staging', 'LO')
RUNNER = os.path.join(LVd, '_work', 'py_check', 'run_py24.ps1')
JOBS = [  # name, script, dir, python 3 too
    ('LV test_lv', os.path.join(LVd, '_work', 'py_check', 'test_lv.py'), LVd, False),
    ('LV test_lv_review', os.path.join(LVd, '_work', 'py_check', 'test_lv_review.py'), LVd, False),
    ('LO test_lo', os.path.join(LOd, '_work', 'py_check', 'wrap_lo.py'), LOd, False),
    ('LO test_lo_review', os.path.join(LOd, '_work', 'py_check', 'wrap_lo_review.py'), LOd, False),
    ('DT test_dt', os.path.join(HZ, 'staging', 'DT', '_work', 'test_dt.py'), HZ, True),
    ('JK test_history', os.path.join(HZ, 'staging', 'JK', '_work', 'test_history.py'), HZ, True),
]
ROOTS = [os.path.join(HZ, 'staging'), os.path.join(R15, 'staging')]


def pycs():
    s = set()
    for r in ROOTS:
        for dp, dns, fns in os.walk(r):
            s.update(os.path.join(dp, f) for f in fns if f.endswith('.pyc'))
            s.update(os.path.join(dp, d) for d in dns if d == '__pycache__')
    return s


def tally(p):
    if not os.path.isfile(p):
        return 0, ['no output file']
    lines = open(p, encoding='latin-1').read().splitlines()
    fails = [l for l in lines if l.startswith('FAIL')]
    res = [l for l in lines if l.startswith('RESULT')]
    return sum(1 for l in lines if l.startswith('PASS')), fails + ([] if res else ['no RESULT line'])


before = pycs()
bad = 0
for name, script, d, py3 in JOBS:
    tag = name.replace(' ', '_')
    o = os.path.join(HERE, 'py24_%s.txt' % tag)
    if os.path.exists(o):
        os.remove(o)
    r = subprocess.run([PS, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', RUNNER, '-Script', script, '-Dir', d,
                        '-Out', o], capture_output=True, text=True)
    p, f = tally(o)
    bad += len(f) + (p == 0) + (r.returncode != 0)
    print('py24 %-20s exit %d PASS %4d FAIL %d' % (name, r.returncode, p, len(f)))
    for l in f[:8]:
        print('     ' + l[:220])
    if py3:
        o3 = os.path.join(HERE, 'py3_%s.txt' % tag)
        if os.path.exists(o3):
            os.remove(o3)
        r = subprocess.run([sys.executable, '-B', script, d, o3], capture_output=True, text=True, cwd=os.path.dirname(script))
        p, f = tally(o3)
        bad += len(f) + (p == 0)
        print('py3  %-20s exit %d PASS %4d FAIL %d %s' % (name, r.returncode, p, len(f), (r.stderr or '')[-160:].strip()))
        for l in f[:8]:
            print('     ' + l[:220])
new = pycs() - before
for x in new:
    shutil.rmtree(x) if os.path.isdir(x) else os.remove(x)
print('removed %d new .pyc / __pycache__' % len(new))
print('RESULT', 'ALL GREEN' if not bad else 'FAILURES %d' % bad)
