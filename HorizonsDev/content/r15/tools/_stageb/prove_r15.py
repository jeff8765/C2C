# -*- coding: ascii -*-
"""Round 15 sandbox proof (r14-tools, Stage B preparation 2026-12-06): the install path of the SANDBOX-assembled final
with the PATCHED sandbox tools, on the sandbox game (made by tools\\proofs_r12\\sbx12.py make: rounds 1-14 installed, unit
r14). The game and the live tools are never touched. Made from content\\r14\\tools\\prove_r14.py.

    python -B prove_r15.py [--only ACD] [--dll rebuilt16]

SG = _stageb\\sbx\\game, SH = SG\\HorizonsDev (the patched tool copies, staging mirror, final, archive tech_units\\r14).
  A  check -> install -> unit r15 + every round-15 file + the voyages fence -> check --deep exit 0 -> install again = 0
     files -> remove LS alone REFUSED -> remove a round-14 batch REFUSED -> remove the 8 -> unit = archived r14, whole ->
     fingerprint of SG (HorizonsDev aside) = the start, byte for byte (records aside)
  C  test_stage install --r15-unit -> status -> remove -> fingerprint = before the stage
  D  install again -> check --deep -> python24 import of the three modules from the installed sandbox (py24_sbx_import.py)
Log: _stageb\\prove\\prove_r15.out.txt
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SG = os.path.join(HERE, 'sbx', 'game')
S = os.path.join(SG, 'HorizonsDev')
TOOLS = os.path.join(S, 'tools')
WORK = os.path.join(HERE, 'prove')
INT = os.path.join(TOOLS, 'integrate.py')
TS = os.path.join(TOOLS, 'test_stage.py')
DLL = sys.argv[sys.argv.index('--dll') + 1] if '--dll' in sys.argv else 'rebuilt16'
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else 'ACD'
sys.path.insert(0, TOOLS)
os.environ['HZ_MOD_ROOT'] = SG
import hz_r15  # noqa: E402
import hz_r14  # noqa: E402
UNIT = list(hz_r15.UNIT)
UNIT14 = list(hz_r14.UNIT)
os.makedirs(WORK, exist_ok=True)
LOG = open(os.path.join(WORK, 'prove_r15.out.txt'), 'a', encoding='utf-8')
fails, n = [], [0]
PS32 = r'C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
PY24 = os.path.join(S, 'staging', 'LV', '_work', 'py_check', 'run_py24.ps1')


def say(s):
    print(s)
    LOG.write(s + '\n')
    LOG.flush()


def env(**extra):
    # prove_shim\sitecustomize.py: the "game running" query answers no for this sandbox root only (see its docstring)
    e = dict(os.environ, HZ_MOD_ROOT=SG, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=os.path.join(HERE, 'prove_shim'))
    for k in ('HZ_FINAL_ROOT', 'HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R13_ACTS', 'HZ_NO_R13', 'HZ_NO_R14',
              'HZ_NO_R15', 'HZ_R10_DLL', 'HZ_R15_DIR'):
        e.pop(k, None)
    e.update(extra)
    return e


def run(args, e, show=12, label=None):
    p = subprocess.run([sys.executable, '-B'] + args, cwd=S, env=e, capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    out = p.stdout + p.stderr
    lines = out.rstrip().splitlines()
    say('--- %s: exit %d (%d lines)' % (label or ' '.join(os.path.basename(a) for a in args[:2]), p.returncode, len(lines)))
    for l in lines[-show:] if show else []:
        say('    | ' + l)
    return p.returncode, out


def check(name, ok):
    n[0] += 1
    say('%s  %s' % ('PASS' if ok else 'FAIL', name))
    if not ok:
        fails.append(name)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def fp(name):
    out = {}
    for dp, dns, fns in os.walk(SG):
        if os.path.normcase(dp) == os.path.normcase(SG):
            dns[:] = [d for d in dns if d != 'HorizonsDev']
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, SG).replace(os.sep, '/')] = sha(p)
    json.dump(out, open(os.path.join(WORK, 'fp_%s.json' % name), 'w'), indent=0, sort_keys=True)
    return out


def fpdiff(a, b, allowed=()):
    ad = sorted(k for k in b if k not in a)
    rm = sorted(k for k in a if k not in b)
    ch = sorted(k for k in a if k in b and a[k] != b[k])
    bad = [k for k in ad + rm + ch if not any(k.startswith(x) for x in allowed)]
    say('    fingerprint: added %d, removed %d, changed %d, unchanged %d%s' % (
        len(ad), len(rm), len(ch), len([k for k in a if k in b and a[k] == b[k]]),
        ('; allowed records: %d' % (len(ad + rm + ch) - len(bad))) if len(bad) < len(ad + rm + ch) else ''))
    for k in bad[:20]:
        say('      %s %s' % ('added' if k in ad else 'removed' if k in rm else 'changed', k))
    return not bad


def unit_gen():
    p = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, %r); import core_units as CU; '
                        'print(CU.unit_round(%r), CU.tech_state(%r)["kind"])' % (TOOLS, SG, SG)],
                       env=env(), capture_output=True, text=True)
    return p.stdout.strip() or p.stderr.strip()[-200:]


def r15_files():
    have = set()
    for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
        d = os.path.join(SG, 'Assets', *sub)
        have |= set(f.lower() for f in os.listdir(d))
    want = set()
    for b in UNIT:
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(S, 'staging', b, *sub)
            if os.path.isdir(d):
                want |= set(f.lower() for f in os.listdir(d) if f.lower().endswith('.xml'))
    for rel in hz_r15.PACK_FILES:
        want.add(rel.lower())
        if os.path.isfile(os.path.join(SG, 'Assets', *rel.split('/'))):
            have.add(rel.lower())
    return len(want), sorted(want - have)


def fence():
    rei = open(os.path.join(SG, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py'), encoding='latin-1').read()
    ini = open(os.path.join(SG, 'Assets', 'Config', 'init.xml'), encoding='latin-1').read()
    return rei.count('# horizons-voyages begin'), ini.count('horizons-voyages begin')


def main():
    # the core-patch scripts refuse while ANY Civ4BeyondSword.exe runs when the root is under the mod folder, as this
    # sandbox is (rehearsal 2026-12-06 12:41 / 12:47: half-way failures) - env() puts prove_shim on PYTHONPATH
    # the sandbox game uses DLL as the live game does at Stage B: the variant's files from the sandbox engine home
    import filecmp
    import shutil
    vdir = os.path.join(S, 'engine', 'dll', DLL)
    if not os.path.isdir(vdir):
        raise SystemExit('prove_r15: no %s in the sandbox engine home - copy it from HZ\\engine\\dll first' % DLL)
    for f in ('CvGameCoreDLL.dll', 'CvGameCoreDLL.pdb'):
        if os.path.isfile(os.path.join(vdir, f)) and not filecmp.cmp(os.path.join(vdir, f), os.path.join(SG, 'Assets', f), shallow=False):
            shutil.copy2(os.path.join(vdir, f), os.path.join(SG, 'Assets', f))
            say('    sandbox Assets\\%s := engine\\dll\\%s (the DLL in use, as live)' % (f, DLL))
    say('\n== prove_r15 %s  sandbox %s  dll %s' % (__import__('time').strftime('%Y-%m-%d %H:%M'), SG, DLL))
    start = fp('start')
    say('    sandbox game: %d files (HorizonsDev aside); tech unit %s' % (len(start), unit_gen()))
    check('the sandbox holds the round-14 unit (archived as tools/tech_units/r14), installed', unit_gen() == 'r14 installed')
    if 'A' in ONLY:
        rc, out = run([INT, 'check', '--dll', DLL], env(), show=30, label='A1 check (before)')
        check('check before the install: plan printed, "final/ carries: r15"', 'files:' in out and 'carries: r15' in out)
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=25, label='A2 install')
        check('install exit 0', rc == 0)
        check('the unit is round 15\'s, installed', unit_gen() == 'r15 installed')
        nw, miss = r15_files()
        check('all %d round-15 module / text / Python files in the sandbox (missing: %s)' % (nw, ' '.join(miss[:4]) or 'none'),
              nw > 20 and not miss)
        check('the voyages fence once in CvRandomEventInterface.py and in init.xml', fence() == (1, 1))
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=14, label='A3 check --deep')
        check('check --deep exit 0, no "!!!"', rc == 0 and '!!!' not in out)
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=4, label='A4 install again')
        check('install again: 0 files', rc == 0 and 'installed 0 files' in out)
        rc, out = run([INT, 'remove', 'LS'], env(), show=3, label='A5 remove LS alone')
        check('remove one round-15 batch alone: REFUSED', rc != 0 and 'ONE unit' in out and 'REFUSED' in out)
        rc, out = run([INT, 'remove', UNIT14[0]], env(), show=3, label='A6 remove %s (round 14) while round 15 stays' % UNIT14[0])
        check('remove a round-14 batch while round 15 is installed: REFUSED', rc != 0 and 'round 15 is installed' in out)
        rc, out = run([INT, 'remove'] + UNIT, env(), show=16, label='A7 remove the 8')
        check('remove the 8: exit 0', rc == 0)
        check('the unit is the archived round-14 one, installed', unit_gen() == 'r14 installed')
        check('no voyages fence left', fence() == (0, 0))
        after = fp('after_A')
        check('fingerprint after install + remove = the start, byte for byte (records aside)',
              fpdiff(start, after, allowed=('backups_', 'remove_journal')))
    if 'C' in ONLY:
        base = fp('before_C')
        rc, out = run([TS, 'install', '--r15-unit'], env(), show=16, label='C1 test_stage install --r15-unit')
        check('test_stage install exit 0', rc == 0)
        check('stage: the unit is round 15\'s', unit_gen() == 'r15 installed')
        nw, miss = r15_files()
        check('stage: all %d round-15 files (missing: %s)' % (nw, ' '.join(miss[:4]) or 'none'), not miss)
        check('stage: the voyages fence once in each file', fence() == (1, 1))
        plate = os.path.join(SG, 'Assets', 'art', 'interface', 'screens', 'horizons', 'hz_lo_sky_chart.dds')
        check('stage: LO\'s screen plate packed into the stage', os.path.isfile(plate))
        rc, out = run([TS, 'status'], env(), show=8, label='C2 test_stage status')
        check('test_stage status exit 0', rc == 0)
        rc, out = run([TS, 'remove'], env(), show=12, label='C3 test_stage remove')
        check('test_stage remove exit 0', rc == 0)
        check('after the stage: the unit is round 14\'s, installed', unit_gen() == 'r14 installed')
        check('fingerprint = before the stage', fpdiff(base, fp('after_C')))
    if 'D' in ONLY:
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=6, label='D1 install again (after the remove)')
        check('install again exit 0, unit r15', rc == 0 and unit_gen() == 'r15 installed')
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=6, label='D2 check --deep')
        check('check --deep exit 0, no "!!!"', rc == 0 and '!!!' not in out)
        o24 = os.path.join(WORK, 'py24_sbx_import.txt')
        p = subprocess.run([PS32, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', PY24, '-Script',
                            os.path.join(HERE, 'py24_sbx_import.py'), '-Dir', SG, '-Out', o24],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        say('--- D3 python24 import: exit %d | %s' % (p.returncode, (p.stdout + p.stderr).strip().replace('\n', ' | ')[:300]))
        res = open(o24, encoding='latin-1').read() if os.path.isfile(o24) else ''
        for l in res.splitlines():
            say('    | ' + l)
        check('python24: the three modules import from the installed sandbox, 0 failed', p.returncode == 0 and
              'checks, 0 failed' in res)
    say('\n%s (%d checks)%s' % ('ALL PASS' if not fails else 'FAILED %d' % len(fails), n[0],
                                 ''.join('\n  FAIL ' + f for f in fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
