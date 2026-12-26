# -*- coding: utf-8 -*-
"""Round 9 proofs of integrate.py (install / check / remove / uninstall) on a sandbox copy of the ROUND-8 game.
Nothing of the game is written: the sandbox is a copy made by tools/proofs_r7/sbx.py from the live game (rounds 1-8
installed, with round 8's two updates), and every tool call carries HZ_MOD_ROOT=<sandbox>.

    python tools/proofs_r9/prove_install_r9.py <clone>\\HorizonsDev <work folder> [A D B U] --sandbox DIR --snap JSON

<clone>\\HorizonsDev  a working copy of HorizonsDev (tools/proofs_r7/devclone.py) whose final\\ has been assembled WITH
                     round 9 (assemble.py --standins with HZ_MOD_ROOT=<sandbox>) - the tools are run from there
<work folder>        logs (step_NNN_*.log) and the result table RESULTS.md

Every group starts from the round-8 state; each "= round-8 state" is a sha256 comparison of every sandbox file with the
snapshot taken before (sbx.py snap).

  A  install round 9 -> check --deep (exit 0) -> install again (0 files) -> what changed against round 8 -> remove every
     round-9 batch = the round-8 state byte for byte (the archived round-8 files are back, the archive is gone)
  D  on the installed state: remove a round-8 batch (KY) while round 9 is installed (refused, nothing changed); remove
     BR alone (its 14 font cells go: both fonts = the round-8 textures, every other file of round 9 stays); then the
     rest of round 9 = the round-8 state
  B  install killed after 10 files (check exit 0 or 1, install again completes and verifies); removal killed after 3
     files went (remove again = the round-8 state)
  U  install -> uninstall: every original back, no pack file, backup or archive left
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
        self.r9 = [b for b in integrate.R9_BATCHES if integrate.in_final(b)]
        self.n = 0
        log('sandbox %s (%d files in its snapshot); final/ carries %d round-9 batches: %s'
            % (sandbox, len(self.s0), len(self.r9), ' '.join(self.r9)))

    def tool(self, args, env=None, name='integrate.py'):
        e = dict(os.environ)
        e['HZ_MOD_ROOT'] = self.s
        e.pop('HZ_TEST_KILL_AT', None)
        e.update(env or {})
        t = time.time()
        r = subprocess.run([sys.executable, os.path.join(self.clone, 'tools', name)] + list(args), cwd=self.clone,
                           env=e, capture_output=True, text=True, encoding='utf-8', errors='replace')
        out = (r.stdout or '') + (r.stderr or '')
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

    def at_r8(self):
        return same(self.s0, self.snap())

    def remove_r9(self, env=None, which=None):
        return self.tool(['remove'] + (which or self.r9), env)

    def back_to_r8(self, why):
        ok, d = self.at_r8()
        if ok:
            return True
        rc, out = self.remove_r9()
        ok, d = self.at_r8()
        if not ok:
            result('reset to the round-8 state (%s)' % why, False, 'remove exit %d; %s' % (rc, d))
        return ok


PY_FILES = ('Assets/Python/EntryPoints/CvRandomEventInterface.py', 'Assets/Python/Contrib/HzTapestry.py',
            'Assets/Python/Contrib/HzFirmament.py')


def python_patches(R):
    """BA's patches applied exactly once (fence counts), the wrapper blocks in the order 'original, DA, BA, TX, AY'
    at the end of CvRandomEventInterface.py, HzFirmament.py present; sig = sha256 of the three files."""
    import hashlib
    txt = {}
    for rel in PY_FILES:
        p = os.path.join(R.s, *rel.split('/'))
        txt[rel] = open(p, encoding='latin-1').read() if os.path.isfile(p) else None
    rei, tap = txt[PY_FILES[0]] or '', txt[PY_FILES[1]] or ''
    fb_rei = rei.count('# horizons-firmament begin')
    fe_rei = rei.count('# horizons-firmament end')
    fb_tap = tap.count('# horizons-firmament begin')
    fd_tap = tap.count('# horizons-crescendo begin')
    order = re.findall(r'(?m)^# horizons-([a-z0-9-]+) begin', rei)
    ok = (fb_rei == 1 and fe_rei == 1 and fb_tap >= 1 and fd_tap >= 1 and txt[PY_FILES[2]] is not None and
          'firmament' in order and 'crescendo' in order and order.index('crescendo') < order.index('firmament'))
    sig = tuple(hashlib.sha256((txt[r] or '').encode('latin-1')).hexdigest() for r in PY_FILES)
    return {'ok': ok, 'sig': sig, 'detail': 'CvRandomEventInterface.py: %d firmament block(s), blocks in order %s; '
                                             'HzTapestry.py: %d firmament and %d crescendo insertion(s); HzFirmament.py %s'
                                             % (fb_rei, ' '.join(order), fb_tap, fd_tap,
                                                'present' if txt[PY_FILES[2]] is not None else 'MISSING')}


def group_a(R):
    log('== A: install round 9 on the round-8 state, check, install again, remove = round-8 state')
    rc, out = R.tool(['install'])
    m = re.search(r'installed (\d+) files', out)
    arc = re.search(r'round-8 state: (\d+) files', out)
    result('A1 install round 9', rc == 0 and 'verified: all' in out,
           'exit %d; %s; round-8 files archived first: %s' % (rc, m.group(0) if m else 'no count', arc.group(1) if arc else 0))
    rc, out = R.tool(['check', '--deep'])
    m = re.search(r'files: (\d+)\s+(\{[^}]*\})', out)
    gen = re.search(r'generation installed: (\S+); final/ carries: (\S+)', out)
    r9 = re.search(r'round 9: final/ carries[^\n]*', out)
    result('A2 check --deep', bool(rc == 0 and gen and gen.group(1).startswith('r8')),
           'exit %d; %s; generation %s; %s' % (rc, m.group(0) if m else '?', gen.group(0) if gen else '?',
                                               r9.group(0)[:160] if r9 else '?'))
    p1 = python_patches(R)
    result('A2b the Python patches, once each', p1['ok'], p1['detail'])
    rc, out = R.tool(['install'])
    m = re.search(r'installed (\d+) files', out)
    p2 = python_patches(R)
    result('A3 install again', rc == 0 and m and m.group(1) == '0' and p2['sig'] == p1['sig'],
           'exit %d; %s; Python files after the second install %s' % (rc, m.group(0) if m else 'no count',
                                                                     'byte-identical to the first' if p2['sig'] == p1['sig'] else 'DIFFER'))
    s1 = R.snap()
    add, rem, ch = diff(R.s0, s1)
    with open(os.path.join(R.work, 'A4_changed_against_r8.txt'), 'w', encoding='utf-8') as f:
        f.write('added %d\n' % len(add) + ''.join('+ %s\n' % k for k in add) + 'removed %d\n' % len(rem) +
                ''.join('- %s\n' % k for k in rem) + 'changed %d\n' % len(ch) + ''.join('~ %s\n' % k for k in ch))
    result('A4 what changed against round 8', not rem, 'added %d, removed %d, changed %d: %s' % (
        len(add), len(rem), len(ch), ', '.join(k for k in ch)))
    rc, out = R.remove_r9()
    ok, d = R.at_r8()
    m = re.search(r'removed (\d+) files of batches', out)
    back = len(re.findall(r'back as round 8 had it|already as round 8 had it', out))
    result('A5 remove every round-9 batch = round-8 state', rc == 0 and ok and 'round-9' in out,
           'exit %d; %s; %s; %d archived round-8 files put back; save note %s'
           % (rc, m.group(0) if m else '?', d, back, 'printed' if 'round-9' in out else 'MISSING'))


def group_d(R):
    log('== D: refusals and a partial removal on the installed round-9 state')
    rc, out = R.tool(['install'])
    if rc != 0:
        result('D0 install', False, 'exit %d' % rc)
        return
    before = R.snap()
    rc, out = R.tool(['remove', 'KY'])
    result('D1 remove round-8 batch KY while round 9 is installed', rc != 0 and 'REFUSED' in out and 'round 9 first' in out,
           'exit %d; %s' % (rc, next((l.strip() for l in out.splitlines() if 'REFUSED' in l), 'no REFUSED line')[:150]))
    rc, out = R.tool(['remove', 'TX'])
    result('D1b remove round-7 batch TX while round 9 (BA) is installed', rc != 0 and 'REFUSED' in out,
           'exit %d; %s' % (rc, next((l.strip() for l in out.splitlines() if 'REFUSED' in l), 'no REFUSED line')[:150]))
    ok, d = same(before, R.snap())
    result('D2 state unchanged after the refusals', ok, d)
    rc, out = R.tool(['remove', 'BR'])
    s2 = R.snap()
    fonts = ['Assets/res/Fonts/GameFont.tga', 'Assets/res/Fonts/GameFont_75.tga']
    f_ok = all(s2.get(f) == R.s0.get(f) for f in fonts)
    add, rem, ch = diff(before, s2)
    br_only = all(('_BR_' in k or k in fonts or '/Horizons/hz_' in k or 'ArtDefines' in k) for k in rem + ch)
    result('D3 remove BR alone: fonts = the round-8 textures, only BR goes', rc == 0 and f_ok and not add and br_only,
           'exit %d; fonts %s; removed %d, changed %d (%s), added %d' % (
               rc, '= round 8' if f_ok else 'DIFFER from round 8', len(rem), len(ch), ', '.join(k.split('/')[-1] for k in ch), len(add)))
    rc, out = R.remove_r9(which=[b for b in R.r9 if b != 'BR'])
    ok, d = R.at_r8()
    result('D4 then the rest of round 9 = round-8 state', rc == 0 and ok, 'exit %d; %s' % (rc, d))
    R.back_to_r8('after D')


def group_b(R):
    log('== B: interruptions')
    rc, out = R.tool(['install'], {'HZ_TEST_KILL_AT': 'copy'})
    rc2, out2 = R.tool(['check'])
    rc3, out3 = R.tool(['install'])
    result('B1 install killed after 10 files; install again completes', rc == 9 and rc3 == 0 and 'verified: all' in out3,
           'kill exit %d; check exit %d; install again exit %d' % (rc, rc2, rc3))
    rc, out = R.remove_r9({'HZ_TEST_KILL_AT': 'removing'})
    rc2, out2 = R.tool(['check'])
    rc3, out3 = R.remove_r9()
    ok, d = R.at_r8()
    result('B2 removal killed after 3 files went; remove again = round-8 state', rc == 9 and rc3 == 0 and ok,
           'kill exit %d; check exit %d; remove again exit %d; %s' % (rc, rc2, rc3, d))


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
    left = [k for k in s if k.endswith('.pre-horizons.bak') or '/Horizons/' in k or k.startswith('backups_r')
            or k.endswith(('HzCrescendo.py', 'HzCrescendoData.py', 'HzTapestry.py', 'HzFirmament.py'))]
    result('U1 uninstall from round 9', rc == 0 and not bad and not left and 'round-9' in out,
           'exit %d; %d originals restored differently %s; %d pack files / backups / archives left %s; saves note %s'
           % (rc, len(bad), bad[:3], len(left), left[:3], 'printed' if 'round-9' in out else 'MISSING'))


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    sandbox = argv[argv.index('--sandbox') + 1]
    snap = argv[argv.index('--snap') + 1]
    args = [a for a in args if a not in (sandbox, snap)]
    clone, work = args[0], args[1]
    groups = args[2:] or ['A', 'D', 'B']
    R = Run(clone, work, sandbox, snap)
    ok, d = R.at_r8()
    result('S0 the sandbox is the round-8 state', ok, d)
    if not ok:
        return 1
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
