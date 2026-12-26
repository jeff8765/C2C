# -*- coding: utf-8 -*-
"""Stage A proof of round 15's author tools (throw-away probe ZZ). Writes only inside content\\r15.

    python -B prove_r15.py          -> _proof\\prove_r15.txt; last line "PROOF: PASS" or "PROOF: FAIL (...)"

1. _make\\make_probe_r15.py writes the clean probe (staging\\_probe\\ZZ) and a faulted copy (_proof\\stage\\_probe\\ZZ).
2. validate_r15 on the clean probe: ERRORS: 0.  cost_r15 check: 0 PRICE lines.
3. validate_r15 on the faulted copy (HZ_R15_STAGING = _proof\\stage): every fault caught by its rule.
4. names_r15: a claim, the same name claimed by another batch (CLASH), a plan row of another batch (PLANNED), release.
5. Both probe folders are deleted; the claims file holds no ZZ row.
"""
import io
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.dirname(HERE)
PY = [sys.executable, '-B']
CLEAN = os.path.join(R15, 'staging', '_probe', 'ZZ')
ALT = os.path.join(HERE, '_proof', 'stage')
FAULT = os.path.join(ALT, '_probe', 'ZZ')
LOG = os.path.join(HERE, '_proof', 'prove_r15.txt')
EXPECT = [  # (fault, a line must contain all of these)
    ('F1 cut-off', ('BUILDING_HZ_ZZ_EARLY', 'R15-CUTOFF')),
    ('F2 doubling tag', ('BUILDING_HZ_ZZ_EVERY', 'R15-EVERY')),
    ('F3 price', ('BUILDING_HZ_ZZ_PRICE', 'breaks the mod cost table')),
    ('F4 unknown hook', ('EVENTTRIGGER_HZ_ZZ_HOOK', 'is neither in the mod')),
    ('F5 marker outside LK', ('BUILDING_HZ_LV_ALPHA_CENTAURI_S1', 'R15-MARK')),
    ('F6 Python file', ('R15-KIND a Python file',)),
    ('F7 TechInfo', ('TECH_HZ_ZZ_PROBE', 'R15-KIND')),
    ('F8 non-ASCII', ('R15-ASCII',)),
    ('F9 colon', ('BUILDING_HZ_ZZ_PRICE', 'R13-COLON')),
    ('F10 ungated story', ('EVENTTRIGGER_HZ_ZZ_LOOSE', 'R15-STORY')),
]


def run(args, env=None):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(PY + args, cwd=HERE, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.returncode, r.stdout.decode('utf-8', 'replace')


def main():
    out, fails = [], []
    rc, s = run([os.path.join('_make', 'make_probe_r15.py')])
    out.append('== make probe (rc %d)\n%s' % (rc, s))
    rc, s = run(['validate_r15.py', CLEAN])
    last = s.strip().splitlines()[-1] if s.strip() else ''
    out.append('== validate clean probe (rc %d): %s' % (rc, last))
    if last != 'ERRORS: 0  WARNINGS: 1' and not last.startswith('ERRORS: 0 '):
        fails.append('clean probe: ' + last)
        out.append(s)
    rc, s = run(['cost_r15.py', 'check', CLEAN])
    out.append('== cost check clean probe (rc %d)\n%s' % (rc, s))
    if rc:
        fails.append('cost check')
    rc, s = run(['validate_r15.py', FAULT], {'HZ_R15_STAGING': ALT})
    out.append('== validate faulted copy (rc %d): %s' % (rc, s.strip().splitlines()[-1]))
    lines = s.splitlines()
    for name, needles in EXPECT:
        hit = [l for l in lines if all(n in l for n in needles) and ('ERROR' in l)]
        out.append('  %-22s %s' % (name, ('caught: ' + hit[0].strip()[:150]) if hit else 'NOT CAUGHT'))
        if not hit:
            fails.append(name)
    rc1, s1 = run(['names_r15.py', '--mine', 'ZZ', 'BUILDING_HZ_ZZ_TEST="Zeta Claim Test"'])
    rc2, s2 = run(['names_r15.py', '--mine', 'LS', 'BUILDING_HZ_ZZ_TEST2="Zeta Claim Test"'])
    rc3, s3 = run(['names_r15.py', 'BUILDING_HZ_LV_HELIOPAUSE_OBSERVATORY="Heliopause Observatory"'])
    rc4, s4 = run(['names_r15.py', '--release', 'ZZ', 'BUILDING_HZ_ZZ_TEST'])
    rc5, s5 = run(['names_r15.py', '--claims', 'ZZ'])
    ok = ('CLAIMED for ZZ' in s1 and rc1 == 0, 'CLASH' in s2 and rc2 == 1, 'PLANNED' in s3 and 'batch LH' in s3,
          'released ZZ' in s4, s5.strip().endswith('0 claim(s) of ZZ'))
    out.append('== names: claim %s, clash for another batch %s, plan row of LH %s, release %s, no ZZ claim left %s'
               % tuple('ok' if x else 'FAIL' for x in ok))
    if not all(ok):
        fails.append('names')
        out += [s1, s2, s3, s4, s5]
    for d in (os.path.dirname(CLEAN), ALT):
        shutil.rmtree(d, ignore_errors=True)
    out.append('== probe folders deleted: %s' % (not os.path.exists(CLEAN) and not os.path.exists(FAULT)))
    out.append('PROOF: PASS' if not fails else 'PROOF: FAIL (%s)' % ', '.join(fails))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    io.open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out[1:]))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
