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
NEVER while somebody plays or watches something (2026-12-23: a picture run was started while Minecraft was being played): bring()
asks player_busy() first and then fails, which ends the run cleanly.  While a file chooser or a question of Windows is in front and
somebody is at the PC (question_open(), 2026-12-24 / 25) bench.py waits up to a quarter of an hour and touches nothing.  A chain waits for a quiet moment before it starts with
    python front.py wait [hours, default 6]        exit code 0 = nobody is busy, 1 = still busy after that time
    python front.py busy                           says whether somebody is busy now, and why
"""
import ctypes, os, sys, threading, time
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


class _LastInput(ctypes.Structure):
    _fields_ = [('size', wintypes.UINT), ('tick', wintypes.DWORD)]


def idle_seconds():
    """Seconds since the last key or mouse input of this Windows session."""
    li = _LastInput(ctypes.sizeof(_LastInput), 0)
    user32.GetLastInputInfo(ctypes.byref(li))
    return ((ctypes.windll.kernel32.GetTickCount() - li.tick) & 0xFFFFFFFF) / 1000.0


def exe_name(hwnd):
    """File name of the program a window belongs to, lower case ('' = cannot tell)."""
    k = ctypes.windll.kernel32
    k.OpenProcess.restype = wintypes.HANDLE
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(wintypes.HWND(hwnd), ctypes.byref(pid))
    h = k.OpenProcess(0x1000, False, pid.value)                    # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ''
    b, n = ctypes.create_unicode_buffer(1024), wintypes.DWORD(1024)
    ok = k.QueryFullProcessImageNameW(wintypes.HANDLE(h), 0, b, ctypes.byref(n))
    k.CloseHandle(wintypes.HANDLE(h))
    return os.path.basename(b.value).lower() if ok else ''


def gamepads():
    """Number of game controllers that are switched on (their input does not count as keyboard or mouse input)."""
    try:
        x, b = ctypes.windll.LoadLibrary('xinput1_4.dll'), ctypes.create_string_buffer(16)
        return sum(1 for i in range(4) if x.XInputGetState(i, b) == 0)
    except OSError:
        return 0


GAMES = ('minecraft', 'javaw')                                     # also when they are played in a window
SCREEN = {2: 'a program fills the screen', 3: 'a full-screen Direct3D program', 4: 'presentation mode', 7: 'a full-screen app'}


def player_busy(idle=1200):
    """'' when a window may come to the front, else the reason why not: the program in front fills the screen or is a game, and somebody
    used the keyboard or mouse within the last <idle> seconds or a game controller is on.  Program names only, never a title."""
    fg, pads = foreground(), gamepads()
    if not fg or (idle_seconds() > idle and not pads):
        return ''
    exe = exe_name(fg)
    if exe in ('civ4beyondsword.exe', 'explorer.exe', 'lockapp.exe'):
        return ''
    q = ctypes.c_int(0)
    ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(q))
    why = SCREEN.get(q.value) or (exe.startswith(GAMES) and 'a game in a window') or ''
    return why and '%s (%s, last input %d s ago, %d game controller(s) on)' % (why, exe or 'unknown program', idle_seconds(), pads)


DIALOGS = ('Shell_SystemDialog', '#32770')


def dialog_in_front():
    """The user is choosing a file or answering a question of Windows or of a program: nothing comes to the front past that."""
    return class_name(foreground()) in DIALOGS


_person = {}


def _watch():
    p, w = wintypes.POINT(), _person
    while True:
        time.sleep(1.0)
        user32.GetCursorPos(ctypes.byref(p))
        tick = ctypes.windll.kernel32.GetTickCount() - int(1000 * idle_seconds())
        w['row'] = w['row'] + 1 if abs(tick - w['tick']) > 60 else 0
        if abs(p.x - w['x']) + abs(p.y - w['y']) > 3 or w['row'] >= 3:
            w['seen'] = time.time()
        w['x'], w['y'], w['tick'] = p.x, p.y, tick


def person_seconds():
    """Seconds since a PERSON was seen at mouse or keyboard: the pointer went more than 3 pixels, or input came in three seconds running.  The time of
    the last input alone does not tell (2026-12-25: single events every 2 to 50 seconds, the pointer never moved, and a question of
    Windows stood open for an hour).  The watch starts with the first call; until it has seen something, that call counts as the time."""
    if not _person:
        _person.update(seen=time.time(), x=0, y=0, tick=0, row=0)
        p = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(p))
        _person.update(x=p.x, y=p.y, tick=ctypes.windll.kernel32.GetTickCount() - int(1000 * idle_seconds()))
        threading.Thread(target=_watch, daemon=True).start()
    return time.time() - _person['seen']


def question_open(quiet=300):
    """A dialog is in front and somebody was at the PC within the last <quiet> seconds"""
    return person_seconds() < quiet and dialog_in_front()


def screen_blocked():
    """A question of Windows itself (firewall, 2026-12-25: PickerHost FirewallNotificationDialogServer) dims the whole screen and lets no window past until it
    is answered.  Answering it is up to the user: never click it, never close it."""
    return class_name(foreground()) == 'Shell_SystemDialog'


def bring(game_hwnd):
    """Returns (previous foreground hwnd or None, its class name, ok, message)."""
    import wake_display
    prev = foreground()
    prev_cls = class_name(prev)
    if prev == game_hwnd:
        return None, prev_cls, True, 'the game is already the foreground window'
    busy = player_busy()
    if busy:
        return prev, prev_cls, False, 'NOT brought to the front, the player is busy: ' + busy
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


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'busy':
        print(player_busy() or 'nobody is busy (last input %d s ago)' % idle_seconds())
    elif cmd == 'wait':
        end, quiet, said = time.time() + 3600 * float(sys.argv[2] if len(sys.argv) > 2 else 6), 0, False
        while quiet < 3 and time.time() < end:                     # three looks in a row, half a minute apart
            b = player_busy() or (screen_blocked() and 'a question of Windows blocks the screen, the user has to answer it') or (
                question_open() and 'a dialog is open')
            if b and not said:
                print(time.strftime('%H:%M'), 'waiting:', b, flush=True)
                said = True
            quiet = 0 if b else quiet + 1
            time.sleep(30)
        print(time.strftime('%H:%M'), 'nobody is busy' if quiet >= 3 else 'still busy', flush=True)
        sys.exit(0 if quiet >= 3 else 1)
    else:
        print(__doc__)
