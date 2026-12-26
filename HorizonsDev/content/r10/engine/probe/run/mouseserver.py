# -*- coding: utf-8 -*-
"""Mouse requests of a bench scenario, sent ONLY to the bench's own game window (r10-bench, 2026-11-16).

    python mouseserver.py <bench run outdir> <seconds>

The scenario (probe_gfx_v2.py, mouse()) writes <outdir>\\mouse\\NNN.req with one line:
    move <fx> <fy>      put the pointer at that point of the game window's client area (fractions 0..1)
    lclick <fx> <fy>    pointer there, then a left click
    rclick <fx> <fy>    pointer there, then a right click
and waits for NNN.res ("OK ..." or "SKIP <why>").

Guards before EVERY action (memory mouse-input-allowed: only the bench's game window, no input to any other window):
  * the game window exists (wincap.game_window: the visible top-level window of Civ4BeyondSword.exe);
  * it is the FOREGROUND window;
  * the target point lies inside its client area and WindowFromPoint(target) belongs to the game process.
If any guard fails the request is answered SKIP and nothing is sent.  No keys are ever sent.
"""
import ctypes, os, sys, time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))), 'bench')
sys.path.insert(0, BENCH)
import wincap  # noqa: E402

user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wintypes.HWND
user32.WindowFromPoint.restype = wintypes.HWND
user32.WindowFromPoint.argtypes = [wintypes.POINT]
user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]

INPUT_MOUSE = 0
MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP = 0x0002, 0x0004
MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP = 0x0008, 0x0010


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [('mi', MOUSEINPUT), ('pad', ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _anonymous_ = ('u',)
    _fields_ = [('type', wintypes.DWORD), ('u', _U)]


def send_flags(flags):
    inp = INPUT()
    inp.type = INPUT_MOUSE
    inp.mi = MOUSEINPUT(0, 0, 0, flags, 0, 0)
    return user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def pid_of(hwnd):
    p = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
    return p.value


def act(line):
    parts = line.split()
    if len(parts) != 3 or parts[0] not in ('move', 'lclick', 'rclick'):
        return 'SKIP bad request %r' % line
    kind, fx, fy = parts[0], float(parts[1]), float(parts[2])
    if not (0.0 <= fx <= 1.0 and 0.0 <= fy <= 1.0):
        return 'SKIP point outside 0..1'
    g = wincap.game_window()
    if not g:
        return 'SKIP no game window'
    hwnd = g['hwnd']
    if user32.GetForegroundWindow() != hwnd:
        return 'SKIP the game window is not the foreground window'
    cw, ch = g['client']
    pt = wintypes.POINT(int(fx * (cw - 1)), int(fy * (ch - 1)))
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    under = user32.WindowFromPoint(pt)
    if not under or pid_of(under) != g['pid']:
        return 'SKIP the point (%d,%d) is not over the game window' % (pt.x, pt.y)
    user32.SetCursorPos(pt.x, pt.y)
    time.sleep(0.15)
    if user32.GetForegroundWindow() != hwnd:
        return 'SKIP foreground changed before the click'
    sent = 0
    if kind == 'lclick':
        sent = send_flags(MOUSEEVENTF_LEFTDOWN)
        time.sleep(0.08)
        sent += send_flags(MOUSEEVENTF_LEFTUP)
    elif kind == 'rclick':
        sent = send_flags(MOUSEEVENTF_RIGHTDOWN)
        time.sleep(0.08)
        sent += send_flags(MOUSEEVENTF_RIGHTUP)
    return 'OK %s client (%d,%d) of %dx%d screen (%d,%d) inputs %d' % (kind, int(fx * (cw - 1)), int(fy * (ch - 1)), cw, ch, pt.x, pt.y, sent)


def main():
    outdir, secs = sys.argv[1], float(sys.argv[2])
    d = os.path.join(outdir, 'mouse')
    os.makedirs(d, exist_ok=True)
    t_end = time.time() + secs
    log = open(os.path.join(d, 'mouse.log'), 'a')
    while time.time() < t_end:
        for f in sorted(os.listdir(d)):
            if not f.endswith('.req'):
                continue
            p = os.path.join(d, f)
            try:
                line = open(p).read().strip()
            except OSError:
                continue
            try:
                res = act(line)
            except Exception as e:  # never let a bad request stop the server
                res = 'SKIP error %s' % e
            open(p[:-4] + '.res', 'w').write(res + '\n')
            os.remove(p)
            log.write('%s %s -> %s\n' % (time.strftime('%H:%M:%S'), line, res))
            log.flush()
        time.sleep(0.2)


if __name__ == '__main__':
    main()
