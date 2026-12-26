# -*- coding: utf-8 -*-
"""Checks that a rebuilt game DLL behaves exactly like the mod's own DLL.  Run from anywhere; the game must be closed.

    python verify_dll.py <variant> <saved game> [steps=iface,save,roundtrip,det1,det2]

<variant> is a name dllswap.py knows (rebuilt, rebuilt2, ...); <saved game> is a COPY of a big late-game save.

  iface      same machine type, sections, exported functions and imports as the original (the exe links by name)
  save       the save is loaded and every player's turn is processed once, on the original and on the variant; a
             digest of every city (population, food, production, culture, yields, commerce, happiness, health,
             connected resources, every building owned / active / buildable) and of every player's finances must be
             identical right after loading and after each player's turn
  roundtrip  the variant writes a save of that game; the original loads it and must arrive at the same digests
  det1 det2  a new game with fixed random seeds is played by the AI for 60 / 50 turns on both; the per-turn digest of
             all cities must be identical on every turn

Reference runs with the original DLL are kept in bench\\out\\ref_* and reused.  The DLL that was in use is put back.
Each game run opens the game in a small window for one to five minutes.
"""
import os, re, sys, io, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(os.path.dirname(HERE), 'bench')
OUT = os.path.join(BENCH, 'out')
PY = sys.executable


def sh(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, r.stdout + r.stderr


def in_use():
    return re.search(r'in use: (\S+)', sh([PY, os.path.join(HERE, 'dllswap.py'), 'status'])[1]).group(1)


def fp_lines(name):
    log = os.path.join(OUT, name, 'bench.log')
    if not os.path.isfile(log):
        return None
    lines = [re.sub(r' \([\d.]+ s\)$', '', l) for l in io.open(log, encoding='latin-1').read().splitlines() if l.startswith('FP ')]
    tsv = os.path.join(OUT, name, 'bench.log.cities.tsv')
    return lines, (io.open(tsv, 'rb').read() if os.path.isfile(tsv) else b'')


def t_lines(name):
    log = os.path.join(OUT, name, 'bench.log')
    if not os.path.isfile(log):
        return None
    txt = io.open(log, encoding='latin-1').read()
    if '\nDONE' not in txt:
        return None
    return [re.sub(r'^T (\d+) [\d.]+ ', r'T \1 ', l) for l in txt.splitlines() if l.startswith('T ')]


def run_fp(name, save, dll):
    return sh([PY, os.path.join(BENCH, 'ab.py'), name, save, 'dll=' + dll, 'ctl:fingerprint=2',
               r'stop=^FP t\d+ player=0 ', 'maxwait=600'])


DET = {'det1': (['turns=60', 'Era=C2C_ERA_CLASSICAL'], 60),
       'det2': (['turns=50', 'Era=C2C_ERA_INDUSTRIAL', 'maprandseed=777', 'syncrandseed=31337'], 50)}


def run_det(name, key, dll):
    sh([PY, os.path.join(HERE, 'dllswap.py'), 'use', dll])
    return sh([PY, os.path.join(BENCH, 'bench.py'), 'run', name, 'timeout=1500', 'autorun=1', 'quickstart=1',
               'WorldSize=WORLDSIZE_STANDARD', 'ctl:fingerprint=1'] + DET[key][0])


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    variant, save = sys.argv[1], sys.argv[2]
    steps = 'iface,save,roundtrip,det1,det2'
    for a in sys.argv[3:]:
        if a.startswith('steps='):
            steps = a[6:]
    steps = steps.split(',')
    before = in_use()
    results = []

    def note(step, ok, text):
        results.append((step, ok))
        print('%-10s %s  %s' % (step, 'PASS' if ok else 'FAIL', text), flush=True)

    try:
        if 'iface' in steps:
            rc, out = sh([PY, os.path.join(HERE, 'pecompare.py'),
                          os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'CvGameCoreDLL.dll.pre-horizons-perf.bak'),
                          os.path.join(HERE, 'dll', variant, 'CvGameCoreDLL.dll')])
            note('iface', 'compatible at the interface level' in out, (re.findall(r'exports: [^;]*', out) or ['?'])[0])
        ref = None
        if 'save' in steps or 'roundtrip' in steps:
            ref = fp_lines('ref_fp')
            if not ref or not ref[0]:
                run_fp('ref_fp', save, 'original')
                ref = fp_lines('ref_fp')
            if not ref or not ref[0]:
                note('save', False, 'the reference run with the original DLL produced no digests')
                ref = None
        if 'save' in steps and ref:
            run_fp('ver_%s_fp' % variant, save, variant)
            got = fp_lines('ver_%s_fp' % variant)
            ok = bool(got) and got == ref
            note('save', ok, '%d digest lines, %d city rows%s' % (len(ref[0]), ref[1].count(b'\n'),
                                                                 '' if ok else ' - DIFFERENT (compare bench\\out\\ref_fp and ver_%s_fp)' % variant))
        if 'roundtrip' in steps and ref:
            tmp = os.path.join(OUT, 'ver_%s_roundtrip.CivBeyondSwordSave' % variant)
            sh([PY, os.path.join(BENCH, 'ab.py'), 'ver_%s_rt_write' % variant, save, 'dll=' + variant, 'ctl:savetest=' + tmp,
                'stop=^SAVETEST 2', 'maxwait=600'])
            if not os.path.isfile(tmp):
                note('roundtrip', False, 'the variant did not write a save')
            else:
                run_fp('ver_%s_rt_read' % variant, tmp, 'original')
                got = fp_lines('ver_%s_rt_read' % variant)
                ok = bool(got) and got == ref
                note('roundtrip', ok, 'save written by %s, loaded by the original%s' % (variant, '' if ok else ' - DIFFERENT'))
                for f in (tmp, tmp + '.2nd'):
                    if os.path.isfile(f):
                        os.remove(f)
        for key in ('det1', 'det2'):
            if key not in steps:
                continue
            r = t_lines('ref_' + key)
            if not r or len(r) != DET[key][1]:
                run_det('ref_' + key, key, 'original')
                r = t_lines('ref_' + key)
            run_det('ver_%s_%s' % (variant, key), key, variant)
            g = t_lines('ver_%s_%s' % (variant, key))
            ok = bool(r) and len(r) == DET[key][1] and g == r
            first = ''
            if r and g and not ok:
                for a, b in zip(r, g):
                    if a != b:
                        first = ' - first difference: %s | %s' % (a, b)
                        break
            note(key, ok, '%s of %d turns identical%s' % (len(r) if ok else 'not all', DET[key][1], first))
    finally:
        sh([PY, os.path.join(HERE, 'dllswap.py'), 'use', before])
        print('DLL in use again: %s' % in_use())
        sh([PY, os.path.join(BENCH, 'bench.py'), 'steamstop'])      # only closes Steam if a run had to start it
    bad = [s for s, ok in results if not ok]
    print('RESULT for %s: %s' % (variant, 'ALL CHECKS PASSED' if results and not bad else 'FAILED: ' + ', '.join(bad) if bad else 'nothing was run'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
