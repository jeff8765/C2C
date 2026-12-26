# -*- coding: utf-8 -*-
"""Round 8 follow-up update (2026-11-15: WA's 18 animal re-skins, WI / WT's 13 improvement models) proved on a sandbox
copy of the LIVE game (round 8 installed at 15:46). Nothing of the game is written: the sandbox is made by
tools/proofs_r7/sbx.py, and every tool call carries HZ_MOD_ROOT=<sandbox>. The real tools and the real final\\ are used.

    python tools/proofs_r8/prove_update_r8.py <work folder> --sandbox DIR [--kept DIR]

--kept   the kept copy of the 15:46 final (default HZ\\backups\\final_r8_1546)

  U0  the sandbox (the pack's folders of the live game) is the 15:46 install: tools/fingerprint_after_install_r8.json
  U1  install (final\\ = the update) -> exit 0; check --deep exit 0; against U0 exactly final's new files added and its
      changed files changed (final\\ against the kept final), nothing else
  U2  take the update back: HZ_FINAL_ROOT=<kept> install -> exit 0; check --deep against the kept final exit 0; the
      sandbox = U0 byte for byte; the folders U1 made are gone
  U3  the update again -> the sandbox = U1's state byte for byte
  U4  remove every round-8 batch -> the sandbox = the round-7 state of tools/fingerprint_before_install_r8.json (sha256
      where it has one; else size + time, and the bytes the sandbox had at U0); the folders U1 made are gone; no
      round-7 archive and no removal journal left
"""
import hashlib, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
HZ = os.path.dirname(TOOLS)
sys.path.insert(0, HERE)
import prove_install_r8 as P     # noqa: E402
sbx = P.sbx
log, result = P.log, P.result


def tree(root):
    """{rel: sha256} of every file below root (as sbx.snap, pruned_* copies left out)."""
    return sbx.snap(root)


def dirs_of(root):
    out = set()
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith('pruned_') and d != '__pycache__']
        for d in dirs:
            out.add(os.path.relpath(os.path.join(base, d), root).replace(os.sep, '/').lower())
    return out


def take(root):
    """the fingerprint layout of tools/fingerprint.py for the sandbox: {rel: [size, time, sha256]} below Assets and
    PrivateMaps."""
    out = {}
    for top in ('Assets', 'PrivateMaps'):
        for base, dirs, files in os.walk(os.path.join(root, top)):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            for f in files:
                p = os.path.join(base, f)
                st = os.stat(p)
                out[os.path.relpath(p, root).replace(os.sep, '/')] = [st.st_size, int(st.st_mtime),
                                                                    hashlib.sha256(open(p, 'rb').read()).hexdigest()]
    return out


def scope(fp):
    """the entries of a live-game fingerprint that a sandbox holds (sbx.DIRS / sbx.FILES)."""
    pre = tuple(('/'.join(d) + '/').lower() for d in sbx.DIRS)
    files = set()
    for f in sbx.FILES:
        files.add('/'.join(f).lower())
        files.add('/'.join(f).lower() + '.pre-horizons.bak')
    return dict((k, v) for k, v in fp.items() if '__pycache__' not in k and (k.lower() in files or k.lower().startswith(pre)))


def fp_same(fp, sb, start=None):
    """fp (scope) against the sandbox: the same files; sha256 where fp has one, else size and time - and, with
    start (a tree() of the sandbox at U0), the bytes it had then. -> ok, detail"""
    a = dict((k.lower(), (k, v)) for k, v in fp.items())
    b = dict((k.lower(), (k, v)) for k, v in sb.items())
    st = dict((k.lower(), v) for k, v in (start or {}).items())
    add = sorted(b[k][0] for k in set(b) - set(a))
    rem = sorted(a[k][0] for k in set(a) - set(b))
    ch, touched, by_sha, by_size, by_start = [], [], 0, 0, 0
    for k in set(a) & set(b):
        va, vb = a[k][1], b[k][1]
        if len(va) > 2:
            by_sha += 1
            if va[2] != vb[2]:
                ch.append(a[k][0])
            continue
        by_size += 1
        if va[0] != vb[0]:
            ch.append(a[k][0])
        elif va[1] != vb[1]:
            touched.append(a[k][0])
        if k in st:
            by_start += 1
            if st[k] != vb[2]:
                ch.append(a[k][0] + ' (bytes differ from U0)')
    ok = not (add or rem or ch or touched)
    d = '%d of %d files identical (%d by sha256, %d by size + time%s)' % (
        len(set(a) & set(b)) - len(ch) - len(touched), len(a), by_sha, by_size,
        (', %d of these also byte for byte with U0' % by_start) if start is not None else '')
    if not ok:
        d += '; added %d %s, removed %d %s, changed %d %s, other time %d %s' % (
            len(add), add[:4], len(rem), rem[:4], len(ch), ch[:6], len(touched), touched[:4])
    return ok, d


def final_delta(kept):
    """final\\ against the kept final: (added, changed) paths below Assets, lower case."""
    def t(root):
        out = {}
        a = os.path.join(root, 'Assets')
        for base, dirs, files in os.walk(a):
            for f in files:
                p = os.path.join(base, f)
                out[('Assets/' + os.path.relpath(p, a).replace(os.sep, '/')).lower()] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        return out
    n, o = t(os.path.join(HZ, 'final')), t(kept)
    return sorted(set(n) - set(o)), sorted(k for k in set(n) & set(o) if n[k] != o[k]), sorted(set(o) - set(n))


def main(argv):
    work = [a for a in argv if not a.startswith('--')][0]
    sandbox = argv[argv.index('--sandbox') + 1]
    kept = argv[argv.index('--kept') + 1] if '--kept' in argv else os.path.join(HZ, 'backups', 'final_r8_1546')
    os.makedirs(work, exist_ok=True)
    if not (os.path.isdir(sandbox) and os.listdir(sandbox)):
        sbx.make(sandbox)
        ra = os.path.join(HZ, 'backups', 'r7_state')
        if os.path.isdir(ra):
            import shutil
            shutil.copytree(ra, os.path.join(sandbox, 'backups_r7_state'))
            log('round-7 archive seeded: %s -> %s' % (ra, os.path.join(sandbox, 'backups_r7_state')))
    snapf = os.path.join(work, 'snap_U0.json')
    s0 = tree(sandbox)
    with open(snapf, 'w') as f:
        json.dump(s0, f)
    dirs0 = dirs_of(sandbox)
    R = P.Run(HZ, work, sandbox, snapf)
    added, changed, gone = final_delta(kept)
    log('final\\ against the kept final %s: %d new, %d changed, %d no longer there' % (kept, len(added), len(changed), len(gone)))

    basefp = argv[argv.index('--base-fp') + 1] if '--base-fp' in argv else 'fingerprint_after_install_r8.json'
    fa = scope(json.load(open(os.path.join(TOOLS, basefp))))
    ok, d = fp_same(fa, take(sandbox))
    result('U0 the sandbox is the installed state the kept final gave (%s)' % basefp, ok, d)

    # U1
    rc, out = R.tool(['install'])
    rc2, out2 = R.tool(['check', '--deep'])
    fl = [l for l in out2.splitlines() if l.startswith('files:')]
    s1 = tree(sandbox)
    a_, r_, c_ = P.diff(s0, s1)
    al, cl = set(k.lower() for k in a_), set(k.lower() for k in c_)
    ok = rc == 0 and rc2 == 0 and not r_ and al == set(added) and cl == set(changed)
    result('U1 install the update', ok, 'install exit %d; check --deep exit %d (%s); added %d (final\'s new: %d), changed %d: %s; '
           'removed %d%s' % (rc, rc2, fl[-1][:60] if fl else '?', len(a_), len(added), len(c_),
                             ', '.join(os.path.basename(k) for k in c_), len(r_),
                             '' if ok else '; unexpected added %s, unexpected changed %s, missing %s' % (
                                 sorted(al - set(added))[:4], sorted(cl - set(changed))[:4],
                                 sorted((set(added) - al) | (set(changed) - cl))[:4])))
    with open(os.path.join(work, 'U1_update_against_1546.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(['+ ' + k for k in a_] + ['~ ' + k for k in c_] + ['- ' + k for k in r_]) + '\n')
    dirs1 = dirs_of(sandbox)
    new_dirs = sorted(dirs1 - dirs0)
    log('    folders the update made: %d (%s ...)' % (len(new_dirs), ', '.join(new_dirs[:3])))

    # U2
    env = {'HZ_FINAL_ROOT': kept}
    rc, out = R.tool(['install'], env)
    pr = [l for l in out.splitlines() if l.startswith('pruned ')]
    rc2, out2 = R.tool(['check', '--deep'], env)
    fl = [l for l in out2.splitlines() if l.startswith('files:')]
    ok0, d0 = P.same(s0, tree(sandbox))
    left = sorted(set(new_dirs) & dirs_of(sandbox))
    result('U2 take the update back (HZ_FINAL_ROOT=%s; install)' % os.path.basename(kept), rc == 0 and rc2 == 0 and ok0 and not left,
           'install exit %d (%s); check --deep exit %d (%s); against U0: %s; folders of the update left: %d %s'
           % (rc, pr[-1][:70] if pr else 'no prune line', rc2, fl[-1][:40] if fl else '?', d0, len(left), left[:3]))

    # U3
    rc, out = R.tool(['install'])
    ok1, d1 = P.same(s1, tree(sandbox))
    result('U3 the update again', rc == 0 and ok1, 'install exit %d; against U1: %s' % (rc, d1))

    # U4
    rc, out = R.remove_r8()
    fb = scope(json.load(open(os.path.join(TOOLS, 'fingerprint_before_install_r8.json'))))
    ok, d = fp_same(fb, take(sandbox), s0)
    left = sorted(set(new_dirs) & dirs_of(sandbox))
    arch = os.path.isdir(os.path.join(sandbox, 'backups_r7_state'))
    jour = os.path.isfile(os.path.join(sandbox, 'remove_journal.json'))
    result('U4 remove every round-8 batch = round 7 (fingerprint_before_install_r8.json)',
           rc == 0 and ok and not left and not arch and not jour,
           'remove exit %d; %s; folders of the update left: %d %s; round-7 archive left: %s; journal left: %s'
           % (rc, d, len(left), left[:3], arch, jour))

    lines = ['| proof | result | detail |', '|---|---|---|']
    lines += ['| %s | %s | %s |' % (n, 'PASS' if ok else 'FAIL', d.replace('|', '/')) for n, ok, d in P.RESULTS]
    with open(os.path.join(work, 'RESULTS.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    nf = sum(1 for r in P.RESULTS if not r[1])
    log('%d proofs, %d failed, %d tool runs' % (len(P.RESULTS), nf, R.n))
    return 1 if nf else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
