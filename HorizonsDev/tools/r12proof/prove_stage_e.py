# -*- coding: ascii -*-
"""Stage E dry run on a sandbox that mirrors the REAL game NOW (Acts II + III installed, engine rebuilt14) - r12-tools,
2026-12-02 (DECISIONS_R12 22: Act I goes in with rc2 under the final name rebuilt15).

    python prove_stage_e.py <work dir> [--dll rebuilt15]

  sbx/     tools/proofs_r12/sbx12.py make (refused unless the copy runs rebuilt14 and holds JK VK VL)
  final/   HZ_MOD_ROOT=sbx HZ_FINAL_ROOT=final assemble.py --no-pack-models --dll rebuilt15 --r12-acts=I,II,III
Steps (the bench's A1 C1 I1 V1 I2, then removal of Act I ALONE and a second install):
  A1 assemble; C1 check --dll; I1 install --dll; V1 check --deep --dll; I2 install again (0 files);
  R1 remove KA KB KT KS KE KP KX -> rebuilt14, tech unit r11, Acts II + III untouched, fingerprint 0 / 0 / 0;
  I3 install again -> V2 check --deep. The full outputs go to <work>/out_<step>.txt (the bench's expected lines).
"""
import hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
ARGS = sys.argv[1:]
DLLNAME = 'rebuilt15'
if '--dll' in ARGS:
    i = ARGS.index('--dll')
    DLLNAME = ARGS[i + 1]
    del ARGS[i:i + 2]
WORK = os.path.abspath(ARGS[0])
SBX = os.path.join(WORK, 'sbx')
FIN = os.path.join(WORK, 'final')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
R11FP = os.path.join(TOOLS, 'fingerprint_before_install_r12.json')
ACT1 = ['KA', 'KB', 'KT', 'KS', 'KE', 'KP', 'KX']
fails = []
os.makedirs(FP, exist_ok=True)
sys.path.insert(0, TOOLS)
import strata_unit  # noqa: E402
SRC_DLL = os.path.join(strata_unit.variant_source(DLLNAME), 'CvGameCoreDLL.dll')
D14 = os.path.join(S, 'engine', 'dll', 'rebuilt14', 'CvGameCoreDLL.dll')


def env(final=None):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_R11_FP=R11FP, PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R10_DLL', 'HZ_R12_DEFINES', 'HZ_FINAL_ROOT'):
        e.pop(k, None)
    if final:
        e['HZ_FINAL_ROOT'] = final
    return e


def run(args, e, step):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'out_%s.txt' % step), 'w', encoding='utf-8') as f:
        f.write('$ python %s\n(exit %d)\n%s\n' % (' '.join(os.path.relpath(a, S) if os.path.isabs(a) and a.startswith(S) else a for a in args),
                                                   r.returncode, out))
    sys.stdout.flush()
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    sys.stdout.flush()
    if not ok:
        fails.append(name)
    return ok


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], env(), 'fp_' + name)
    return p


def fpdiff(a, b):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env(), 'diff')
    lines = out.splitlines()
    for l in [x for x in lines[:-1] if not x.startswith('  t ')][:8]:
        print('      ' + l)
    print('    fingerprint: ' + lines[-1])
    return lines[-1].startswith('added 0, removed 0, changed 0,')


def gen():
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import core_units as CU; print(CU.unit_round(%r))' % (TOOLS, SBX)], env(), 'gen')
    return out.strip().splitlines()[-1]


def installed():
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; print(" ".join(sorted(I.r12_installed())))' % TOOLS], env(), 'inst')
    return out.strip().splitlines()[-1].split()


def show(out, pats, n=40):
    for l in [l for l in out.splitlines() if any(re.search(p, l) for p in pats)][:n]:
        print('    | ' + l[:210])


A = os.path.join(SBX, 'Assets')
PY = os.path.join(A, 'Python')
W = {'dll': os.path.join(A, 'CvGameCoreDLL.dll'), 'schema': os.path.join(A, 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml'),
     'gda': os.path.join(A, 'XML', 'GlobalDefinesAlt.xml'), 'init': os.path.join(A, 'Config', 'init.xml'),
     'mainui': os.path.join(PY, 'Screens', 'CvMainInterface.py'), 'evi': os.path.join(PY, 'EntryPoints', 'CvRandomEventInterface.py'),
     'artdef': os.path.join(A, 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml'),
     'wn_impr': os.path.join(A, 'Modules', 'Horizons', 'Horizons_WN_CIV4ImprovementInfos.xml'),
     'wn_build': os.path.join(A, 'Modules', 'Horizons', 'Horizons_WN_CIV4BuildInfos.xml'),
     'ph': os.path.join(A, 'Modules', 'Horizons', 'Horizons_PH_CIV4BuildingInfos.xml'),
     'kz': os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_KZ_CIV4GameText.xml'),
     'kadef': os.path.join(A, 'Modules', 'Horizons', 'Horizons_KA_GlobalDefines.xml'),
     'hist': os.path.join(PY, 'Contrib', 'HzHistory.py')}


def has(k, needle):
    return os.path.isfile(W[k]) and needle in open(W[k], 'rb').read()


# ---------------------------------------------------------------------------------------------- 0. sandbox
if os.path.isfile(os.path.join(TOOLS, 'test_stage_manifest.json')):
    raise SystemExit('a test stage is in the game - wait')
if not os.path.isdir(SBX):
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], dict(os.environ), 'sbx')
    check('sandbox made', rc == 0)
if not check('the sandbox runs rebuilt14 and holds Acts II + III (JK VK VL)', sha(W['dll']) == sha(D14) and installed() == ['JK', 'VK', 'VL']):
    raise SystemExit(1)
START = dict((k, sha(p)) for k, p in W.items())
models = len([1 for d, _, fs in os.walk(os.path.join(A, 'art', 'Terrain', 'Horizons')) for f in fs if f.startswith('hz_wm_') and f.endswith('.nif')])
print('    wonder models in the sandbox: %d' % models)
f0 = fp('start')

# ---------------------------------------------------------------------------------------------- A1 C1
if not os.path.isdir(FIN):
    rc, out = run([os.path.join(TOOLS, 'assemble.py'), '--no-pack-models', '--dll', DLLNAME, '--r12-acts=I,II,III'], env(FIN), 'A1_assemble')
    show(out, [r'^=== round 12', r'^=== round 12 re-homes', r'apply: \d+ lines', r'^=== staging', r'WITH FAILURES', r'^assembly complete'])
    check('A1 assemble --r12-acts=I,II,III --dll %s exit 0' % DLLNAME, rc == 0 and 'assembly complete' in out)
rc, out = run([INT, 'check', '--dll', DLLNAME], env(FIN), 'C1_check')
show(out, [r'^files:', r'will replace', r'^round 12', r'!!!', r'generation installed', r'engine unit', r'\(apply_core_patch'])
check('C1 check --dll %s exit 0, no "!!!"' % DLLNAME, rc == 0 and '!!!' not in out)

# ---------------------------------------------------------------------------------------------- I1 V1 I2
rc, out = run([INT, 'install', '--dll', DLLNAME], env(FIN), 'I1_install')
show(out, [r'^round 12', r'round-11 state', r'engine unit', r'^installed \d+', r'tech unit', r'core patch', r'patched', r'verified'], 30)
check('I1 install --dll %s exit 0' % DLLNAME, rc == 0)
check('I1 DLL = %s, tech unit r12, schema patched' % DLLNAME, sha(W['dll']) == sha(SRC_DLL) and gen() == 'r12' and has('schema', b'horizons-worldwright'))
check('I1 re-homes in the game copy (WN improvement + build, PH) and KZ links Dikes and Sluices',
      all(has(k, b'hz-rehome r12') for k in ('wn_impr', 'wn_build', 'ph')) and has('kz', b'[LINK=TECH_HZ_DIKES_AND_SLUICES]'))
check('I1 KP\'s init.xml line beside JK\'s, KP\'s wrapper in CvRandomEventInterface.py, JK\'s 4 blocks kept',
      has('init', b'horizons-worldwright') and open(W['init'], 'rb').read().count(b'<!-- horizons-history begin') == 1
      and has('evi', b'hzWorldwrightStoryTurn') and open(W['mainui'], 'rb').read().count(b'# horizons-history begin') == 4
      and sha(W['hist']) == START['hist'])
check('I1 the defines in the module file, NOT in GlobalDefinesAlt.xml (switch off)',
      has('kadef', b'HZ_CHANNEL_EDGES_PER_CITY') and sha(W['gda']) == START['gda'])
check('I1 Act II models still in the shared art define', has('artdef', b'hz_wm_pantheon'))
rc, out = run([INT, 'check', '--deep', '--dll', DLLNAME], env(FIN), 'V1_check_deep')
show(out, [r'^files:', r'^round 12', r'!!!', r'generation installed'])
check('V1 check --deep exit 0, every file same, no "!!!", installed = JK KA KB KE KP KS KT KX VK VL',
      rc == 0 and '!!!' not in out and "'CHANGE'" not in out and "'new'" not in out
      and installed() == sorted(ACT1 + ['JK', 'VK', 'VL']))
rc, out = run([INT, 'install', '--dll', DLLNAME], env(FIN), 'I2_install_again')
check('I2 a second install: installed 0 files', rc == 0 and 'installed 0 files' in out)

# ---------------------------------------------------------------------------------------------- R1 (Act I alone)
rc, out = run([INT, 'remove'] + ACT1, env(FIN), 'R1_remove_act1')
show(out, [r'engine', r'tech unit', r'core patch', r'^removed', r'NOTE', r'revert'], 20)
check('R1 remove %s exit 0' % ' '.join(ACT1), rc == 0)
check('R1 DLL back to rebuilt14, tech unit r11, schema / GlobalDefinesAlt / init / event interface back',
      sha(W['dll']) == sha(D14) and gen() == 'r11' and all(sha(W[k]) == START[k] for k in ('schema', 'gda', 'init', 'evi')))
check('R1 Acts II + III untouched (installed JK VK VL; art define, CvMainInterface, HzHistory the start bytes)',
      installed() == ['JK', 'VK', 'VL'] and all(sha(W[k]) == START[k] for k in ('artdef', 'mainui', 'hist')))
check('R1 fingerprint 0 / 0 / 0 against the start', fpdiff(f0, fp('after_R1')))

# ---------------------------------------------------------------------------------------------- I3 V2
rc, out = run([INT, 'install', '--dll', DLLNAME], env(FIN), 'I3_install_again')
check('I3 install again exit 0, tech unit r12, DLL %s' % DLLNAME, rc == 0 and gen() == 'r12' and sha(W['dll']) == sha(SRC_DLL))
rc, out = run([INT, 'check', '--deep', '--dll', DLLNAME], env(FIN), 'V2_check_deep')
check('V2 check --deep exit 0, no "!!!"', rc == 0 and '!!!' not in out)
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
