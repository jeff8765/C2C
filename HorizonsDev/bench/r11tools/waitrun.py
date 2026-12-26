# Foreground wait for a bench run that was started in the background (round 7, bench owner; copied for round 8).
#   python waitrun.py <run name> [--max SECONDS] [--tail N] [--show REGEX] [--no-cleanup]
# Ends when the driver (ab.py / bench.py run) has printed its final report, when the game shows a dialog box (a
# C++ runtime error, an "XML Error" or "Unreadable Save Game" box: nobody is there to click it), or after --max s.
# On a dialog box: its text and the files the game has open are printed, then (unless --no-cleanup) the driver is
# stopped and "bench.py finish" is run, as the bench rules ask after an interrupted run.
# Only windows of the game's own process are read (class and text of its dialog boxes); no input is sent anywhere.
import ctypes, io, os, re, subprocess, sys, time
from ctypes import wintypes

SP = os.path.dirname(os.path.abspath(__file__))
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
u = ctypes.WinDLL('user32', use_last_error=True)
k = ctypes.WinDLL('kernel32', use_last_error=True)
k.OpenProcess.restype = wintypes.HANDLE
k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k.CloseHandle.argtypes = [wintypes.HANDLE]
k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
u.EnumWindows.argtypes = [EnumProc, wintypes.LPARAM]
u.EnumChildWindows.argtypes = [wintypes.HWND, EnumProc, wintypes.LPARAM]
u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
u.GetWindowTextLengthW.argtypes = [wintypes.HWND]
u.IsWindowVisible.argtypes = [wintypes.HWND]
u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]


def _cls(h):
    b = ctypes.create_unicode_buffer(200)
    u.GetClassNameW(h, b, 199)
    return b.value


def _text(h):
    n = u.GetWindowTextLengthW(h)
    b = ctypes.create_unicode_buffer(n + 2)
    u.GetWindowTextW(h, b, n + 1)
    return b.value


def _exe(pid):
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return ''
    b = ctypes.create_unicode_buffer(1024)
    n = wintypes.DWORD(1023)
    ok = k.QueryFullProcessImageNameW(h, 0, b, ctypes.byref(n))
    k.CloseHandle(h)
    return b.value if ok else ''


def game_dialogs():
    """[(title, [texts of its controls])] of the visible message boxes that belong to a Civ4BeyondSword.exe process:
    dialog windows WITH a button.  The game's own loading box ("[Caveman2Cosmos] Init ...", title "Civ IV: Beyond The
    Sword") is a dialog window too, but has no button - it is not an error (2026-11-14: taken for one once)."""
    out = []

    def top(h, l):
        if u.IsWindowVisible(h) and _cls(h) == '#32770':
            pid = wintypes.DWORD()
            u.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if _exe(pid.value).lower().endswith('civ4beyondsword.exe'):
                texts = []
                buttons = []

                def child(c, l2):
                    texts.append(_text(c))
                    if _cls(c).lower() == 'button':
                        buttons.append(_text(c))
                    return True
                u.EnumChildWindows(h, EnumProc(child), 0)
                if buttons and not [t for t in texts if t.startswith('[Caveman2Cosmos] Init')]:
                    out.append((_text(h), [t for t in texts if t]))
        return True
    u.EnumWindows(EnumProc(top), 0)
    return out


def ps(cmd):
    return subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True, text=True).stdout


def game_procs():
    return ps("Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue | ForEach-Object { '{0} started {1:HH:mm:ss} cpu {2:n0} s {3}' -f $_.Id, $_.StartTime, $_.CPU, $_.PriorityClass }").strip()


def cut(s, n=330):
    return s if len(s) <= n else s[:n] + ' ...'


def main():
    a = sys.argv[1:]
    name = a[0]
    opt = lambda key, d: a[a.index(key) + 1] if key in a else d
    mx = int(opt('--max', 500))
    tail = int(opt('--tail', 40))
    show = re.compile(opt('--show', r'^(R11|G\d|R9|R7 SUMMARY|R7 per|HOOKERROR|FATAL|DONE|START|SCENARIO|LOADED|KILLHUMAN|AUTOPLAY|P 0 |SUMMARY|SHOT|LOADFILE|SAVETEST|T \d)'))
    out = os.path.join(SP, 'runs', name + '.out')
    log = os.path.join(HZ, 'bench', 'out', name, 'bench.log')
    t0 = time.time()
    state = 'still running'
    dialogs = []
    while time.time() - t0 < mx:
        if os.path.isfile(out):
            txt = io.open(out, encoding='utf-16' if open(out, 'rb').read(2) in (b'\xff\xfe', b'\xfe\xff') else 'latin-1', errors='replace').read()
            if re.search(r'saves checked|Traceback|no such save|was not finished|already running', txt):
                state = 'driver finished'
                break
        dialogs = game_dialogs()
        if dialogs:
            state = 'GAME DIALOG BOX'
            break
        time.sleep(3)
    print('%s: %s after %.0f s (%s)' % (name, state, time.time() - t0, time.strftime('%H:%M:%S')))
    if dialogs:
        for title, texts in dialogs:
            print('  dialog %r: %s' % (title, cut(' | '.join(t.replace('\r', '').replace('\n', ' / ') for t in texts), 900)))
        r = subprocess.run([sys.executable, os.path.join(SP, 'handles.py')], capture_output=True, text=True)
        hl = [l for l in r.stdout.splitlines() if 'Caveman2Cosmos' in l or 'My Games' in l or 'pid' in l]
        print('  files the game holds open (%d lines, mod / My Games only):' % len(hl))
        for l in hl[:45]:
            print('   ' + cut(l.strip(), 260))
        if '--no-cleanup' not in a:
            # only the driver of THIS run: "ab.py <name> ..." or "bench.py run <name> ..."
            pat = r'(?<![\w.])ab\.py\s+%s\b|(?<![\w.])bench\.py\s+run\s+%s\b' % (re.escape(name), re.escape(name))
            ids = ps("Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and $_.CommandLine -match '%s' } | ForEach-Object { $_.ProcessId }" % pat).split()
            for pid in ids:
                subprocess.run(['taskkill', '/PID', pid, '/F'], capture_output=True)
            print('  driver processes stopped: %s; running bench.py finish ...' % (ids or 'none found'))
            r = subprocess.run([sys.executable, os.path.join(HZ, 'bench', 'bench.py'), 'finish'], capture_output=True, text=True)
            for l in (r.stdout + r.stderr).splitlines():
                if not l.startswith('state'):
                    print('   ' + cut(l))
    if os.path.isfile(out):
        raw = open(out, 'rb').read()
        txt = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'latin-1', errors='replace')
        lines = [l for l in txt.splitlines() if l.strip()]
        print('--- driver output (last lines of %d)' % len(lines))
        for l in lines[-14:]:
            print('  ' + cut(l))
    if os.path.isfile(log):
        lines = io.open(log, encoding='latin-1').read().splitlines()
        m = [l for l in lines if show.search(l)]
        print('--- bench.log: %d lines, %d matching (last %d shown)' % (len(lines), len(m), min(tail, len(m))))
        for l in m[-tail:]:
            print(cut(l, 600))
    else:
        print('--- no bench.log yet')
    mw = os.path.join(SP, 'runs', 'mem_%s.txt' % name)
    if os.path.isfile(mw):
        ml = io.open(mw, encoding='latin-1').read().splitlines()
        sm = [l for l in ml if l.startswith('SUMMARY')]
        print('--- memwatch11: ' + (('\n'.join(sm)) if sm else ('(running) ' + (ml[-1] if ml else ''))))
    if state == 'still running':
        for p in (os.path.expanduser(r'~\OneDrive\Documents\My Games\Beyond the Sword\Logs\init.log'),
                  os.path.expanduser(r'~\Documents\My Games\Beyond the Sword\Logs\init.log')):
            if os.path.isfile(p):
                ls = io.open(p, encoding='latin-1').read().splitlines()
                print('--- live init.log (written %s): %s' % (time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))), cut(ls[-1] if ls else '')))
                break
        print('--- game processes: ' + (game_procs() or 'none'))
    st = os.path.join(HZ, 'bench', 'state.json')
    print('--- bench state: ' + open(st).read().replace('\n', ' '))
    sys.exit(3 if dialogs else 0)


if __name__ == '__main__':
    main()
