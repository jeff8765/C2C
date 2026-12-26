# -*- coding: utf-8 -*-
"""click11.py lclick|move <fx> <fy>       (r11-bench, 2026-11-29; from r10's content\\r10\\engine\\probe\\run\\mouseserver.py)

ONE guarded mouse action into the bench's OWN game window (coordinator's ruling for B6: the recalculation question).
(fx, fy) = fractions 0..1 of the game window's client area.  Guards before the action: the bench's game window exists
(wincap.game_window(): the bench's own pid), it is the FOREGROUND window, the point lies in its client area and the
window under the point (WindowFromPoint) belongs to the game process; the guards are checked again right before the
click.  The cursor position is saved first and put back afterwards.  No keys are ever sent.
"""
import ctypes, os, sys, time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import wincap  # noqa: E402

user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wintypes.HWND
user32.WindowFromPoint.restype = wintypes.HWND
user32.WindowFromPoint.argtypes = [wintypes.POINT]
user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [('mi', MOUSEINPUT), ('pad', ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _anonymous_ = ('u',)
    _fields_ = [('type', wintypes.DWORD), ('u', _U)]


def send(flags):
    inp = INPUT()
    inp.type = 0
    inp.mi = MOUSEINPUT(0, 0, 0, flags, 0, 0)
    return user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def pid_of(h):
    p = wintypes.DWORD()
    user32.GetWindowThreadProcessId(h, ctypes.byref(p))
    return p.value


def guard(g, pt):
    if user32.GetForegroundWindow() != g['hwnd']:
        return 'the game window is not the foreground window'
    under = user32.WindowFromPoint(pt)
    if not under or pid_of(under) != g['pid']:
        return 'the point (%d,%d) is not over the bench game window' % (pt.x, pt.y)
    return None


def main():
    kind, fx, fy = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    if kind not in ('lclick', 'move') or not (0 <= fx <= 1 and 0 <= fy <= 1):
        raise SystemExit('SKIP bad request')
    g = wincap.game_window()
    if not g:
        raise SystemExit('SKIP no bench game window')
    cw, ch = g['client']
    pt = wintypes.POINT(int(fx * (cw - 1)), int(fy * (ch - 1)))
    user32.ClientToScreen(g['hwnd'], ctypes.byref(pt))
    why = guard(g, pt)
    if why:
        raise SystemExit('SKIP ' + why)
    old = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(old))
    user32.SetCursorPos(pt.x, pt.y)
    time.sleep(0.2)
    why = guard(g, pt)
    sent = 0
    if why:
        res = 'SKIP (after the move) ' + why
    else:
        if kind == 'lclick':
            sent = send(0x0002)
            time.sleep(0.08)
            sent += send(0x0004)
        res = 'OK %s client (%d,%d) of %dx%d, screen (%d,%d), inputs %d' % (kind, int(fx * (cw - 1)), int(fy * (ch - 1)), cw, ch, pt.x, pt.y, sent)
    time.sleep(0.3)
    user32.SetCursorPos(old.x, old.y)
    print(res + '; cursor put back to (%d,%d)' % (old.x, old.y))


if __name__ == '__main__':
    main()
