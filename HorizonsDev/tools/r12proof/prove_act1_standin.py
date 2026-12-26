# -*- coding: ascii -*-
"""Round 12 sandbox proof of the REAL install path for Act I (and all three acts at once) - r12-tools, 2026-12-01.

    python prove_act1.py <work dir>

With what is staged NOW (KA KB KT KS KE KP; KU / KX not yet) and the round-12 weave output content/r12/weave/out.
No rebuilt15 DLL exists yet: the sandbox's variants home gets a STAND-IN "rebuilt15-proof" (a copy of
engine/dll/rebuilt13 - a different real DLL; the proof is about files, not about what the DLL does).
  sbx/        tools/proofs_r12/sbx12.py make (a bench test stage in the game is undone in the COPY)
  final_1/    HZ/final + gather --r12-acts=I + pack --no-manifest --standins          (Act I)
  final_all/  HZ/final + gather --r12-acts=I,II,III + pack --no-manifest --standins --skyline=VK   (the round)
Steps (HZ_MOD_ROOT=sbx, HZ_R11_FP=the sandbox's own fingerprint): check; install Act I --dll rebuilt15-proof; check
--deep; install again (0 files); remove Act I (round 11's unit, the DLL and the round-11 files back) -> fingerprint
0 / 0 / 0; install the whole round; check --deep; remove all -> 0 / 0 / 0. The game is never touched.
"""
import hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
F1, FALL = os.path.join(WORK, 'final_1'), os.path.join(WORK, 'final_all')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
sys.path.insert(0, TOOLS)
import hz_r12  # noqa: E402
fails = []


def base_final():
    """The round-11 final the sandbox's game was installed from: the newest kept copy backups/final_r11_* (the bench's K1
    step; HZ/final may be in the middle of another assembly), else HZ/final. It must hold 6383 files and the fonts."""
    import glob
    kept = sorted(glob.glob(os.path.join(S, 'backups', 'final_r11_*')), key=os.path.getmtime)
    for cand in ([kept[-1]] if kept else []) + [os.path.join(S, 'final')]:
        n = sum(len(f) for _, _, f in os.walk(os.path.join(cand, 'Assets')))
        if n == 6383 and os.path.isfile(os.path.join(cand, 'Assets', 'res', 'Fonts', 'GameFont.tga')):
            return cand
    raise SystemExit('no complete round-11 final (6383 files with the fonts) in backups/final_r11_* or final/')


BASE_FINAL = base_final()
print('    base final: %s' % BASE_FINAL)


def env(final=None):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_R11_FP=os.path.join(FP, 'start.json'), PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R10_DLL'):
        e.pop(k, None)
    if final:
        e['HZ_FINAL_ROOT'] = final
    return e


def run(args, e, show=20, label=None):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'log.txt'), 'a', encoding='utf-8') as f:
        f.write('\n\n##### %s\n%s\n' % (label or ' '.join(args), out))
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


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], env(), show=0, label='fp ' + name)
    return p


def fpdiff(a, b):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env(), show=0, label='diff')
    lines = out.splitlines()
    for l in [x for x in lines[:-1] if not x.startswith('  t ')][:10]:
        print('      ' + l)
    print('    fingerprint: ' + lines[-1])
    return lines[-1].startswith('added 0, removed 0, changed 0,')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def gen():
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import core_units as CU; print(CU.unit_round(%r))' % (TOOLS, SBX)],
                  env(), show=0, label='gen')
    return out.strip().splitlines()[-1]


ART = os.path.join(SBX, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml')
SCHEMA = os.path.join(SBX, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml')
DLL = os.path.join(SBX, 'Assets', 'CvGameCoreDLL.dll')
os.makedirs(FP, exist_ok=True)

# ---------------------------------------------------------------------------------------------- 0. sandbox, finals
if not os.path.isdir(SBX):
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], dict(os.environ), show=6, label='sbx12 make')
    check('sandbox made', rc == 0)
fp11 = json.load(open(os.path.join(TOOLS, 'fingerprint_after_install_r11.json')))
clean = (sha(ART) == fp11['Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Building.xml'][2] and
         not any(os.path.isfile(os.path.join(SBX, 'Assets', *r.split('/'))) for r in hz_r12.PACK_FILES))
if not check('the sandbox is the round-11 game (art define = the round-11 install\'s, no round-12 pack file)', clean):
    raise SystemExit(1)
var = os.path.join(SBX, 'HorizonsDev', 'engine', 'dll', 'rebuilt15-proof')
os.makedirs(var, exist_ok=True)
for f in ('CvGameCoreDLL.dll', 'CvGameCoreDLL.pdb'):
    shutil.copy2(os.path.join(S, 'engine', 'dll', 'rebuilt13', f), os.path.join(var, f))
f0 = fp('start')
D0, SC0 = sha(DLL), sha(SCHEMA)
a1 = [b for b in hz_r12.act_batches('I') if hz_r12.staged(b)]
print('    Act I batches staged now: %s' % ' '.join(a1))
MODELS = ','.join(b for b in hz_r12.act_batches('II') if hz_r12.staged(b))      # every staged model batch (VK, VL ...)
for fin, acts, sky in ((F1, 'I', None), (FALL, 'I,II,III', MODELS or None)):
    if os.path.isdir(fin):
        continue
    shutil.copytree(BASE_FINAL, fin)
    rc, out = run([INT, 'gather', '--r12-acts=' + acts], env(fin), show=8, label='gather ' + acts)
    if not check('gather --r12-acts=%s exit 0' % acts, rc == 0):
        raise SystemExit(1)
    rc, out = run([os.path.join(S, 'art', 'build_art.py'), 'pack', os.path.join(fin, 'Assets'), '--no-manifest', '--standins'] +
                  (['--skyline=' + sky] if sky else []), env(fin), show=4, label='pack ' + acts)
    check('pack (%s) exit 0' % acts, rc == 0)

# ---------------------------------------------------------------------------------------------- 1. Act I
rc, out = run([INT, 'check', '--dll', 'rebuilt15-proof'], env(F1), show=0, label='check final_1')
chg = [l.strip() for l in out.splitlines() if 'will replace' in l]
print('    final_1 against the sandbox: %s' % [l for l in out.splitlines() if l.startswith('files:')][0][:90])
for l in chg[:12]:
    print('      ' + l)
check('check with Act I in final/: exit 0', rc == 0)
rc, out = run([INT, 'install', '--dll', 'rebuilt15-proof'], env(F1), show=30, label='install I')
check('install Act I exit 0', rc == 0)
check('tech unit round 12, DLL rebuilt15-proof, KA schema patched',
      gen() == 'r12' and sha(DLL) == sha(os.path.join(var, 'CvGameCoreDLL.dll')) and b'horizons-worldwright' in open(SCHEMA, 'rb').read())
rc, out = run([INT, 'check', '--deep', '--dll', 'rebuilt15-proof'], env(F1), show=0, label='check deep I')
r12l = [l for l in out.splitlines() if l.startswith('round 12') or '!!!' in l]
for l in r12l[:8]:
    print('      ' + l)
check('check --deep after Act I: exit 0, every file same, no "!!!"', rc == 0 and '!!!' not in out and "'CHANGE'" not in out
      and "'new'" not in out)
rc, out = run([INT, 'install', '--dll', 'rebuilt15-proof'], env(F1), show=3, label='install I again')
check('a second install: installed 0 files', rc == 0 and 'installed 0 files' in out)
inst = [b for b in a1]
rc, out = run([INT, 'remove'] + inst, env(F1), show=25, label='remove Act I')
check('remove %s exit 0' % ' '.join(inst), rc == 0)
check('the round-11 unit, the DLL and the schema back', gen() == 'r11' and sha(DLL) == D0 and sha(SCHEMA) == SC0)
check('fingerprint 0 / 0 / 0 after Act I out', fpdiff(f0, fp('after_I')))

# ---------------------------------------------------------------------------------------------- 2. the whole round
rc, out = run([INT, 'install', '--dll', 'rebuilt15-proof'], env(FALL), show=12, label='install all')
check('install Acts I + II + III exit 0', rc == 0)
rc, out = run([INT, 'check', '--deep', '--dll', 'rebuilt15-proof'], env(FALL), show=0, label='check deep all')
for l in [l for l in out.splitlines() if l.startswith('round 12') or '!!!' in l][:8]:
    print('      ' + l)
check('check --deep after the whole round: exit 0, no "!!!"', rc == 0 and '!!!' not in out)
rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; print(" ".join(I.r12_installed()))' % TOOLS],
              env(FALL), show=0, label='installed r12')
every = out.strip().splitlines()[-1].split()
print('    installed round-12 batches before the removal: %s' % ' '.join(every))
rc, out = run([INT, 'remove'] + every, env(FALL), show=12, label='remove all')
check('remove every round-12 batch exit 0', rc == 0)
check('fingerprint 0 / 0 / 0 after the whole round out', fpdiff(f0, fp('after_all')))
check('the DLL and the schema the start bytes', sha(DLL) == D0 and sha(SCHEMA) == SC0)

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
