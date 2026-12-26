# dlgtext.py: prints the texts of the game's dialog boxes (class #32770) and their child controls - read only, no
# input.  (r10-bench, 2026-11-16)
import ctypes, sys, os
from ctypes import wintypes
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', '..', 'bench'))
import wincap
user32 = ctypes.windll.user32
EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
for w in wincap.windows(set(wincap.pids())):
    if w['class'] != '#32770':
        continue
    print('DIALOG %r' % w['title'])

    def cb(h, l):
        n = user32.GetWindowTextLengthW(h)
        b = ctypes.create_unicode_buffer(n + 1)
        user32.GetWindowTextW(h, b, n + 1)
        c = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(h, c, 64)
        print('  [%s] %s' % (c.value, b.value))
        return True
    user32.EnumChildWindows(w['hwnd'], EnumProc(cb), 0)
