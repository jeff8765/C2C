# -*- coding: ascii -*-
"""Round 12 sandbox proof of `test_stage.py install VK` / `remove` (r12-tools, 2026-12-01).

    python prove_vk.py <sandbox mod root> <pack_vk art define>

<sandbox mod root> holds a copy of the game's Assets subtrees (Modules/Horizons, art/Terrain/Horizons, Python, Config,
XML/Technologies, XML/GameText/Modules/Horizons, res/Fonts). <pack_vk art define> is the
Horizons_CIV4ArtDefines_Building.xml that `art/build_art.py pack <dir> --no-manifest --skyline=VK` wrote.
Every step runs with HZ_MOD_ROOT=<sandbox>; the game is never touched. Prints PASS / FAIL per step; exit 0 = all pass.
"""
import hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
SBX, PACKVK = sys.argv[1], sys.argv[2]
ENV = dict(os.environ, HZ_MOD_ROOT=SBX)
ENV.pop('HZ_TEST_KILL_AT', None)
ART = os.path.join(SBX, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml')
FP = os.path.join(SBX, '_fp')
os.makedirs(FP, exist_ok=True)
fails = []


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def run(args, env=None, show=True):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=env or ENV, cwd=S)
    out = (r.stdout + r.stderr).rstrip()
    if show:
        print('\n'.join('    | ' + l for l in out.splitlines()[-40:]))
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    if not ok:
        fails.append(name)


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], show=False)
    return p


def fpdiff(a, b):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], show=False)
    last = out.splitlines()[-1]
    print('    fingerprint: ' + last)
    return last.startswith('added 0, removed 0, changed 0,')


TS = os.path.join(TOOLS, 'test_stage.py')
MODELS = [os.path.join(SBX, 'Assets', 'art', 'Terrain', 'Horizons', n, n + e) for n in
          ('hz_wm_step_pyramid', 'hz_wm_stelae_of_aksum', 'hz_wm_pantheon') for e in ('.nif', '.dds')]
STAGED = [os.path.join(S, 'staging', 'VK', 'Assets', 'art', 'Terrain', 'Horizons', n, n + e) for n in
          ('hz_wm_step_pyramid', 'hz_wm_stelae_of_aksum', 'hz_wm_pantheon') for e in ('.nif', '.dds')]

print('== 1. plain stage: install VK -> check -> status -> remove')
f0 = fp('vk0')
sha0 = sha(ART)
rc, out = run([TS, 'install', 'VK'])
check('install VK exit 0', rc == 0)
check('art define = pack --skyline=VK bytes', sha(ART) == sha(PACKVK))
check('art define differs from before', sha(ART) != sha0)
check('6 model files present, byte-identical to staging/VK', all(sha(a) == sha(b) for a, b in zip(MODELS, STAGED)))
rc, out = run([TS, 'status'])
check('status names the skyline as installed', 'as installed' in out and 'skyline (VK)' in out)
rc, out = run([TS, 'install', 'VK'])
check('a second install is refused (stage in place)', rc != 0 and 'already in place' in out)
rc, out = run([TS, 'remove'])
check('remove exit 0', rc == 0)
check('art define back (sha256 = before)', sha(ART) == sha0)
check('models gone', not any(os.path.exists(a) for a in MODELS))
check('fingerprint 0 / 0 / 0', fpdiff(f0, fp('vk1')))

for kp in ('copy', 'copied', 'skyline'):
    print('== 2. install killed at "%s", then remove' % kp)
    rc, out = run([TS, 'install', 'VK'], env=dict(ENV, HZ_TEST_KILL_AT=kp))
    check('killed at %s (exit 9)' % kp, rc == 9)
    rc, out = run([TS, 'remove'])
    check('remove after kill at %s exit 0' % kp, rc == 0)
    check('fingerprint 0 / 0 / 0 after kill at %s' % kp, fpdiff(f0, fp('vk_kill_' + kp)))

print('== 3. refusals: nothing changed')
raw = open(ART, 'rb').read()
edited = raw.replace(b'<Type>ART_DEF_BUILDING_HZ_PANTHEON</Type>\n\t\t\t<LSystem/>',
                     b'<Type>ART_DEF_BUILDING_HZ_PANTHEON</Type>\n\t\t\t<LSystem>LSYSTEM_3x3</LSystem>', 1)
assert edited != raw
open(ART, 'wb').write(edited)
fe = fp('vk_edit0')
rc, out = run([TS, 'install', 'VK'])
check('an entry that is not the empty template is refused', rc != 0 and 'REFUSED' in out and 'PANTHEON' in out)
check('refusal changed nothing', fpdiff(fe, fp('vk_edit1')))
open(ART, 'wb').write(raw)
os.utime(ART, None)
nifdst = MODELS[0]
os.makedirs(os.path.dirname(nifdst), exist_ok=True)
open(nifdst, 'wb').write(b'x')
fe = fp('vk_clash0')
rc, out = run([TS, 'install', 'VK'])
check('a model file already in the game is refused', rc != 0 and 'exist in the game already' in out)
check('refusal changed nothing', fpdiff(fe, fp('vk_clash1')))
os.remove(nifdst)
os.rmdir(os.path.dirname(nifdst))

print('== 4. a change by something else during the stage: kept aside, then the file is put back')
rc, out = run([TS, 'install', 'VK'], show=False)
open(ART, 'ab').write(b'<!-- edited during the stage -->\n')
rc, out = run([TS, 'remove'])
check('remove exit 0 and conflict kept', rc == 0 and 'changed by something else' in out)
check('art define back (sha256 = before)', sha(ART) == sha0)
for d in os.listdir(SBX):
    if d.startswith('test_stage_conflict_'):
        shutil.rmtree(os.path.join(SBX, d))
check('fingerprint 0 / 0 / 0 at the end', fpdiff(f0, fp('vk_end')))

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
