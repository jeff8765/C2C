# -*- coding: ascii -*-
"""Round 16 whole-round rehearsal (r16-census, Stage B 2026-12-08; round 15's prove_r15.py for the round-16 unit): the
install path of the LIVE-assembled final (byte copy) with the PATCHED tools (byte copies), on the sandbox game (a copy of
the game as it is: rounds 1-15 + 15.1 + 15.2, unit r15). The game and the live tools are never touched.

    python -B prove_r16.py [--only ACD] [--dll rebuilt18]

SG = _stageb\\sbx\\game (make_sbx_r16.py game + hz), S = SG\\HorizonsDev.
  A  check -> install -> unit still r15, every round-16 file, MF's models, DY's override file, the sunward fence once
     after the voyages fence, the core tech file and the TX module byte-unchanged -> check --deep exit 0, no "!!!" ->
     install again = 0 files -> remove ST alone REFUSED -> remove LV (round 15) REFUSED -> remove the 6 -> unit r15,
     no sunward fence, voyages fence once -> fingerprint of SG (HorizonsDev aside) = the start, byte for byte
  C  test_stage install --r16-unit -> the same contents -> status -> remove -> fingerprint = before the stage
  D  install again -> check --deep -> python24 import of the three modules from the installed sandbox
Log: _stageb\\prove\\prove_r16.out.txt
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SG = os.path.join(HERE, 'sbx', 'game')
S = os.path.join(SG, 'HorizonsDev')
TOOLS = os.path.join(S, 'tools')
WORK = os.path.join(HERE, 'prove')
INT = os.path.join(TOOLS, 'integrate.py')
TS = os.path.join(TOOLS, 'test_stage.py')
DLL = sys.argv[sys.argv.index('--dll') + 1] if '--dll' in sys.argv else 'rebuilt18'
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else 'ACD'
SHIM = os.path.join(HERE, '..', '..', '..', 'r15', 'tools', '_stageb', 'prove_shim')
PS32 = r'C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
PY24 = os.path.join(S, 'staging', 'SW', '_work', 'py_check', 'run_py24.ps1')
os.environ['HZ_MOD_ROOT'] = SG
import importlib.util  # noqa: E402
_sp = importlib.util.spec_from_file_location('hz_r16_tools', os.path.join(TOOLS, 'hz_r16.py'))
R16 = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(R16)
UNIT = list(R16.UNIT)
os.makedirs(WORK, exist_ok=True)
LOG = open(os.path.join(WORK, 'prove_r16.out.txt'), 'a', encoding='utf-8')
fails, n = [], [0]
TECH_FILES = ('Assets/XML/Technologies/CIV4TechInfos.xml', 'Assets/Modules/Horizons/Horizons_TX_CIV4TechInfos.xml')


def say(s):
    print(s)
    LOG.write(s + '\n')
    LOG.flush()


def env(**extra):
    # round 15's prove_shim: the "game running" query answers no for this sandbox root only (its docstring)
    e = dict(os.environ, HZ_MOD_ROOT=SG, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=os.path.normpath(SHIM))
    for k in ('HZ_FINAL_ROOT', 'HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R13_ACTS', 'HZ_NO_R13', 'HZ_NO_R14',
              'HZ_NO_R15', 'HZ_NO_R16', 'HZ_R10_DLL', 'HZ_R15_DIR', 'HZ_R16_DIR', 'HZ_STAGING'):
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
    with open(os.path.join(WORK, 'out_%s.txt' % (label or 'run').split()[0]), 'w', encoding='utf-8') as f:
        f.write(out)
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
        ('; allowed records: %d (%s)' % (len(ad + rm + ch) - len(bad), ', '.join(sorted(set(
            k for k in ad + rm + ch if k not in bad))[:6]))) if len(bad) < len(ad + rm + ch) else ''))
    for k in bad[:20]:
        say('      %s %s' % ('added' if k in ad else 'removed' if k in rm else 'changed', k))
    return not bad


def unit_gen():
    p = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, %r); import core_units as CU; '
                        'print(CU.unit_round(%r), CU.tech_state(%r)["kind"])' % (TOOLS, SG, SG)],
                       env=env(), capture_output=True, text=True)
    return p.stdout.strip() or p.stderr.strip()[-200:]


def r16_files():
    """(number wanted, missing) - the module / text / Python files and MF's art files of the six batches."""
    want, miss = 0, []
    for b in UNIT:
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(S, 'staging', b, *sub)
            for f in (sorted(os.listdir(d)) if os.path.isdir(d) else []):
                if f.lower().endswith('.xml'):
                    want += 1
                    if not os.path.isfile(os.path.join(SG, 'Assets', *sub, f)):
                        miss.append(f)
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for dp, dns, fns in os.walk(art):
            for f in fns:
                rel = os.path.relpath(os.path.join(dp, f), os.path.join(S, 'staging', b, 'Assets'))
                want += 1
                q = os.path.join(SG, 'Assets', rel)
                if not os.path.isfile(q) or sha(q) != sha(os.path.join(dp, f)):
                    miss.append(rel)
    for rel in R16.PACK_FILES:
        want += 1
        if not os.path.isfile(os.path.join(SG, 'Assets', *rel.split('/'))):
            miss.append(rel)
    return want, miss


def pictures():
    """(found, missing) of the 19 painted pictures as the game paths name them."""
    ids = {'icon': [], 'event': []}
    for b in UNIT:
        for p in (os.path.join(S, 'staging', b, 'art_%s.tsv' % b), os.path.join(S, 'staging', b, '_work', 'art_%s.tsv' % b)):
            if os.path.isfile(p):
                for line in open(p, encoding='utf-8').read().splitlines()[1:]:
                    c = line.split('\t')
                    if len(c) > 1 and c[1].strip() in ids:
                        ids[c[1].strip()].append(c[0].strip())
                break
    paths = ['art/Interface/Buttons/Horizons/%s.dds' % i for i in ids['icon']] + \
        ['art/Event_Images/Horizons/%s.dds' % i for i in ids['event']]
    miss = [p for p in paths if not os.path.isfile(os.path.join(SG, 'Assets', *p.split('/')))]
    return len(paths), miss


def fence():
    rei = open(os.path.join(SG, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py'), encoding='latin-1').read()
    ini = open(os.path.join(SG, 'Assets', 'Config', 'init.xml'), encoding='latin-1').read()
    order = rei.find('# horizons-voyages end') < rei.find('# horizons-sunward begin') and \
        ini.find('horizons-voyages end') < ini.find('horizons-sunward begin')
    return (rei.count('# horizons-sunward begin'), ini.count('horizons-sunward begin'),
            rei.count('# horizons-voyages begin'), ini.count('horizons-voyages begin'), bool(order))


def contents(tag, tech0):
    nw, miss = r16_files()
    check('%s: all %d round-16 module / text / Python / model files (missing: %s)' % (tag, nw, ' '.join(miss[:4]) or 'none'),
          nw == 75 and not miss)   # 18 module + 6 text + 3 Python + 48 model files (COUNTS_R16.md)
    np_, pm = pictures()
    check('%s: the %d painted pictures at the paths the XML names (missing: %s)' % (tag, np_, ' '.join(pm[:4]) or 'none'),
          np_ == 19 and not pm)
    check('%s: DY\'s zDepend_Horizons_DY_CIV4TechInfos.xml in Modules\\Horizons' % tag,
          os.path.isfile(os.path.join(SG, 'Assets', 'Modules', 'Horizons', 'zDepend_Horizons_DY_CIV4TechInfos.xml')))
    check('%s: the sunward fence once in each file, after the voyages fence (voyages once)' % tag, fence() == (1, 1, 1, 1, True))
    check('%s: the tech unit stays round 15\'s, installed' % tag, unit_gen() == 'r15 installed')
    check('%s: the core tech file and Horizons_TX_CIV4TechInfos.xml byte-unchanged' % tag,
          all(sha(os.path.join(SG, *r.split('/'))) == tech0[r] for r in TECH_FILES))


def main():
    import filecmp
    import shutil
    vdir = os.path.join(S, 'engine', 'dll', DLL)
    for f in ('CvGameCoreDLL.dll', 'CvGameCoreDLL.pdb'):
        if os.path.isfile(os.path.join(vdir, f)) and not filecmp.cmp(os.path.join(vdir, f), os.path.join(SG, 'Assets', f), shallow=False):
            shutil.copy2(os.path.join(vdir, f), os.path.join(SG, 'Assets', f))
            say('    sandbox Assets\\%s := engine\\dll\\%s (the DLL in use, as live)' % (f, DLL))
    say('\n== prove_r16 %s  sandbox %s  dll %s' % (time.strftime('%Y-%m-%d %H:%M'), SG, DLL))
    start = fp('start')
    tech0 = dict((r, sha(os.path.join(SG, *r.split('/')))) for r in TECH_FILES)
    say('    sandbox game: %d files (HorizonsDev aside); tech unit %s' % (len(start), unit_gen()))
    check('the sandbox holds the round-15 unit, installed', unit_gen() == 'r15 installed')
    if 'A' in ONLY:
        rc, out = run([INT, 'check', '--dll', DLL], env(), show=12, label='A1 check (before)')
        check('check before the install: exit 0, plan printed', rc == 0 and 'files:' in out)
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=16, label='A2 install')
        check('install exit 0', rc == 0)
        contents('installed', tech0)
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=10, label='A3 check --deep')
        check('check --deep exit 0, no "!!!"', rc == 0 and '!!!' not in out)
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=4, label='A4 install again')
        check('install again: 0 files', rc == 0 and 'installed 0 files' in out)
        rc, out = run([INT, 'remove', 'ST'], env(), show=3, label='A5 remove ST alone')
        check('remove one round-16 batch alone: REFUSED', rc != 0 and 'ONE unit' in out and 'REFUSED' in out)
        rc, out = run([INT, 'remove', 'LV'], env(), show=3, label='A6 remove LV (round 15) while round 16 stays')
        check('remove a round-15 batch while round 16 is installed: REFUSED', rc != 0 and 'round 16 is installed' in out)
        rc, out = run([INT, 'remove'] + UNIT, env(), show=16, label='A7 remove the 6')
        check('remove the 6: exit 0', rc == 0)
        check('after remove: the unit is round 15\'s, installed', unit_gen() == 'r15 installed')
        check('after remove: no sunward fence, the voyages fence once', fence()[:4] == (0, 0, 1, 1))
        after = fp('after_A')
        check('fingerprint after install + remove = the start, byte for byte (records aside)',
              fpdiff(start, after, allowed=('backups_', 'remove_journal')))
    if 'C' in ONLY:
        base = fp('before_C')
        rc, out = run([TS, 'install', '--r16-unit'], env(), show=16, label='C1 test_stage install --r16-unit')
        check('test_stage install --r16-unit exit 0', rc == 0)
        contents('stage', tech0)
        rc, out = run([TS, 'status'], env(), show=8, label='C2 test_stage status')
        check('test_stage status exit 0', rc == 0)
        rc, out = run([TS, 'remove'], env(), show=12, label='C3 test_stage remove')
        check('test_stage remove exit 0', rc == 0)
        check('after the stage: the unit is round 15\'s, installed; no sunward fence', unit_gen() == 'r15 installed'
              and fence()[:4] == (0, 0, 1, 1))
        check('fingerprint = before the stage', fpdiff(base, fp('after_C')))
    if 'D' in ONLY:
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=6, label='D1 install again (after the remove)')
        check('install again exit 0', rc == 0)
        contents('installed again', tech0)
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=6, label='D2 check --deep')
        check('check --deep exit 0, no "!!!"', rc == 0 and '!!!' not in out)
        o24 = os.path.join(WORK, 'py24_sbx_import.txt')
        p = subprocess.run([PS32, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', PY24, '-Script',
                            os.path.join(HERE, 'py24_sbx_import_r16.py'), '-Dir', SG, '-Out', o24],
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
