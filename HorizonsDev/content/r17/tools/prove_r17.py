# -*- coding: utf-8 -*-
"""Stage A proof of round 17's author tools (throw-away probe ZZ). Writes only inside content\\r17.

    python -B prove_r17.py          -> _proof\\prove_r17.txt; last line "PROOF: PASS" or "PROOF: FAIL (...)"

1. _make\\make_probe_r17.py writes the clean probe (staging\\_probe\\ZZ: an ordinary building at Trails, a World Wonder
   at Candle Making, a National Wonder at Philosophy - each with its art define and texts), a faulted copy
   (_proof\\stage\\_probe\\ZZ) and a proof plan (_proof\\plan_zz.tsv) in which ZZ owns three rows.
2. Clean probe: validate_r17 ERRORS: 0; cost_r17 check 0 PRICE / WEAK lines; value_r17 0 flagged.
3. Faulted copy (HZ_R17_STAGING = _proof\\stage, HZ_R17_PLAN = the proof plan): every fault caught by its rule, every
   value fault by its flag.
4. names_r17: a claim, the same name claimed by another batch (CLASH), release; no ZZ claim left.
5. value_r17 --proof ZL: the installed batch ZL scored through the tool equals the audit's building_values.tsv.
6. The probe folders and the proof plan are deleted.
"""
import io
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(HERE)
PY = [sys.executable, '-B']
CLEAN = os.path.join(R17, 'staging', '_probe', 'ZZ')
ALT = os.path.join(HERE, '_proof', 'stage')
FAULT = os.path.join(ALT, '_probe', 'ZZ')
PLAN = os.path.join(HERE, '_proof', 'plan_zz.tsv')
LOG = os.path.join(HERE, '_proof', 'prove_r17.txt')
EXPECT = [  # (fault, a line must contain all of these, level)
    ('F1 KIND zDepend merge', ('BUILDING_BAKERY', 'R17-KIND a zDepend_'), 'ERROR'),
    ('F1 KIND unit', ('UNIT_HZ_ZZ_PROBE', 'R17-KIND'), 'ERROR'),
    ('F1 KIND Python file', ('R17-KIND a Python file',), 'ERROR'),
    ('F2 HOME off plan', ('BUILDING_HZ_ZZ_OFFPLAN', 'R17-HOME <PrereqTech>TECH_AGRICULTURE is no plan technology'), 'ERROR'),
    ('F3 HOME later TechTypes', ('BUILDING_HZ_ZZ_LATE_TT', 'R17-HOME <TechTypes>TECH_BREAD_MAKING'), 'ERROR'),
    ('F4 HOME bGlobal', ('BUILDING_HZ_ZZ_GLOBAL_TT', 'R17-HOME', 'bGlobal'), 'ERROR'),
    ('F5 GENERAL religion', ('BUILDING_HZ_ZZ_FAITH', 'R17-GENERAL <PrereqReligion>'), 'ERROR'),
    ('F6 GENERAL culture unit', ('BUILDING_HZ_ZZ_CULTURE_ZETA', 'R17-GENERAL a culture-unit'), 'ERROR'),
    ('F7 GENERAL bonus not tradeable', ('BUILDING_HZ_ZZ_OIL_GATE', 'R17-GENERAL <Bonus>BONUS_OIL'), 'ERROR'),
    ('F8 GENERAL map category', ('BUILDING_HZ_ZZ_NO_MAP', 'R17-GENERAL <MapCategoryTypes>'), 'ERROR'),
    ('F9 LIFE', ('BUILDING_HZ_ZZ_SHORT_LIFE', 'R17-LIFE'), 'ERROR'),
    ('F10 ASCII', ('R17-ASCII',), 'ERROR'),
    ('F11 EVERY', ('BUILDING_HZ_ZZ_EVERY', 'R17-EVERY'), 'ERROR'),
    ('F12 price', ('BUILDING_HZ_ZZ_PRICE', 'breaks the mod cost table'), 'ERROR'),
    ('F12 colon', ('BUILDING_HZ_ZZ_PRICE', 'R13-COLON'), 'ERROR'),
    ('F13 PREFIX art tag', ('BUILDING_HZ_ZZ_ARTTAG', 'R17-PREFIX <ArtDefineTag>'), 'ERROR'),
    ('F14 PREFIX Type', ('BUILDING_ZZ_NOPREFIX', 'R17-PREFIX'), 'ERROR'),
    ('F15 HOME disabled', ('BUILDING_HZ_ZZ_DISABLED_TT', 'R17-HOME', 'DISABLED'), 'ERROR'),
    ('F16 NEED cap', ('R17-NEED batch ZZ holds',), 'ERROR'),
    ('F16 NEED row over', ('R17-NEED plan row TECH_CANDLE_MAKING',), 'WARN'),
    ('F16 MIX', ('R17-MIX',), 'WARN'),
]
VEXPECT = [  # (value fault, Type, flag)
    ('V1 OVERPOWERED', 'BUILDING_HZ_ZZ_HUGE', 'OVERPOWERED'),
    ('V1 ABOVE-P75', 'BUILDING_HZ_ZZ_HUGE', 'ABOVE-P75'),
    ('V2 ABOVE-1.6', 'BUILDING_HZ_ZZ_BIG_WONDER', 'ABOVE-1.6'),
    ('V3 NEAR-DUPLICATE', 'BUILDING_HZ_ZZ_TWIN_SEAT', 'NEAR-DUPLICATE'),
    ('V4 DOMINATED', 'BUILDING_HZ_ZZ_PLAIN', 'DOMINATED'),
    ('V5 NET-NEGATIVE', 'BUILDING_HZ_ZZ_SMOKE', 'NET-NEGATIVE'),
    ('V6 FOR-SHOW', 'BUILDING_HZ_ZZ_PRICE', 'FOR-SHOW'),
    ('V6 BELOW-MEDIAN', 'BUILDING_HZ_ZZ_PRICE', 'BELOW-MEDIAN'),
    ('V7 SHORT-LIVED', 'BUILDING_HZ_ZZ_SHORT_LIFE', 'SHORT-LIVED'),
]


def run(args, env=None):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(PY + args, cwd=HERE, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.returncode, r.stdout.decode('utf-8', 'replace')


def last(s):
    ls = s.strip().splitlines()
    return ls[-1] if ls else ''


def main():
    out, fails = [], []
    rc, s = run([os.path.join('_make', 'make_probe_r17.py')])
    out.append('== make probe (rc %d)\n%s' % (rc, s.strip()))
    rc, s = run(['validate_r17.py', CLEAN])
    out.append('== validate clean probe (rc %d): %s' % (rc, last(s)))
    if not last(s).startswith('ERRORS: 0 '):
        fails.append('clean probe: ' + last(s))
        out.append(s)
    rc, s = run(['cost_r17.py', 'check', CLEAN])
    out.append('== cost check clean probe (rc %d)\n%s' % (rc, s.strip()))
    if rc:
        fails.append('cost check')
    rc, s = run(['value_r17.py', CLEAN])
    out.append('== value clean probe (rc %d)\n%s' % (rc, s.strip()))
    if rc or ' 0 flagged' not in last(s):
        fails.append('value clean probe')
    env = {'HZ_R17_STAGING': ALT, 'HZ_R17_PLAN': PLAN}
    rc, s = run(['validate_r17.py', FAULT], env)
    out.append('== validate faulted copy (rc %d): %s' % (rc, last(s)))
    lines = s.splitlines()
    for name, needles, level in EXPECT:
        hit = [l for l in lines if all(n in l for n in needles) and level in l]
        out.append('  %-32s %s' % (name, ('caught: ' + hit[0].strip()[:150]) if hit else 'NOT CAUGHT'))
        if not hit:
            fails.append(name)
    if 'TOOL FAULT' in s:
        fails.append('validator TOOL FAULT')
    rc, s = run(['value_r17.py', FAULT], env)
    out.append('== value faulted copy (rc %d): %s' % (rc, last(s)))
    lines = s.splitlines()
    for name, t, flag in VEXPECT:
        hit = [l for l in lines if l.startswith(t + ' ') and flag in l]
        out.append('  %-32s %s' % (name, ('caught: ' + hit[0].strip()[:150]) if hit else 'NOT CAUGHT'))
        if not hit:
            fails.append(name)
    rc1, s1 = run(['names_r17.py', '--mine', 'ZZ', 'BUILDING_HZ_ZZ_TEST="Zeta Claim Test"'])
    rc2, s2 = run(['names_r17.py', '--mine', 'FP', 'BUILDING_HZ_ZZ_TEST2="Zeta Claim Test"'])
    rc3, s3 = run(['names_r17.py', 'BUILDING_HZ_ZZ_X="Bakery"'])
    rc4, s4 = run(['names_r17.py', '--release', 'ZZ', 'BUILDING_HZ_ZZ_TEST'])
    rc5, s5 = run(['names_r17.py', '--claims', 'ZZ'])
    rc6, s6 = run(['names_r17.py', '--claims', 'FP'])
    ok = ('CLAIMED for ZZ' in s1 and rc1 == 0, 'CLASH' in s2 and rc2 == 1, 'EXACT' in s3 and rc3 == 1,
          'released ZZ' in s4, last(s5).endswith('0 claim(s) of ZZ'), 'Zeta' not in s6)
    out.append('== names: claim %s, clash for another batch %s, live name clash %s, release %s, no ZZ claim left %s, '
               'no FP claim made %s' % tuple('ok' if x else 'FAIL' for x in ok))
    if not all(ok):
        fails.append('names')
        out += [s1, s2, s3, s4, s5]
    rc, s = run(['value_r17.py', '--proof', 'ZL'])
    out.append('== value_r17 --proof ZL: %s' % s.strip())
    if 'equal (within 0.01) for 39' not in s or 'equal for 39; audit flags equal for 39' not in s:
        fails.append('ZL proof')
    for d in (os.path.dirname(CLEAN), ALT):
        shutil.rmtree(d, ignore_errors=True)
    if os.path.isfile(PLAN):
        os.remove(PLAN)
    out.append('== probe folders and proof plan deleted: %s' % (not os.path.exists(CLEAN) and not os.path.exists(FAULT)
                                                            and not os.path.exists(PLAN)))
    out.append('PROOF: PASS' if not fails else 'PROOF: FAIL (%s)' % ', '.join(fails))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    io.open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out[1:]))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
