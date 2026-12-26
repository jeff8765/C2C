# Round 8 bench owner, 2026-11-15: watch what bench.py's running() sees while a run goes (the 19:24-19:50 fault: the
# driver declared "GAME EXITED" after 300 s although the game process existed - boost.ps1 saw it).  Every 3 s: the
# exact tasklist call of bench.py (return code, first line of stdout / stderr, time taken), the process list's own
# view (Toolhelp snapshot through ctypes, no child process), and the commit headroom.  Writes runs\procmon.log.
#   python procmon.py --max 900
import ctypes, ctypes.wintypes as wt, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, 'runs', 'procmon.log')
STOP = os.path.join(HERE, 'runs', 'procmon.stop')


class MEMSTAT(ctypes.Structure):
    _fields_ = [('dwLength', wt.DWORD), ('dwMemoryLoad', wt.DWORD), ('ullTotalPhys', ctypes.c_ulonglong),
                ('ullAvailPhys', ctypes.c_ulonglong), ('ullTotalPageFile', ctypes.c_ulonglong),
                ('ullAvailPageFile', ctypes.c_ulonglong), ('ullTotalVirtual', ctypes.c_ulonglong),
                ('ullAvailVirtual', ctypes.c_ulonglong), ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]


class PE32(ctypes.Structure):
    _fields_ = [('dwSize', wt.DWORD), ('cntUsage', wt.DWORD), ('th32ProcessID', wt.DWORD),
                ('th32DefaultHeapID', ctypes.c_void_p), ('th32ModuleID', wt.DWORD), ('cntThreads', wt.DWORD),
                ('th32ParentProcessID', wt.DWORD), ('pcPriClassBase', ctypes.c_long), ('dwFlags', wt.DWORD),
                ('szExeFile', ctypes.c_wchar * 260)]


def commit():
    m = MEMSTAT()
    m.dwLength = ctypes.sizeof(MEMSTAT)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPageFile / 2.0 ** 30, m.ullTotalPageFile / 2.0 ** 30


def snapshot(name):
    k = ctypes.windll.kernel32
    k.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
    h = k.CreateToolhelp32Snapshot(2, 0)
    out = []
    e = PE32()
    e.dwSize = ctypes.sizeof(PE32)
    ok = k.Process32FirstW(ctypes.c_void_p(h), ctypes.byref(e))
    while ok:
        if e.szExeFile.lower() == name.lower():
            out.append(e.th32ProcessID)
        ok = k.Process32NextW(ctypes.c_void_p(h), ctypes.byref(e))
    k.CloseHandle(ctypes.c_void_p(h))
    return out


def main():
    mx = 900
    if '--max' in sys.argv:
        mx = int(sys.argv[sys.argv.index('--max') + 1])
    if os.path.isfile(STOP):
        os.remove(STOP)
    t0 = time.time()
    f = open(LOG, 'a')
    f.write('%s procmon start (pid %d)\n' % (time.strftime('%H:%M:%S'), os.getpid()))
    f.flush()
    while time.time() - t0 < mx and not os.path.isfile(STOP):
        t1 = time.time()
        try:
            r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/FO', 'CSV', '/NH'],
                               capture_output=True, text=True, timeout=120)
            tl = 'rc %d out %r err %r' % (r.returncode, r.stdout.strip()[:90], r.stderr.strip()[:90])
        except Exception as ex:
            tl = 'EXCEPTION %r' % (ex,)
        dt = time.time() - t1
        try:
            snap = snapshot('Civ4BeyondSword.exe')
        except Exception as ex:
            snap = 'EXC %r' % (ex,)
        a, t = commit()
        f.write('%s tasklist %.1fs %s | toolhelp %s | commit free %.1f of %.1f GB\n' % (time.strftime('%H:%M:%S'), dt, tl, snap, a, t))
        f.flush()
        time.sleep(3)
    f.write('%s procmon end\n' % time.strftime('%H:%M:%S'))
    f.close()


if __name__ == '__main__':
    main()
