# -*- coding: utf-8 -*-
"""memwatch11.py <run name> [--max SECONDS] [--every SECONDS] [--boost 0|1]      (r11-bench, 2026-11-28)

Round 11 bench: memory and load-time watcher for ONE bench run (started just before `bench.py run <name>` /
`ab.py <name>`; it waits for the run's game).  Only the bench's OWN game is watched (bench.running(): the pid that
bench.py recorded at its launch) - never a game the player started.  Memory part from round 10's
content\\r10\\engine\\rc3run\\memwatch.py (VirtualQueryEx walk of the low 4 GB; no debugger).

Writes bench\\r11tools\\runs\\mem_<name>.txt:
  - every --every s (default 2): wall time, seconds since the watcher started, working set, private bytes, VIRTUAL
    SIZE (reserved + committed below 4 GB), largest free block, total free below 4 GB;
  - every new line of the run's bench.log that matters for timing (INIT, START, LOADFILE, LOADED, R11..., DONE)
    with the wall time at which it first appeared (polled, so +- one period);
  - at the end a SUMMARY: launch->game process, ->INIT (main menu reached, XML + Python loaded), ->START NEW / LOAD,
    LOADFILE request -> START LOAD (= the save's load time), and the memory at the first "R11MEM settled" line (or
    at the end), the peak virtual size and the smallest largest-free block.
--boost 1: the bench's own game gets the priority class AboveNormal (as round 7's boost.ps1, own pid only).
"""
import ctypes, io, os, re, sys, time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
import bench  # noqa: E402
sys.path.insert(0, HERE)
import ownpid  # noqa: E402  (read-only: bench.running() writes state.json and raced with bench.py)  (running(): the bench's own game only)

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
psapi = ctypes.WinDLL('psapi', use_last_error=True)
k32.OpenProcess.restype = wintypes.HANDLE
k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k32.CloseHandle.argtypes = [wintypes.HANDLE]
k32.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]


class PMC(ctypes.Structure):
    _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD), ('PeakWorkingSetSize', ctypes.c_size_t),
                ('WorkingSetSize', ctypes.c_size_t), ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
                ('QuotaPagedPoolUsage', ctypes.c_size_t), ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
                ('QuotaNonPagedPoolUsage', ctypes.c_size_t), ('PagefileUsage', ctypes.c_size_t),
                ('PeakPagefileUsage', ctypes.c_size_t), ('PrivateUsage', ctypes.c_size_t)]


class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_uint64), ('AllocationBase', ctypes.c_uint64), ('AllocationProtect', wintypes.DWORD),
                ('PartitionId', wintypes.WORD), ('RegionSize', ctypes.c_uint64), ('State', wintypes.DWORD),
                ('Protect', wintypes.DWORD), ('Type', wintypes.DWORD), ('pad', wintypes.DWORD)]


k32.VirtualQueryEx.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.VirtualQueryEx.restype = ctypes.c_size_t
psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
M = 1024 * 1024
KEEP = re.compile(r'^(INIT|START |LOADFILE|LOADED|SCENARIO|R11|DONE|FATAL|HOOKERROR|AUTOPLAY|T \d+ |P 0 )')


def vm(h):
    addr, free_total, free_max, used = 0x10000, 0, 0, 0
    mbi = MBI()
    while addr < 0x100000000:
        if not k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            break
        size = mbi.RegionSize
        if mbi.State == 0x10000:      # MEM_FREE
            s = min(size, 0x100000000 - mbi.BaseAddress)
            free_total += s
            free_max = max(free_max, s)
        else:
            used += size
        addr = mbi.BaseAddress + size
    return used, free_max, free_total


def mem(h):
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb)
    used, fmax, ftot = vm(h)
    return pmc.WorkingSetSize // M, pmc.PrivateUsage // M, used // M, fmax // M, ftot // M


def main():
    a = sys.argv[1:]
    name = a[0]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    mx, every, boost = float(opt('--max', 3600)), float(opt('--every', 2)), opt('--boost', '1') == '1'
    os.makedirs(os.path.join(HERE, 'runs'), exist_ok=True)
    f = open(os.path.join(HERE, 'runs', 'mem_%s.txt' % name), 'w')
    t0 = time.time()
    w = lambda s: (f.write(s + '\n'), f.flush())
    w('# memwatch11 %s start %s' % (name, time.strftime('%Y-%m-%d %H:%M:%S')))
    log = os.path.join(BENCH, 'out', name, 'bench.log')
    seen = 0
    ev = {}            # first wall time (s since start) of a marker
    samples = []       # (t, ws, priv, virt, fmax, ftot)
    pid = h = None
    first_mem_at_settle = None
    while time.time() - t0 < mx:
        t = time.time() - t0
        if h is None:
            own = ownpid.own_pid()
            if own:
                pid = own
                h = k32.OpenProcess(0x1F0FFF, False, pid)
                ev.setdefault('game process', t)
                w('%s +%.1f game pid %d (handle %s)' % (time.strftime('%H:%M:%S'), t, pid, bool(h)))
                if boost and h:
                    w('# priority AboveNormal: %s' % bool(k32.SetPriorityClass(h, 0x8000)))
        if os.path.isfile(log):
            try:
                lines = io.open(log, encoding='latin-1').read().splitlines()
            except OSError:
                lines = []
            for l in lines[seen:]:
                if KEEP.match(l):
                    w('%s +%.1f LOG %s' % (time.strftime('%H:%M:%S'), t, l[:200]))
                    for key in ('INIT', 'START NEW', 'START LOAD', 'LOADFILE', 'LOADED', 'DONE', 'R11MEM settled'):
                        if l.startswith(key):
                            ev.setdefault(key, t)
            seen = len(lines)
        if h is not None:
            if k32.WaitForSingleObject(h, 0) == 0:
                w('%s +%.1f game process ended' % (time.strftime('%H:%M:%S'), t))
                break
            try:
                s = mem(h)
                samples.append((t,) + s)
                w('%s +%.1f ws %d private %d virtual %d largest-free %d free %d' % ((time.strftime('%H:%M:%S'), t) + s))
                if 'R11MEM settled' in ev and first_mem_at_settle is None:
                    first_mem_at_settle = (t,) + s
            except Exception as e:
                w('# sample error %s' % e)
        elif ev.get('DONE') and t - ev['DONE'] > 30:
            break
        time.sleep(every)
    # summary
    d = lambda a_, b_: ('%.0f s' % (ev[b_] - ev[a_])) if a_ in ev and b_ in ev else '-'
    w('SUMMARY run %s' % name)
    w('SUMMARY markers (s after watcher start): ' + ', '.join('%s %.0f' % kv for kv in sorted(ev.items(), key=lambda x: x[1])))
    w('SUMMARY watcher start -> INIT (main menu: XML + Python loaded): %s' % (('%.0f s' % ev['INIT']) if 'INIT' in ev else '-'))
    w('SUMMARY INIT -> START NEW: %s; LOADFILE request -> START LOAD (save load): %s; START LOAD -> LOADED: %s' % (
        d('INIT', 'START NEW'), d('LOADFILE', 'START LOAD'), d('START LOAD', 'LOADED')))
    if samples:
        pk = max(samples, key=lambda s: s[3])
        lf = min(samples, key=lambda s: s[4])
        ref = first_mem_at_settle or samples[-1]
        w('SUMMARY memory at %s (+%.0f s): working set %d MB, private %d MB, VIRTUAL %d MB, largest free %d MB, free %d MB' % (
            'R11MEM settled' if first_mem_at_settle else 'the last sample', ref[0], ref[1], ref[2], ref[3], ref[4], ref[5]))
        w('SUMMARY peak virtual %d MB (+%.0f s); smallest largest-free block %d MB (+%.0f s); %d samples' % (
            pk[3], pk[0], lf[4], lf[0], len(samples)))
    f.close()
    if h:
        k32.CloseHandle(h)


if __name__ == '__main__':
    main()
