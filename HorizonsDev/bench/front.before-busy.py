# -*- coding: utf-8 -*-
"""Bring the game window to the front for a picture run, and give the foreground back afterwards (bench.py ctl:front=1).

Civ4 renders nothing while another program has the foreground (SHOTS.md, runs r6pic_fix3/4, 2026-11-13).  This does
the least that makes the game the foreground window:
  1. remember the window that is in front now (only its CLASS name is ever printed - titles can hold private page
     names);
  2. the one-pixel pointer nudge from wake_display.py (movement only), so that this process sent the last input and
     Windows lets it set the foreground;
  3. SetForegroundWindow(game) and a check with GetForegroundWindow.
It never clicks, presses keys, minimises, closes or moves another window.  If step 3 does not work, it reports that and
does nothing more.  give_back(prev) makes the remembered window the foreground again if it still exists.

ONLY with the user's permission for that run (taking the foreground from a program someone may be using).
"""
import ctypes, time
from ctypes import wintypes

user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.IsWindow.argtypes = [wintypes.HWND]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]


def class_name(hwnd):
    if not hwnd:
        return '(none)'
    b = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, b, 256)
    return b.value or '(no class)'


def foreground():
    return user32.GetForegroundWindow()


def bring(game_hwnd):
    """Returns (previous foreground hwnd or None, its class name, ok, message)."""
    import wake_display
    prev = foreground()
    prev_cls = class_name(prev)
    if prev == game_hwnd:
        return None, prev_cls, True, 'the game is already the foreground window'
    sent = wake_display.nudge()
    r = user32.SetForegroundWindow(game_hwnd)
    time.sleep(0.5)
    now = foreground()
    ok = bool(now) and now == game_hwnd
    msg = 'in front before: class %s; nudge accepted %d of 2; SetForegroundWindow returned %d; game in front now: %s' % (
        prev_cls, sent, r, ok)
    if not ok:
        msg += ' (in front now: class %s) - NOT escalated' % class_name(now)
    return prev, prev_cls, ok, msg


def give_back(prev):
    """Make prev the foreground window again if it still exists.  Returns a message."""
    if not prev:
        return 'foreground: nothing to give back'
    if not user32.IsWindow(prev):
        return 'foreground: the window that was in front (class %s) no longer exists' % class_name(prev)
    if foreground() == prev:
        return 'foreground: already back with class %s' % class_name(prev)
    import wake_display
    wake_display.nudge()
    user32.SetForegroundWindow(prev)
    time.sleep(0.3)
    return 'foreground given back to class %s: %s' % (class_name(prev), foreground() == prev)
