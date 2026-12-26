# -*- coding: ascii -*-
"""Round 12 sandbox proof of the REAL install path for Acts II and III (r12-tools, 2026-12-01).

    python prove_acts.py <work dir>          (an empty or missing folder; about 2 GB)

Builds, in <work dir>:
  sbx/        tools/proofs_r12/sbx12.py make - a copy of today's game (round 11 installed, the governor in)
  final_a/    a copy of HZ/final (= the installed round-11 final, `check`: 6383 same) + `integrate.py gather
              --r12-acts=II` + `art/build_art.py pack final_a/Assets --no-manifest --skyline=VK`  (Act II assembled)
  final_b/    a copy of final_a + `integrate.py gather --r12-acts=II,III`                     (Acts II + III assembled)
and runs every integrate.py step with HZ_MOD_ROOT=sbx, HZ_FINAL_ROOT=final_x, HZ_R11_FP=<the sandbox's own fingerprint
taken first>. Steps: install Act II -> check --deep -> install II+III -> check --deep -> install again (0 files) ->
remove JK (= the Act II state) -> remove VK (= the start, fingerprint 0 / 0 / 0) -> install II+III at once -> remove VK JK
(= the start) -> install II+III -> uninstall (JK's blocks out by its script before the backups come back; the governor's
blocks stay). The game is never touched. Prints PASS / FAIL; exit 0 = all pass.
"""
import hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
FA, FB = os.path.join(WORK, 'final_a'), os.path.join(WORK, 'final_b')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
fails = []


def env(final=None, **kw):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_R11_FP=os.path.join(FP, 'start.json'), PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12'):
        e.pop(k, None)
    if final:
        e['HZ_FINAL_ROOT'] = final
    e.update(kw)
    return e


def run(args, e, show=25, label=None):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'log.txt'), 'a', encoding='utf-8') as f:
        f.write('\n\n##### %s\n%s\n' % (label or ' '.join(args), out))
    if show:
        print('\n'.join('    | ' + l for l in out.splitlines()[-show:]))
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    sys.stdout.flush()
    if not ok:
        fails.append(name)


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], env(), show=0, label='fp ' + name)
    return p


def fpdiff(a, b, show=8):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env(), show=0, label='diff')
    lines = out.splitlines()
    for l in lines[:-1][:show]:
        print('      ' + l)
    print('    fingerprint: ' + lines[-1])
    return lines[-1]


def zero(line):
    return line.startswith('added 0, removed 0, changed 0,')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


ART = os.path.join(SBX, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml')
MAINUI = os.path.join(SBX, 'Assets', 'Python', 'Screens', 'CvMainInterface.py')
INIT = os.path.join(SBX, 'Assets', 'Config', 'init.xml')


def blocks():
    return (open(MAINUI, 'rb').read().count(b'# horizons-history begin'), open(INIT, 'rb').read().count(b'horizons-history begin'),
            open(MAINUI, 'rb').read().count(b'CITYGOVERNOR-ADMIN-BEGIN'))


def models():
    t = open(ART, 'rb').read()
    return t.count(b'<NIF>Art/Terrain/Horizons/hz_wm_')


# ---------------------------------------------------------------------------------------------- 0. the sandbox, finals
os.makedirs(WORK, exist_ok=True)
os.makedirs(FP, exist_ok=True)
if not os.path.isdir(SBX):
    # the bench owner may have a TEST STAGE in the game (2026-12-01 18:5x: JK was staged while the first sandbox was
    # copied, so it started "with JK installed"): no sandbox is made from a staged game
    if os.path.isfile(os.path.join(TOOLS, 'test_stage_manifest.json')):
        raise SystemExit('a test stage is in the game (tools/test_stage_manifest.json) - the sandbox would copy it; wait')
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], dict(os.environ), show=4, label='sbx12 make')
    check('sandbox made', rc == 0)
    if os.path.isfile(os.path.join(TOOLS, 'test_stage_manifest.json')):
        raise SystemExit('a test stage came into the game while the sandbox was copied - delete %s and run again' % WORK)
clean = (not os.path.isfile(os.path.join(SBX, 'Assets', 'Python', 'Contrib', 'HzHistory.py')) and
         b'horizons-history' not in open(MAINUI, 'rb').read() and models() == 0)
check('the sandbox is the round-11 game without any round-12 file (no stage was copied)', clean)
if not clean:
    raise SystemExit('the sandbox holds round-12 files (a test stage was in the game when it was copied) - delete %s' % WORK)
f0 = fp('start')
rc, out = run([INT, 'check'], env(os.path.join(S, 'final')), show=0, label='check start')
check('check on the sandbox with the installed final: exit 0, every file same', rc == 0 and "{'same': 6383}" in out)
G0 = (sha(MAINUI), sha(INIT), sha(ART))
if not os.path.isdir(FA):
    shutil.copytree(os.path.join(S, 'final'), FA)
    rc, out = run([INT, 'gather', '--r12-acts=II'], env(FA), show=6, label='gather II')
    check('gather --r12-acts=II exit 0', rc == 0)
    rc, out = run([os.path.join(S, 'art', 'build_art.py'), 'pack', os.path.join(FA, 'Assets'), '--no-manifest', '--skyline=VK'],
                  env(FA), show=3, label='pack II')
    check('pack --skyline=VK exit 0', rc == 0 and 'SKYLINE: 3 wonder models' in out)
if not os.path.isdir(FB):
    shutil.copytree(FA, FB)
    rc, out = run([INT, 'gather', '--r12-acts=II,III'], env(FB), show=6, label='gather II,III')
    check('gather --r12-acts=II,III exit 0', rc == 0)
rc, out = run([INT, 'check'], env(FA), show=0, label='check final_a')
chg = [l.strip() for l in out.splitlines() if 'will replace' in l]
print('    final_a against the sandbox: %s; %s' % ([l for l in out.splitlines() if l.startswith('files:')][0][:80], chg[:6]))
check('final_a replaces only the shared building art define (+ adds the six models)',
      chg == ['will replace: Modules\\Horizons\\Horizons_CIV4ArtDefines_Building.xml'] and "'new': 6" in out)

# ---------------------------------------------------------------------------------------------- 1. Act II, then III
rc, out = run([INT, 'install'], env(FA), label='install II')
check('install Act II exit 0', rc == 0 and 'round-11 state: 1 files' in out)
check('the art define carries the three models', models() == 3)
rc, out = run([INT, 'check', '--deep'], env(FA), show=0, label='check deep II')
check('check --deep after Act II: exit 0, every file same, Act II installed VK',
      rc == 0 and "{'same': 6389}" in out and 'round 12 Act II: final/ carries VK; installed VK' in out)
fa = fp('after_II')
rc, out = run([INT, 'install'], env(FB), label='install II+III')
check('install Acts II + III exit 0, JK patched', rc == 0 and 'core patch JK' in out)
check('JK blocks in (4 + 1), governor kept', blocks() == (4, 1, 1))
rc, out = run([INT, 'check', '--deep'], env(FB), show=0, label='check deep II+III')
check('check --deep after II + III: exit 0; Act III installed JK; JK script applied', rc == 0 and
      'round 12 Act III: final/ carries JK; installed JK' in out and '!!!' not in out)
rc, out = run([INT, 'install'], env(FB), show=4, label='install again')
check('a second install: installed 0 files', rc == 0 and 'installed 0 files' in out)

# ---------------------------------------------------------------------------------------------- 2. remove by acts
rc, out = run([INT, 'remove', 'JK'], env(FB), label='remove JK')
check('remove JK exit 0', rc == 0)
check('JK blocks out, governor kept', blocks() == (0, 0, 1))
d = fpdiff(fa, fp('after_remove_JK'))
check('the game = the Act II state (fingerprint 0 / 0 / 0)', zero(d))
rc, out = run([INT, 'remove', 'VK'], env(FA), label='remove VK')
check('remove VK exit 0; models out of the art define first; round-11 files back', rc == 0 and 'skyline:' in out and
      'round-11 state: files of the round-11 game put back' in out)
check('no model left in the art define', models() == 0)
d = fpdiff(f0, fp('after_remove_VK'))
check('the game = the start (fingerprint 0 / 0 / 0)', zero(d))
check('the three watched files are the start bytes', (sha(MAINUI), sha(INIT), sha(ART)) == G0)

# ---------------------------------------------------------------------------------------------- 3. both acts at once
rc, out = run([INT, 'install'], env(FB), show=6, label='install II+III at once')
check('install II + III at once exit 0', rc == 0 and models() == 3 and blocks() == (4, 1, 1))
rc, out = run([INT, 'remove', 'VK', 'JK'], env(FB), show=6, label='remove VK JK')
check('remove VK JK exit 0', rc == 0)
d = fpdiff(f0, fp('after_remove_both'))
check('the game = the start (fingerprint 0 / 0 / 0)', zero(d))

# ---------------------------------------------------------------------------------------------- 4. order rules
rc, out = run([INT, 'install'], env(FB), show=0, label='install for order rule')
rc, out = run([INT, 'remove', 'WN'], env(FB), show=3, label='remove WN while r12')
check('remove of a round-11 batch while round 12 is installed: REFUSED', rc != 0 and 'round 12 is installed' in out)
rc, out = run([INT, 'install'], env(FA), show=3, label='install final_a while JK installed')
check('install of a final without JK while JK is installed: REFUSED', rc != 0 and 'JK' in out and 'REFUSED' in out)

# ---------------------------------------------------------------------------------------------- 5. uninstall (the gap)
rc, out = run([INT, 'uninstall'], env(FB), show=8, label='uninstall')
check('uninstall exit 0; JK reverted by its script before the backups', rc == 0 and 'core patch JK' in out)
b = blocks()
check('after uninstall: no JK block, the governor blocks still there (no stale backup restored)', b[0] == 0 and b[1] == 0 and b[2] == 1)
check('CvMainInterface.py = the start bytes (governor state kept)', sha(MAINUI) == G0[0])

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
