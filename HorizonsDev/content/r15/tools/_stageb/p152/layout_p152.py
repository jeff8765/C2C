"""Patch 15.2: the module's own _layout (old 566490cf vs new) at four screen sizes, font scales 0-2 (r14-tools).
Only _layout and the constants it reads are executed (extracted by name; the rest of the module needs the game)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HZ = os.path.dirname(os.path.dirname(R15))
NEW = os.path.join(R15, 'staging', 'LO', 'Python', 'Contrib', 'HzVoyagesScreen.py')
OLD = os.path.join(HZ, 'staging', 'LO', 'Python', 'Contrib', 'HzVoyagesScreen.py')   # mirror, still 566490cf


def load(p):
    src = open(p, encoding='latin-1').read().replace('\r\n', '\n')
    ns = {}
    for c in ('WIDE', 'MAX_ROWS', 'MIN_CHART'):
        m = re.search(r'^%s\s*=\s*([^#\n]+)' % c, src, re.M)
        ns[c] = eval(m.group(1))
    m = re.search(r'^def _layout\(.*?(?=^\S)', src, re.M | re.S)
    exec(m.group(0).replace('\t', '    '), ns)
    return ns['_layout'], dict((c, ns[c]) for c in ('WIDE', 'MAX_ROWS', 'MIN_CHART'))


fo, co = load(OLD)
fn, cn = load(NEW)
print('constants old %s new %s' % (co, cn))
bad = 0
for X, Y in ((1920, 1080), (1024, 768), (1280, 720), (1366, 768)):
    for fs in (0, 1, 2):
        a, b = fo(X, Y, fs), fn(X, Y, fs)
        rest = dict((k, v) for k, v in b.items() if k != 'capH')
        same = rest == a
        lh = b['lh']
        cap = b.get('capH')
        line = '%4d x %4d fs %d: wide %-5s chart %s caption y %d capH %s (%s rows of %d; old %d = 2 rows) others %s' % (
            X, Y, fs, b['wide'], b['chart'], b['caption'], cap, '-' if cap is None else '%.2f' % ((cap - 4) / float(lh)),
            lh, 2 * lh + 4, 'UNCHANGED' if same else 'DIFFER %s' % a)
        print(line)
        bad += not same
        if (X, Y) == (1920, 1080) and fs == 1:
            ok = b['chart'][2] == 768 and cap is not None and cap >= 3 * lh + 4
            print('    1920 x 1080 check: chart %d px (768 wanted), capH %s >= 3 rows (%d): %s' % (
                b['chart'][2], cap, 3 * lh + 4, 'OK' if ok else 'FAIL'))
            bad += not ok
print('RESULT: %d problems' % bad)
sys.exit(1 if bad else 0)
