# -*- coding: ascii -*-
"""Round 12 sandbox proof of the BENCH's test stages with the real engine (r12-tools, 2026-12-01).

    python prove_stage_rc1.py <sandbox mod root> [--dll rebuilt15-rc1] [--out <dir for the full outputs>]

<sandbox mod root> = a clean sbx12 copy of the game (e.g. prove_act1's work\sbx after its run: it ends at the start
bytes). Every test_stage step runs with HZ_MOD_ROOT=<sandbox>. Steps:
  0. refusal: install KA without --dll -> REFUSED, nothing changed
  1. Act I stage, defines switch OFF: install KA KB KT KS KE KP KX --dll <v>; DLL / schema / tech unit r12 / no
     block in GlobalDefinesAlt.xml; status; remove -> fingerprint 0 / 0 / 0
  2. the same with the switch ON (HZ_R12_DEFINES=core = what the file content/r12/engine/DEFINES_IN_CORE does):
     the block in GlobalDefinesAlt.xml; remove -> 0 / 0 / 0
  3. the whole round on one stage: KA KB KT KS KE KP KX VK VL JK --dll <v> (switch OFF): JK's blocks, KP's wrapper,
     the VK / VL models in the shared art define; remove -> 0 / 0 / 0
The full outputs of steps 1-3 are written to <out>/stage_<n>_<what>.txt (the "expected output" in R12_TOOLS.md).
"""
import hashlib, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
ARGS = sys.argv[1:]


def opt(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        v = ARGS[i + 1]
        del ARGS[i:i + 2]
        return v
    return default


DLLNAME = opt('--dll', 'rebuilt15-rc1')
OUT = opt('--out', HERE)
SBX = os.path.abspath(ARGS[0])
sys.path.insert(0, TOOLS)
import hz_r12  # noqa: E402
import strata_unit  # noqa: E402
SRC_DLL = os.path.join(strata_unit.variant_source(DLLNAME) or 'none', 'CvGameCoreDLL.dll')
TS = os.path.join(TOOLS, 'test_stage.py')
FP = os.path.join(SBX, '_fp_stage')
DLL = os.path.join(SBX, 'Assets', 'CvGameCoreDLL.dll')
SCHEMA = os.path.join(SBX, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml')
GDA = os.path.join(SBX, 'Assets', 'XML', 'GlobalDefinesAlt.xml')
ART = os.path.join(SBX, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml')
MAINUI = os.path.join(SBX, 'Assets', 'Python', 'Screens', 'CvMainInterface.py')
EVI = os.path.join(SBX, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
ACT1 = ['KA', 'KB', 'KT', 'KS', 'KE', 'KP', 'KX']
ALL = ACT1 + ['VK', 'VL', 'JK']
fails = []
if os.path.isfile(os.path.join(hz_r12.R12_DIR, 'engine', 'DEFINES_IN_CORE')):
    raise SystemExit('content/r12/engine/DEFINES_IN_CORE exists: the OFF position cannot be proven')
if os.path.isfile(os.path.join(SBX, 'test_stage_manifest.json')):
    raise SystemExit('a test stage is in the sandbox already')


def env(core=False, **kw):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_DEFINES', 'HZ_FINAL_ROOT', 'HZ_R12_ACTS', 'HZ_NO_R12'):
        e.pop(k, None)
    if core:
        e['HZ_R12_DEFINES'] = 'core'
    e.update(kw)
    return e


def run(args, e, show=0, save=None):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    if save:
        with open(os.path.join(OUT, save), 'w', encoding='utf-8') as f:
            f.write('$ python %s\n(exit %d)\n%s\n' % (' '.join(os.path.relpath(a, S) if os.path.isabs(a) else a for a in args),
                                                       r.returncode, out))
    if show:
        print('\n'.join('    | ' + l for l in out.splitlines()[-show:]))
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


def has(p, needle):
    return os.path.isfile(p) and needle in open(p, 'rb').read()


def fp(name):
    os.makedirs(FP, exist_ok=True)
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], env())
    return p


def fpdiff(a, b):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env())
    lines = out.splitlines()
    for l in [x for x in lines[:-1] if not x.startswith('  t ')][:8]:
        print('      ' + l)
    print('    fingerprint: ' + lines[-1])
    return lines[-1].startswith('added 0, removed 0, changed 0,')


def gen():
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import core_units as CU; print(CU.unit_round(%r))' % (TOOLS, SBX)], env())
    return out.strip().splitlines()[-1]


print('    sandbox %s, engine %s' % (SBX, DLLNAME))
f0 = fp('start')
D0, SC0, G0, A0, M0, E0 = sha(DLL), sha(SCHEMA), sha(GDA), sha(ART), sha(MAINUI), sha(EVI)

print('== 0. refusal without --dll')
rc, out = run([TS, 'install'] + ACT1, env(), save='stage_0_refusal.txt', show=2)
check('install of Act I without --dll refused (exit != 0, "REFUSED")', rc != 0 and 'REFUSED' in out)
check('nothing changed (no manifest, DLL / schema same bytes)',
      not os.path.isfile(os.path.join(SBX, 'test_stage_manifest.json')) and sha(DLL) == D0 and sha(SCHEMA) == SC0)


def stage(n, batches, core, what):
    pos = 'ON' if core else 'OFF'
    print('== %d. %s, defines switch %s' % (n, ' '.join(batches), pos))
    rc, out = run([TS, 'install'] + batches + ['--dll', DLLNAME], env(core), save='stage_%d_%s_install.txt' % (n, what), show=6)
    check('[%d] install exit 0' % n, rc == 0)
    check('[%d] DLL = %s, schema patched, tech unit r12' % (n, DLLNAME),
          sha(DLL) == sha(SRC_DLL) and has(SCHEMA, b'horizons-worldwright') and gen() == 'r12')
    check('[%d] GlobalDefinesAlt.xml: %s' % (n, 'the KA block present' if core else 'untouched'),
          has(GDA, b'horizons-worldwright-defines begin') if core else sha(GDA) == G0)
    check('[%d] KP wrapper in CvRandomEventInterface.py' % n, has(EVI, b'hzWorldwrightStoryTurn'))
    rc, out = run([TS, 'status'], env(core), save='stage_%d_%s_status.txt' % (n, what), show=0)
    check('[%d] status exit 0 and lists the batches' % n, rc == 0 and all(b in out for b in batches))
    rc, out = run([TS, 'remove'], env(core), save='stage_%d_%s_remove.txt' % (n, what), show=4)
    check('[%d] remove exit 0' % n, rc == 0)
    check('[%d] DLL, schema, GlobalDefinesAlt, art define, CvMainInterface, CvRandomEventInterface: start bytes' % n,
          (sha(DLL), sha(SCHEMA), sha(GDA), sha(ART), sha(MAINUI), sha(EVI)) == (D0, SC0, G0, A0, M0, E0))
    check('[%d] fingerprint 0 / 0 / 0' % n, fpdiff(f0, fp('after_%d' % n)))
    return out


stage(1, ACT1, False, 'act1_off')
stage(2, ACT1, True, 'act1_on')
print('== 3. the whole round on one stage')
rc, out = run([TS, 'install'] + ALL + ['--dll', DLLNAME], env(), save='stage_3_round_install.txt', show=6)
check('[3] install exit 0', rc == 0)
check('[3] JK blocks in CvMainInterface.py (4), KP wrapper, VK / VL models in the shared art define',
      open(MAINUI, 'rb').read().count(b'# horizons-history begin') == 4 and has(EVI, b'hzWorldwrightStoryTurn')
      and sha(ART) != A0 and sha(DLL) == sha(SRC_DLL) and gen() == 'r12')
rc, out = run([TS, 'status'], env(), save='stage_3_round_status.txt')
check('[3] status lists all ten batches', rc == 0 and all(b in out for b in ALL))
rc, out = run([TS, 'remove'], env(), save='stage_3_round_remove.txt', show=4)
check('[3] remove exit 0', rc == 0)
check('[3] fingerprint 0 / 0 / 0', fpdiff(f0, fp('after_3')))
check('[3] DLL, schema, GlobalDefinesAlt, art define, Python: start bytes',
      (sha(DLL), sha(SCHEMA), sha(GDA), sha(ART), sha(MAINUI), sha(EVI)) == (D0, SC0, G0, A0, M0, E0))
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
