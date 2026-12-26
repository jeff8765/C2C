# -*- coding: utf-8 -*-
"""Is the console session locked, is a display attached and awake?  (Read-only; no input, wakes nothing.)

    python deskstate.py

Pictures of the game (SHOTS.md) need a session whose desktop is drawn: in a LOCKED session the game stops drawing
frames (its window keeps the last frame it drew before the lock - e.g. the loading screen)."""
import ctypes, subprocess
from ctypes import wintypes


def session_lock_state():
    """'locked' / 'unlocked' / 'unknown' for the session of this process (WTSSessionInfoEx.SessionFlags)."""
    wts = ctypes.windll.wtsapi32
    kernel32 = ctypes.windll.kernel32
    sid = wintypes.DWORD()
    kernel32.ProcessIdToSessionId(kernel32.GetCurrentProcessId(), ctypes.byref(sid))
    buf = ctypes.c_void_p()
    n = wintypes.DWORD()
    WTSSessionInfoEx = 25
    if not wts.WTSQuerySessionInformationW(None, sid.value, WTSSessionInfoEx, ctypes.byref(buf), ctypes.byref(n)):
        return 'unknown (WTSQuerySessionInformation failed)', sid.value
    try:
        # WTSINFOEXW: DWORD Level; then the union WTSINFOEX_LEVEL_W, which is 8-byte aligned (WTSINFOEX_LEVEL1_W holds
        # LARGE_INTEGERs): offset 8 SessionId, 12 SessionState (0 = WTSActive), 16 SessionFlags.
        # (Fixed 2026-11-13: offset 12 was read before - SessionState, 0 for any active session -> "locked" always.)
        level = ctypes.c_uint32.from_address(buf.value).value
        sstate = ctypes.c_int32.from_address(buf.value + 12).value
        flags = ctypes.c_int32.from_address(buf.value + 16).value
    finally:
        wts.WTSFreeMemory(buf)
    # note: on Windows 7 / Server 2008 R2 the meaning of the two values is swapped; this PC runs Windows 11
    return {0: 'locked', 1: 'unlocked'}.get(flags, 'unknown (%d)' % flags), sid.value, sstate


def state():
    u = ctypes.windll.user32
    lock, sid, sstate = session_lock_state()
    h = u.OpenInputDesktop(0, False, 0x0001)
    name = ''
    if h:
        buf = ctypes.create_unicode_buffer(256)
        n = wintypes.DWORD()
        u.GetUserObjectInformationW(h, 2, buf, 512, ctypes.byref(n))
        name = buf.value
        u.CloseDesktop(h)
    # "unlocked" only when the flags say so AND the input desktop is the user's (not Winlogon / the lock screen)
    if lock == 'unlocked' and name != 'Default':
        lock = 'locked? (flags say unlocked, input desktop %r)' % (name or '(not accessible)')
    logonui = 'LogonUI.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq LogonUI.exe'],
                                              capture_output=True, text=True).stdout
    return {'session': sid, 'session_state': sstate, 'lock': lock, 'input_desktop': name or '(not accessible)',
            'logonui_running': logonui, 'monitors': u.GetSystemMetrics(80)}


if __name__ == '__main__':
    for k, v in state().items():
        print('%-16s %s' % (k, v))
