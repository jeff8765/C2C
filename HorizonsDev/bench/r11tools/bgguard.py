# -*- coding: utf-8 -*-
"""bgguard.py <run name> [--max SECONDS]       (r11-bench, 2026-11-29; coordinator's binding rule for phase B)

Keeps the bench's OWN game window out of the way of whoever uses the PC, for every run except the B6 picture session:
  * the foreground window at the start is remembered (later: the last foreground window that is not the game's);
  * once the bench's game process (bench.running(): the pid bench.py recorded at the launch) has visible top-level
    windows, every one of them is put at the BOTTOM of the z-order without activating it
    (SetWindowPos HWND_BOTTOM, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE) - never minimised (a minimised Civ4 may stop its
    loop), and the foreground is given back to the remembered window (front.give_back: the one-pixel pointer nudge so
    that Windows accepts SetForegroundWindow, then SetForegroundWindow);
  * repeated every second while the game runs, whenever the game has taken the foreground again.
Nothing else: no clicks, no keys, no other window touched.  Only CLASS names are logged (titles can hold private
text): runs\\bg_<run>.txt - the foreground class before the launch, every time the game had the foreground and was sent
back, and the foreground class at the end.
"""
import ctypes, os, sys, time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
import bench  # noqa: E402
sys.path.insert(0, HERE)
import ownpid  # noqa: E402  (read-only: bench.running() writes state.json and raced with bench.py)
import front  # noqa: E402

u = ctypes.windll.user32
u.GetForegroundWindow.restype = wintypes.HWND
u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
u.IsWindowVisible.argtypes = [wintypes.HWND]
u.IsWindow.argtypes = [wintypes.HWND]
EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
u.EnumWindows.argtypes = [EnumProc, wintypes.LPARAM]
HWND_BOTTOM = wintypes.HWND(1)
FLAGS = 0x0002 | 0x0001 | 0x0010      # SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE


def pid_of(h):
    p = wintypes.DWORD()
    u.GetWindowThreadProcessId(h, ctypes.byref(p))
    return p.value


def game_windows(pid):
    out = []

    def cb(h, l):
        if u.IsWindowVisible(h) and pid_of(h) == pid:
            out.append(h)
        return True
    u.EnumWindows(EnumProc(cb), 0)
    return out


def main():
    a = sys.argv[1:]
    name = a[0]
    mx = float(a[a.index('--max') + 1]) if '--max' in a else 7200
    os.makedirs(os.path.join(HERE, 'runs'), exist_ok=True)
    f = open(os.path.join(HERE, 'runs', 'bg_%s.txt' % name), 'w')
    w = lambda s: (f.write('%s %s\n' % (time.strftime('%H:%M:%S'), s)), f.flush())
    prev = u.GetForegroundWindow()
    w('start: foreground class %s' % front.class_name(prev))
    t0 = time.time()
    pid = None
    seen = False
    known = []
    n_back = 0
    n_bottom = 0
    while time.time() - t0 < mx:
        if pid is None:
            own = ownpid.own_pid()
            if own:
                pid = own
                w('game pid %d' % pid)
        fg = u.GetForegroundWindow()
        if pid is not None:
            if bench.proc_ctime(pid) is None:
                w('game process ended')
                break
            ws = game_windows(pid)
            new = [h for h in ws if h not in known]
            if new:
                seen = True
                for h in new:
                    known.append(h)
                    u.SetWindowPos(h, HWND_BOTTOM, 0, 0, 0, 0, FLAGS)
                n_bottom += 1
                w('new game window(s) (%d, classes %s): put at the bottom; foreground class now %s' % (
                    len(new), ','.join(sorted(set(front.class_name(h) for h in new))), front.class_name(u.GetForegroundWindow())))
            if fg and pid_of(fg) == pid:
                for h in ws:
                    u.SetWindowPos(h, HWND_BOTTOM, 0, 0, 0, 0, FLAGS)
                msg = front.give_back(prev) if prev and u.IsWindow(prev) and pid_of(prev) != pid else 'no window to give the foreground back to'
                n_back += 1
                if n_back <= 30 or n_back % 50 == 0:
                    w('the game had the foreground (class %s): sent to the bottom; %s' % (front.class_name(fg), msg))
        if fg and (pid is None or pid_of(fg) != pid) and fg != prev:
            prev = fg       # the player moved on to another window: that one gets the foreground back from now on
        time.sleep(1.0)
    w('end: foreground class %s; the game had the foreground %d times; bottom on appearance %d' % (
        front.class_name(u.GetForegroundWindow()), n_back, n_bottom))
    f.close()


if __name__ == '__main__':
    main()
