# -*- coding: utf-8 -*-
"""Round 8 proofs of integrate.py (install / check / remove / uninstall) on a sandbox copy of the ROUND-7 game.
Nothing of the game is written: the sandbox is a copy made by tools/proofs_r7/sbx.py from the live game (rounds 1-7
installed), and every tool call carries HZ_MOD_ROOT=<sandbox>.

    python tools/proofs_r8/prove_install_r8.py <clone>\\HorizonsDev <work folder> [A D B U] --sandbox DIR --snap JSON

<clone>\\HorizonsDev  a working copy of HorizonsDev (tools/proofs_r7/devclone.py) whose final\\ has been assembled WITH
                     round 8 (assemble.py --standins with HZ_MOD_ROOT=<sandbox>) - the tools are run from there
<work folder>        logs (step_NNN_*.log) and the result table RESULTS.md

Every group starts from the round-7 state; each "= round-7 state" is a sha256 comparison of every sandbox file with
the snapshot taken before (sbx.py snap).

  A  install round 8 -> check --deep (exit 0) -> install again (0 files) -> what changed against round 7 -> remove every
     round-8 batch = the round-7 state byte for byte (the archived round-7 tech unit is back)
  D  refusals on the installed state: remove DV alone (VICTORY_HZ_VOYAGE would lose its threshold buildings), remove
     a thread alone (its technologies' texts), remove DA alone (Types / hooks other round-8 batches name); the state
     is unchanged afterwards
  B  install killed after 10 files (check exit 1, install again completes); removal killed after the patch came off
     and three files went, and killed after the round-7 module file came back but before its patch (check exit 1;
     remove again = the round-7 state)
  U  install -> uninstall: core tech file, fonts and every patched Python file are their pre-pack bytes, no backup
     and no pack file left (last: the sandbox is not the round-7 state afterwards)
"""
import hashlib, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'proofs_r7'))
import sbx     # noqa: E402

RESULTS = []


def log(msg):
    print('[%s] %s' % (time.strftime('%H:%M:%S'), msg))
    sys.stdout.flush()


def result(name, ok, detail):
    RESULTS.append((name, bool(ok), detail))
    log('%s  %s - %s' % ('PASS' if ok else 'FAIL', name, detail))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def diff(a, b):
    add = sorted(set(b) - set(a))
    rem = sorted(set(a) - set(b))
    ch = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    return add, rem, ch


def same(a, b):
    add, rem, ch = diff(a, b)
    ok = not (add or rem or ch)
    d = '%d of %d files identical' % (len(set(a) & set(b)) - len(ch), len(a))
    if not ok:
        d += '; added %d %s, removed %d %s, changed %d %s' % (len(add), add[:4], len(rem), rem[:4], len(ch), ch[:6])
    return ok, d


class Run(object):
    def __init__(self, clone, work, sandbox, snap):
        self.clone, self.work = clone, work
        self.s, self.s0 = sandbox, json.load(open(snap))
        os.makedirs(work, exist_ok=True)
        sys.path.insert(0, os.path.join(clone, 'tools'))
        os.environ['HZ_MOD_ROOT'] = sandbox
        import integrate
        self.I = integrate
        self.r8 = [b for b in integrate.R8_BATCHES if integrate.in_final(b)]
        self.n = 0
        log('sandbox %s (%d files in its snapshot); final/ carries %d round-8 batches: %s'
            % (sandbox, len(self.s0), len(self.r8), ' '.join(self.r8)))

    def tool(self, args, env=None, name='integrate.py'):
        e = dict(os.environ)
        e['HZ_MOD_ROOT'] = self.s
        e.pop('HZ_TEST_KILL_AT', None)
        e.update(env or {})
        t = time.time()
        for attempt in range(4):
            r = subprocess.run([sys.executable, os.path.join(self.clone, 'tools', name)] + list(args), cwd=self.clone,
                               env=e, capture_output=True, text=True, encoding='utf-8', errors='replace')
            out = (r.stdout or '') + (r.stderr or '')
            if 'MemoryError' not in out and r.returncode not in (3221225773, -1073741523):
                break
            log('    (the machine is short of memory - running the step again)')
            time.sleep(20)
        self.n += 1
        with open(os.path.join(self.work, 'step_%03d_%s.log' % (self.n, '_'.join(a for a in args[:2] if len(a) < 12))),
                  'w', encoding='utf-8') as f:
            f.write('> %s %s   (HZ_MOD_ROOT=%s%s)\n%s\n[exit %d, %.0f s]\n' % (name, ' '.join(args), self.s,
                    (' ' + repr(env)) if env else '', out, r.returncode, time.time() - t))
        log('    step %d: %s %s%s -> exit %d (%.0f s)' % (self.n, name, ' '.join(args)[:70],
                                                       (' ' + repr(env)) if env else '', r.returncode, time.time() - t))
        return r.returncode, out

    def snap(self):
        return sbx.snap(self.s)

    def at_r7(self):
        return same(self.s0, self.snap())

    def core(self):
        return sha(os.path.join(self.s, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'))

    def remove_r8(self, env=None):
        return self.tool(['remove'] + self.r8, env)

    def back_to_r7(self, why):
        ok, d = self.at_r7()
        if ok:
            return True
        rc, out = self.remove_r8()
        ok, d = self.at_r7()
        if not ok:
            result('reset to the round-7 state (%s)' % why, False, 'remove exit %d; %s' % (rc, d))
        return ok


def group_a(R):
    log('== A: install round 8 on the round-7 state, check, install again, remove = round-7 state')
    core7 = R.core()
    rc, out = R.tool(['install'])
    m = re.search(r'installed (\d+) files', out)
    ok = rc == 0 and 'verified: all' in out and 'tech unit whole' in out
    result('A1 install round 8', ok, 'exit %d; %s; %s' % (rc, m.group(0) if m else 'no count',
                                                         'core tech file %s -> %s' % (core7[:8], (R.core() or '-')[:8])))
    rc, out = R.tool(['check', '--deep'])
    m = re.search(r'files: (\d+)\s+(\{[^}]*\})', out)
    gen = re.search(r'generation installed: (\S+); final/ carries: (\S+)', out)
    vic = re.findall(r'(VICTORY_HZ_\w+): (\d+) threshold', out)
    result('A2 check --deep', bool(rc == 0 and gen and gen.group(1).startswith('r8')),
           'exit %d; %s; generation %s; victories %s' % (rc, m.group(0) if m else '?', gen.group(0) if gen else '?',
                                                          ', '.join('%s %s' % v for v in vic) or 'none'))
    rc, out = R.tool(['install'])
    m = re.search(r'installed (\d+) files', out)
    result('A3 install again', rc == 0 and m and m.group(1) == '0', 'exit %d; %s' % (rc, m.group(0) if m else 'no count'))
    s1 = R.snap()
    add, rem, ch = diff(R.s0, s1)
    old = [k for k in ch]
    with open(os.path.join(R.work, 'A4_changed_against_r7.txt'), 'w', encoding='utf-8') as f:
        f.write('added %d\n' % len(add) + ''.join('+ %s\n' % k for k in add) + 'removed %d\n' % len(rem) +
                ''.join('- %s\n' % k for k in rem) + 'changed %d\n' % len(ch) + ''.join('~ %s\n' % k for k in ch))
    result('A4 what changed against round 7', not rem, 'added %d, removed %d, changed %d: %s' % (
        len(add), len(rem), len(ch), ', '.join(k.split('/')[-1] for k in old[:14]) + (' ...' if len(old) > 14 else '')))
    rc, out = R.remove_r8()
    ok, d = R.at_r7()
    m = re.search(r'removed (\d+) files of batches', out)
    result('A5 remove every round-8 batch = round-7 state', rc == 0 and ok,
           'exit %d; %s; %s; tech unit %s' % (rc, m.group(0) if m else '?', d,
                                             'swapped back' if 'tech unit swapped' in out else 'NOT swapped'))


def group_d(R):
    log('== D: refusals on the installed round-8 state')
    rc, out = R.tool(['install'])
    if rc != 0:
        result('D0 install', False, 'exit %d' % rc)
        return
    before = R.snap()
    for name, args, want in (('D1 remove DV alone', ['remove', 'DV'], 'VICTORY_HZ_VOYAGE'),
                             ('D2 remove thread CA alone', ['remove', 'CA'], 'texts of technologies that stay'),
                             ('D3 remove DA alone', ['remove', 'DA'], 'refers to')):
        rc, out = R.tool(args)
        result(name, rc != 0 and 'REFUSED' in out and want in out, 'exit %d; %s' % (
            rc, next((l.strip() for l in out.splitlines() if want in l), 'expected line missing')[:160]))
    ok, d = same(before, R.snap())
    result('D4 state unchanged after the refusals', ok, d)
    R.back_to_r7('after D')


def group_b(R):
    log('== B: interruptions')
    rc, out = R.tool(['install'], {'HZ_TEST_KILL_AT': 'copy'})
    rc2, out2 = R.tool(['check'])
    st = re.search(r'(HALF STATE[^\n]*|CRASH STATE[^\n]*|installed: [^\n]*)', out2)
    result('B1 install killed after 10 files: check', rc2 == 1 and st and 'HALF' in st.group(0),
           'kill exit %d; check exit %d; %s' % (rc, rc2, st.group(0)[:100] if st else '?'))
    rc, out = R.tool(['install'])
    result('B1 install again completes', rc == 0 and 'verified: all' in out, 'exit %d' % rc)
    rc, out = R.remove_r8({'HZ_TEST_KILL_AT': 'removing'})
    rc2, out2 = R.tool(['check'])
    st = re.search(r'(HALF STATE[^\n]*|CRASH STATE[^\n]*|installed: [^\n]*)', out2)
    rc3, out3 = R.remove_r8()
    ok, d = R.at_r7()
    result('B2 removal killed after the patch came off and 3 files went; remove again = round-7 state',
           rc2 == 1 and st and 'HALF' in st.group(0) and rc3 == 0 and ok,
           'kill exit %d; check exit %d (%s); remove again exit %d; %s' % (rc, rc2, st.group(0)[:60] if st else '?', rc3, d))
    rc, out = R.tool(['install'])
    rc, out = R.remove_r8({'HZ_TEST_KILL_AT': 'swap'})
    rc2, out2 = R.tool(['check'])
    st = re.search(r'(HALF STATE[^\n]*|CRASH STATE[^\n]*|installed: [^\n]*)', out2)
    rc3, out3 = R.remove_r8()
    ok, d = R.at_r7()
    result('B3 removal killed after the round-7 module file came back (before its patch); remove again = round-7 state',
           st and 'HALF' in st.group(0) and rc3 == 0 and ok,
           'kill exit %d; check exit %d (%s); remove again exit %d; %s' % (rc, rc2, st.group(0)[:60] if st else '?', rc3, d))


def group_u(R):
    log('== U: install, uninstall')
    rc, out = R.tool(['install'])
    rc, out = R.tool(['uninstall'])
    s = R.snap()
    pristine = dict((k, v) for k, v in R.s0.items() if k.endswith('.pre-horizons.bak'))
    bad = []
    for k, v in pristine.items():
        orig = k[:-len('.pre-horizons.bak')]
        if s.get(orig) != v:
            bad.append(orig)
    left = [k for k in s if k.endswith('.pre-horizons.bak') or '/Horizons/' in k or k.endswith(('HzCrescendo.py', 'HzCrescendoData.py', 'HzTapestry.py'))]
    result('U1 uninstall from round 8', rc == 0 and not bad and not left and 'round-8' in out,
           'exit %d; %d originals restored differently %s; %d pack files / backups left %s; saves note %s'
           % (rc, len(bad), bad[:3], len(left), left[:3], 'printed' if 'round-8' in out else 'MISSING'))


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    clone, work = args[0], args[1]
    groups = args[2:] or ['A', 'D', 'B']
    sandbox = argv[argv.index('--sandbox') + 1]
    snap = argv[argv.index('--snap') + 1]
    groups = [g for g in groups if g not in (sandbox, snap)]
    R = Run(clone, work, sandbox, snap)
    ok, d = R.at_r7()
    result('S0 the sandbox is the round-7 state', ok, d)
    for g in groups:
        {'A': group_a, 'D': group_d, 'B': group_b, 'U': group_u}[g](R)
    lines = ['| proof | result | detail |', '|---|---|---|']
    lines += ['| %s | %s | %s |' % (n, 'PASS' if ok else 'FAIL', d.replace('|', '/')) for n, ok, d in RESULTS]
    with open(os.path.join(work, 'RESULTS.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    nf = sum(1 for r in RESULTS if not r[1])
    log('%d proofs, %d failed, %d tool runs' % (len(RESULTS), nf, R.n))
    return 1 if nf else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
