# -*- coding: utf-8 -*-
"""Proof (d) of batch LG: apply_core_patch_lg.py on a SCRATCH copy of the installed Assets/Python (never the game).

    python staging/LG/_work/proof_patch_lg.py <scratch dir>      -> prints the proof; _work/proof_patch_lg.txt keeps it

Steps: copy <mod>/Assets/Python to <scratch>/Assets/Python; the other rounds' core-patch scripts (AY, TX, DA, BA) say
"check" on the copy BEFORE; LG check (pending) -> apply -> check (applied) -> apply again (nothing changes) -> the
other scripts' check AFTER (each must still be clean: exit 0 and no "pending" line) -> LG revert -> the three files
are byte-identical to the installed ones, and no backup of LG's is left. Also: the block order at the end of
CvRandomEventInterface.py, and an "upgrade" (an older LG block inside the fences is replaced, never doubled).
"""
import hashlib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
SCRIPT = os.path.join(HERE, 'apply_core_patch_lg.py')
OTHERS = [('AY', os.path.join(HZ, 'staging', 'AY', '_work', 'apply_core_patch_ay.py')),
          ('TX', os.path.join(HZ, 'staging', 'TX', '_work', 'apply_core_patch_tx.py')),
          ('DA', os.path.join(HZ, 'tools', 'apply_core_patch_da.py')),
          ('BA', os.path.join(HZ, 'staging', 'BA', '_work', 'apply_core_patch_ba.py'))]
FILES = ['Assets/Python/EntryPoints/CvRandomEventInterface.py', 'Assets/Python/Screens/Advisors/CvForeignAdvisor.py',
         'Assets/Python/Screens/Advisors/CvCivicsScreen.py', 'Assets/Python/Contrib/HzTapestry.py']
OUT = []
FAIL = []


def say(s):
    OUT.append(s)
    print(s)


def ok(cond, what):
    say('%s  %s' % ('PASS' if cond else 'FAIL', what))
    if not cond:
        FAIL.append(what)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def run(script, *args):
    r = subprocess.run([sys.executable, script] + list(args), capture_output=True, text=True, cwd=os.path.dirname(script))
    return r.returncode, r.stdout + r.stderr


def main(scratch):
    root = os.path.join(scratch, 'lgproof')
    if os.path.isdir(root):
        shutil.rmtree(root)
    shutil.copytree(os.path.join(MOD, 'Assets', 'Python'), os.path.join(root, 'Assets', 'Python'))
    live = dict((f, sha(os.path.join(MOD, *f.split('/')))) for f in FILES)
    say('scratch copy of the installed Assets/Python: %s' % root)
    before = {}
    for b, s in OTHERS:
        rc, out = run(s, 'check', '--root', root)
        before[b] = (rc, out.count('pending'))
        say('  %s check BEFORE: exit %d, %d "pending" lines' % (b, rc, out.count('pending')))
    rc, out = run(SCRIPT, 'check', '--root', root)
    ok(rc == 0 and out.count('pending') == 5, 'LG check on the installed files: exit 0, five insertions pending (wrappers, 2 screens, 2 HzTapestry)')
    rc, out = run(SCRIPT, 'apply', '--root', root)
    ok(rc == 0 and out.count('patched') == 4 and 'pack file, no backup' in out, 'LG apply: exit 0, four files patched (HzTapestry.py as a pack file: no backup)')
    say('    ' + out.strip().replace('\n', '\n    '))
    rc, out = run(SCRIPT, 'check', '--root', root)
    ok(rc == 0 and out.count('applied') == 5 and 'pending' not in out, 'LG check after apply: all five "applied"')
    shas = dict((f, sha(os.path.join(root, *f.split('/')))) for f in FILES)
    rc, out = run(SCRIPT, 'apply', '--root', root)
    same = all(sha(os.path.join(root, *f.split('/'))) == shas[f] for f in FILES)
    ok(rc == 0 and out.count('already applied') == 4 and same, 'LG apply again: nothing changes (idempotent)')
    rei = open(os.path.join(root, *FILES[0].split('/')), 'rb').read().decode('latin-1')
    order = re.findall(r'(?m)^# horizons-([a-z0-9-]+) begin', rei)
    say('  top-level blocks of CvRandomEventInterface.py, in file order: %s' % ', '.join(order))
    ok(order[-5:] == ['crescendo', 'firmament', 'grandeur', 'tapestry', 'atlas'],
       'block order "original, DA, BA, LG, TX, AY"')
    for f, want in zip(FILES[1:], (1, 1, 2)):
        txt = open(os.path.join(root, *f.split('/')), 'rb').read().decode('latin-1')
        ok(txt.count('# horizons-grandeur begin') == want and txt.count('# horizons-grandeur end') == want,
           '%s: %d fenced LG block(s)' % (f.split('/')[-1], want))
    # gather_final (integrate.gather's contract): final/'s HzTapestry.py (= the installed one: TX's copy + DA + BA) gets the
    # same bytes the install leaves in the game; a second call changes nothing
    fin = os.path.join(scratch, 'lgproof_final', 'Assets')
    if os.path.isdir(os.path.dirname(fin)):
        shutil.rmtree(os.path.dirname(fin))
    os.makedirs(os.path.join(fin, 'Python', 'Contrib'))
    shutil.copy2(os.path.join(MOD, 'Assets', 'Python', 'Contrib', 'HzTapestry.py'), os.path.join(fin, 'Python', 'Contrib'))
    sys.path.insert(0, HERE)
    sys.dont_write_bytecode = True
    import apply_core_patch_lg as LGP
    l1 = LGP.gather_final(fin, os.path.join(scratch, 'no_such_payload_dir'))
    same = sha(os.path.join(fin, 'Python', 'Contrib', 'HzTapestry.py')) == sha(os.path.join(root, *FILES[3].split('/')))
    l2 = LGP.gather_final(fin, None)
    ok(same and 'applied' in l1[0] and 'already' in l2[0], 'gather_final: final/\'s HzTapestry.py equals the installed '
       'result byte for byte; a second gather changes nothing (%s)' % l1[0])
    shutil.rmtree(os.path.dirname(fin))
    for b, s in OTHERS:
        rc, out = run(s, 'check', '--root', root)
        ok(rc == before[b][0] and out.count('pending') == before[b][1],
           '%s check AFTER LG: exit %d, %d "pending" lines - as before' % (b, rc, out.count('pending')))
    # upgrade: an older LG block (other lines inside the fences) is taken out and the current one put in
    p = os.path.join(root, *FILES[1].split('/'))
    txt = open(p, 'rb').read().decode('latin-1')
    old = re.sub(r'(# horizons-grandeur begin[^\n]*\n)(?:[^\n]*\n)*?(\t\t# horizons-grandeur end)',
                 lambda m: m.group(1) + '\t\tpass  # an older payload\n' + m.group(2), txt, count=1)
    open(p, 'wb').write(old.encode('latin-1'))
    rc, out = run(SCRIPT, 'check', '--root', root)
    ok(rc == 0 and 'upgrade' in out, 'an older LG block in the Foreign Advisor: check says "upgrade"')
    rc, out = run(SCRIPT, 'apply', '--root', root)
    ok(rc == 0 and sha(p) == shas[FILES[1]], 'apply replaces it: the file equals the freshly patched one')
    rc, out = run(SCRIPT, 'revert', '--root', root)
    ok(rc == 0 and out.count('LG blocks removed') == 4, 'LG revert: exit 0, four files reverted')
    for f in FILES:
        ok(sha(os.path.join(root, *f.split('/'))) == live[f], '%s byte-identical to the installed file after revert'
           % f.split('/')[-1])
    # the scratch copy held .pre-horizons.bak files of the installed pack; LG's apply must not have created or changed any
    baks = [f for f in FILES if os.path.exists(os.path.join(root, *f.split('/')) + '.pre-horizons.bak')]
    ok(all(sha(os.path.join(root, *f.split('/')) + '.pre-horizons.bak') ==
           sha(os.path.join(MOD, *f.split('/')) + '.pre-horizons.bak') for f in baks),
       'the installed pack\'s backups (%d of the 4 files have one) are untouched' % len(baks))
    ok(not os.path.exists(os.path.join(root, *FILES[3].split('/')) + '.pre-horizons.bak'),
       'no backup of the pack file HzTapestry.py was made')
    rc, out = run(SCRIPT, 'revert', '--root', root)
    ok(rc == 0 and out.count('nothing to revert') == 4, 'revert again: nothing to revert')
    shutil.rmtree(root)
    say('RESULT: %d checks, %d failed' % (len([l for l in OUT if l.startswith(('PASS', 'FAIL'))]), len(FAIL)))
    with open(os.path.join(HERE, 'proof_patch_lg.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(OUT) + '\n')
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
