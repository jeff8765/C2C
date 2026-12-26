# -*- coding: ascii -*-
"""Round 12 sandbox proof of the engine unit on a test stage (part C; r12-tools, 2026-12-01).

    python prove_engine.py <work dir>

No rebuilt15 DLL exists yet, so a STAND-IN variant is used: a copy of engine/dll/rebuilt13 (a real, different DLL)
named "rebuilt15-proof", put into the SANDBOX's variants home (<sbx>/HorizonsDev/engine/dll) - the game's engine/dll
and content/r12/engine/dll are not touched. Proves: a stage with --dll <rebuilt15 name> switches the DLL first and
"remove" puts the DLL in use before back byte for byte (round 10's unit, now open to any stage); an Act I batch
without --dll or with a non-rebuilt15 DLL is refused; the variant search covers content/r12/engine/dll
(strata_unit.DLL_SOURCES). Fingerprint 0 / 0 / 0 at the end.
"""
import hashlib, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
fails = []


def run(args, env=None, show=12):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, PYTHONDONTWRITEBYTECODE='1')
    e.pop('HZ_R10_DLL', None)
    e.update(env or {})
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S)
    out = (r.stdout + r.stderr).rstrip()
    if show:
        print('\n'.join('    | ' + l for l in out.splitlines()[-show:]))
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    if not ok:
        fails.append(name)


def sha(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


os.makedirs(WORK, exist_ok=True)
if not os.path.isdir(SBX):
    if os.path.isfile(os.path.join(TOOLS, 'test_stage_manifest.json')):
        raise SystemExit('a test stage is in the game - the sandbox would copy it; wait')
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], show=2)
    check('sandbox made', rc == 0)
var = os.path.join(SBX, 'HorizonsDev', 'engine', 'dll', 'rebuilt15-proof')
os.makedirs(var, exist_ok=True)
for f in ('CvGameCoreDLL.dll', 'CvGameCoreDLL.pdb'):
    shutil.copy2(os.path.join(S, 'engine', 'dll', 'rebuilt13', f), os.path.join(var, f))
DLL = os.path.join(SBX, 'Assets', 'CvGameCoreDLL.dll')
PDB = os.path.join(SBX, 'Assets', 'CvGameCoreDLL.pdb')
d0, p0 = sha(DLL), sha(PDB)
fp0 = os.path.join(WORK, 'fp0.json')
run([os.path.join(TOOLS, 'fingerprint.py'), 'take', fp0, '--art'], show=0)
TS = os.path.join(TOOLS, 'test_stage.py')

rc, out = run([TS, 'install', 'JK', '--dll', 'rebuilt15-proof'])
check('install JK --dll rebuilt15-proof exit 0', rc == 0)
check('the stand-in DLL is in use', sha(DLL) == sha(os.path.join(var, 'CvGameCoreDLL.dll')) and
      sha(PDB) == sha(os.path.join(var, 'CvGameCoreDLL.pdb')))
rc, out = run([TS, 'status'], show=4)
check('status names the engine unit', 'engine unit: rebuilt15-proof in use' in out)
rc, out = run([TS, 'remove'])
check('remove exit 0', rc == 0)
check('the DLL and its symbols are the ones from before, byte for byte', sha(DLL) == d0 and sha(PDB) == p0)
fp1 = os.path.join(WORK, 'fp1.json')
run([os.path.join(TOOLS, 'fingerprint.py'), 'take', fp1, '--art'], show=0)
rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', fp0, fp1], show=0)
print('    fingerprint: ' + out.splitlines()[-1])
check('fingerprint 0 / 0 / 0', out.splitlines()[-1].startswith('added 0, removed 0, changed 0,'))

# Act I refusals (KT may be staged by its author; a synthetic Act I code is not needed: the rule is on the code)
import importlib.util  # noqa: E402
sys.path.insert(0, TOOLS)
os.environ['HZ_MOD_ROOT'] = SBX
import hz_r12  # noqa: E402
a1 = [b for b in hz_r12.act_batches('I') if os.path.isdir(os.path.join(S, 'staging', b))]
if a1:
    rc, out = run([TS, 'install', a1[0]], show=2)
    check('an Act I batch (%s) without --dll is REFUSED, nothing changed' % a1[0], rc != 0 and 'REFUSED' in out and
          'rebuilt15' in out and sha(DLL) == d0)
    rc, out = run([TS, 'install', a1[0], '--dll', 'rebuilt14'], show=2)
    check('an Act I batch with --dll rebuilt14 is REFUSED, nothing changed', rc != 0 and 'REFUSED' in out and sha(DLL) == d0)
else:
    print('    (no Act I batch folder staged - the Act I refusals are not run)')
import strata_unit as SU  # noqa: E402
check('the variant search covers content/r12/engine/dll', os.path.normcase(SU.R12_DLL_SRC) in
      [os.path.normcase(x) for x in SU.DLL_SOURCES])
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
