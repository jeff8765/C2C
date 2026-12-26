# -*- coding: utf-8 -*-
"""Unattended test / benchmark driver for Caveman2Cosmos.

    python bench.py run <name> [turns=N] [timeout=SECONDS] [load=<save file>] [ini key=value ...] [ctl:key=value ...]
    python bench.py status
    python bench.py finish        stop the bench's OWN game and put the player's settings back (also the emergency "undo");
                                  a game the bench did not launch is reported and left alone (2026-11-17)
    python bench.py idle [wait=N] [max=M]   seconds since the last keyboard / mouse input (optionally wait for N s of it)
    python bench.py steamstop     close the Steam client if a test run had to start it

Every run opens the game in a small window and loads a processor core and the graphics card, and timings taken
while the PC does other work are not comparable.  "idle" cannot tell a person from a program: on this PC input also
comes from automation, from Steam starting up and from display mode switches.  If it matters whether somebody is at
the PC, ask.

How a run works
  1. The player's CivilizationIV.ini, profile and engine autosaves are copied to bench\\backup (first time only for the
     ini / profile) and a manifest of every file under "My Games\\Beyond the Sword\\Saves" is written.
  2. A temporary ini is written (windowed 1024x768, no sound, logging on, engine autosaves off, fixed random seeds,
     autorun = all-AI game started straight from the [GAME] section) and bench\\control.txt is created.  The in-game
     hook Assets\\Python\\Horizons\\HorizonsBench.py only wakes up when that file exists.
  3. The game is started the normal way (through Steam).  NEVER with /ALTROOT: that makes the game MOVE the player's
     whole My Games folder into the alternate root.
  4. When the hook reports DONE (or on timeout) the game is closed, the ini / profile are restored byte for byte, the
     Saves manifest is compared (new files are moved to bench\\run_saves, changed engine autosaves are restored), the
     logs are copied to bench\\out\\<name>\\ and control.txt is removed.
"""
import os, io, re, sys, json, time, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(os.path.dirname(HERE))
BTS = os.path.dirname(os.path.dirname(MOD))
EXE = os.path.join(BTS, 'Civ4BeyondSword.exe')
BACKUP = os.path.join(HERE, 'backup')
OUT = os.path.join(HERE, 'out')
STATE = os.path.join(HERE, 'state.json')
CONTROL = os.path.join(HERE, 'control.txt')


def user_dir():
    for p in (os.path.expanduser(r'~\OneDrive\Documents\My Games\Beyond the Sword'),
              os.path.expanduser(r'~\Documents\My Games\Beyond the Sword')):
        if os.path.isfile(os.path.join(p, 'CivilizationIV.ini')):
            return p
    raise SystemExit('cannot find My Games\\Beyond the Sword')


U = user_dir()
L = os.path.expanduser(r'~\AppData\Local\My Games\beyond the sword')
INI = os.path.join(U, 'CivilizationIV.ini')
PROTECTED = [  # (live path, backup name)
    (INI, 'CivilizationIV.ini'),
    (INI + '.bak', 'CivilizationIV.ini.bak'),
    (os.path.join(L, 'Profiles', 'Default Profile.pfl'), 'Default Profile.pfl'),
    # the mod's BUG setting file: picture runs switch off the Revolution start popup (revpopup=0) for one run
    (os.path.join(MOD, 'UserSettings', 'Revolution.ini'), 'Revolution.ini'),
]
REV_INI = os.path.join(MOD, 'UserSettings', 'Revolution.ini')
BASE = [
    ('loggingenabled', '1'), ('overwritelogs', '1'), ('autorun', '1'), ('autorunturnlimit', '0'),
    ('screenheight', '768'), ('screenwidth', '1024'), ('fullscreen', '0'), ('nointromovie', '1'),
    ('audioenable', '0'), ('playmusic', '0'), ('autosaveinterval', '100000'),
    ('hidepythonexceptions', '1'), ('maprandseed', '20261111'), ('syncrandseed', '424242'),
    ('Alias', 'bench'), ('GameName', 'bench'),
]


def load_state():
    if os.path.isfile(STATE):
        return json.load(open(STATE))
    return {}


def save_state(s):
    json.dump(s, open(STATE, 'w'), indent=1)


def setk(t, k, v):
    pat = re.compile(r'(?im)^(%s\s*=\s*).*$' % re.escape(k))
    if not pat.search(t):
        raise SystemExit('ini key not found: %s' % k)
    return pat.sub(lambda m: m.group(1) + v, t)


def user_activity():
    """(seconds since the last keyboard / mouse input in this session, title of the foreground window).
    Every run opens a game window and loads a core and the graphics card: look before starting runs."""
    import ctypes

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]

    li = LASTINPUTINFO()
    li.cbSize = ctypes.sizeof(LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li))
    idle = ((ctypes.windll.kernel32.GetTickCount() - li.dwTime) & 0xFFFFFFFF) / 1000.0
    buf = ctypes.create_unicode_buffer(200)
    ctypes.windll.user32.GetWindowTextW(ctypes.windll.user32.GetForegroundWindow(), buf, 200)
    return idle, buf.value


def last_input_tick():
    """The tick count of the last keyboard / mouse input.  Other programs produce input too (Steam starting up, a
    display mode switch, automation that drives another program), so one new value does not mean a person."""
    import ctypes

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]

    li = LASTINPUTINFO()
    li.cbSize = ctypes.sizeof(LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li))
    return li.dwTime


def _pids(image):
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq %s' % image, '/FO', 'CSV', '/NH'],
                         capture_output=True, text=True).stdout
    return [int(l.split(',')[1].strip('"')) for l in out.splitlines() if l.lower().startswith('"%s"' % image.lower())]


def all_games():
    """Every Civ4BeyondSword.exe process - the bench's own game AND a game the user may be playing."""
    return _pids('Civ4BeyondSword.exe')


# 2026-11-17 (F10 fix, r10-bench): the bench only ever acts on a game it launched itself.  launch() records the
# system time just before it starts the game ("launch_ft", a FILETIME); a Civ4BeyondSword.exe process created after
# that moment, while a run is open (state "dirty"), is the bench's game and is recorded with its creation time
# ("game_pid" / "game_ctime").  finish(), the run loops, ab.py and the watcher act on that pid only, and only while
# its creation time still matches (a reused pid is not ours).  Any other game is "foreign": reported, never closed.
# Copy of the file before this change: bench.before-ownpid.py.

def _filetime_now():
    import ctypes
    from ctypes import wintypes
    ft = wintypes.FILETIME()
    ctypes.windll.kernel32.GetSystemTimeAsFileTime(ctypes.byref(ft))
    return (ft.dwHighDateTime << 32) | ft.dwLowDateTime


def proc_ctime(pid):
    """Creation time of a process (FILETIME as an int), or None when it does not run / cannot be read."""
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.OpenProcess.restype = wintypes.HANDLE
    k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    h = k.OpenProcess(0x1000, False, int(pid))      # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        c, e, kt, ut = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
        if not k.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(ut)):
            return None
        code = wintypes.DWORD()
        if k.GetExitCodeProcess(h, ctypes.byref(code)) and code.value != 259:
            return None                             # ended (STILL_ACTIVE = 259)
        return (c.dwHighDateTime << 32) | c.dwLowDateTime
    finally:
        k.CloseHandle(h)


def own_game():
    """The pid of the bench's own game, or None.  A recorded pid counts only while its creation time matches; while a
    run is open, a game process created after the launch is claimed and recorded."""
    st = load_state()
    pid, ct = st.get('game_pid'), st.get('game_ctime')
    if pid and ct and proc_ctime(pid) == ct:
        return pid
    if not st.get('dirty') or not st.get('launch_ft'):
        return None
    for p in all_games():
        c = proc_ctime(p)
        if c is not None and c >= st['launch_ft']:
            st = load_state()
            st['game_pid'], st['game_ctime'] = p, c
            save_state(st)
            return p
    return None


def running():
    """The bench's OWN game as a list ([] or [pid]); a game the bench did not start is never in it (see foreign())."""
    p = own_game()
    return [p] if p else []


def foreign():
    """Game processes the bench did not start (the user's)."""
    own = running()
    return [p for p in all_games() if p not in own]


FOREIGN_MSG = 'a game not started by the bench is running - left alone (pid %s)'


# The game is started through Steam.  When the Steam client is not running, the hand-over takes half a minute or
# more and Steam opens its own window; so the client is started first, quietly, and closed again by
# "python bench.py steamstop" (series.py, cycle.py and verify_dll.py do that themselves when they are done).
STEAM_EXE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(BTS)))), 'steam.exe')
STEAM_MARK = os.path.join(HERE, 'steam_started_by_bench')


def ensure_steam():
    if _pids('steam.exe') or not os.path.isfile(STEAM_EXE):
        return False
    subprocess.Popen([STEAM_EXE, '-silent'], cwd=os.path.dirname(STEAM_EXE))
    open(STEAM_MARK, 'w').write(time.strftime('%Y-%m-%d %H:%M:%S'))
    t0 = time.time()
    while time.time() - t0 < 180:               # a client that updates itself first needs a while
        if _pids('steam.exe') and _pids('steamwebhelper.exe'):
            break
        time.sleep(2)
    time.sleep(25)                              # let it finish signing in before a game is asked for
    return True


def stop_steam_if_started():
    """Close the Steam client if ensure_steam() started it (and only then)."""
    if not os.path.isfile(STEAM_MARK):
        return False
    if _pids('steam.exe') and not all_games():     # never while ANY game runs (also the user's)
        subprocess.run([STEAM_EXE, '-shutdown'], capture_output=True)
        for _ in range(30):
            if not _pids('steam.exe'):
                break
            time.sleep(2)
    os.remove(STEAM_MARK)
    return True


def manifest():
    m = {}
    base = os.path.join(U, 'Saves')
    for dp, dn, fn in os.walk(base):
        for f in fn:
            p = os.path.join(dp, f)
            try:
                st = os.stat(p)
                m[os.path.relpath(p, base)] = [st.st_size, st.st_mtime_ns]
            except OSError:
                m[os.path.relpath(p, base)] = [-1, -1]
    return m


def engine_autosaves():
    d = os.path.join(U, 'Saves', 'single', 'auto')
    return [os.path.join(d, f) for f in os.listdir(d) if f.startswith('AutoSave_')] if os.path.isdir(d) else []


def protect():
    st = load_state()
    if st.get('dirty'):
        raise SystemExit('a previous run was not finished: run "python bench.py finish" first')
    if all_games():
        raise SystemExit('a game is already running (pid %s) - no run is started while any game runs' % all_games())
    os.makedirs(BACKUP, exist_ok=True)
    for live, name in PROTECTED:           # always refresh: the live files are pristine whenever state is clean
        if os.path.isfile(live):
            shutil.copy2(live, os.path.join(BACKUP, name))
    ad = os.path.join(BACKUP, 'autosaves')
    if os.path.isdir(ad):
        shutil.rmtree(ad)
    os.makedirs(ad)
    for p in engine_autosaves():
        shutil.copy2(p, os.path.join(ad, os.path.basename(p)))
    json.dump(manifest(), open(os.path.join(BACKUP, 'saves_manifest.json'), 'w'))
    # the game's own screenshots (Print Screen, used by picture runs as a fallback) land in the player's folder
    json.dump(screenshot_files(), open(os.path.join(BACKUP, 'screenshots_manifest.json'), 'w'))


def screenshot_files():
    d = os.path.join(U, 'ScreenShots')
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def launch(name, ini_over, ctl, load=None):
    protect()
    if not ensure_steam():
        time.sleep(10)      # Steam needs a moment to notice that a previous run of the game has ended
    txt = io.open(INI, encoding='latin-1').read()
    for k, v in list(BASE) + list(ini_over):
        txt = setk(txt, k, v)
    out = os.path.join(OUT, name)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    c = {'log': os.path.join(out, 'bench.log'), 'name': name}
    c.update(ctl)
    save_state({'dirty': True, 'name': name, 'launched': time.time(), 'quick': ctl.get('quickload') == '1',
                'launch_ft': _filetime_now()})
    if ctl.get('quickload') == '1':
        # the game's own quick-load slot: a copy of the save to benchmark goes there for the length of the run
        qd = os.path.join(U, 'Saves', 'single', 'quick')
        os.makedirs(qd, exist_ok=True)
        shutil.copy2(ctl['quicksave'], os.path.join(qd, 'QuickSave.CivBeyondSwordSave'))
    io.open(INI, 'w', encoding='latin-1', newline='\r\n').write(txt)
    if ctl.get('revpopup') == '0' and os.path.isfile(REV_INI):
        # "Caveman2Cosmos Ctrl+Shift+Q" popup at game start (RevolutionInit.showActivePopup) covers a third of the
        # screen in picture runs; the file is in PROTECTED, so finish() puts the player's copy back
        r = io.open(REV_INI, encoding='latin-1').read()
        r2 = re.sub(r'(?im)^(ActivePopup\s*=\s*).*$', lambda m: m.group(1) + 'False', r)
        io.open(REV_INI, 'w', encoding='latin-1', newline='').write(r2)
    io.open(CONTROL, 'w', encoding='latin-1', newline='\r\n').write(''.join('%s=%s\n' % kv for kv in sorted(c.items())))
    args = [EXE, 'mod= mods\\Caveman2Cosmos']
    if ctl.get('modarg') == '0':
        # 2026-11-17 (S6 launch time, r10-bench): the user's way - no mod argument, the mod comes from the ini's
        # "mod = Caveman2Cosmos" line.  Copy before this change: bench.before-modarg.py.
        args = [EXE]
    if load:
        form = ctl.get('loadform', 'a')
        if form == 'a':
            args = [EXE, '/fxsload=%s' % load, 'mod= mods\\Caveman2Cosmos']
        elif form == 'b':
            args = [EXE, 'mod= mods\\Caveman2Cosmos', '/fxsload=%s' % load]
        elif form == 'c':
            args = [EXE, '/fxsload=%s' % load]
        elif form == 'd':
            args = [EXE, 'mod= mods\\Caveman2Cosmos', load]
    stub = subprocess.Popen(args, cwd=BTS)
    # the process started here only hands over to Steam and exits; the game itself is a later process
    st = load_state()
    st.update({'launched': time.time(), 'stub': stub.pid})
    save_state(st)
    return out


LAUNCH_GRACE = 150      # seconds after a launch during which Steam may still be about to start the game


def _front_due(when, log):
    """ctl:frontwhen=<text> (2026-11-14, round 7): with ctl:front=1 the game window is brought to the front only once
    <text> has appeared in the run's bench.log (e.g. "SCENARIO loaded"), so that it is in front for the pictures and
    not for the whole load.  Without the key: as soon as the window exists, as before."""
    if not when:
        return True
    try:
        return os.path.isfile(log) and when in io.open(log, encoding='latin-1').read()
    except OSError:
        return False


def finish(quiet=False):
    """Stop the game and put the player's files back.

    A run can be stopped before Steam has actually started the game (2026-11-11: a run was aborted 10 seconds after
    its launch, the settings were restored, and half a minute later the game came up on its own with the player's
    normal full-screen settings).  So the settings are only restored once the game process has been seen and closed,
    or once the grace period after the launch is over: a game that starts late still gets the temporary windowed,
    silent settings, and is closed the moment it appears."""
    st = load_state()
    stub = st.get('stub')
    deadline = (st.get('launched', 0) + LAUNCH_GRACE) if st.get('dirty') else 0
    game_seen = False
    waited = False
    while True:
        pids = running()            # the bench's own game only (creation time checked); never a foreign game
        for pid in pids:
            # 2026-11-13: when Steam is already running, the process started by launch() can BE the game (same pid
            # as the "stub"); a process still alive half a minute after the launch is the game in any case
            if pid != stub or time.time() - st.get('launched', 0) > 30:
                game_seen = True
            subprocess.run(['taskkill', '/PID', str(pid), '/F'], capture_output=True)
        if pids:
            for _ in range(40):
                if not running():
                    break
                time.sleep(0.5)
        if game_seen or time.time() >= deadline:
            break
        waited = True
        time.sleep(0.5)
    time.sleep(1.5)
    report = []
    fg = foreign()
    if fg:
        report.append(FOREIGN_MSG % fg)
    if st.get('front_prev'):
        # ctl:front=1 took the foreground for the picture run: give it back (front.py; class name only, no titles)
        try:
            import front as frontmod
            report.append(frontmod.give_back(st['front_prev']))
        except Exception as e:
            report.append('foreground: give back failed: %s' % e)
    if waited:
        report.append('note: the run was stopped before Steam had started the game; %s'
                      % ('the game was closed as soon as it appeared' if game_seen else 'no game appeared within %d s of the launch' % LAUNCH_GRACE))
    if st.get('dirty'):
        for live, name in PROTECTED:
            b = os.path.join(BACKUP, name)
            if os.path.isfile(b):
                shutil.copy2(b, live)
            elif os.path.isfile(live) and name != 'CivilizationIV.ini':
                os.remove(live)           # did not exist before the run
        # saves: compare with the manifest taken before the run
        before = json.load(open(os.path.join(BACKUP, 'saves_manifest.json')))
        after = manifest()
        base = os.path.join(U, 'Saves')
        new = sorted(set(after) - set(before))
        gone = sorted(set(before) - set(after))
        changed = sorted(k for k in before if k in after and before[k] != after[k])
        if new:
            dst = os.path.join(HERE, 'run_saves', st.get('name', 'run'))
            os.makedirs(dst, exist_ok=True)
            for k in new:
                if os.path.basename(k) == 'QuickSave.CivBeyondSwordSave' and st.get('quick'):
                    os.remove(os.path.join(base, k))      # our own temporary copy
                    continue
                shutil.move(os.path.join(base, k), os.path.join(dst, os.path.basename(k)))
            report.append('moved %d new save file(s) out of the player folder to %s' % (len(new), dst))
        for k in gone + changed:
            b = os.path.join(BACKUP, 'autosaves', os.path.basename(k))
            if os.path.isfile(b) and os.path.basename(k).startswith('AutoSave_'):
                shutil.copy2(b, os.path.join(base, k))
                report.append('restored %s' % k)
            elif os.path.basename(k).startswith('WBQuickSave.'):
                # scratch file the engine rewrites at every game start (the map of the game that was last started)
                report.append('note: the engine rewrote its scratch file %s' % k)
            else:
                report.append('!!! PLAYER SAVE %s: %s - no backup' % ('MISSING' if k in gone else 'CHANGED', k))
        sm = os.path.join(BACKUP, 'screenshots_manifest.json')
        if os.path.isfile(sm):
            extra = sorted(set(screenshot_files()) - set(json.load(open(sm))))
            if extra:
                dst = os.path.join(OUT, st.get('name', 'run'), 'shots', 'moved_from_ScreenShots')
                os.makedirs(dst, exist_ok=True)
                for f in extra:
                    shutil.move(os.path.join(U, 'ScreenShots', f), os.path.join(dst, f))
                report.append('moved %d new file(s) out of the player\'s ScreenShots folder to %s' % (len(extra), dst))
        if os.path.isfile(CONTROL):
            os.remove(CONTROL)
        out = os.path.join(OUT, st.get('name', 'run'), 'logs')
        os.makedirs(out, exist_ok=True)
        ld = os.path.join(U, 'Logs')
        if os.path.isdir(ld):
            for f in os.listdir(ld):
                try:
                    shutil.copy2(os.path.join(ld, f), os.path.join(out, f))
                except OSError:
                    pass
        save_state({'dirty': False, 'last': st.get('name')})
        # 2026-12-23: the counts used to be those from BEFORE the restore ("10 missing" for autosaves that were already
        # back in their place); what matters is the state the player finds, so the folder is read again here
        now = manifest()
        off = sorted(k for k in set(before) | set(now)
                     if before.get(k) != now.get(k) and not os.path.basename(k).startswith('WBQuickSave.'))
        report.append('settings restored; saves checked: %d files, %s (during the run: %d new moved away, %d changed, %d removed by the game)'
                      % (len(now), off and '!!! NOT AS BEFORE THE RUN: %s' % ', '.join(off) or 'all as before the run',
                         len(new), len(changed), len(gone)))
    elif os.path.isfile(CONTROL):
        os.remove(CONTROL)
    if not quiet:
        for r in report:
            print(r)
    return report


def run(name, kv):
    turns = int(dict(kv).get('turns', 20))
    timeout = int(dict(kv).get('timeout', 1800))
    load = dict(kv).get('load')
    ini_over = [(k[4:], v) for k, v in kv if k.startswith('ini:')]
    ctl = dict((k[4:], v) for k, v in kv if k.startswith('ctl:'))
    ctl['turns'] = str(turns)
    wake = None
    if ctl.get('wake') == '1':
        # picture runs: wake the display (one-pixel mouse movement, allowed by the user 2026-11-13) and keep it on for
        # the length of the run - Civ4 draws nothing while the display is asleep (SHOTS.md)
        wake = subprocess.Popen([sys.executable, '-u', os.path.join(HERE, 'wake_display.py'), '--hold', str(timeout + 60)],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print('wake: ' + (wake.stdout.readline().strip() or '(no answer)'))
        time.sleep(5)
    out = launch(name, ini_over, ctl, load)
    log = os.path.join(out, 'bench.log')
    t0 = time.time()
    last_seen = None
    last_check = 0
    status = 'TIMEOUT'
    shots = ShotServer(out, ctl.get('shotmethod', 'pw2'))
    front = ctl.get('front') == '1'
    front_done, front_tries, front_since = False, 0, None
    if front:
        # never the screen-DC capture when the game may be brought to the front: it copies whatever window is on top
        shots.methods = [m for m in shots.methods if m != 'scr'] or ['pw2']
    try:
        import deskstate
        if deskstate.session_lock_state()[0] == 'locked':
            print('note: the Windows session is locked - the game will draw no frames, pictures (if any) will be BAD')
    except Exception:
        pass
    if front:
        import front as frontmod
        frontmod.person_seconds()           # from now on: is somebody at the PC? (question_open below)
    while time.time() - t0 < timeout:
        time.sleep(0.3)
        shots.serve()                       # picture requests of the scenario (shotlib.py), see SHOTS.md
        if time.time() - last_check < 3:
            continue
        last_check = time.time()
        if running():
            last_seen = time.time()
            if front and not front_done and _front_due(ctl.get('frontwhen'), log):
                # ctl:front=1 (only with the user's permission for the run): the game window to the front once it
                # exists; the window that was in front is given back by finish()
                import wincap
                import front as frontmod
                gw = wincap.game_window()
                if gw and gw['client'][0] >= 640:
                    front_since = front_since or time.time()
                    if (frontmod.screen_blocked() or frontmod.question_open()) and time.time() - front_since < 900:
                        # somebody is choosing a file or answering a question (2026-12-24: a run ended after 13 minutes of loading
                        # because a file chooser was open): wait, touch nothing, look again in 3 seconds
                        if not front_tries:
                            print('front: a dialog is open, waiting', flush=True)
                            front_tries = 1
                        continue
                    front_done = True
                    prev, prev_cls, ok, msg = frontmod.bring(gw['hwnd'])
                    print('front: ' + msg, flush=True)
                    if prev_cls != 'Ghost':
                        st = load_state()
                        st['front_prev'] = prev
                        save_state(st)
                    if not ok and ('class Ghost' in msg or 'class (none)' in msg) and front_tries < 25:
                        # Windows shows a stand-in ('Ghost'), or for a moment nothing at all, while the game is too busy
                        # to answer: no force, ask again later
                        front_tries += 1
                        front_done = False
                        time.sleep(5)
                        continue
                    if not ok:
                        status = 'FRONT FAILED'
                        break
        elif (last_seen and time.time() - last_seen > 60) or (not last_seen and time.time() - t0 > 300):
            # the first process only hands over to Steam, so a short gap without a game process is normal
            status = 'GAME EXITED'
            break
        if os.path.isfile(log):
            txt = io.open(log, encoding='latin-1').read()
            if '\nDONE' in txt or txt.startswith('DONE'):
                status = 'DONE'
                break
            if '\nFATAL' in txt:
                status = 'FATAL'
                break
    print('%s after %.0f s (game processes now: %s)' % (status, time.time() - t0, running()))
    if shots.n:
        print('pictures: %d taken, %d rejected - see %s' % (shots.n - shots.nbad, shots.nbad, shots.dir))
    finish()
    if wake is not None and wake.poll() is None:
        wake.terminate()                    # ends the "keep the display on" request
    return status


class ShotServer:
    """Answers the picture requests that shotlib.py (inside the game) writes into out\\<run>\\shots: grabs the game
    window (wincap.py: PrintWindow with PW_RENDERFULLCONTENT), checks the picture and writes <seq>_<name>.res.
    A picture that is uniform (e.g. black) or, when it should differ, identical to the previous one is saved as
    <name>.BAD.png and answered with BAD - never silently accepted."""

    def __init__(self, out, methods='pw2'):
        self.dir = os.path.join(out, 'shots')
        self.prev = None
        self.n = self.nbad = 0
        self.methods = [m for m in methods.split(',') if m]
        self.diag = set()

    def serve(self):
        if not os.path.isdir(self.dir):
            return
        for f in sorted(os.listdir(self.dir)):
            if f.endswith('.req'):
                self.answer(f[:-4])

    def answer(self, base):
        req = {}
        try:
            for line in io.open(os.path.join(self.dir, base + '.req'), encoding='latin-1').read().splitlines():
                if '=' in line:
                    k, v = line.split('=', 1)
                    req[k] = v
        except OSError:
            return
        name = req.get('name', base)
        t0 = time.time()
        try:
            res = self.take(name, req.get('differ', '1') == '1')
        except Exception as e:      # never let a picture problem stop the run (and the restore after it)
            res = 'BAD capture error %r' % (e,)
        self.n += 1
        if not res.startswith('OK'):
            self.nbad += 1
        res += ' (%.2f s)' % (time.time() - t0)
        tmp = os.path.join(self.dir, base + '.rtmp')
        io.open(tmp, 'w', encoding='latin-1').write(res + '\n')
        os.replace(tmp, os.path.join(self.dir, base + '.res'))
        os.remove(os.path.join(self.dir, base + '.req'))
        io.open(os.path.join(self.dir, 'shots.tsv'), 'a', encoding='latin-1').write('%s\t%s\n' % (name, res))

    def take(self, name, differ):
        import wincap
        gw = wincap.game_window()
        if gw is None:
            return 'BAD no visible game window'
        notes = []
        first = None
        import deskstate
        lock = deskstate.session_lock_state()[0]
        if lock == 'locked' and 'evenlocked' not in self.methods:
            # proven 2026-11-13 (runs shots2-shots4): in a locked session the game draws no frames after its loading
            # screen; every method returns a white window or that stale loading-screen frame
            img, how = wincap.grab(gw['hwnd'], 'pw2')
            if img is not None and 'locked' not in self.diag:
                self.diag.add('locked')
                img.save(os.path.join(self.dir, '_diag_locked_%s.png' % name))
            return 'BAD the Windows session is LOCKED - the game draws no frames while it is locked (see SHOTS.md)'
        if 'nudge' in self.methods:
            # experiment (2026-11-13): tell the game window it is active (posted messages, game window only)
            notes.append('nudge posted: %s' % wincap.nudge_active(gw['hwnd']))
            time.sleep(1.0)
        for k, m in enumerate([m for m in self.methods if m != 'nudge']):
            for attempt in range(3 if k == 0 else 1):
                if m == 'game':
                    img, how = self.game_shot(gw['hwnd'], name)
                else:
                    img, how = wincap.grab(gw['hwnd'], m)
                if img is None:
                    ok, txt = False, how
                    break
                ok, txt = wincap.check(img, self.prev if differ else None)
                if ok:
                    break
                time.sleep(0.7)         # a frame in the middle of a screen change: try again
            if ok:
                img.save(os.path.join(self.dir, name + '.png'))
                if self.prev is None:
                    txt += ' (first picture of the run: not compared with a previous one)'
                self.prev = img
                return 'OK %s %dx%d %s%s' % (m, img.size[0], img.size[1], txt, (' (failed before: %s)' % '; '.join(notes)) if notes else '')
            notes.append('%s: %s' % (m, txt))
            if img is not None:
                if first is None:
                    first = img
                if m not in self.diag:      # one sample per method that failed, for diagnosis
                    self.diag.add(m)
                    img.save(os.path.join(self.dir, '_diag_%s_%s.png' % (m, name)))
        if first is not None:
            first.save(os.path.join(self.dir, name + '.BAD.png'))
        return 'BAD %s' % '; '.join(notes)

    def game_shot(self, hwnd, name):
        """The game's own screenshot: Print Screen posted to the game window; the file the game writes into the
        player's ScreenShots folder is moved out to the run's shots folder at once (the folder is also compared
        before / after the run by finish())."""
        import wincap
        from PIL import Image
        d = os.path.join(U, 'ScreenShots')
        before = set(os.listdir(d)) if os.path.isdir(d) else set()
        if not wincap.post_printscreen(hwnd):
            return None, 'PostMessage failed'
        t0 = time.time()
        while time.time() - t0 < 8:
            time.sleep(0.4)
            new = sorted(set(os.listdir(d)) - before) if os.path.isdir(d) else []
            if new:
                p = os.path.join(d, new[-1])
                s1 = os.path.getsize(p)
                time.sleep(0.5)
                if os.path.getsize(p) != s1 or s1 == 0:
                    continue
                dst = os.path.join(self.dir, '%s.game%s' % (name, os.path.splitext(p)[1].lower()))
                for f in new:
                    shutil.move(os.path.join(d, f), dst if f == new[-1] else os.path.join(self.dir, f))
                img = Image.open(dst)
                img.load()
                return img.convert('RGB'), 'game screenshot %s' % new[-1]
        return None, 'the game wrote no screenshot within 8 s'


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'run':
        name = sys.argv[2]
        kv = [a.split('=', 1) for a in sys.argv[3:] if '=' in a]
        kv = [(k if (k.startswith('ini:') or k.startswith('ctl:') or k in ('turns', 'timeout', 'load')) else 'ini:' + k, v) for k, v in kv]
        run(name, kv)
    elif cmd == 'finish':
        finish()
        print('state', load_state(), 'running', running(), 'foreign', foreign())
    elif cmd == 'steamstop':
        print('Steam client closed' if stop_steam_if_started() else 'the Steam client was not started by a test run - left alone')
    elif cmd == 'idle':
        # python bench.py idle [wait=SECONDS_OF_IDLENESS] [max=SECONDS_TO_WAIT]
        kv = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
        want, mx, t0 = float(kv.get('wait', 0)), float(kv.get('max', 0)), time.time()
        while True:
            idle, fg = user_activity()
            if idle >= want or time.time() - t0 >= mx:
                break
            time.sleep(5)
        print('last input %.0f s ago; foreground window: %r%s' % (idle, fg, '' if idle >= want else '  (still in use)'))
    elif cmd == 'status':
        idle, fg = user_activity()
        print('last input %.0f s ago; foreground window: %r' % (idle, fg))
        print('state', load_state(), 'running', running(), 'control file', os.path.isfile(CONTROL))
        if foreign():
            print(FOREIGN_MSG % foreign())
        ld = os.path.join(U, 'Logs')
        now = time.time()
        if os.path.isdir(ld):
            for f in sorted(os.listdir(ld), key=lambda f: os.path.getmtime(os.path.join(ld, f))):
                p = os.path.join(ld, f)
                print('  %-24s %9d bytes  %6.0f s ago' % (f, os.path.getsize(p), now - os.path.getmtime(p)))
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
