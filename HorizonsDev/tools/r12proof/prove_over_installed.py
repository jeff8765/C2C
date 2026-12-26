# -*- coding: ascii -*-
"""Stage G1 proof (r12-bench3, 2026-12-02): test_stage.py --over-installed on a sandbox of the REAL game (KS installed).

    python prove_over_installed.py <work dir>          (the work dir should be OUTSIDE the mod folder)

  sbx/      tools/proofs_r12/sbx12.py make (the game as it is now, without a bench test stage)
  fin/      a partial install record (HZ_FINAL_ROOT): final/Assets' KS module / text files and hz_ft_* art folders
  Two installed KS models in sbx/ are made to differ from staging (bytes appended, the same bytes put into fin/), so
  the swap and the restore are visible; staging and the real game are only READ.
Cases:
  A  install KS (no switch)                  -> REFUSED as before, sandbox fingerprint unchanged, no manifest
  B  --over-installed, one KS file missing from the record -> REFUSED (foreign), unchanged, no manifest
  C  --over-installed                         -> exit 0, status lists every swapped file, the two models = staged bytes
  D  remove                                   -> exit 0, sandbox fingerprint (--art) 0 / 0 / 0 against the start
  E  install killed after the 10th copy, remove -> exit 0, fingerprint 0 / 0 / 0
  F  install, remove killed after the first put-back, status, remove again -> exit 0, fingerprint 0 / 0 / 0
"""
import hashlib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
REAL_FINAL = os.path.join(S, 'final', 'Assets')
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
FIN = os.path.join(WORK, 'fin')
FIN2 = os.path.join(WORK, 'fin_missing')
FP = os.path.join(WORK, 'fp')
TS = os.path.join(TOOLS, 'test_stage.py')
ALTERED = ['art/Terrain/Horizons/hz_ft_venus/hz_ft_cooling_crust_v1.nif',
           'art/Terrain/Horizons/hz_ft_venus/hz_ft_temperate_basins_v2.nif']
MISSING = 'art/Terrain/Horizons/hz_ft_venus/hz_ft_venus.dds'
fails = []


def env(final=FIN, kill=None):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, PYTHONDONTWRITEBYTECODE='1', HZ_FINAL_ROOT=final)
    e.pop('HZ_TEST_KILL_AT', None)
    if kill:
        e['HZ_TEST_KILL_AT'] = kill
    return e


def run(args, e, step):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'out_%s.txt' % step), 'w', encoding='utf-8') as f:
        f.write('$ python %s\n(exit %d)\n%s\n' % (' '.join(args), r.returncode, out))
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    sys.stdout.flush()
    if not ok:
        fails.append(name)
    return ok


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], env(), 'fp_' + name)
    return p


def same_fp(a, b, step):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env(), 'diff_' + step)
    last = out.splitlines()[-1]
    print('    fingerprint %s: %s' % (step, last))
    return re.match(r'added 0, removed 0, changed 0,', last) is not None and ' t ' not in out


def manifest():
    return os.path.isfile(os.path.join(SBX, 'test_stage_manifest.json'))


def main():
    if os.path.normcase(WORK).startswith(os.path.normcase(os.path.dirname(S))):
        raise SystemExit('use a work dir outside the mod folder')
    os.makedirs(FP, exist_ok=True)
    if not os.path.isdir(SBX):
        r = subprocess.run([sys.executable, os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], cwd=S)
        if r.returncode:
            raise SystemExit('sbx12 make failed')
    A = os.path.join(SBX, 'Assets')
    # the partial install record: KS's module / text files and the three hz_ft_* folders of final/Assets
    for fin in (FIN, FIN2):
        if os.path.isdir(fin):
            shutil.rmtree(fin)
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(REAL_FINAL, *sub)
            for f in os.listdir(d):
                if re.match(r'(zDepend_)?Horizons_KS_.*\.xml$', f):
                    os.makedirs(os.path.join(fin, 'Assets', *sub), exist_ok=True)
                    shutil.copy2(os.path.join(d, f), os.path.join(fin, 'Assets', *sub, f))
        for body in ('mars', 'moon', 'venus'):
            rel_ = os.path.join('art', 'Terrain', 'Horizons', 'hz_ft_' + body)
            shutil.copytree(os.path.join(REAL_FINAL, rel_), os.path.join(fin, 'Assets', rel_))
    os.remove(os.path.join(FIN2, 'Assets', *MISSING.split('/')))
    # two installed models differ from staging (in the sandbox and in its record alike)
    for r_ in ALTERED:
        p = os.path.join(A, *r_.split('/'))
        if not open(p, 'rb').read().endswith(b'G1PROOF'):
            with open(p, 'ab') as f:
                f.write(b'G1PROOF')
        shutil.copy2(p, os.path.join(FIN, 'Assets', *r_.split('/')))
        shutil.copy2(p, os.path.join(FIN2, 'Assets', *r_.split('/')))
    before = {r_: sha1(os.path.join(A, *r_.split('/'))) for r_ in ALTERED}
    staged = {r_: sha1(os.path.join(S, 'staging', 'KS', 'Assets', *r_.split('/'))) for r_ in ALTERED}
    check('setup: the two altered models differ from staging', all(before[r_] != staged[r_] for r_ in ALTERED))
    f0 = fp('start')

    rc, out = run([TS, 'install', 'KS', '--dll', 'rebuilt15'], env(), 'A_install_noswitch')
    check('A: without the switch REFUSED as before (exit 1, "exist in the game already")',
          rc == 1 and 'exist in the game already' in out and 'Nothing was changed' in out)
    check('A: no manifest, sandbox unchanged', not manifest() and same_fp(f0, fp('A'), 'A'))

    rc, out = run([TS, 'install', 'KS', '--dll', 'rebuilt15', '--over-installed'], env(FIN2), 'B_install_foreign')
    check('B: a KS file missing from the install record -> REFUSED (--over-installed), names it',
          rc == 1 and 'REFUSED (--over-installed)' in out and 'hz_ft_venus.dds' in out and 'not in the install record' in out)
    check('B: no manifest, sandbox unchanged', not manifest() and same_fp(f0, fp('B'), 'B'))

    rc, out = run([TS, 'install', 'KS', '--dll', 'rebuilt15', '--over-installed'], env(), 'C_install')
    check('C: --over-installed install exit 0', rc == 0)
    check('C: the two altered models now carry the staged bytes',
          all(sha1(os.path.join(A, *r_.split('/'))) == staged[r_] for r_ in ALTERED))
    rc, out = run([TS, 'status'], env(), 'C_status')
    n_sw = len([l for l in out.splitlines() if l.startswith('swapped (KS)')])
    check('C: status lists the swapped files (%d) with "staged bytes in place"' % n_sw,
          n_sw >= 30 and all('staged bytes in place' in l for l in out.splitlines() if l.startswith('swapped')))
    rc, out = run([TS, 'remove'], env(), 'D_remove')
    check('D: remove exit 0, "VERIFIED byte-identical"', rc == 0 and 'replaced installed files VERIFIED' in out and not manifest())
    check('D: the altered models back', all(sha1(os.path.join(A, *r_.split('/'))) == before[r_] for r_ in ALTERED))
    check('D: sandbox fingerprint 0 / 0 / 0 against the start', same_fp(f0, fp('D'), 'D'))

    rc, out = run([TS, 'install', 'KS', '--dll', 'rebuilt15', '--over-installed'], env(kill='copy'), 'E_install_killed')
    check('E: install killed after the 10th copy (exit 9), manifest left', rc == 9 and manifest())
    rc, out = run([TS, 'remove'], env(), 'E_remove')
    check('E: remove after the killed install exit 0', rc == 0 and not manifest())
    check('E: sandbox fingerprint 0 / 0 / 0', same_fp(f0, fp('E'), 'E'))

    rc, out = run([TS, 'install', 'KS', '--dll', 'rebuilt15', '--over-installed'], env(), 'F_install')
    check('F: install exit 0', rc == 0)
    rc, out = run([TS, 'remove'], env(kill='over_restore'), 'F_remove_killed')
    check('F: remove killed after the first put-back (exit 9), manifest left', rc == 9 and manifest())
    rc, out = run([TS, 'status'], env(), 'F_status')
    check('F: status after the killed remove shows one back, one still staged',
          'as before the test install' in out and 'staged bytes in place' in out)
    rc, out = run([TS, 'remove'], env(), 'F_remove_again')
    check('F: remove again exit 0', rc == 0 and not manifest())
    check('F: sandbox fingerprint 0 / 0 / 0', same_fp(f0, fp('F'), 'F'))
    print('ALL PASS' if not fails else 'FAILED: %s' % '; '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
