# -*- coding: ascii -*-
"""Stage G3 proof (r12-bench3, 2026-12-02): test_stage.py --over-installed for the Act II model batches VK VL with a
held-back model (Lalibela) moved back into models_VL.tsv, on the sandbox of prove_over_installed.py (sbx/ = the game).

    python prove_over_installed_vl.py <work dir of prove_over_installed.py>

  A  install VK VL (no switch)          -> REFUSED (skyline: entries not the empty template), sandbox unchanged
  B  install VK VL --over-installed     -> exit 0; the art define changed ONLY in Lalibela's entry; Lalibela's 2 files
                                           created; the 34 installed VK / VL files swapped (same bytes); status
  C  remove                             -> exit 0, the art define VERIFIED, sandbox fingerprint (--art) 0 / 0 / 0
"""
import hashlib, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
FP = os.path.join(WORK, 'fp')
TS = os.path.join(TOOLS, 'test_stage.py')
ART = os.path.join(SBX, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml')
LALI = os.path.join(SBX, 'Assets', 'art', 'Terrain', 'Horizons', 'hz_wm_lalibela_churches', 'hz_wm_lalibela_churches.nif')
fails = []


def env():
    e = dict(os.environ, HZ_MOD_ROOT=SBX, PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_FINAL_ROOT'):
        e.pop(k, None)
    return e


def run(args, step):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=env(), cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'vl_out_%s.txt' % step), 'w', encoding='utf-8') as f:
        f.write('$ python %s\n(exit %d)\n%s\n' % (' '.join(args), r.returncode, out))
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    if not ok:
        fails.append(name)


def fp(name):
    p = os.path.join(FP, 'vl_' + name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], 'fp_' + name)
    return p


def same(a, b, step):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], 'diff_' + step)
    last = out.splitlines()[-1]
    print('    fingerprint %s: %s' % (step, last))
    return last.startswith('added 0, removed 0, changed 0,') and '\n  t ' not in out


def entries(p):
    t = open(p, 'rb').read().decode('ascii')
    return dict((m.group(1), m.group(0)) for m in re.finditer(r'\t\t<BuildingArtInfo>\n\t\t\t<Type>(ART_DEF_[A-Z0-9_]+)</Type>\n.*?\t\t</BuildingArtInfo>\n', t, re.S))


f0 = fp('start')
e0 = entries(ART)
rc, out = run([TS, 'install', 'VK', 'VL'], 'A')
check('A without the switch: REFUSED, nothing changed', rc == 1 and 'not the empty template' in out and
      not os.path.isfile(os.path.join(SBX, 'test_stage_manifest.json')) and same(f0, fp('A'), 'A'))
rc, out = run([TS, 'install', 'VK', 'VL', '--over-installed'], 'B')
e1 = entries(ART)
diff = sorted(k for k in set(e0) | set(e1) if e0.get(k) != e1.get(k))
check('B --over-installed exit 0; the art define differs only in Lalibela\'s entry (%s)' % diff,
      rc == 0 and diff == ['ART_DEF_BUILDING_HZ_LALIBELA_CHURCHES'] and 'hz_wm_lalibela_churches.nif' in e1[diff[0]])
check('B Lalibela\'s model created', os.path.isfile(LALI))
rc, out = run([TS, 'status'], 'B_status')
n = len([l for l in out.splitlines() if l.startswith('swapped (')])
check('B status lists %d swapped installed model files' % n, n == 34)
rc, out = run([TS, 'remove'], 'C')
check('C remove exit 0, skyline VERIFIED, Lalibela gone', rc == 0 and 'VERIFIED byte-identical' in out and not os.path.isfile(LALI))
check('C sandbox fingerprint 0 / 0 / 0', same(f0, fp('C'), 'C'))
print('ALL PASS' if not fails else 'FAILED: %s' % '; '.join(fails))
sys.exit(1 if fails else 0)
