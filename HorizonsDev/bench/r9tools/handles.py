# Read-only diagnosis of the bench's own game process (Civ4BeyondSword.exe): the disk files and folders it has open
# right now.  When the game dies at start with "Runtime Error ... terminate it in an unusual way" (an unhandled C++
# exception: the stack is not unwound), the file it was working on is still open - this names it.
#   python handles.py [pid]
import ctypes, subprocess, sys, time
from ctypes import wintypes

nt = ctypes.WinDLL('ntdll')
k = ctypes.WinDLL('kernel32', use_last_error=True)
k.OpenProcess.restype = wintypes.HANDLE
k.GetCurrentProcess.restype = wintypes.HANDLE
k.DuplicateHandle.argtypes = [wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.HANDLE), wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k.GetFileType.argtypes = [wintypes.HANDLE]
k.GetFinalPathNameByHandleW.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
k.CloseHandle.argtypes = [wintypes.HANDLE]
k.CreateFileW.restype = wintypes.HANDLE


class ENTRY(ctypes.Structure):
    _fields_ = [('Object', ctypes.c_void_p), ('UniqueProcessId', ctypes.c_size_t), ('HandleValue', ctypes.c_size_t),
                ('GrantedAccess', ctypes.c_ulong), ('CreatorBackTraceIndex', ctypes.c_ushort),
                ('ObjectTypeIndex', ctypes.c_ushort), ('HandleAttributes', ctypes.c_ulong), ('Reserved', ctypes.c_ulong)]


def all_handles():
    size = 1 << 24
    while True:
        buf = ctypes.create_string_buffer(size)
        ret = ctypes.c_ulong(0)
        st = nt.NtQuerySystemInformation(64, buf, size, ctypes.byref(ret)) & 0xFFFFFFFF
        if st == 0xC0000004:
            size = max(size * 2, ret.value + (1 << 20))
            continue
        if st != 0:
            raise SystemExit('NtQuerySystemInformation failed: %08x' % st)
        n = ctypes.c_size_t.from_buffer(buf, 0).value
        off = 2 * ctypes.sizeof(ctypes.c_size_t)
        return (ENTRY * n).from_buffer(buf, off), buf


def game_pids():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    return [int(l.split(',')[1].strip('"')) for l in out.splitlines() if l.lower().startswith('"civ4beyondsword.exe"')]


pids = [int(sys.argv[1])] if len(sys.argv) > 1 else game_pids()
if not pids:
    raise SystemExit('no game process')
# which object type number is "File": open one file here and look our own handle up
me = k.GetCurrentProcessId()
probe = k.CreateFileW(sys.executable, 0x80000000, 7, None, 3, 0, None)
entries, keep = all_handles()
ftype = None
for e in entries:
    if e.UniqueProcessId == me and e.HandleValue == probe:
        ftype = e.ObjectTypeIndex
        break
print('%s game pids %s; object type number of files: %s; %d handles in the system' % (time.strftime('%H:%M:%S'), pids, ftype, len(entries)))
for pid in pids:
    hp = k.OpenProcess(0x0040, False, pid)          # PROCESS_DUP_HANDLE
    if not hp:
        print('  cannot open process %d: error %d' % (pid, ctypes.get_last_error()))
        continue
    rows = []
    nfile = 0
    for e in entries:
        if e.UniqueProcessId != pid or e.ObjectTypeIndex != ftype:
            continue
        nfile += 1
        dup = wintypes.HANDLE()
        if not k.DuplicateHandle(hp, wintypes.HANDLE(e.HandleValue), k.GetCurrentProcess(), ctypes.byref(dup), 0, False, 2):
            continue
        try:
            if k.GetFileType(dup) != 1:             # FILE_TYPE_DISK
                continue
            b = ctypes.create_unicode_buffer(1024)
            if k.GetFinalPathNameByHandleW(dup, b, 1023, 0):
                rows.append((e.HandleValue, '%08x' % e.GrantedAccess, b.value[4:] if b.value.startswith('\\\\?\\') else b.value))
        finally:
            k.CloseHandle(dup)
    print('  pid %d: %d file-type handles, %d disk files / folders:' % (pid, nfile, len(rows)))
    for hv, acc, path in sorted(rows):
        print('    handle %5d access %s  %s' % (hv, acc, path))
    k.CloseHandle(hp)
