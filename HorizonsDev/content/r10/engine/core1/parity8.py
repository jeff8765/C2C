# -*- coding: utf-8 -*-
"""Round 10 "Strata", step E1: option-OFF / no-layer parity of a rebuilt8 variant against rebuilt7g (PREPARED, NOT
RUN by its author).  The same steps as HZ\\engine\\verify_dll.py, but the reference is a variant you name (default
rebuilt7g) instead of the shipped "original", and every run folder gets its own prefix, so nothing of verify_dll's
cached bench\\out\\ref_* is reused or overwritten.  The game must be closed; each step opens it (1-5 minutes).

    python parity8.py <variant> <saved game COPY> [ref=rebuilt7g] [steps=save,roundtrip,det1,det2] [tag=e1]

  save       both DLLs load the save and process every player's turn once; the state digests (every city and every
             player's finances, bench hook ctl:fingerprint=2) right after loading and after each player's turn must be
             identical
  roundtrip  the variant writes a save of that game; the REFERENCE loads it and must reach the same digests
  det1 det2  a new game with fixed seeds, 60 / 50 AI turns (verify_dll's settings); the per-turn city digests of both
             DLLs must be identical on every turn

Both variants must be folders of HZ\\engine\\dll (dllswap.py lists them).  The DLL in use before is put back.
Results: one line per step (PASS / FAIL); run folders bench\\out\\<tag>_<step>_<variant>.
"""
import os, re, sys, io, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
ENGINE = os.path.join(HZ, 'engine')
BENCH = os.path.join(HZ, 'bench')
OUT = os.path.join(BENCH, 'out')
PY = sys.executable

DET = {'det1': (['turns=60', 'Era=C2C_ERA_CLASSICAL'], 60),
       'det2': (['turns=50', 'Era=C2C_ERA_INDUSTRIAL', 'maprandseed=777', 'syncrandseed=31337'], 50)}


def sh(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, r.stdout + r.stderr


def in_use():
    m = re.search(r'in use: (\S+)', sh([PY, os.path.join(ENGINE, 'dllswap.py'), 'status'])[1])
    return m.group(1) if m else None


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


LIMITS = {'maxwait': '600', 'timeout': '1500'}      # r10-bench 2026-11-16: options maxwait= / timeout= (a big save
                                                    # on a loaded PC needs more than 600 s to load and play a turn)


def run_fp(name, save, dll):
    return sh([PY, os.path.join(BENCH, 'ab.py'), name, save, 'dll=' + dll, 'ctl:fingerprint=2',
               r'stop=^FP t\d+ player=0 ', 'maxwait=' + LIMITS['maxwait']])


def run_det(name, key, dll):
    sh([PY, os.path.join(ENGINE, 'dllswap.py'), 'use', dll])
    return sh([PY, os.path.join(BENCH, 'bench.py'), 'run', name, 'timeout=' + LIMITS['timeout'], 'autorun=1', 'quickstart=1',
               'WorldSize=WORLDSIZE_STANDARD', 'ctl:fingerprint=1'] + DET[key][0])


def first_diff(a, b):
    for x, y in zip(a, b):
        if x != y:
            return ' - first difference: %s | %s' % (x, y)
    if len(a) != len(b):
        return ' - %d against %d lines' % (len(a), len(b))
    return ''


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    variant, save = sys.argv[1], sys.argv[2]
    opts = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
    ref = opts.get('ref', 'rebuilt7g')
    tag = opts.get('tag', 'e1')
    steps = opts.get('steps', 'save,roundtrip,det1,det2').split(',')
    for k in LIMITS:
        if k in opts:
            LIMITS[k] = opts[k]
    for key in list(DET):          # r10-bench: det1turns= / det2turns= shorten a det run on a slow PC
        if key + 'turns' in opts:
            n = int(opts[key + 'turns'])
            DET[key] = (['turns=%d' % n] + [a for a in DET[key][0] if not a.startswith('turns=')], n)
    if not os.path.isfile(save):
        raise SystemExit('no such save: %s' % save)
    status = sh([PY, os.path.join(ENGINE, 'dllswap.py'), 'status'])[1]
    for v in (variant, ref):
        if ('available: %s ' % v) not in status:
            raise SystemExit('variant %s is not a folder of HZ\\engine\\dll:\n%s' % (v, status))
    before = in_use()
    results = []

    def note(step, ok, text):
        results.append((step, ok))
        print('%-10s %s  %s' % (step, 'PASS' if ok else 'FAIL', text), flush=True)

    try:
        r = None
        if 'save' in steps or 'roundtrip' in steps:
            run_fp('%s_fp_%s' % (tag, ref), save, ref)
            r = fp_lines('%s_fp_%s' % (tag, ref))
            if not r or not r[0]:
                note('save', False, 'the reference run (%s) produced no digests' % ref)
                r = None
        if 'save' in steps and r:
            run_fp('%s_fp_%s' % (tag, variant), save, variant)
            g = fp_lines('%s_fp_%s' % (tag, variant))
            ok = bool(g) and g == r
            note('save', ok, '%d digest lines, %d city rows%s' % (len(r[0]), r[1].count(b'\n'),
                 '' if ok else (first_diff(r[0], g[0] if g else []) or ' - city rows differ')))
        if 'roundtrip' in steps and r:
            tmp = os.path.join(OUT, '%s_rt_%s.CivBeyondSwordSave' % (tag, variant))
            sh([PY, os.path.join(BENCH, 'ab.py'), '%s_rtw_%s' % (tag, variant), save, 'dll=' + variant, 'ctl:savetest=' + tmp,
                'stop=^SAVETEST 2', 'maxwait=' + LIMITS['maxwait']])
            if not os.path.isfile(tmp):
                note('roundtrip', False, 'the variant did not write a save')
            else:
                run_fp('%s_rtr_%s' % (tag, ref), tmp, ref)
                g = fp_lines('%s_rtr_%s' % (tag, ref))
                ok = bool(g) and g == r
                note('roundtrip', ok, 'save written by %s, loaded by %s%s' % (variant, ref, '' if ok else ' - DIFFERENT'))
                for f in (tmp, tmp + '.2nd'):
                    if os.path.isfile(f):
                        os.remove(f)
        for key in ('det1', 'det2'):
            if key not in steps:
                continue
            run_det('%s_%s_%s' % (tag, key, ref), key, ref)
            a = t_lines('%s_%s_%s' % (tag, key, ref))
            run_det('%s_%s_%s' % (tag, key, variant), key, variant)
            b = t_lines('%s_%s_%s' % (tag, key, variant))
            ok = bool(a) and len(a) == DET[key][1] and a == b
            note(key, ok, '%s of %d turns identical%s' % (len(a) if ok else 'not all', DET[key][1],
                 '' if ok or not (a and b) else first_diff(a, b)))
    finally:
        if before:
            sh([PY, os.path.join(ENGINE, 'dllswap.py'), 'use', before])
    print('ALL PASS' if results and all(ok for _, ok in results) else 'NOT ALL PASS')


if __name__ == '__main__':
    main()
