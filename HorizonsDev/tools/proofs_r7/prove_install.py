# -*- coding: utf-8 -*-
"""Round 7 proofs of integrate.py (install / check / remove / uninstall) on a sandbox copy. Nothing of the game is
written: the sandbox is a copy made by sbx.py, and every tool call carries HZ_MOD_ROOT=<sandbox>.

    python tools/proofs_r7/prove_install.py <clone>\\HorizonsDev <work folder> [A D E B C F U] [--sandbox DIR --snap JSON]

<clone>\\HorizonsDev  a working copy of HorizonsDev (devclone.py) whose final\\ has been assembled WITH round 7
                     (stand-in batches from standin_batches.py or the real ones) - the tools are run from there
<work folder>        logs and the result table go here; the sandbox too, unless --sandbox names a pristine one
                     (with --snap = its sbx.py snapshot) to save the copy

One sandbox serves all proofs (the PC is busy during a round: a copy of the 1,748 files takes minutes); every group
starts from the round-6 state and says so, and each "= round-6 state" is a sha256 comparison of every file.

  A  install -> check (all same) -> install again (0 files) -> what changed against the round-6 state (old batches
     unaffected) -> remove all of round 7 = the round-6 state byte for byte
  D  refusals on the installed state: remove TX alone, remove a thread alone (its technologies stay), remove AN alone
     (round 6 rule); remove TR alone (fonts back, models gone); install from a final/ without its tech file
  E  the crash state made by hand (module tech file deleted under a patched core file): check says so, install repairs
  B  install killed at three points -> check names the state -> install repairs; a removal killed half way -> check ->
     remove again = the round-6 state
  C  the weave output changes between two installs (the second one killed after the old patch came off): the old patch
     comes off first, the new one goes on; back again; remove = the round-6 state
  F  remove rounds 7 and 6 together, install everything again, remove round 7 = the round-6 state
  U  install -> uninstall: the core tech file and the fonts are their pre-pack bytes, no backup and no pack file left
     (last: the sandbox is not the round-6 state afterwards)
"""
import hashlib, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sbx     # noqa: E402

R6 = 'AN AS AB AV AW AY AP AQ AA AO AX AG'.split()
RESULTS = []
T0 = time.time()


def log(msg):
    print('[%s] %s' % (time.strftime('%H:%M:%S'), msg))
    sys.stdout.flush()


def result(name, ok, detail):
    RESULTS.append((name, bool(ok), detail))
    log('%s  %s - %s' % ('PASS' if ok else 'FAIL', name, detail))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


class Run(object):
    def __init__(self, clone, work, sandbox=None, snap=None):
        self.clone, self.work = clone, work
        sys.path.insert(0, os.path.join(clone, 'tools'))
        os.environ['HZ_MOD_ROOT'] = os.path.join(work, 'none')      # integrate is imported only for its batch list
        import integrate
        self.r7 = [b for b in integrate.R7_BATCHES
                   if os.path.isdir(os.path.join(clone, 'staging', b, 'Modules')) or os.path.isdir(os.path.join(clone, 'staging', b, 'XML'))]
        self.n = 0
        self.at_r6 = True
        if sandbox and snap:
            self.s, self.s0 = sandbox, json.load(open(snap))
            log('sandbox %s (given as pristine, %d files in its snapshot)' % (sandbox, len(self.s0)))
        else:
            self.s = os.path.join(work, 'sbx')
            if os.path.isdir(self.s):
                shutil.rmtree(self.s)
            sbx.make(self.s)
            self.s0 = sbx.snap(self.s)

    def tool(self, args, env=None, name='integrate.py'):
        """(exit code, output); a step that died of the machine's memory shortage is run again (all steps are idempotent)."""
        e = dict(os.environ)
        e['HZ_MOD_ROOT'] = self.s
        e.pop('HZ_TEST_KILL_AT', None)
        e.update(env or {})
        t = time.time()
        for attempt in range(4):
            r = subprocess.run([sys.executable, os.path.join(self.clone, 'tools', name)] + list(args), cwd=self.clone, env=e,
                               capture_output=True, text=True, encoding='utf-8', errors='replace')
            out = (r.stdout or '') + (r.stderr or '')
            if 'MemoryError' not in out and r.returncode not in (3221225773, -1073741523):
                break
            log('    (the machine is short of memory - running the step again)')
            time.sleep(20)
        self.n += 1
        self.at_r6 = False
        with open(os.path.join(self.work, 'step_%03d_%s.log' % (self.n, '_'.join(args[:2]))), 'w', encoding='utf-8') as f:
            f.write('> %s %s   (HZ_MOD_ROOT=%s%s)\n%s\n[exit %d, %.0f s]\n' % (name, ' '.join(args), self.s, (' ' + repr(env)) if env else '',
                                                                           out, r.returncode, time.time() - t))
        log('    step %d: %s %s%s -> exit %d (%.0f s)' % (self.n, name, ' '.join(args)[:60], (' ' + repr(env)) if env else '', r.returncode, time.time() - t))
        return r.returncode, out

    def same0(self):
        ok, d = same(self.s0, sbx.snap(self.s))
        self.at_r6 = ok
        return ok, d

    def core(self):
        return sha(os.path.join(self.s, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'))

    def to_round6(self, why):
        """Bring the sandbox back to the round-6 state by removing round 7 (reported only if it does not get there)."""
        if self.at_r6:
            return True
        rc, out = self.tool(['remove'] + self.r7)
        ok, d = self.same0()
        if not ok:
            result('reset to the round-6 state (%s)' % why, False, 'remove exit %d; %s' % (rc, d))
        return ok


def diff(a, b):
    add = sorted(set(b) - set(a))
    rem = sorted(set(a) - set(b))
    ch = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    return add, rem, ch


def same(a, b):
    add, rem, ch = diff(a, b)
    return not (add or rem or ch), '%d added, %d removed, %d changed, %d identical%s' % (
        len(add), len(rem), len(ch), len(set(a) & set(b)) - len(ch),
        (' - e.g. ' + ', '.join((add + rem + ch)[:5])) if (add or rem or ch) else '')


def line(out, word):
    return next((l.strip() for l in out.splitlines() if word in l), '')


def state_of(out):
    """(kind, the line) of the tech unit as `integrate.py check` prints it."""
    for word, kind in (('CRASH STATE', 'CRASH'), ('HALF STATE', 'half'), ('not installed:', 'absent'), ('installed:', 'installed')):
        l = line(out, word)
        if l:
            return kind, l
    return '?', ''


EXPECTED_CHANGES = (
    'Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Building.xml', 'Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Movie.xml',
    'Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Bonus.xml',
    'Assets/XML/Technologies/CIV4TechInfos.xml', 'Assets/res/Fonts/GameFont.tga', 'Assets/res/Fonts/GameFont_75.tga',
    'Assets/Python/EntryPoints/CvRandomEventInterface.py', 'Assets/Python/Contrib/DynamicCivNames.py',
    'Assets/Python/Screens/Advisors/CvCivicsScreen.py', 'Assets/Python/Screens/Advisors/CvForeignAdvisor.py')
FONTS = ('Assets/res/Fonts/GameFont.tga', 'Assets/res/Fonts/GameFont_75.tga')


def proof_a(R):
    rc, out = R.tool(['install'])
    result('A1 install', rc == 0 and 'verified: all' in out and 'verified: tech unit whole' in out,
           '%s; %s' % (line(out, 'installed ') or 'exit %d' % rc, line(out, 'verified: tech unit')[:150]))
    rc, out = R.tool(['check', '--deep'])
    files = line(out, 'files: ')
    result('A2 check --deep after install', rc == 0 and "'new'" not in files and "'CHANGE'" not in files and 'will prune' not in out
           and 'installed core file = what final/ gives' in out and out.count('= the assembled texture') == 2,
           '%s; %s; fonts %d of 2 = the assembled texture' % (files[:60], line(out, 'installed core file')[:110], out.count('= the assembled texture')))
    rc, out = R.tool(['install'])
    result('A3 install again', rc == 0 and 'installed 0 files' in out, line(out, 'installed ') or 'exit %d' % rc)
    s1 = sbx.snap(R.s)
    add, rem, ch = diff(R.s0, s1)
    # a pack file of an earlier round may differ only by re-home marks (rehome_apply.py, mode "own"): without the
    # marks it must be the round-6 file
    import integrate
    rehomed = []
    for k in list(ch):
        if k not in EXPECTED_CHANGES and '/Modules/Horizons/' in k:
            raw = open(os.path.join(R.s, *k.split('/')), 'rb').read()
            text, n = integrate.unmark_rehomes(raw.decode('latin-1'))
            if n and hashlib.sha256(text.encode('latin-1')).hexdigest() == R.s0.get(k):
                rehomed.append((k, n))
    other = [k for k in ch if k not in EXPECTED_CHANGES and k not in [r[0] for r in rehomed]]
    old_added = [k for k in add if '/Horizons_' in k and not any('Horizons_%s_' % b in k for b in R.r7)
                 and not k.endswith('.pre-horizons.bak')]
    result('A4 old batches unaffected', not other and not rem and not old_added,
           '%d files added, %d changed (%s), 0 removed; of these %d files of earlier rounds differ only by %d re-home marks; '
           'changed files outside the expected ten: %s; added module / text files of earlier rounds: %s'
           % (len(add), len(ch), ', '.join(os.path.basename(k) for k in ch[:14]) + (' ...' if len(ch) > 14 else ''), len(rehomed),
              sum(r[1] for r in rehomed), other or 'none', old_added or 'none'))
    rc, out = R.tool(['remove'] + R.r7)
    ok, d = R.same0()
    result('A5 remove round 7 = round-6 state', rc == 0 and ok, '%s; %s' % (line(out, 'removed ')[:120] or 'exit %d' % rc, d))


def proof_d(R):
    rc, out = R.tool(['install'])
    s1 = sbx.snap(R.s)
    rc, out = R.tool(['remove', 'TX'])
    result('D1 remove TX alone', rc != 0 and 'REFUSED' in out, line(out, 'REFUSED')[:150])
    threads = [b for b in R.r7 if b not in ('TX', 'TV', 'TI', 'TR', 'ZA', 'ZB', 'ZC', 'TY')]
    if threads:
        rc, out = R.tool(['remove', threads[0]])
        result('D2 remove thread %s alone' % threads[0], rc != 0 and 'REFUSED' in out,
               (line(out, 'texts of technologies') or line(out, 'refers to'))[:150])
    rc, out = R.tool(['remove', 'AN'])
    result('D3 remove AN alone (round 6 rule)', rc != 0 and 'REFUSED' in out, line(out, 'refers to')[:120])
    # final/ without its tech file: nothing may be installed
    fin_mod = os.path.join(R.clone, 'final', 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')
    os.replace(fin_mod, fin_mod + '.aside')
    try:
        rc, out = R.tool(['install'])
        result('D4 install from a final/ without the tech file', rc != 0 and 'REFUSED' in out, line(out, 'REFUSED')[:150])
    finally:
        os.replace(fin_mod + '.aside', fin_mod)
    ok, d = same(s1, sbx.snap(R.s))
    result('D5 the four refusals changed nothing', ok, d)
    if 'TR' in R.r7:
        rc, out = R.tool(['remove', 'TR'])
        s2 = sbx.snap(R.s)
        fonts = all(s2.get(k) == R.s0.get(k) for k in FONTS)
        left = [k for k in s2 if 'Horizons_TR_' in k or '/hz_bn_' in k or '/hz_bonus_' in k or k.endswith('.tga.pre-horizons.bak')]
        if rc == 0:
            result('D6 remove TR alone', fonts and not left, 'fonts = the originals: %s; TR files, models, resource buttons, font backups '
                   'left: %d; %s' % (fonts, len(left), line(out, 'removed ')[:100]))
        else:
            result('D6 remove TR alone', 'REFUSED' in out, 'refused (a batch that stays names its resources): ' + line(out, 'refers to')[:110])


def proof_e(R):
    rc, out = R.tool(['install'])
    os.remove(os.path.join(R.s, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml'))
    rc, out = R.tool(['check'])
    kind, l = state_of(out)
    rc2, out2 = R.tool(['install'])
    result('E crash state made by hand', rc == 1 and kind == 'CRASH' and 'DO NOT START THE GAME' in out and rc2 == 0
           and 'verified: tech unit whole' in out2,
           'check exit %d: %s ...; install exit %d: %s; %s' % (rc, l[:110], rc2, line(out2, 'tech unit: the installed core patch')[:70],
                                                              line(out2, 'verified: tech unit')[:50]))


def proof_b(R):
    for k in ('copy', 'scripts', 'tech'):
        if not R.to_round6('before the kill at "%s"' % k):
            return
        rc, out = R.tool(['install'], env={'HZ_TEST_KILL_AT': k})
        rc_c, out_c = R.tool(['check'])
        kind, l = state_of(out_c)
        rc_i, out_i = R.tool(['install'])
        # check must exit 1 on a half state; after "tech" everything is in place and only the verification is missing
        ok = rc == 9 and kind in (('installed',) if k == 'tech' else ('half',)) and (rc_c == 1) == (kind == 'half') and \
            rc_i == 0 and 'verified: tech unit whole' in out_i
        result('B install killed at "%s"' % k, ok, 'kill exit %d; check exit %d: %s; install again exit %d: %s'
               % (rc, rc_c, l[:100], rc_i, line(out_i, 'installed ')[:70]))
    # a removal that is killed after the core patch came off and three files went
    rc, out = R.tool(['remove'] + R.r7, env={'HZ_TEST_KILL_AT': 'removing'})
    rc_c, out_c = R.tool(['check'])
    kind, l = state_of(out_c)
    rc2, out2 = R.tool(['remove'] + R.r7)
    ok, d = R.same0()
    result('B removal killed half way', rc == 9 and kind == 'half' and rc_c == 1 and rc2 == 0 and ok,
           'kill exit %d; check exit %d: %s; remove again exit %d (%s); %s' % (rc, rc_c, l[:90], rc2, line(out2, 'continuing')[:60], d))


def proof_c(R, standin):
    """A second install with another weave output: the stand-in weave (tools/proofs_r7/standin_weave.py) holds the same
    141 technologies in a tech file and a patch that differ byte for byte from the architect's."""
    if not R.to_round6('before C'):
        return
    rc, out = R.tool(['install'])
    core1 = R.core()
    fin = os.path.join(R.clone, 'final')
    keep = os.path.join(R.work, 'final_weave_keep')
    mod = os.path.join(fin, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')
    if os.path.isdir(keep):
        shutil.rmtree(keep)
    shutil.copytree(os.path.join(fin, 'weave'), keep)
    try:
        for f in os.listdir(os.path.join(fin, 'weave')):
            os.remove(os.path.join(fin, 'weave', f))
        for f in os.listdir(standin):
            if os.path.isfile(os.path.join(standin, f)) and 'placeholder' not in f:
                shutil.copy2(os.path.join(standin, f), os.path.join(fin, 'weave', f))
        shutil.copy2(os.path.join(standin, 'Horizons_TX_CIV4TechInfos.xml'), mod)
        rc_k, out_k = R.tool(['install'], env={'HZ_TEST_KILL_AT': 'reverted'})
        rc_c, out_c = R.tool(['check'])
        kind, l = state_of(out_c)
        result('C0 killed after the old patch came off', rc_k == 9 and kind == 'half' and rc_c == 1 and R.core() == R.s0.get('Assets/XML/Technologies/CIV4TechInfos.xml'),
               'kill exit %d; core tech file = the original: %s; check exit %d: %s' % (rc_k, R.core() == R.s0.get('Assets/XML/Technologies/CIV4TechInfos.xml'), rc_c, l[:90]))
        rc2, out2 = R.tool(['install'])
        core2 = R.core()
        result('C1 install with a changed weave output', rc == 0 and rc2 == 0 and 'verified: tech unit whole' in out2 and core1 != core2,
               '%s; core file sha %s -> %s' % (line(out2, 'installed ')[:80], core1[:10], core2[:10]))
    finally:
        for f in os.listdir(os.path.join(fin, 'weave')):
            os.remove(os.path.join(fin, 'weave', f))
        for f in os.listdir(keep):
            shutil.copy2(os.path.join(keep, f), os.path.join(fin, 'weave', f))
        shutil.copy2(os.path.join(keep, 'Horizons_TX_CIV4TechInfos.xml'), mod)
    rc3, out3 = R.tool(['install'])
    result('C2 back to the first weave output', rc3 == 0 and 'taking it off before the files change' in out3 and R.core() == core1,
           '%s; core file sha %s again: %s' % (line(out3, 'tech unit: the installed core patch')[:80], core1[:10], R.core() == core1))
    rc, out = R.tool(['remove'] + R.r7)
    ok, d = R.same0()
    result('C3 remove round 7 afterwards = round-6 state', rc == 0 and ok, d)


def proof_f(R):
    if not R.to_round6('before F'):
        return
    R.tool(['install'])
    rc, out = R.tool(['remove'] + R.r7 + R6)
    s1 = sbx.snap(R.s)
    gone = [k for k in s1 if any('Horizons_%s_' % b in k for b in R6 + R.r7)]
    result('F1 remove rounds 7 and 6 together', rc == 0 and not gone, '%s; files of those batches left: %d' % (line(out, 'removed ')[:110], len(gone)))
    rc, out = R.tool(['install'])
    rc2, out2 = R.tool(['remove'] + R.r7)
    ok, d = R.same0()
    result('F2 install again, remove round 7 = round-6 state', rc == 0 and rc2 == 0 and ok, d)


def proof_u(R):
    rc, out = R.tool(['install'])
    rc2, out2 = R.tool(['uninstall'])
    s2 = sbx.snap(R.s)
    keys = ('Assets/XML/Technologies/CIV4TechInfos.xml',) + FONTS
    baks = [k for k in s2 if k.endswith('.pre-horizons.bak')]
    left = [k for k in s2 if '/Horizons/' in k or k.endswith('HzTapestry.py') or k.endswith('HzAtlas.py')]
    py = [k for k in ('Assets/Python/Screens/Advisors/CvCivicsScreen.py', 'Assets/Python/Screens/Advisors/CvForeignAdvisor.py') if s2.get(k) != R.s0.get(k)]
    result('U1 install + uninstall', rc == 0 and rc2 == 0 and all(s2.get(k) == R.s0.get(k) for k in keys) and not baks and not left and not py,
           'core tech file and both fonts = their bytes before the pack: %s; backups left: %d; pack files left: %d; '
           'CvCivicsScreen / CvForeignAdvisor as before: %s; %s' % (all(s2.get(k) == R.s0.get(k) for k in keys), len(baks), len(left), not py,
                                                                     line(out2, 'uninstall: ')))
    # the whole pack again from nothing (round 2's hand-applied LD patch included), then round 7 out: the round-6 state
    rc3, out3 = R.tool(['install'])
    rc4, out4 = R.tool(['remove'] + R.r7)
    ok, d = R.same0()
    result('U2 after the uninstall: install the whole pack, remove round 7 = round-6 state', rc3 == 0 and rc4 == 0 and ok,
           '%s; %s; %s' % (line(out3, 'installed ')[:80], line(out3, 'core patch LD')[:70], d))


def main(argv):
    opt = {}
    args = []
    i = 0
    while i < len(argv):
        if argv[i] in ('--sandbox', '--snap'):
            opt[argv[i]] = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) < 2:
        raise SystemExit(__doc__)
    clone, work = os.path.abspath(args[0]), os.path.abspath(args[1])
    if os.path.isfile(os.path.join(os.path.dirname(clone), 'Assets', 'CvGameCoreDLL.dll')):
        raise SystemExit('give a CLONE of HorizonsDev (devclone.py): the proofs rewrite its final/ for a moment')
    if not os.path.isdir(os.path.join(clone, 'final', 'Assets', 'Modules', 'Horizons')):
        raise SystemExit('%s has no assembled final/' % clone)
    os.makedirs(work, exist_ok=True)
    which = [a.upper() for a in args[2:]] or list('ADEBCFU')
    R = Run(clone, work, opt.get('--sandbox'), opt.get('--snap'))
    log('round-7 batches in the clone: %s' % ' '.join(R.r7))
    standin = os.path.join(work, 'weave_standin')
    if 'C' in which:
        subprocess.run([sys.executable, os.path.join(HERE, 'standin_weave.py'), standin], check=True, capture_output=True)
    for w in which:
        try:
            {'A': proof_a, 'B': proof_b, 'C': lambda r: proof_c(r, standin), 'D': proof_d, 'E': proof_e, 'F': proof_f, 'U': proof_u}[w](R)
        except Exception as e:
            result('%s (the proof itself broke)' % w, False, '%s: %s' % (type(e).__name__, e))
        with open(os.path.join(work, 'results.json'), 'w') as f:
            json.dump(RESULTS, f, indent=1)
    bad = [r for r in RESULTS if not r[1]]
    log('%d proofs, %d FAILED, %d tool runs in %.0f minutes (logs: %s)' % (len(RESULTS), len(bad), R.n, (time.time() - T0) / 60, work))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
