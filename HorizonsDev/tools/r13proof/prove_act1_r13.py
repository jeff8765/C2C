# -*- coding: ascii -*-
"""Round 13 sandbox proof of the REAL install path and of the test stage for Act I - r13 tools, 2026-12-05.

    python tools/r13proof/prove_act1_r13.py <work dir>

With what is staged NOW in HZ/staging (DT, DM; FD when it is staged) and the real HZ/mapfix/v4 (read only).
  sbx/      tools/proofs_r12/sbx12.py make  (a copy of the game as it is: round 12 installed, map = mapfix/v3)
  final_1/  HZ/final (must equal the game) + integrate.py gather --r13-acts=I + mapfix/v4 -> PrivateMaps (= assemble 738)
Steps (HZ_MOD_ROOT=sbx; the game is never touched):
  A  check; install Act I; check --deep (every file same, map v4); install again = 0 files;
     remove DM alone -> map back to v3 byte for byte, DT stays; remove DT alone while FD stays -> refused;
     remove the rest -> fingerprint = start except the earlier rounds' files this final changes (the Act 0 WA file;
     with a bare gather also PH WN KX KZ, whose installed bytes come from assemble's re-home step) - they stay
  B  install Act I; remove all round-13 batches at once (remove order) -> the same
  B2 Act II alone (DT + YA, no DM): map stays v3, the rules module comes with DT (decision 19); remove -> start
  C  test stage: test_stage.py install DT DM (map v4 + DT's three core patches) -> status; remove -> 0 / 0 / 0
  D  test stage killed after the map step (HZ_TEST_KILL_AT=map) -> remove -> 0 / 0 / 0
"""
import hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
F1 = os.path.join(WORK, 'final_1')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
# r13-map may edit mapfix/v4 while the proof runs: every step uses ONE frozen copy of the map scripts (HZ_R13_MAPFIX)
MAPFIX = os.path.join(WORK, 'mapfix')
if not os.path.isdir(MAPFIX):
    for d in os.listdir(os.path.join(S, 'mapfix')):
        src = os.path.join(S, 'mapfix', d, 'C2C_Sol.py')
        if os.path.isfile(src):
            os.makedirs(os.path.join(MAPFIX, d))
            shutil.copy2(src, os.path.join(MAPFIX, d, 'C2C_Sol.py'))
os.environ['HZ_R13_MAPFIX'] = MAPFIX
TS = os.path.join(TOOLS, 'test_stage.py')
sys.path.insert(0, TOOLS)
import hz_r13  # noqa: E402  (imported after HZ_R13_MAPFIX is set)
fails = []
WA_REL = 'Assets/Modules/Horizons/Horizons_WA_CIV4SpawnInfos.xml'


def env(final=None, **extra):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_R11_FP=os.path.join(FP, 'start.json'), PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R13_ACTS', 'HZ_NO_R13', 'HZ_R10_DLL', 'HZ_FINAL_ROOT'):
        e.pop(k, None)
    if final:
        e['HZ_FINAL_ROOT'] = final
    e.update(extra)
    return e


def run(args, e, show=20, label=None):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'log.txt'), 'a', encoding='utf-8') as f:
        f.write('\n\n##### %s (exit %d)\n%s\n' % (label or ' '.join(args), r.returncode, out))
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


def fpdiff(a, b, allowed=()):
    """True when the two fingerprints differ in nothing but the files of `allowed` (changed)."""
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env(), show=0, label='diff')
    lines = out.splitlines()
    body = [x for x in lines[:-1] if not x.startswith('  t ')]
    for l in body[:10]:
        print('      ' + l)
    print('    fingerprint: ' + lines[-1])
    # "?" = same size, other time, not hashed (Assets/Config): compared here byte for byte with the game (= the start)
    def same_as_game(l):
        r = l.strip()[2:].split(' (')[0]
        return sha1(os.path.join(SBX, *r.split('/'))) == sha1(os.path.join(os.path.dirname(S), *r.split('/')))
    unhashed = [l for l in body if l.strip().startswith('? ')]
    bad = [l for l in unhashed if not same_as_game(l)]
    for l in unhashed:
        print('      %s: %s' % ('byte for byte as the game' if l not in bad else 'DIFFERS from the game', l.strip()[2:].split(' (')[0]))
    rest = [l for l in body if l.strip() and not l.strip().startswith('? ') and not any(x in l for x in allowed)]
    n = len(allowed)
    return not bad and not rest and lines[-1].startswith('added 0, removed 0, changed %d,' % n)


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


MAP = os.path.join(SBX, 'PrivateMaps', 'C2C_Sol.py')
V3 = sha1(os.path.join(MAPFIX, 'v3', 'C2C_Sol.py'))
V4 = sha1(os.path.join(MAPFIX, 'v4', 'C2C_Sol.py'))
CORE = {'REI': os.path.join(SBX, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py'),
        'init': os.path.join(SBX, 'Assets', 'Config', 'init.xml'),
        'history': os.path.join(SBX, 'Assets', 'Python', 'Contrib', 'HzHistory.py')}


def blocks():
    return dict((k, b'horizons-deeptime begin' in open(p, 'rb').read()) for k, p in CORE.items())


os.makedirs(FP, exist_ok=True)
check('mapfix/v4 exists (r13-map) and differs from v3', V4 is not None and V4 != V3)
a1 = [b for b in hz_r13.act_batches('I') if hz_r13.staged(b)]
print('    Act I batches staged now: %s' % ' '.join(a1))
if not check('DT and DM are staged', 'DT' in a1 and 'DM' in a1):
    raise SystemExit(1)

# ---------------------------------------------------------------------------------------------- 0. sandbox, final
if not os.path.isdir(SBX):
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], dict(os.environ), show=4, label='sbx12 make')
    check('sandbox made', rc == 0)
clean = sha1(MAP) == V3 and not any(os.path.isfile(os.path.join(SBX, 'Assets', *r.split('/'))) for r in hz_r13.PACK_FILES) \
    and not any(blocks().values())
if not check('the sandbox is the game before round 13 (map = mapfix/v3, no round-13 pack file, no deeptime block)', clean):
    raise SystemExit(1)
f0 = fp('start')
if not os.path.isdir(F1):
    shutil.copytree(os.path.join(S, 'final'), F1)
    rc, out = run([INT, 'check'], env(F1), show=0, label='check base final')
    fl = [l for l in out.splitlines() if l.startswith('files:')]
    print('    base final (HZ/final) against the sandbox: %s' % (fl[0][:100] if fl else '?'))
    check('HZ/final = the game (check before gather: exit 0, nothing to change)', rc == 0 and 'will replace' not in out)
    rc, out = run([INT, 'gather', '--r13-acts=I'], env(F1), show=8, label='gather I')
    if not check('gather --r13-acts=I exit 0', rc == 0):
        raise SystemExit(1)
    shutil.copy2(os.path.join(MAPFIX, 'v4', 'C2C_Sol.py'), os.path.join(F1, 'PrivateMaps', 'C2C_Sol.py'))

# ---------------------------------------------------------------------------------------------- A. Act I, remove one by one
rc, out = run([INT, 'check'], env(F1), show=0, label='check final_1')
for l in [l for l in out.splitlines() if l.startswith(('files:', 'map script', 'round 13'))][:8]:
    print('      ' + l[:150])
check('check with Act I in final/: exit 0', rc == 0)
# files outside round 13 that this final changes too (Act 0 repairs and other staged fixes since the last install):
# pack files of earlier rounds - removing round 13 leaves them, so the end state is the start + exactly these
OTHER = sorted('Assets/' + l.split('will replace:', 1)[1].strip().replace(chr(92), '/') for l in out.splitlines()
               if 'will replace:' in l)
OTHER = [r for r in OTHER if r not in ['Assets/' + x for x in hz_r13.PACK_FILES] and not r.endswith('/HzHistory.py')]
print('    non-round-13 files this final changes (they stay after a round-13 removal): %d' % len(OTHER))
for r in OTHER:
    print('      ' + r)
check('the Act 0 WA file is among them', WA_REL in OTHER)
rc, out = run([INT, 'install'], env(F1), show=25, label='install I')
check('install Act I exit 0', rc == 0)
check('map = mapfix/v4, DT blocks in REI / init.xml / HzHistory.py', sha1(MAP) == V4 and all(blocks().values()))
check('the kept map record names mapfix/v3', os.path.isfile(os.path.join(SBX, 'backups_r13_map', 'r13_map.json')) and
      json.load(open(os.path.join(SBX, 'backups_r13_map', 'r13_map.json'))).get('sha1') == V3)
rc, out = run([INT, 'check', '--deep'], env(F1), show=0, label='check deep I')
for l in [l for l in out.splitlines() if l.startswith(('map script', 'round 13')) or '!!!' in l][:8]:
    print('      ' + l[:150])
check('check --deep after Act I: exit 0, no "!!!", the map line names v4 live', rc == 0 and '!!!' not in out and
      'live: mapfix/v4' in out)
rc, out = run([INT, 'install'], env(F1), show=3, label='install I again')
check('a second install: installed 0 files', rc == 0 and 'installed 0 files' in out)
rc, out = run([INT, 'remove', 'DM'], env(F1), show=12, label='remove DM')
check('remove DM exit 0; map = mapfix/v3 byte for byte; DT blocks still in', rc == 0 and sha1(MAP) == V3 and all(blocks().values()))
check('the map record is gone after remove DM', not os.path.isfile(os.path.join(SBX, 'backups_r13_map', 'r13_map.json')))
rest = [b for b in a1 if b != 'DM']
if len(rest) > 1:
    rc, out = run([INT, 'remove', 'DT'], env(F1), show=3, label='remove DT alone (FD stays: refused)')
    check('remove DT alone while FD stays: REFUSED, nothing changed', rc != 0 and 'needs DT' in out and all(blocks().values()))
rc, out = run([INT, 'remove'] + rest, env(F1), show=12, label='remove ' + ' '.join(rest))
check('remove %s exit 0; no deeptime block left' % ' '.join(rest), rc == 0 and not any(blocks().values()))
check('fingerprint = start except the non-round-13 files above (they stay by design)', fpdiff(f0, fp('after_A'), OTHER))

# ---------------------------------------------------------------------------------------------- B. Act I, remove all at once
rc, out = run([INT, 'install'], env(F1), show=6, label='install I (B)')
check('install Act I again exit 0 (map v4)', rc == 0 and sha1(MAP) == V4)
rc, out = run([INT, 'remove'] + a1, env(F1), show=12, label='remove all of Act I')
check('remove %s (registry order; the tool sorts) exit 0; map v3; no block' % ' '.join(a1), rc == 0 and sha1(MAP) == V3 and not any(blocks().values()))
check('fingerprint = start except the non-round-13 files above', fpdiff(f0, fp('after_B'), OTHER))

# ---------------------------------------------------------------------------------------------- B2. Act II alone
# decision 19: the rules module installs with DT, so a game with Act II alone (no DM: map stays v3) has it
RULES = os.path.join(SBX, 'Assets', 'Python', 'Contrib', 'HzDeepTimeRules.py')
a2 = [b for b in hz_r13.act_batches('II') if hz_r13.staged(b)]
if a2:
    F2 = os.path.join(WORK, 'final_2')
    if not os.path.isdir(F2):
        shutil.copytree(os.path.join(S, 'final'), F2)
        rc, out = run([INT, 'gather', '--r13-acts=II'], env(F2), show=6, label='gather II')
        check('gather --r13-acts=II exit 0', rc == 0)
    rc, out = run([INT, 'check'], env(F2), show=0, label='check final_2')
    for l in [l for l in out.splitlines() if l.startswith(('files:', 'map script', 'round 13'))][:5]:
        print('      ' + l[:150])
    OTHER2 = sorted('Assets/' + l.split('will replace:', 1)[1].strip().replace(chr(92), '/') for l in out.splitlines()
                    if 'will replace:' in l)
    OTHER2 = [r for r in OTHER2 if not r.endswith('/HzHistory.py')]
    rc, out = run([INT, 'install'], env(F2), show=10, label='install II')
    inst = out
    check('install Act II (%s + DT, no DM) exit 0' % ' '.join(a2), rc == 0)
    check('Act II alone: map stays mapfix/v3, HzDeepTimeRules.py installed (with DT), DT blocks in',
          sha1(MAP) == V3 and os.path.isfile(RULES) and all(blocks().values()))
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; print(" ".join(I.r13_installed()))' % TOOLS],
                  env(F2), show=0, label='installed r13 (II)')
    got = out.strip().splitlines()[-1].split() if out.strip() else []
    check('installed round-13 batches = DT + Act II (DM not detected)', sorted(got) == sorted(['DT'] + a2))
    rc, out = run([INT, 'remove'] + a2 + ['DT'], env(F2), show=8, label='remove II')
    check('remove %s DT exit 0; no rules module, no block' % ' '.join(a2),
          rc == 0 and not os.path.isfile(RULES) and not any(blocks().values()))
    check('fingerprint = start except the earlier rounds\' files', fpdiff(f0, fp('after_B2'), sorted(set(OTHER) | set(OTHER2))))
    OTHER = sorted(set(OTHER) | set(OTHER2))
else:
    print('    Act II: nothing staged - step B2 skipped')

# ---------------------------------------------------------------------------------------------- C/D. the test stage
# back to the exact start for the stage: the non-round-13 files from the game (= the sandbox at its start)
for r in OTHER:
    shutil.copy2(os.path.join(os.path.dirname(S), *r.split('/')), os.path.join(SBX, *r.split('/')))
f1 = fp('stage_start')
check('the sandbox is the start again (those files put back from the game)', fpdiff(f0, f1))
rc, out = run([TS, 'install', 'DT', 'DM'], env(), show=15, label='stage install DT DM')
check('test_stage install DT DM exit 0', rc == 0)
check('stage: map v4, DT blocks in, DT pack files in', sha1(MAP) == V4 and all(blocks().values()) and
      all(os.path.isfile(os.path.join(SBX, 'Assets', *r.split('/'))) for r in hz_r13.PACK_FILES))
rc, out = run([TS, 'status'], env(), show=8, label='stage status')
check('test_stage status exit 0, names the map', rc == 0 and 'map' in out.lower())
rc, out = run([TS, 'remove'], env(), show=12, label='stage remove')
check('test_stage remove exit 0', rc == 0)
check('fingerprint 0 / 0 / 0 after the stage', fpdiff(f1, fp('after_C')))
rc, out = run([TS, 'install', 'DT', 'DM'], env(HZ_TEST_KILL_AT='map'), show=6, label='stage install killed at map')
check('stage install killed after the map step (exit != 0)', rc != 0)
rc, out = run([TS, 'remove'], env(), show=12, label='stage remove after kill')
check('test_stage remove after the kill exit 0', rc == 0)
check('fingerprint 0 / 0 / 0 after the killed stage', fpdiff(f1, fp('after_D')))

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
