# -*- coding: ascii -*-
"""Round 12 proof of tools/apply_core_patch_kp.py (r12-tools, 2026-12-01) on a COPY: KP alone, KP with JK in both
orders (the shared init.xml anchor), and every other installed core-patch script of the pack still "applied" after
KP's wrapper went into CvRandomEventInterface.py (the "original, DA, BA, LG, KP, TX, AY" order).

    python prove_kp_blocks.py <root>      (<root> = a copy holding Assets/Python and Assets/Config of the game)
"""
import hashlib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
ROOT = sys.argv[1]
KP = os.path.join(TOOLS, 'apply_core_patch_kp.py')
JK = os.path.join(TOOLS, 'apply_core_patch_jk.py')
REI = os.path.join(ROOT, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
INIT = os.path.join(ROOT, 'Assets', 'Config', 'init.xml')
fails = []


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def run(script, mode, show=False):
    r = subprocess.run([sys.executable, script, mode, '--root', ROOT], capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
    if show:
        print('\n'.join('    | ' + l for l in (r.stdout + r.stderr).rstrip().splitlines()[-8:]))
    return r.returncode, r.stdout + r.stderr


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    if not ok:
        fails.append(name)


def state():
    return sha(REI), sha(INIT)


def baks():
    return [p for p in (REI + '.pre-horizons.bak', INIT + '.pre-horizons.bak') if os.path.isfile(p)]


B0 = state()
bak0 = baks()
rc, out = run(KP, 'apply', True)
check('KP apply exit 0', rc == 0)
t = open(REI, 'rb').read().decode('latin-1')
order = re.findall(r'(?m)^# horizons-([a-z0-9-]+) begin', t)
print('    CvRandomEventInterface.py block order: %s' % ', '.join(order))
check('the wrapper stands after grandeur (LG) and before tapestry (TX) / atlas (AY)',
      order[-5:] == ['grandeur', 'worldwright', 'tapestry', 'atlas'][-5:] or
      (order.index('worldwright') == order.index('grandeur') + 1 and order.index('worldwright') < order.index('tapestry')))
i = open(INIT, 'rb').read()
check('init.xml: the events line right after WoodlandCycle (CRLF anchor kept)',
      b'<events module="WoodlandCycle"/>\r\n\t<!-- horizons-worldwright begin' in i)
rc, out = run(KP, 'check')
check('KP check: applied', rc == 0 and out.count('applied') >= 2)
KPONLY = state()
# every other script of the pack that patches CvRandomEventInterface.py must still be "applied"
others = [os.path.join(TOOLS, 'apply_core_patch_da.py')]
for b in ('BA', 'LG', 'TX', 'AY'):
    d = os.path.join(S, 'staging', b, '_work')
    others += sorted(os.path.join(d, f) for f in os.listdir(d) if f.startswith('apply_core_patch_') and f.endswith('.py')) \
        if os.path.isdir(d) else []
for s in others:
    rc, out = run(s, 'check')
    pend = [l.strip() for l in out.splitlines() if re.search(r'pending|PROBLEM|NOT FOUND|FOUND \d+ TIMES|MARKERS', l)
            and not l.startswith(('+', '-', '@'))]
    check('%s check after KP: exit 0, nothing pending' % os.path.relpath(s, S), rc == 0 and not pend)
    if pend:
        print('      ' + '; '.join(pend[:4]))
rc, out = run(KP, 'revert')
check('KP revert: both files byte-identical to the start, no new backup left', state() == B0 and baks() == bak0)

print('== JK then KP, revert JK first')
run(JK, 'apply'), run(KP, 'apply')
ii = open(INIT, 'rb').read()
check('init.xml order: JK block, then KP block', ii.find(b'horizons-history begin') < ii.find(b'horizons-worldwright begin'))
run(JK, 'revert')
check('after JK revert: = the KP-only state', state() == KPONLY)
run(KP, 'revert')
check('after KP revert: = the start', state() == B0 and baks() == bak0)

print('== KP then JK, revert KP first')
run(KP, 'apply'), run(JK, 'apply')
rc, out = run(KP, 'check')
check('KP check with JK in: applied', rc == 0 and 'pending' not in out)
rc, out = run(JK, 'check')
check('JK check with KP in: applied', rc == 0 and 'pending' not in out)
run(KP, 'revert')
rc, out = run(JK, 'check')
check('after KP revert: JK still applied', rc == 0 and 'pending' not in out)
run(JK, 'revert')
check('after JK revert: = the start', state() == B0 and baks() == bak0)

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
