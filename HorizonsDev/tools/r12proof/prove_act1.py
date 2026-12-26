# -*- coding: ascii -*-
"""Round 12 sandbox proof of the REAL install path for Act I and the whole round - r12-tools, 2026-12-01 (rc1 version;
the earlier stand-in-DLL version is kept as prove_act1_standin.py).

    python prove_act1.py <work dir> [--dll <variant>] [--assembled <final>]

    --dll        the round-12 engine (default rebuilt15-rc1; it must be in content/r12/engine/dll/<variant>/ - the
                 sandbox's variants home gets it through strata_unit.ensure_variant, exactly as the game's would)
    --assembled  a final/ made by a FULL `HZ_FINAL_ROOT=<final> assemble.py --dll <variant> --r12-acts=I,II,III` (weave
                 r12 emitted + verified, the re-homes applied, gen_kx, validate_r12) - used as final_all; without it
                 final_all is the base final + gather --r12-acts=I,II,III + pack --standins --skyline=<model batches>

  sbx/        tools/proofs_r12/sbx12.py make (a bench test stage in the game is undone in the COPY)
  final_1/    base final + gather --r12-acts=I + pack --no-manifest --standins          (Act I)
  final_all/  the assembled final (or the gather above)                                  (the round)
Steps (HZ_MOD_ROOT=sbx, HZ_R11_FP=the sandbox's own fingerprint):
  1. Act I, defines switch OFF: check; install; check --deep; install again (0 files); no defines block in core;
     remove Act I -> round 11's unit, the DLL, schema, GlobalDefinesAlt back -> fingerprint 0 / 0 / 0
  2. Act I, defines switch ON (HZ_R12_DEFINES=core): the same, plus the block in GlobalDefinesAlt.xml -> 0 / 0 / 0
  3. the whole round (switch ON): install; check --deep; install again (0 files); the re-homes + weave r12 in the
     game copy; remove every round-12 batch -> 0 / 0 / 0
The game is never touched.
"""
import hashlib, json, os, shutil, subprocess, sys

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
ASSEMBLED = opt('--assembled')
WORK = os.path.abspath(ARGS[0])
SBX = os.path.join(WORK, 'sbx')
F1, FALL = os.path.join(WORK, 'final_1'), os.path.join(WORK, 'final_all')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
sys.path.insert(0, TOOLS)
import hz_r12  # noqa: E402
import strata_unit  # noqa: E402
fails = []
SRC_DLL = os.path.join(strata_unit.variant_source(DLLNAME) or 'none', 'CvGameCoreDLL.dll')
if not os.path.isfile(SRC_DLL):
    raise SystemExit('variant %s not found in %s' % (DLLNAME, ' / '.join(strata_unit.DLL_SOURCES)))
SWITCH_FILE = os.path.join(hz_r12.R12_DIR, 'engine', 'DEFINES_IN_CORE')
if os.path.isfile(SWITCH_FILE):
    raise SystemExit('content/r12/engine/DEFINES_IN_CORE exists: the OFF position cannot be proven (env only switches ON)')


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
print('    engine: %s (%s)' % (DLLNAME, SRC_DLL))


def env(final=None, core=False):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_R11_FP=os.path.join(FP, 'start.json'), PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R10_DLL', 'HZ_R12_DEFINES', 'HZ_FINAL_ROOT'):
        e.pop(k, None)
    if final:
        e['HZ_FINAL_ROOT'] = final
    if core:
        e['HZ_R12_DEFINES'] = 'core'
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


def has(p, needle):
    return os.path.isfile(p) and needle in open(p, 'rb').read()


def grep_tree(root, needle):
    n = 0
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith('.xml') and needle in open(os.path.join(d, f), 'rb').read():
                n += 1
    return n


ART = os.path.join(SBX, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml')
SCHEMA = os.path.join(SBX, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml')
GDA = os.path.join(SBX, 'Assets', 'XML', 'GlobalDefinesAlt.xml')
DLL = os.path.join(SBX, 'Assets', 'CvGameCoreDLL.dll')
DEFBLOCK = b'horizons-worldwright-defines begin'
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
f0 = fp('start')
D0, SC0, G0 = sha(DLL), sha(SCHEMA), sha(GDA)
a1 = [b for b in hz_r12.act_batches('I') if hz_r12.staged(b)]
print('    Act I batches staged now: %s' % ' '.join(a1))
MODELS = ','.join(b for b in hz_r12.act_batches('II') if hz_r12.staged(b))      # every staged model batch (VK, VL ...)
plan = [(F1, 'I', None, None)]
plan.append((FALL, 'I,II,III', MODELS or None, ASSEMBLED))
for fin, acts, sky, src in plan:
    if os.path.isdir(fin):
        continue
    if src:
        shutil.copytree(src, fin)
        print('    %s = a copy of the assembled final %s' % (os.path.basename(fin), src))
        continue
    shutil.copytree(BASE_FINAL, fin)
    rc, out = run([INT, 'gather', '--r12-acts=' + acts], env(fin), show=8, label='gather ' + acts)
    if not check('gather --r12-acts=%s exit 0' % acts, rc == 0):
        raise SystemExit(1)
    rc, out = run([os.path.join(S, 'art', 'build_art.py'), 'pack', os.path.join(fin, 'Assets'), '--no-manifest', '--standins'] +
                  (['--skyline=' + sky] if sky else []), env(fin), show=4, label='pack ' + acts)
    check('pack (%s) exit 0' % acts, rc == 0)
nre = grep_tree(os.path.join(FALL, 'Assets'), b'hz-rehome r12')
check('final_all carries the round-12 re-homes (%d files with "hz-rehome r12" marks)' % nre, nre > 0)


# ---------------------------------------------------------------------------------------------- 1 + 2. Act I, both positions
def act1(core):
    pos = 'ON' if core else 'OFF'
    rc, out = run([INT, 'check', '--dll', DLLNAME], env(F1, core), show=0, label='check final_1 ' + pos)
    print('    [defines %s] final_1 against the sandbox: %s' % (pos, ([l for l in out.splitlines() if l.startswith('files:')] or ['?'])[0][:90]))
    check('[defines %s] check with Act I in final/: exit 0' % pos, rc == 0)
    rc, out = run([INT, 'install', '--dll', DLLNAME], env(F1, core), show=0, label='install I ' + pos)
    print('\n'.join('    | ' + l for l in out.splitlines() if 'apply_core_patch' in l or 'GlobalDefinesAlt' in l or l.startswith('installed'))[:1600])
    check('[defines %s] install Act I exit 0' % pos, rc == 0)
    check('[defines %s] tech unit r12, DLL = %s, KA schema patched' % (pos, DLLNAME),
          gen() == 'r12' and sha(DLL) == sha(SRC_DLL) and has(SCHEMA, b'horizons-worldwright'))
    check('[defines %s] defines block in GlobalDefinesAlt.xml: %s' % (pos, 'present' if core else 'absent (file untouched)'),
          has(GDA, DEFBLOCK) if core else (sha(GDA) == G0))
    rc, out = run([INT, 'check', '--deep', '--dll', DLLNAME], env(F1, core), show=0, label='check deep I ' + pos)
    for l in [l for l in out.splitlines() if l.startswith('round 12') or '!!!' in l][:6]:
        print('      ' + l)
    check('[defines %s] check --deep after Act I: exit 0, every file same, no "!!!"' % pos,
          rc == 0 and '!!!' not in out and "'CHANGE'" not in out and "'new'" not in out)
    rc, out = run([INT, 'install', '--dll', DLLNAME], env(F1, core), show=0, label='install I again ' + pos)
    check('[defines %s] a second install: installed 0 files' % pos, rc == 0 and 'installed 0 files' in out)
    rc, out = run([INT, 'remove'] + a1, env(F1, core), show=6, label='remove Act I ' + pos)
    check('[defines %s] remove %s exit 0' % (pos, ' '.join(a1)), rc == 0)
    check('[defines %s] round 11\'s unit, the DLL, the schema and GlobalDefinesAlt.xml back' % pos,
          gen() == 'r11' and sha(DLL) == D0 and sha(SCHEMA) == SC0 and sha(GDA) == G0)
    check('[defines %s] fingerprint 0 / 0 / 0 after Act I out' % pos, fpdiff(f0, fp('after_I_' + pos)))


act1(False)
act1(True)

# ---------------------------------------------------------------------------------------------- 3. the whole round
rc, out = run([INT, 'check', '--dll', DLLNAME], env(FALL, True), show=0, label='check final_all')
print('    final_all against the sandbox: %s' % ([l for l in out.splitlines() if l.startswith('files:')] or ['?'])[0][:90])
check('check with the whole round in final/: exit 0', rc == 0)
rc, out = run([INT, 'install', '--dll', DLLNAME], env(FALL, True), show=8, label='install all')
check('install Acts I + II + III exit 0', rc == 0)
check('whole round: tech unit r12, DLL, schema, defines block, re-home marks in the game copy',
      gen() == 'r12' and sha(DLL) == sha(SRC_DLL) and has(SCHEMA, b'horizons-worldwright') and has(GDA, DEFBLOCK)
      and grep_tree(os.path.join(SBX, 'Assets', 'Modules', 'Horizons'), b'hz-rehome r12') > 0)
rc, out = run([INT, 'check', '--deep', '--dll', DLLNAME], env(FALL, True), show=0, label='check deep all')
for l in [l for l in out.splitlines() if l.startswith('round 12') or '!!!' in l][:8]:
    print('      ' + l)
check('check --deep after the whole round: exit 0, no "!!!"', rc == 0 and '!!!' not in out)
rc, out = run([INT, 'install', '--dll', DLLNAME], env(FALL, True), show=0, label='install all again')
check('whole round, a second install: installed 0 files', rc == 0 and 'installed 0 files' in out)
rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; print(" ".join(I.r12_installed()))' % TOOLS],
              env(FALL, True), show=0, label='installed r12')
every = out.strip().splitlines()[-1].split()
print('    installed round-12 batches before the removal: %s' % ' '.join(every))
rc, out = run([INT, 'remove'] + every, env(FALL, True), show=8, label='remove all')
check('remove every round-12 batch exit 0', rc == 0)
check('fingerprint 0 / 0 / 0 after the whole round out', fpdiff(f0, fp('after_all')))
check('the DLL, the schema and GlobalDefinesAlt.xml the start bytes', sha(DLL) == D0 and sha(SCHEMA) == SC0 and sha(GDA) == G0)

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
