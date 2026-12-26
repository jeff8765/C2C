# -*- coding: ascii -*-
"""Round 14 sandbox proof (r14-tools, Stage B proper, 2026-12-06): the real install path of the assembled HZ\\final and
the round-14 test stage, on a COPY of the game. The game is never touched.

    python -B content\\r14\\tools\\prove_r14.py <work dir> [--dll rebuilt16] [--only A|C]

  <work>\\sbx   tools\\proofs_r12\\sbx12.py make (a copy of the game as it is: rounds 1-13 installed, unit r12)
Steps (HZ_MOD_ROOT=sbx, HZ_FINAL_ROOT=HZ\\final):
  A  check (counts) -> install -> check --deep exit 0 -> install again = 0 files -> the unit is r14 and whole, every
     round-14 module / text file in place -> remove one round-14 batch alone = REFUSED -> remove an earlier-round batch
     = REFUSED -> remove the 41 -> the unit is the archived r12 one, whole -> fingerprint = the start (0 / 0 / 0 but
     the install records the tools keep)
  C  (on the clean sandbox) test_stage install --r14-unit -> status -> remove -> fingerprint 0 / 0 / 0
Log: <work>\\prove_r14.out.txt
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(HERE)
S = os.path.dirname(os.path.dirname(R14))
TOOLS = os.path.join(S, 'tools')
GAME = os.path.dirname(S)
WORK = os.path.abspath(sys.argv[1])
SBX = os.path.join(WORK, 'sbx')
INT = os.path.join(TOOLS, 'integrate.py')
TS = os.path.join(TOOLS, 'test_stage.py')
DLL = sys.argv[sys.argv.index('--dll') + 1] if '--dll' in sys.argv else 'rebuilt16'
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else 'AC'
sys.path.insert(0, TOOLS)
import hz_r14  # noqa: E402
UNIT = list(hz_r14.UNIT)
LOG = open(os.path.join(WORK, 'prove_r14.out.txt'), 'a', encoding='utf-8') if os.path.isdir(WORK) else None
fails, n = [], [0]


def say(s):
    print(s)
    if LOG:
        LOG.write(s + '\n')
        LOG.flush()


def env(**extra):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_FINAL_ROOT=os.path.join(S, 'final'), PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R13_ACTS', 'HZ_NO_R13', 'HZ_NO_R14', 'HZ_R10_DLL'):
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
    for dp, dns, fns in os.walk(SBX):
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, SBX).replace(os.sep, '/')] = sha(p)
    json.dump(out, open(os.path.join(WORK, 'fp_%s.json' % name), 'w'), indent=0, sort_keys=True)
    return out


def fpdiff(a, b, allowed=()):
    ad = sorted(k for k in b if k not in a)
    rm = sorted(k for k in a if k not in b)
    ch = sorted(k for k in a if k in b and a[k] != b[k])
    bad = [k for k in ad + rm + ch if not any(k.startswith(x) for x in allowed)]
    say('    fingerprint: added %d, removed %d, changed %d, unchanged %d%s' % (
        len(ad), len(rm), len(ch), len([k for k in a if k in b and a[k] == b[k]]),
        ('; allowed records: ' + ', '.join(k for k in ad + rm + ch if k not in bad)) if len(bad) < len(ad + rm + ch) else ''))
    for k in bad[:20]:
        say('      %s %s' % ('added' if k in ad else 'removed' if k in rm else 'changed', k))
    return not bad


def unit_gen():
    e = env()
    p = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, %r); import core_units as CU; '
                        'print(CU.unit_round(%r), CU.tech_state(%r)["kind"])' % (TOOLS, SBX, SBX)],
                       env=e, capture_output=True, text=True)
    return p.stdout.strip()


def r14_files_in_sbx():
    md = os.path.join(SBX, 'Assets', 'Modules', 'Horizons')
    td = os.path.join(SBX, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')
    have = set(os.listdir(md)) | set(os.listdir(td))
    want = set()
    for b in UNIT:
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(S, 'staging', b, *sub)
            if os.path.isdir(d):
                want |= set(f for f in os.listdir(d) if f.lower().endswith('.xml'))
    return len(want), sorted(want - have)


def main():
    os.makedirs(WORK, exist_ok=True)
    say('== prove_r14 %s  work %s  dll %s' % (__import__('time').strftime('%Y-%m-%d %H:%M'), WORK, DLL))
    if not os.path.isdir(SBX):
        rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], dict(os.environ), show=4,
                      label='sbx12 make')
        check('sandbox made', rc == 0 and os.path.isdir(os.path.join(SBX, 'Assets')))
    start = fp('start')
    say('    sandbox: %d files; tech unit %s' % (len(start), unit_gen()))
    check('sandbox holds the round-12 unit, installed', unit_gen() == 'r12 installed')
    if 'A' in ONLY:
        rc, out = run([INT, 'check', '--dll', DLL], env(), show=25, label='check (before)')
        check('check before the install: exit 0 or 1 (plan printed)', rc in (0, 1) and 'files:' in out)
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=25, label='install')
        check('install exit 0', rc == 0)
        check('the unit is round 14\'s, installed', unit_gen() == 'r14 installed')
        nw, miss = r14_files_in_sbx()
        check('all %d round-14 module / text files in the sandbox (missing: %s)' % (nw, ' '.join(miss[:4]) or 'none'),
              nw > 80 and not miss)
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=12, label='check --deep')
        check('check --deep exit 0, no "!!!"', rc == 0 and '!!!' not in out)
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=4, label='install again')
        check('install again: 0 files', rc == 0 and 'installed 0 files' in out)
        rc, out = run([INT, 'remove', 'ZK'], env(), show=3, label='remove ZK alone')
        check('remove one round-14 batch alone: REFUSED', rc != 0 and 'ONE unit' in out and 'REFUSED' in out)
        rc, out = run([INT, 'remove', 'DX'], env(), show=3, label='remove DX (round 13) while round 14 stays')
        check('remove a round-13 batch while round 14 is installed: REFUSED', rc != 0 and 'round 14 is installed' in out)
        rc, out = run([INT, 'remove'] + UNIT, env(), show=14, label='remove the 41')
        check('remove the 41: exit 0', rc == 0)
        check('the unit is the archived round-12 one, installed', unit_gen() == 'r12 installed')
        after = fp('after_A')
        check('fingerprint after install + remove = the start (records aside)',
              fpdiff(start, after, allowed=('backups_', 'remove_journal')))
    if 'C' in ONLY:
        base = fp('before_C')
        rc, out = run([TS, 'install', '--r14-unit'], env(), show=14, label='test_stage install --r14-unit')
        check('test_stage install exit 0', rc == 0)
        check('stage: the unit is round 14\'s', unit_gen() == 'r14 installed')
        nw, miss = r14_files_in_sbx()
        check('stage: all %d round-14 module / text files (missing: %s)' % (nw, ' '.join(miss[:4]) or 'none'), not miss)
        rc, out = run([TS, 'status'], env(), show=8, label='test_stage status')
        check('test_stage status exit 0', rc == 0)
        rc, out = run([TS, 'remove'], env(), show=10, label='test_stage remove')
        check('test_stage remove exit 0', rc == 0)
        check('after the stage: the unit is round 12\'s, installed', unit_gen() == 'r12 installed')
        check('fingerprint 0 / 0 / 0 after the stage', fpdiff(base, fp('after_C')))
    say('\n%s (%d checks)%s' % ('ALL PASS' if not fails else 'FAILED %d' % len(fails), n[0],
                                 ''.join('\n  FAIL ' + f for f in fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
