# -*- coding: utf-8 -*-
"""Round 13 proof (tools, 2026-12-05): tools/apply_core_patch_dt.py on COPIES of the live files (read only toward the
game). A stand-in payload (wrappers_DT.py, patch_init_DT.md, patch_history_DT.md) is written to the scratch folder.
Proves: check / apply / "applied" / revert byte-identical (3 files), backups as the rules say, KP's script still
"applied" with DT in, KP and DT reverted in both orders byte-exact, gather_final = the applied HzHistory.py.

    python tools/r13proof/prove_dt_blocks.py <scratch folder>
"""
import hashlib, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
MOD = os.path.dirname(os.path.dirname(TOOLS))
FILES = ['Assets/Python/EntryPoints/CvRandomEventInterface.py', 'Assets/Config/init.xml',
         'Assets/Python/Contrib/HzHistory.py']
WR = ('# horizons-deeptime begin - Deep Time (round 13, batch DT): stand-in payload of the tools proof\n'
      'def hzDeepTimeCanDo(argsList):\n\ttry:\n\t\timport HzDeepTime\n\texcept:\n\t\treturn False\n'
      '\treturn HzDeepTime.canDo(argsList)\n# horizons-deeptime end\n')
INIT = ('# DT init line (stand-in)\n\n```\n\t<!-- horizons-deeptime begin - Deep Time (round 13, batch DT) -->\n'
        '\t<events module="HzDeepTime"/>\n\t<!-- horizons-deeptime end -->\n```\n')
HIST = ('# DT World tab (stand-in)\n\n```file\nAssets/Python/Contrib/HzHistory.py\n```\n\n```anchor\n'
        '\tdef drawTabs(self):\n```\n\n```insert-before\n\t# horizons-deeptime begin - the World tab (stand-in)\n'
        '\tdef hzDeepTimeWorldTab(self):\n\t\treturn None\n\t# horizons-deeptime end\n```\n')


def h(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def run(script, *args):
    r = subprocess.run([sys.executable, script] + list(args), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main(scratch):
    if os.path.isdir(scratch):
        shutil.rmtree(scratch)
    root = os.path.join(scratch, 'mod')
    pay = os.path.join(scratch, 'payload')
    os.makedirs(pay)
    for rel in FILES:
        dst = os.path.join(root, *rel.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(MOD, *rel.split('/')), dst)
        for bak in ('.pre-horizons.bak',):
            if os.path.isfile(os.path.join(MOD, *rel.split('/')) + bak):
                shutil.copy2(os.path.join(MOD, *rel.split('/')) + bak, dst + bak)
    for name, text in (('wrappers_DT.py', WR), ('patch_init_DT.md', INIT), ('patch_history_DT.md', HIST)):
        with open(os.path.join(pay, name), 'w', newline='\n') as f:
            f.write(text)
    dt = os.path.join(TOOLS, 'apply_core_patch_dt.py')
    kp = os.path.join(TOOLS, 'apply_core_patch_kp.py')
    start = dict((rel, h(os.path.join(root, *rel.split('/')))) for rel in FILES)
    baks = dict((rel, os.path.isfile(os.path.join(root, *rel.split('/')) + '.pre-horizons.bak')) for rel in FILES)
    res = []

    def ok(name, cond, extra=''):
        res.append((name, bool(cond)))
        print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, extra))

    rc, out = run(dt, 'check', '--root', root, '--payload', pay)
    ok('1 check before apply exit 0, 3 files pending', rc == 0 and out.count('pending') == 3, '(rc %d)' % rc)
    rc, out = run(dt, 'apply', '--root', root, '--payload', pay)
    ok('2 apply exit 0, 3 files patched', rc == 0 and out.count(': patched') == 3)
    rei = open(os.path.join(root, *FILES[0].split('/')), 'rb').read().decode('latin-1')
    import re
    order = re.findall(r'(?m)^# horizons-([a-z-]+) begin', rei)
    ok('3 REI: DT block after worldwright, before tapestry and atlas', order[-4:] == ['worldwright', 'deeptime', 'tapestry', 'atlas'],
       ' '.join(order))
    ini = open(os.path.join(root, *FILES[1].split('/')), 'rb').read().decode('latin-1')
    ok('4 init.xml: DT line after history and worldwright blocks',
       ini.index('horizons-worldwright end') < ini.index('horizons-deeptime begin') and ini.count('HzDeepTime') == 1)
    rc, out = run(dt, 'check', '--root', root, '--payload', pay)
    ok('5 check after apply: 3 applied', rc == 0 and out.count('applied') >= 3)
    rc, out = run(dt, 'apply', '--root', root, '--payload', pay)
    ok('6 second apply: already applied x3', rc == 0 and out.count('already applied') == 3)
    rc, out = run(kp, 'check', '--root', root)
    ok('7 KP check with DT in: applied', rc == 0 and 'applied' in out and 'pending' not in out)
    # gather_final on a copy of the live HzHistory.py = the applied one
    sys.path.insert(0, TOOLS)
    import apply_core_patch_dt as DT
    fin = os.path.join(scratch, 'final', 'Assets')
    os.makedirs(os.path.join(fin, 'Python', 'Contrib'))
    shutil.copy2(os.path.join(MOD, 'Assets', 'Python', 'Contrib', 'HzHistory.py'), os.path.join(fin, 'Python', 'Contrib'))
    lines = DT.gather_final(fin, pay)
    ok('8 gather_final = the applied HzHistory.py', h(os.path.join(fin, 'Python', 'Contrib', 'HzHistory.py')) ==
       h(os.path.join(root, *FILES[2].split('/'))), lines[0])
    ok('9 gather_final again: idempotent', 'there already' in DT.gather_final(fin, pay)[0])
    # order: KP revert, KP apply (KP now after DT?), then DT revert, KP revert/apply -> start
    rc1, o1 = run(kp, 'revert', '--root', root)
    rc2, o2 = run(kp, 'apply', '--root', root)
    rei2 = open(os.path.join(root, *FILES[0].split('/')), 'rb').read().decode('latin-1')
    ok('10 KP re-applied with DT in: KP block before DT block (STAY_AFTER)', rc1 == 0 and rc2 == 0 and
       rei2.index('# horizons-worldwright begin') < rei2.index('# horizons-deeptime begin'))
    rc, out = run(dt, 'revert', '--root', root)                    # NO payload: revert needs none
    ok('11 DT revert without a payload exit 0', rc == 0, out.strip().splitlines()[-1] if out.strip() else '')
    same = all(h(os.path.join(root, *rel.split('/'))) == start[rel] for rel in FILES)
    ok('12 all three files byte-identical to the start', same)
    ok('13 backups as before (none created / left)', all(os.path.isfile(os.path.join(root, *rel.split('/')) + '.pre-horizons.bak')
                                                         == baks[rel] for rel in FILES))
    # DT first, then KP revert + DT revert, KP apply -> start
    run(dt, 'apply', '--root', root, '--payload', pay)
    run(kp, 'revert', '--root', root)
    run(dt, 'revert', '--root', root)
    run(kp, 'apply', '--root', root)
    ok('14 other order (DT in, KP out, DT out, KP in): byte-identical', all(
        h(os.path.join(root, *rel.split('/'))) == start[rel] for rel in FILES))
    # a hand-edited fence: check exit 1, apply changes nothing
    run(dt, 'apply', '--root', root, '--payload', pay)
    p = os.path.join(root, *FILES[2].split('/'))
    t = open(p, 'rb').read().replace(b'\t# horizons-deeptime end\n', b'')
    open(p, 'wb').write(t)
    before = h(p)
    rc, out = run(dt, 'apply', '--root', root, '--payload', pay)
    ok('15 a broken fence (end line deleted by hand): apply refuses, nothing changed', rc == 1 and h(p) == before)
    rc, out = run(dt, 'revert', '--root', root)
    ok('16 revert refuses that file too (exit 1), the other two reverted', rc == 1 and all(
        h(os.path.join(root, *rel.split('/'))) == start[rel] for rel in FILES[:2]))
    n = sum(1 for x, y in res if y)
    print('%d of %d PASS' % (n, len(res)))
    return 0 if n == len(res) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
