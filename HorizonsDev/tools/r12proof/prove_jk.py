# -*- coding: ascii -*-
"""Round 12 sandbox proof of `test_stage.py install JK` / `remove` with the city governor (r12-tools, 2026-12-01).

    python prove_jk.py <sandbox mod root>

<sandbox mod root> holds a copy of the game's Assets subtrees (Python, Config, Modules/Horizons, ...) taken while the
city governor is installed. The governor's REAL installer is copied to <sandbox>/HorizonsDev/governor/ (so its MOD is
the sandbox) and its install() / undo() are called through an import: its __main__ game check is skipped because the
bench game may be running - nothing of the game is read or written. Every test_stage step runs with
HZ_MOD_ROOT=<sandbox>. Prints PASS / FAIL per step; exit 0 = all pass.
"""
import hashlib, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
SBX = sys.argv[1]
ENV = dict(os.environ, HZ_MOD_ROOT=SBX, PYTHONDONTWRITEBYTECODE='1')
ENV.pop('HZ_TEST_KILL_AT', None)
PY = os.path.join(SBX, 'Assets', 'Python')
MAINUI = os.path.join(PY, 'Screens', 'CvMainInterface.py')
EVENTS = os.path.join(PY, 'CvEventManager.py')
INIT = os.path.join(SBX, 'Assets', 'Config', 'init.xml')
GOVDIR = os.path.join(SBX, 'HorizonsDev', 'governor')
FP = os.path.join(SBX, '_fp')
TS = os.path.join(TOOLS, 'test_stage.py')
PACK = [os.path.join(PY, 'Contrib', n) for n in ('HzHistory.py', 'HzHistoryText.py', 'HzHistoryData.py')]
STAGED = [os.path.join(S, 'staging', 'JK', 'Assets', 'Python', 'Contrib', n) for n in ('HzHistory.py', 'HzHistoryText.py', 'HzHistoryData.py')]
fails = []


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def run(args, env=None, show=True):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=env or ENV, cwd=S)
    out = (r.stdout + r.stderr).rstrip()
    if show:
        print('\n'.join('    | ' + l for l in out.splitlines()[-30:]))
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    if not ok:
        fails.append(name)


def fp(name):
    os.makedirs(FP, exist_ok=True)
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p], show=False)
    return p


def fpdiff(a, b):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], show=False)
    print('    fingerprint: ' + out.splitlines()[-1])
    return out.splitlines()[-1].startswith('added 0, removed 0, changed 0,')


def gov(mode):
    code = ('import sys; sys.dont_write_bytecode = True; sys.path.insert(0, %r); import install_governor as G; '
            'sys.exit(G.%s())' % (GOVDIR, 'undo' if mode == 'undo' else 'install'))
    rc, out = run(['-c', code])
    return rc


def gov_installed():
    return 'CITYGOVERNOR-ADMIN-BEGIN' in open(MAINUI, 'rb').read().decode('latin-1')


def jk_blocks():
    return open(MAINUI, 'rb').read().decode('latin-1').count('# horizons-history begin'), \
        open(INIT, 'rb').read().decode('latin-1').count('<!-- horizons-history begin')


# the governor's real installer, pointed at the sandbox
os.makedirs(GOVDIR, exist_ok=True)
for f in ('install_governor.py', 'CityGovernor.py'):
    shutil.copy2(os.path.join(S, 'governor', f), os.path.join(GOVDIR, f))
check('sandbox starts with the governor installed (copy of the live game)', gov_installed())
check('the installed CityGovernor.py is the governor folder\'s (a re-install copies the same bytes)',
      sha(os.path.join(PY, 'Contrib', 'CityGovernor.py')) == sha(os.path.join(GOVDIR, 'CityGovernor.py')))
G_MAIN, G_EV, G_INIT = sha(MAINUI), sha(EVENTS), sha(INIT)

print('== 0. refusals while the game runs (read only: the guards themselves, never a write to the game)')
sys.path.insert(0, TOOLS)
import apply_core_patch_jk as JK  # noqa: E402
running = JK.game_running()
print('    Civ4BeyondSword.exe running now: %s' % running)
if running:
    check('apply_core_patch_jk refuses on the live mod root while the game runs', JK.refuse_if_running(JK.MOD) is True)
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import test_stage as T; print(T.game_running())' % TOOLS],
                  env=dict((k, v) for k, v in ENV.items() if k != 'HZ_MOD_ROOT'))
    check('test_stage.game_running() is True on the live mod (install / remove raise "the game is running")',
          out.strip().splitlines()[-1] == 'True')
else:
    print('    (game not running: the refusal is the unchanged code path of rounds 6-11)')
check('apply_core_patch_jk never refuses a sandbox root', JK.refuse_if_running(SBX) is False)

print('== 1. plain stage on the governor game: install JK -> check -> remove')
f0 = fp('jk0')
rc, out = run([TS, 'install', 'JK'])
check('install JK exit 0', rc == 0)
check('three pack files present, byte-identical to staging/JK', all(sha(a) == sha(b) for a, b in zip(PACK, STAGED)))
check('four blocks in CvMainInterface.py, one in init.xml', jk_blocks() == (4, 1))
check('governor blocks untouched', gov_installed() and sha(EVENTS) == G_EV)
check('= the bytes of JK\'s own proof (staging/JK/_work/proof)',
      sha(MAINUI) == sha(os.path.join(S, 'staging', 'JK', '_work', 'proof', 'CvMainInterface_live_plus_jk.py')) and
      sha(INIT) == sha(os.path.join(S, 'staging', 'JK', '_work', 'proof', 'init_plus_jk.xml')))
rc, out = run([os.path.join(TOOLS, 'apply_core_patch_jk.py'), 'check', '--root', SBX], show=False)
check('apply_core_patch_jk check: applied', rc == 0 and out.count('applied') >= 5)
rc, out = run([TS, 'status'])
rc, out = run([TS, 'remove'])
check('remove exit 0', rc == 0)
check('CvMainInterface.py and init.xml byte-identical to before', sha(MAINUI) == G_MAIN and sha(INIT) == G_INIT)
check('fingerprint 0 / 0 / 0', fpdiff(f0, fp('jk1')))

print('== 2. order A: governor installed, then JK, then governor --undo, then JK remove')
rc, out = run([TS, 'install', 'JK'], show=False)
check('install JK exit 0', rc == 0)
check('governor --undo exit 0', gov('undo') == 0)
check('JK blocks survive the governor\'s undo', jk_blocks() == (4, 1) and not gov_installed())
rc, out = run([TS, 'remove'])
check('remove exit 0', rc == 0)
check('JK blocks gone, governor blocks absent (its undo is kept)', jk_blocks() == (0, 0) and not gov_installed())
check('init.xml byte-identical to before', sha(INIT) == G_INIT)
check('pack files gone', not any(os.path.exists(p) for p in PACK))
check('governor re-install exit 0', gov('install') == 0)
check('then CvMainInterface.py / CvEventManager.py are the original bytes', sha(MAINUI) == G_MAIN and sha(EVENTS) == G_EV)
check('fingerprint 0 / 0 / 0 against the start', fpdiff(f0, fp('jkA')))

print('== 3. order B: governor removed, JK, then governor install, then JK remove (then governor --undo)')
check('governor --undo exit 0', gov('undo') == 0)
N_MAIN, N_EV = sha(MAINUI), sha(EVENTS)
fB = fp('jkB0')
rc, out = run([TS, 'install', 'JK'], show=False)
check('install JK on the game without governor exit 0', rc == 0)
check('governor install over JK exit 0', gov('install') == 0)
check('both sets of blocks present', jk_blocks() == (4, 1) and gov_installed())
rc, out = run([TS, 'remove'])
check('remove exit 0', rc == 0)
check('JK blocks gone, governor blocks kept', jk_blocks() == (0, 0) and gov_installed())
check('CvMainInterface.py = the governor-installed original bytes', sha(MAINUI) == G_MAIN)
check('governor --undo exit 0', gov('undo') == 0)
check('then CvMainInterface.py / CvEventManager.py = the no-governor bytes', sha(MAINUI) == N_MAIN and sha(EVENTS) == N_EV)
check('fingerprint 0 / 0 / 0 against the no-governor start', fpdiff(fB, fp('jkB1')))
check('governor re-install (back to the live state) exit 0', gov('install') == 0)

print('== 4. a killed install, then remove')
for kp in ('copied', 'scripts'):
    rc, out = run([TS, 'install', 'JK'], env=dict(ENV, HZ_TEST_KILL_AT=kp), show=False)
    check('killed at %s (exit 9)' % kp, rc == 9)
    rc, out = run([TS, 'remove'])
    check('remove after kill at %s exit 0' % kp, rc == 0)
    check('fingerprint 0 / 0 / 0 after kill at %s' % kp, fpdiff(f0, fp('jk_kill_' + kp)))

print('== 5. VK and JK on one stage')
rc, out = run([TS, 'install', 'VK', 'JK'], show=False)
check('install VK JK exit 0', rc == 0 and jk_blocks() == (4, 1))
rc, out = run([TS, 'remove'], show=False)
check('remove exit 0', rc == 0)
check('fingerprint 0 / 0 / 0', fpdiff(f0, fp('jk_vk')))

for d in os.listdir(SBX):
    if d.startswith('test_stage_conflict_'):
        print('    (conflict copies kept by remove: %s)' % d)
        shutil.rmtree(os.path.join(SBX, d))
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
