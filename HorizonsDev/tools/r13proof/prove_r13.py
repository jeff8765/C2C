# -*- coding: ascii -*-
"""Round 13 sandbox proof for the FULL staged set DT DM FD DX YA (Acts I + II; DX = the guide, companion of both) - r13 tools, 2026-12-05 (second round).

    python tools/r13proof/prove_r13.py <work dir>

The real install path with the pictures, and the test stage with FD and YA on it. The game is never touched.
  sbx/      tools/proofs_r12/sbx12.py make  (a copy of the game as it is: round 12 installed, map = mapfix/v3)
  mapfix/   ONE frozen copy of HZ/mapfix/*/C2C_Sol.py (HZ_R13_MAPFIX) - r13-map may edit v4 meanwhile
  final_12/ HZ/final + gather --r13-acts=I,II + mapfix/v4 -> PrivateMaps + build_art.py pack --no-manifest --standins
  final_2/  HZ/final + gather --r13-acts=II + pack (Act II alone: DT + YA, no DM)
Steps (HZ_MOD_ROOT=sbx):
  A  install DT DM FD YA; check --deep; install again = 0 files; remove YA alone (Act I stays whole); remove DM alone
     (map v3 back, DT stays); remove DT while FD stays = REFUSED; remove FD DT -> start, except the earlier rounds'
     files this final changes (Act 0 WA file; a bare gather's re-home differences) - the shared generated art defines
     must be byte for byte the start's
  B  install all; remove DT DM FD YA at once -> the same
  B2 Act II alone: install; DM not counted; the rules module there (decision 19); remove YA DT -> the same
  C  test stage DT DM FD YA -> status -> remove -> 0 / 0 / 0;  D  the same killed after the map step -> 0 / 0 / 0
"""
import hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
GAME = os.path.dirname(S)
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
TS = os.path.join(TOOLS, 'test_stage.py')
ART = os.path.join(S, 'art', 'build_art.py')
MAPFIX = os.path.join(WORK, 'mapfix')
if not os.path.isdir(MAPFIX):
    for d in os.listdir(os.path.join(S, 'mapfix')):
        src = os.path.join(S, 'mapfix', d, 'C2C_Sol.py')
        if os.path.isfile(src):
            os.makedirs(os.path.join(MAPFIX, d))
            shutil.copy2(src, os.path.join(MAPFIX, d, 'C2C_Sol.py'))
os.environ['HZ_R13_MAPFIX'] = MAPFIX
sys.path.insert(0, TOOLS)
import hz_r13  # noqa: E402  (after HZ_R13_MAPFIX)
fails = []
NCHECK = 0
GEN = ['Assets/Modules/Horizons/' + f for f in ('Horizons_CIV4ArtDefines_Building.xml', 'Horizons_CIV4ArtDefines_Movie.xml')]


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
    global NCHECK
    NCHECK += 1
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    sys.stdout.flush()
    if not ok:
        fails.append(name)
    return ok


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], env(), show=0, label='fp ' + name)
    return p


def fpdiff(a, b, allowed=()):
    """True when the fingerprints differ only in CHANGED files of `allowed` (none added or removed); "?" lines (not
    hashed: Assets/Config) are compared byte for byte with the sandbox's start (KEEP0; the game itself may hold a
    bench test stage)."""
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env(), show=0, label='diff')
    lines = out.splitlines()
    body = [x for x in lines[:-1] if not x.startswith('  t ') and x.strip()]
    for l in body[:12]:
        print('      ' + l[:150])
    print('    fingerprint: ' + lines[-1])
    bad = []
    for l in body:
        r = l.strip()[2:].split(' (')[0].split(' [')[0]
        if l.strip().startswith('? '):
            if sha1(os.path.join(SBX, *r.split('/'))) != sha1(os.path.join(KEEP0, *r.split('/'))):
                bad.append(l)
        elif not (l.strip().startswith('~ ') and r in allowed):
            bad.append(l)
    return lines[-1].startswith('added 0, removed 0,') and not bad


MAP = os.path.join(SBX, 'PrivateMaps', 'C2C_Sol.py')
RULES = os.path.join(SBX, 'Assets', 'Python', 'Contrib', 'HzDeepTimeRules.py')
V3 = sha1(os.path.join(MAPFIX, 'v3', 'C2C_Sol.py'))
V4 = sha1(os.path.join(MAPFIX, 'v4', 'C2C_Sol.py'))
CORE = {'REI': os.path.join(SBX, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py'),
        'init': os.path.join(SBX, 'Assets', 'Config', 'init.xml'),
        'history': os.path.join(SBX, 'Assets', 'Python', 'Contrib', 'HzHistory.py')}


def blocks():
    return dict((k, b'horizons-deeptime begin' in open(p, 'rb').read()) for k, p in CORE.items())


def has(b):
    d = os.path.join(SBX, 'Assets', 'Modules', 'Horizons')
    return any(f.startswith(('Horizons_%s_' % b, 'zDepend_Horizons_%s_' % b)) for f in os.listdir(d))


def installed13(final):
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; print(" ".join(I.r13_installed()))' % TOOLS],
                  env(final), show=0, label='r13_installed')
    return sorted(out.strip().splitlines()[-1].split()) if out.strip() else []


def make_final(name, acts, with_map):
    fin = os.path.join(WORK, name)
    if os.path.isdir(fin):
        return fin
    # HZ_R13_FINAL_SRC: another round-12 final to start from (decision 35's proof: HZ/final with the colon fix)
    shutil.copytree(os.environ.get('HZ_R13_FINAL_SRC') or os.path.join(S, 'final'), fin)
    rc, out = run([INT, 'gather', '--r13-acts=' + acts], env(fin), show=5, label='gather ' + acts)
    check('gather --r13-acts=%s exit 0' % acts, rc == 0)
    if with_map:
        shutil.copy2(os.path.join(MAPFIX, 'v4', 'C2C_Sol.py'), os.path.join(fin, 'PrivateMaps', 'C2C_Sol.py'))
    # as assemble.py (lines 711-713): the round-12 Act II wonder models go into the shared building art define
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; '
                   'print(",".join(b for b in I.R12_ACT2 if I.staged(b)))' % TOOLS], env(fin), show=0, label='r12 models')
    sky = out.strip().splitlines()[-1].strip() if rc == 0 and out.strip() else ''
    print('    pack --skyline=%s (as assemble.py)' % sky)
    rc, out = run([ART, 'pack', os.path.join(fin, 'Assets'), '--no-manifest', '--standins'] + (['--skyline=' + sky] if sky else []),
                  env(fin), show=6, label='pack ' + acts)
    check('build_art pack (%s) exit 0' % acts, rc == 0)
    return fin


def other_files(final):
    rc, out = run([INT, 'check'], env(final), show=0, label='check ' + os.path.basename(final))
    for l in [l for l in out.splitlines() if l.startswith(('files:', 'map script', 'round 13'))][:6]:
        print('      ' + l[:150])
    o = sorted('Assets/' + l.split('will replace:', 1)[1].strip().replace(chr(92), '/') for l in out.splitlines() if 'will replace:' in l)
    return rc, [r for r in o if r not in ['Assets/' + x for x in hz_r13.PACK_FILES] and not r.endswith('/HzHistory.py')]


os.makedirs(FP, exist_ok=True)
check('mapfix/v4 exists and differs from v3', V4 is not None and V4 != V3)
allb = [b for b in hz_r13.CODES if hz_r13.staged(b)]
print('    staged round-13 batches: %s' % ' '.join(allb))
if not check('DT DM FD DX YA are staged', all(b in allb for b in ('DT', 'DM', 'FD', 'DX', 'YA'))):
    raise SystemExit(1)
if not os.path.isdir(SBX):
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], dict(os.environ), show=3, label='sbx12 make')
    check('sandbox made', rc == 0)
if not check('the sandbox is the game before round 13', sha1(MAP) == V3 and not os.path.isfile(RULES) and not any(blocks().values())):
    raise SystemExit(1)
KEEP0 = os.path.join(WORK, 'start_files')         # the start's bytes of Assets/Config and of the files put back
if not os.path.isdir(KEEP0):
    shutil.copytree(os.path.join(SBX, 'Assets', 'Config'), os.path.join(KEEP0, 'Assets', 'Config'))
f0 = fp('start')
G0 = dict((g, sha1(os.path.join(SBX, *g.split('/')))) for g in GEN)

# ------------------------------------------------------------------------------------ A. Acts I + II, removed in steps
F12 = make_final('final_12', 'I,II', True)
rc, OTHER = other_files(F12)
check('check with Acts I + II in final/: exit 0', rc == 0)
OTHER = [r for r in OTHER if r not in GEN]          # the shared art defines must come back exactly (checked apart)
for r in OTHER:
    os.makedirs(os.path.dirname(os.path.join(KEEP0, *r.split('/'))), exist_ok=True)
    shutil.copy2(os.path.join(SBX, *r.split('/')), os.path.join(KEEP0, *r.split('/')))
print('    earlier rounds\' files this final changes (they stay): %s' % ', '.join(r.split('/')[-1] for r in OTHER))
rc, out = run([INT, 'install'], env(F12), show=8, label='install I+II')
check('install DT DM FD DX YA exit 0', rc == 0)
check('map v4, rules module, DT blocks, FD, DX and YA files in', sha1(MAP) == V4 and os.path.isfile(RULES) and all(blocks().values())
      and has('FD') and has('YA') and has('DX'))
check('installed round-13 batches = DM DT DX FD YA', installed13(F12) == ['DM', 'DT', 'DX', 'FD', 'YA'])
gt = os.path.join(SBX, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DX_CIV4GameText.xml')
check('the guide pages are in the game (DX text: both Concepts pages, 8 hints)', os.path.isfile(gt) and all(
    k in open(gt, encoding='latin-1').read() for k in ('CONCEPT_HZ_DEEPTIME_ICE_AGE_PEDIA', 'CONCEPT_HZ_DEEPTIME_SEASONS_PEDIA',
                                                      'TXT_KEY_HZ_DEEPTIME_HINT_8')))
pics = [f for f in os.listdir(os.path.join(SBX, 'Assets', 'art', 'Interface', 'Buttons', 'Horizons')) if f.startswith(('hz_mark_ice_age', 'hz_terrain_shelf'))]
check('DT\'s painted buttons installed (hz_mark_ice_age, hz_terrain_shelf)', len(pics) == 2)
gb = open(os.path.join(SBX, *GEN[0].split('/')), encoding='latin-1').read()
import re
dt_own = set(re.findall(r'<Type>(ART_DEF_BUILDING_[A-Z0-9_]+)</Type>', open(os.path.join(S, 'staging', 'DT', 'Modules', 'Horizons',
             'Horizons_DT_CIV4ArtDefines_Building.xml'), encoding='latin-1').read()))
check('the shared building art define does NOT define DT\'s %d markers again' % len(dt_own),
      len(dt_own) == 13 and not any('<Type>%s</Type>' % t in gb for t in dt_own))
rc, out = run([INT, 'check', '--deep'], env(F12), show=0, label='check deep')
check('check --deep: exit 0, no "!!!"', rc == 0 and '!!!' not in out and 'live: mapfix/v4' in out)
rc, out = run([INT, 'install'], env(F12), show=2, label='install again')
check('a second install: installed 0 files', rc == 0 and 'installed 0 files' in out)
rc, out = run([INT, 'remove', 'YA'], env(F12), show=6, label='remove YA')
check('remove YA alone: exit 0; YA gone; Act I whole (map v4, rules, blocks, FD, the guide DX)', rc == 0 and not has('YA') and has('FD') and has('DX') and
      sha1(MAP) == V4 and os.path.isfile(RULES) and all(blocks().values()))
rc, out = run([INT, 'remove', 'DM'], env(F12), show=4, label='remove DM')
check('remove DM alone: map v3 byte for byte, rules module + DT stay', rc == 0 and sha1(MAP) == V3 and os.path.isfile(RULES)
      and all(blocks().values()))
rc, out = run([INT, 'remove', 'DT'], env(F12), show=2, label='remove DT alone')
check('remove DT while FD stays: REFUSED, nothing changed', rc != 0 and 'needs DT' in out and all(blocks().values()))
rc, out = run([INT, 'remove', 'FD', 'DX', 'DT'], env(F12), show=6, label='remove FD DX DT')
check('remove FD DX DT: exit 0; no rules module, no block, no guide', rc == 0 and not os.path.isfile(RULES) and
      not any(blocks().values()) and not has('DX'))
check('fingerprint = start except the earlier rounds\' files', fpdiff(f0, fp('after_A'), OTHER))
check('the shared art defines (building, movie) byte for byte the start\'s', all(sha1(os.path.join(SBX, *g.split('/'))) == G0[g] for g in GEN))

# ------------------------------------------------------------------------------------ B. all at once
rc, out = run([INT, 'install'], env(F12), show=3, label='install all (B)')
check('install all again exit 0', rc == 0 and sha1(MAP) == V4)
rc, out = run([INT, 'remove', 'DT', 'DM', 'FD', 'DX', 'YA'], env(F12), show=6, label='remove all')
check('remove DT DM FD DX YA at once: exit 0; map v3; no block', rc == 0 and sha1(MAP) == V3 and not any(blocks().values()))
check('fingerprint = start except the earlier rounds\' files (B)', fpdiff(f0, fp('after_B'), OTHER))
check('the shared art defines the start\'s (B)', all(sha1(os.path.join(SBX, *g.split('/'))) == G0[g] for g in GEN))

# ------------------------------------------------------------------------------------ B2. Act II alone
F2 = make_final('final_2', 'II', False)
rc, out = run([INT, 'install'], env(F2), show=4, label='install II')
check('install Act II alone (DT DX YA) exit 0; map stays v3; rules module in', rc == 0 and sha1(MAP) == V3 and os.path.isfile(RULES))
check('installed round-13 batches = DT DX YA (the guide goes with Act II too; DM not counted)', installed13(F2) == ['DT', 'DX', 'YA'])
rc, out = run([INT, 'remove', 'YA', 'DX', 'DT'], env(F2), show=4, label='remove II')
check('remove YA DX DT: exit 0', rc == 0 and not os.path.isfile(RULES) and not any(blocks().values()) and not has('DX'))
check('fingerprint = start except the earlier rounds\' files (B2)', fpdiff(f0, fp('after_B2'), OTHER))

# ------------------------------------------------------------------------------------ C / D. the test stage
for r in OTHER:
    shutil.copy2(os.path.join(KEEP0, *r.split('/')), os.path.join(SBX, *r.split('/')))
f1 = fp('stage_start')
check('the sandbox is the start again', fpdiff(f0, f1))
rc, out = run([TS, 'install', 'DT', 'DM', 'FD', 'DX', 'YA'], env(), show=12, label='stage install')
check('test_stage install DT DM FD DX YA exit 0', rc == 0)
check('stage: map v4, rules module, blocks, FD, DX and YA files', sha1(MAP) == V4 and os.path.isfile(RULES) and all(blocks().values())
      and has('FD') and has('YA') and has('DX'))
rc, out = run([TS, 'status'], env(), show=6, label='stage status')
check('test_stage status exit 0, names the map', rc == 0 and 'map' in out.lower())
rc, out = run([TS, 'remove'], env(), show=8, label='stage remove')
check('test_stage remove exit 0', rc == 0)
check('fingerprint 0 / 0 / 0 after the stage', fpdiff(f1, fp('after_C')))
rc, out = run([TS, 'install', 'DT', 'DM', 'FD', 'DX', 'YA'], env(HZ_TEST_KILL_AT='map'), show=3, label='stage killed at map')
check('stage install killed after the map step (exit != 0)', rc != 0)
rc, out = run([TS, 'remove'], env(), show=6, label='stage remove after kill')
check('test_stage remove after the kill exit 0', rc == 0)
check('fingerprint 0 / 0 / 0 after the killed stage', fpdiff(f1, fp('after_D')))

print('\nALL PASS (%d checks)' % NCHECK if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
