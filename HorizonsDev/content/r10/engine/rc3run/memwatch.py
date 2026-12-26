# -*- coding: utf-8 -*-
"""memwatch.py <log file> <bench run dir> [--debug <dump dir>] [--max SECONDS]  (r10-bench, 2026-11-17, block F7)

Waits for the game process (Civ4BeyondSword.exe with more than 200 MB working set), then every 10 seconds writes one
line: time, game turn (last "T " line of the run's bench.log), working set, private bytes, virtual size (reserved +
committed, from a VirtualQueryEx walk of the low 4 GB), the largest free block and the total free space below 4 GB.
At the end it logs the process exit code (GetExitCodeProcess - no debugger needed).
--debug attaches as a debugger (DebugActiveProcess, kill-on-exit OFF): first-chance exceptions are passed on to the
game unchanged; on a SECOND-chance (unhandled) exception it writes a full minidump (MiniDumpWithFullMemory) into
<dump dir> before letting the game die.  No software is installed; only Windows' own kernel32 / dbghelp are used.
"""
import ctypes, os, re, subprocess, sys, time
from ctypes import wintypes

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
psapi = ctypes.WinDLL('psapi', use_last_error=True)
dbghelp = ctypes.WinDLL('dbghelp', use_last_error=True)

PROCESS_ALL = 0x1F0FFF
k32.OpenProcess.restype = wintypes.HANDLE
k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]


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


def game_pid():
    # 2026-11-17 (bench own-game fix): only the BENCH's own game (bench.running(): pid recorded at the launch with its
    # creation time) - never a game the user started.  Copy before this change: memwatch.before-ownpid.py.
    import sys as _sys
    _b = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'bench'))
    if _b not in _sys.path:
        _sys.path.insert(0, _b)
    import bench
    own = bench.running()
    if not own:
        return None
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    best = None
    for l in out.splitlines():
        f = [x.strip('"') for x in l.split('","')]
        if len(f) >= 5 and f[0].lower().startswith('civ4beyondsword'):
            kb = int(re.sub(r'[^0-9]', '', f[4]) or 0)
            if int(f[1]) in own and kb > 200000 and (best is None or kb > best[1]):
                best = (int(f[1]), kb)
    return best[0] if best else None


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


def turn(run_dir):
    p = os.path.join(run_dir, 'bench.log')
    try:
        t = open(p, encoding='latin-1').read()
        m = re.findall(r'^T (\d+) ', t, re.M)
        return m[-1] if m else '-'
    except OSError:
        return '-'


def sample(h, run_dir, f):
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb)
    used, fmax, ftot = vm(h)
    M = 1024 * 1024
    f.write('%s T %s ws %d MB private %d MB virtual %d MB largest-free %d MB free %d MB\n' % (
        time.strftime('%H:%M:%S'), turn(run_dir), pmc.WorkingSetSize // M, pmc.PrivateUsage // M, used // M, fmax // M, ftot // M))
    f.flush()


# --- debugger part -------------------------------------------------------------------------------------------------
DUMPS = [0]


class DEBUG_EVENT(ctypes.Structure):
    _fields_ = [('code', wintypes.DWORD), ('pid', wintypes.DWORD), ('tid', wintypes.DWORD), ('pad', wintypes.DWORD),
                ('u', ctypes.c_ubyte * 160)]


def run(log_path, run_dir, dump_dir, max_s):
    f = open(log_path, 'a')
    f.write('# memwatch start %s, debug %s\n' % (time.strftime('%H:%M:%S'), bool(dump_dir)))
    t_end = time.time() + max_s
    pid = None
    while pid is None and time.time() < t_end:
        pid = game_pid()
        if pid is None:
            time.sleep(3)
    if pid is None:
        f.write('# no game process\n')
        return
    h = k32.OpenProcess(PROCESS_ALL, False, pid)
    f.write('# game pid %d handle %s\n' % (pid, bool(h)))
    f.flush()
    attached = False
    if dump_dir:
        attached = bool(k32.DebugActiveProcess(pid))
        if attached:
            k32.DebugSetProcessKillOnExit(False)
        f.write('# DebugActiveProcess: %s (error %d)\n' % (attached, ctypes.get_last_error()))
        f.flush()
    ev = DEBUG_EVENT()
    last = 0
    while time.time() < t_end:
        if time.time() - last >= 10:
            last = time.time()
            try:
                sample(h, run_dir, f)
            except Exception as e:
                f.write('# sample error %s\n' % e)
        if attached:
            if not k32.WaitForDebugEvent(ctypes.byref(ev), 1000):
                continue
            cont = 0x00010002          # DBG_CONTINUE
            code = ev.code
            if code == 1:              # EXCEPTION_DEBUG_EVENT
                ex = ctypes.cast(ctypes.byref(ev.u), ctypes.POINTER(ctypes.c_uint32))
                ecode = ex[0]
                first = ctypes.cast(ctypes.addressof(ev.u) + 152, ctypes.POINTER(ctypes.c_uint32))[0]
                addr = ctypes.cast(ctypes.addressof(ev.u) + 16, ctypes.POINTER(ctypes.c_uint64))[0]
                if ecode in (0x80000003, 0x4000001F, 0x80000004, 0x4000001E):
                    cont = 0x00010002
                else:
                    cont = 0x80010001  # DBG_EXCEPTION_NOT_HANDLED: the game's own handlers decide
                    # F8 (soak, exit 0xC0000005 without a second-chance event: the game's own handler ends the
                    # process): log every first-chance exception that is not a breakpoint, and dump on the first two
                    # first-chance access violations
                    if first:
                        f.write('%s first-chance exception 0x%08x at 0x%x thread %d' % (time.strftime('%H:%M:%S'), ecode, addr, ev.tid) + chr(10))
                        f.flush()
                    if first and ecode == 0xC0000005 and DUMPS[0] < 2:
                        DUMPS[0] += 1
                        first = 0      # write the dump below
                    if not first:
                        f.write('%s exception (second chance or first AV) 0x%08x at 0x%x thread %d\n' % (time.strftime('%H:%M:%S'), ecode, addr, ev.tid))
                        f.flush()
                        os.makedirs(dump_dir, exist_ok=True)
                        dp = os.path.join(dump_dir, 'civ4_%s_%08x.dmp' % (time.strftime('%H%M%S'), ecode))
                        hf = k32.CreateFileW(dp, 0x40000000, 0, None, 2, 0x80, None)
                        ok = dbghelp.MiniDumpWriteDump(wintypes.HANDLE(h), pid, wintypes.HANDLE(hf), 2, None, None, None)
                        k32.CloseHandle(wintypes.HANDLE(hf))
                        f.write('# dump %s written: %s (%d bytes)\n' % (dp, bool(ok), os.path.getsize(dp) if os.path.exists(dp) else -1))
                        f.flush()
            elif code in (3, 6):       # CREATE_PROCESS / LOAD_DLL: close the file handle
                hfile = ctypes.cast(ctypes.byref(ev.u), ctypes.POINTER(ctypes.c_uint64))[0]
                if hfile:
                    k32.CloseHandle(wintypes.HANDLE(hfile))
            elif code == 5:            # EXIT_PROCESS
                xc = ctypes.cast(ctypes.byref(ev.u), ctypes.POINTER(ctypes.c_uint32))[0]
                f.write('%s EXIT_PROCESS (debug event) code 0x%08x\n' % (time.strftime('%H:%M:%S'), xc))
                f.flush()
                k32.ContinueDebugEvent(ev.pid, ev.tid, cont)
                break
            k32.ContinueDebugEvent(ev.pid, ev.tid, cont)
        else:
            if k32.WaitForSingleObject(wintypes.HANDLE(h), 1000) == 0:
                break
    xc = wintypes.DWORD()
    k32.GetExitCodeProcess(wintypes.HANDLE(h), ctypes.byref(xc))
    f.write('%s process ended / watch over: exit code 0x%08x (259 = still running)\n' % (time.strftime('%H:%M:%S'), xc.value))
    f.close()


if __name__ == '__main__':
    log_path, run_dir = sys.argv[1], sys.argv[2]
    dump_dir = None
    max_s = 7200
    a = sys.argv[3:]
    if '--debug' in a:
        dump_dir = a[a.index('--debug') + 1]
    if '--max' in a:
        max_s = int(a[a.index('--max') + 1])
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    dbghelp.MiniDumpWriteDump.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    k32.WaitForDebugEvent.argtypes = [ctypes.c_void_p, wintypes.DWORD]
    k32.ContinueDebugEvent.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.DWORD]
    run(log_path, run_dir, dump_dir, max_s)
