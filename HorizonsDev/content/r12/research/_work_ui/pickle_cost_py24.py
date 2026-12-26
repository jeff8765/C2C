# Measures what a history record costs at save time, the way BugData stores it (read-only towards the game).
# Runs under the game's own python24.dll (run_py24.ps1 of staging\BA\_work\py_check) and under Python 3.
# BugData: a module's table is pickled with cPickle.dumps(data) (protocol 0) into the root table, and the root dict is
# pickled again with protocol 0 into CyGame.setScriptData (BugData.py 223, 242) - at EVERY save while the table is dirty.
import sys
if sys.version_info[0] == 2:
    # the game's own standard library (copy_reg, pickle ...), as the game sees it
    sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Assets\Python\System")
try:
    import cPickle as pickle
except ImportError:
    import pickle
try:
    import time
    clock = time.clock
except Exception:
    clock = None
if 'HZ_OUT' not in globals():
    HZ_OUT = sys.argv[1]
try:
    xrange
except NameError:
    xrange = range

lines = []
def say(s):
    lines.append(s)

say('python %s, pickle module %s, clock %s' % (sys.version.split()[0], pickle.__name__, clock is not None))

def record(n):
    # one entry per event: (turn, kind code, a few ints, a short unicode / str argument) - the compact form proposed
    ev = []
    for i in xrange(n):
        ev.append((i // 3, i % 17, 1000 + i % 400, i % 52, 'BUILDING_HZ_SOMETHING_%d' % (i % 900)))
    return {'v': 1, 'p': {0: {'civ': 'CIVILIZATION_AMERICA', 'ev': ev, 'read': n * 7}}}

for n in (500, 2000, 5000, 20000):
    rec = record(n)
    t0 = 0.0
    if clock: t0 = clock()
    child = pickle.dumps(rec)                      # BugData ChildTable._save, protocol 0
    root = pickle.dumps({'Horizons': child, 'Other': 'x' * 3000})   # RootTable._save, protocol 0
    t1 = 0.0
    if clock: t1 = clock()
    back = pickle.loads(pickle.loads(root)['Horizons'])
    t2 = 0.0
    if clock: t2 = clock()
    ok = (back == rec)
    say('events %6d: child pickle %8d bytes, root string %8d bytes, dumps %.1f ms, loads %.1f ms, round trip %s'
        % (n, len(child), len(root), (t1 - t0) * 1000.0, (t2 - t1) * 1000.0, ok))
    # protocol 2 for comparison (what a module could store itself as a str inside its table)
    t3 = 0.0
    if clock: t3 = clock()
    c2 = pickle.dumps(rec, 2)
    root2 = pickle.dumps({'Horizons': c2}, 0)
    t4 = 0.0
    if clock: t4 = clock()
    say('              protocol-2 child %8d bytes, wrapped in protocol 0: %8d bytes, %.1f ms' % (len(c2), len(root2), (t4 - t3) * 1000.0))

f = open(HZ_OUT, 'w')
f.write('\n'.join(lines) + '\n')
f.close()
