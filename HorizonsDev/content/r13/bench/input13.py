# -*- coding: utf-8 -*-
"""input13.py (= content\r12\bench\input12.py, results into content\r13\bench\runs; r13-bench 2026-12-06) <run> [--max SECONDS]        (r12-bench, 2026-12-01; the picture session, player's approval of 2026-12-01)

Guarded input into the bench's OWN game window, on request of the scenario (lines in bench\\out\\<run>\\bench.log):
  R12IN HOVER <x> <y> <hold s>   move the cursor to client point (x, y) of the game window, keep it there <hold> s
                                 (a tooltip needs the cursor to stay), then put the cursor back where it was
  R12IN GLIDE <x> <y> <hold s>   the same, but the pointer GLIDES in 16 small relative SendInput moves into the point
  R12IN KEY ALTCTRLH | ESC       press Alt+Ctrl+H (or Esc) once (SendInput, virtual key + scan code)
Guards before EVERY action (round 11's click11.py rules): the bench's game window exists (wincap.game_window: the
bench's own pid), it is the FOREGROUND window, and for the cursor the point lies over a window of the game process.
Nothing is sent otherwise ("SKIP ..."). No clicks. Results: content\\r12\\bench\\runs\\input_<run>.txt.  Ends when the
game process has gone (after it was seen) or after --max s.
"""
import ctypes, io, os, re, sys, time
from ctypes import wintypes

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'bench'))
import wincap  # noqa: E402

u = ctypes.windll.user32
u.GetForegroundWindow.restype = wintypes.HWND
u.WindowFromPoint.restype = wintypes.HWND
u.WindowFromPoint.argtypes = [wintypes.POINT]
u.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
u.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
u.MapVirtualKeyW.restype = wintypes.UINT


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD), ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD),
                ('dwExtraInfo', ctypes.c_size_t)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [('ki', KEYBDINPUT), ('mi', MOUSEINPUT), ('pad', ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _anonymous_ = ('u',)
    _fields_ = [('type', wintypes.DWORD), ('u', _U)]


def key(vk, up):
    i = INPUT()
    i.type = 1
    i.ki = KEYBDINPUT(vk, u.MapVirtualKeyW(vk, 0), 0x0002 if up else 0, 0, 0)
    return u.SendInput(1, ctypes.byref(i), ctypes.sizeof(INPUT))


def pid_of(h):
    p = wintypes.DWORD()
    u.GetWindowThreadProcessId(h, ctypes.byref(p))
    return p.value


def main():
    run = sys.argv[1]
    mx = float(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 1800
    log = os.path.join(HZ, 'bench', 'out', run, 'bench.log')
    out = os.path.join(HZ, 'content', 'r13', 'bench', 'runs', 'input_%s.txt' % run)
    f = io.open(out, 'a', encoding='ascii', errors='replace')

    def note(s):
        f.write(u'%s %s\n' % (time.strftime('%H:%M:%S'), s))
        f.flush()

    note('input12 start for %s' % run)
    t0 = time.time()
    pos = 0
    seen = False
    while time.time() - t0 < mx:
        time.sleep(0.2)
        g = wincap.game_window()
        if g:
            seen = True
        elif seen:
            time.sleep(5)
            if not wincap.game_window():
                note('game window gone - end')
                break
        if not os.path.isfile(log):
            continue
        with io.open(log, encoding='latin-1') as fh:
            fh.seek(pos)
            new = fh.read()
            pos = fh.tell()
        for line in new.splitlines():
            m = re.match(r'R12IN (HOVER|GLIDE) (\d+) (\d+) ([\d.]+)|R12IN (KEY) (ALTCTRLH|ESC)', line)
            if not m:
                continue
            g = wincap.game_window()
            if not g:
                note('SKIP %s: no bench game window' % line)
                continue
            if u.GetForegroundWindow() != g['hwnd']:
                note('SKIP %s: the game window is not the foreground window' % line)
                continue
            if m.group(1):
                pt = wintypes.POINT(int(m.group(2)), int(m.group(3)))
                u.ClientToScreen(g['hwnd'], ctypes.byref(pt))
                under = u.WindowFromPoint(pt)
                if not under or pid_of(under) != g['pid']:
                    note('SKIP %s: point not over the game window' % line)
                    continue
                old = wintypes.POINT()
                u.GetCursorPos(ctypes.byref(old))
                if m.group(1) == 'GLIDE':
                    # real movement (r12 re-test): start 80 px right of / 40 px below the target, then 16 small steps of
                    # SendInput relative moves (each a WM_MOUSEMOVE the game sees), each step checked to be over the game
                    sx, sy = pt.x + 80, pt.y + 40
                    u.SetCursorPos(sx, sy)
                    time.sleep(0.15)
                    for k in range(16):
                        cur = wintypes.POINT()
                        u.GetCursorPos(ctypes.byref(cur))
                        dx = int(round((pt.x - cur.x) / float(16 - k)))
                        dy = int(round((pt.y - cur.y) / float(16 - k)))
                        mi = INPUT()
                        mi.type = 0
                        mi.mi = MOUSEINPUT(dx, dy, 0, 0x0001, 0, 0)
                        u.SendInput(1, ctypes.byref(mi), ctypes.sizeof(INPUT))
                        time.sleep(0.04)
                    cur = wintypes.POINT()
                    u.GetCursorPos(ctypes.byref(cur))
                    note('glide ended at screen (%d,%d) for target (%d,%d)' % (cur.x, cur.y, pt.x, pt.y))
                    if abs(cur.x - pt.x) > 3 or abs(cur.y - pt.y) > 3:
                        u.SetCursorPos(pt.x, pt.y)
                        note('glide off by more than 3 px (pointer acceleration) - last step by SetCursorPos')
                else:
                    u.SetCursorPos(pt.x, pt.y)
                    time.sleep(0.1)
                    u.SetCursorPos(pt.x + 1, pt.y)      # a second move so that the game sees the cursor arrive
                hold = float(m.group(4))
                note('OK hover client (%s,%s) screen (%d,%d) for %.1f s' % (m.group(2), m.group(3), pt.x, pt.y, hold))
                time.sleep(hold)
                u.SetCursorPos(old.x, old.y)
                note('cursor put back to (%d,%d)' % (old.x, old.y))
            elif m.group(6) == 'ESC':
                n = key(0x1B, False)
                time.sleep(0.08)
                n += key(0x1B, True)
                note('OK key Esc sent (%d inputs) to the foreground game window' % n)
            else:
                n = key(0x12, False) + key(0x11, False) + key(0x48, False)
                time.sleep(0.08)
                n += key(0x48, True) + key(0x11, True) + key(0x12, True)
                note('OK key Alt+Ctrl+H sent (%d inputs) to the foreground game window' % n)
    note('input12 end')
    f.close()


if __name__ == '__main__':
    main()
