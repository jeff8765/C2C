# launchtime.py: one game launch measured to the "Mod Loaded" line of init.log, then the bench's own game is closed
# (no new game, no scenario).  python launchtime.py <name> [modarg=0|1]
# Uses bench.launch (temporary windowed / logging ini, restored by finish); modarg=0 = the user's way: no mod
# argument, the mod comes from the ini's "mod = Caveman2Cosmos".  Prints the seconds from "CIV Init" to "Mod Loaded"
# (init.log's own clock) and the game process's I/O counters at that moment.  (r10-bench, 2026-11-17, S6)
import ctypes, os, re, sys, time
from ctypes import wintypes
HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'bench'))
import bench

name = sys.argv[1]
opts = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
INIT = os.path.join(bench.U, 'Logs', 'init.log')


class IOC(ctypes.Structure):
    _fields_ = [(n, ctypes.c_ulonglong) for n in ('ReadOps', 'WriteOps', 'OtherOps', 'ReadBytes', 'WriteBytes', 'OtherBytes')]


def io_counters(pid):
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.OpenProcess.restype = wintypes.HANDLE
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return None
    c = IOC()
    ok = k.GetProcessIoCounters(h, ctypes.byref(c))
    k.CloseHandle(h)
    return c if ok else None


try:
    t_old = os.path.getmtime(INIT)
except OSError:
    t_old = 0
ctl = {'modarg': opts.get('modarg', '0')}
bench.launch(name, [], ctl)
t0 = time.time()
res = None
last_io = None
while time.time() - t0 < float(opts.get('max', 1200)):
    time.sleep(2)
    pid = bench.own_game()
    if pid:
        c = io_counters(pid)
        if c:
            last_io = (time.time() - t0, c.ReadOps, c.OtherOps, c.ReadBytes)
    try:
        if os.path.getmtime(INIT) <= t_old:
            continue
        txt = open(INIT, encoding='latin-1').read()
    except OSError:
        continue
    a = re.search(r'\[([\d.]+)\] DBG: CIV Init', txt)
    b = re.search(r'\[([\d.]+)\] VERSION: Mod Loaded: (.*)', txt)
    if a and b:
        res = (float(b.group(1)) - float(a.group(1)), b.group(2).strip())
        break
wall = time.time() - t0
if res:
    print('%s: CIV Init -> Mod Loaded %.1f s (init.log clock), %s; wall %.0f s after the launch' % (name, res[0], res[1], wall))
else:
    print('%s: no "Mod Loaded" within %.0f s' % (name, wall))
if last_io:
    print('%s: I/O counters of the game at %.0f s: read ops %d, other ops (file-system queries, opens...) %d, read %.1f MB'
          % (name, last_io[0], last_io[1], last_io[2], last_io[3] / 1e6))
for line in bench.finish(quiet=True):
    print('  finish: ' + line)
