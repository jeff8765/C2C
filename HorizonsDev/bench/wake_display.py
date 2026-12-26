# -*- coding: utf-8 -*-
"""Wake the display with a one-pixel mouse movement and keep it on for a while.

    python wake_display.py            wake only (move the pointer 1 pixel right and back)
    python wake_display.py --hold 300 wake, then keep the display on for 300 s (this process must stay alive)

Why: Civ4 draws nothing while the display is asleep (PrintWindow returns pure white), and this PC turns the display
off after 15 minutes without input.  Picture runs (SHOTS.md) therefore start this in the background with --hold a
little longer than the run.  It changes no setting: the pointer ends where it started, nothing is clicked, and the
"keep the display on" request ends with the process.

The user allowed this on 2026-11-13 ("You can send mouse input whenever you need").  It sends mouse MOVEMENT only -
no buttons, no keys.  It cannot unlock a locked session (deskstate.py tells you which case you are in).
"""
import ctypes, sys, time
from ctypes import wintypes

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

INPUT_MOUSE = 0
MOUSEEVENTF_MOVE = 0x0001
ES_SYSTEM_REQUIRED = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002
ES_CONTINUOUS = 0x80000000


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_void_p)]


class _U(ctypes.Union):
    _fields_ = [('mi', MOUSEINPUT), ('pad', ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _anonymous_ = ('u',)
    _fields_ = [('type', wintypes.DWORD), ('u', _U)]


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [('cbSize', wintypes.UINT), ('dwTime', wintypes.DWORD)]


def idle_seconds():
    li = LASTINPUTINFO()
    li.cbSize = ctypes.sizeof(li)
    user32.GetLastInputInfo(ctypes.byref(li))
    return ((kernel32.GetTickCount() - li.dwTime) & 0xFFFFFFFF) / 1000.0


def nudge():
    """Move the pointer 1 pixel right and 1 pixel back.  Returns the number of input events the system accepted."""
    sent = 0
    for dx in (1, -1):
        inp = INPUT()
        inp.type = INPUT_MOUSE
        inp.mi = MOUSEINPUT(dx, 0, 0, MOUSEEVENTF_MOVE, 0, None)
        sent += user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        time.sleep(0.05)
    return sent


def main():
    hold = 0
    args = sys.argv[1:]
    if '--hold' in args:
        hold = int(args[args.index('--hold') + 1])
    before = idle_seconds()
    sent = nudge()
    time.sleep(0.3)
    after = idle_seconds()
    print('idle before %.0f s; input events accepted %d of 2; idle after %.1f s' % (before, sent, after))
    sys.stdout.flush()
    if sent != 2 or after > 5:
        print('WARNING: the movement was not accepted (locked session, or input blocked) - the display may still be off')
        sys.stdout.flush()
    if hold > 0:
        kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_DISPLAY_REQUIRED | ES_SYSTEM_REQUIRED)
        print('keeping the display on for %d s' % hold)
        sys.stdout.flush()
        end = time.time() + hold
        try:
            while time.time() < end:
                time.sleep(5)
        finally:
            kernel32.SetThreadExecutionState(ES_CONTINUOUS)
            print('released')


if __name__ == '__main__':
    main()
