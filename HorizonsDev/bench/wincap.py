# -*- coding: utf-8 -*-
"""Capture the contents of one window (the game's) into a PNG, without input and without touching other windows.

    python wincap.py list                         top-level windows of Civ4BeyondSword.exe
    python wincap.py grab <out.png> [method]      grab the game window (method: pw2 | pw0 | wdc | scr | all)

Methods (cheapest first):
  pw2  PrintWindow(hwnd, hdc, PW_RENDERFULLCONTENT) - asks DWM for the window's composed surface; works for
       Direct3D windows on Windows 8.1+ also when the window is covered or the display is off
  pw0  PrintWindow(hwnd, hdc, 0) - classic WM_PRINT; Direct3D content usually comes back black
  wdc  BitBlt from GetWindowDC(hwnd)
  scr  BitBlt from the screen DC at the window's rectangle (needs the window visible and on top, and an unlocked,
       composed desktop)
check() reports whether a picture is (nearly) uniform, e.g. all black, so a failed capture is never taken for a picture.
"""
import ctypes, sys, os, subprocess
from ctypes import wintypes

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
try:
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))   # per-monitor v2: real pixel sizes
except Exception:
    pass

PW_CLIENTONLY = 1
PW_RENDERFULLCONTENT = 2


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [('biSize', wintypes.DWORD), ('biWidth', wintypes.LONG), ('biHeight', wintypes.LONG),
                ('biPlanes', wintypes.WORD), ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD),
                ('biSizeImage', wintypes.DWORD), ('biXPelsPerMeter', wintypes.LONG), ('biYPelsPerMeter', wintypes.LONG),
                ('biClrUsed', wintypes.DWORD), ('biClrImportant', wintypes.DWORD)]


def pids(image='Civ4BeyondSword.exe'):
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq %s' % image, '/FO', 'CSV', '/NH'],
                         capture_output=True, text=True).stdout
    return [int(l.split(',')[1].strip('"')) for l in out.splitlines() if l.lower().startswith('"%s"' % image.lower())]


def windows(pid_set):
    res = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def cb(h, l):
        p = wintypes.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value in pid_set:
            t = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(h, t, 256)
            c = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(h, c, 256)
            r = wintypes.RECT()
            user32.GetClientRect(h, ctypes.byref(r))
            res.append({'hwnd': h, 'title': t.value, 'class': c.value, 'visible': bool(user32.IsWindowVisible(h)),
                        'iconic': bool(user32.IsIconic(h)), 'client': (r.right, r.bottom), 'pid': p.value})
        return True
    user32.EnumWindows(WNDENUMPROC(cb), 0)
    return res


def bench_pids():
    """2026-11-17 (r10-bench): the bench's OWN game (bench.running(): recorded pid + creation time) - pictures and the
    front switch never touch a game the bench did not launch.  Copy before this change: wincap.before-ownpid.py."""
    try:
        import bench
        return bench.running()
    except Exception:
        return []


def game_window():
    """The game's main window: the visible top-level window of the BENCH's game process with the largest client area."""
    ws = [w for w in windows(set(bench_pids())) if w['visible']]
    if not ws:
        return None
    ws.sort(key=lambda w: w['client'][0] * w['client'][1], reverse=True)
    return ws[0]


def _dib(hdc_src, w, h, fill):
    """Create a memory DC + 32-bit DIB of w x h; fill(memdc) draws into it; returns a PIL image."""
    from PIL import Image
    mem = gdi32.CreateCompatibleDC(hdc_src)
    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bits = ctypes.c_void_p()
    hbm = gdi32.CreateDIBSection(hdc_src, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
    old = gdi32.SelectObject(mem, hbm)
    ok = fill(mem)
    gdi32.GdiFlush()
    buf = ctypes.string_at(bits, w * h * 4)
    gdi32.SelectObject(mem, old)
    gdi32.DeleteObject(hbm)
    gdi32.DeleteDC(mem)
    img = Image.frombuffer('RGBX', (w, h), buf, 'raw', 'BGRX', 0, 1).convert('RGB')
    return img, ok


def client_rect_on_screen(hwnd):
    r = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    return pt.x, pt.y, r.right, r.bottom


def grab(hwnd, method='pw2'):
    """Returns (PIL image of the client area or None, note)."""
    x, y, w, h = client_rect_on_screen(hwnd)
    if w <= 0 or h <= 0:
        return None, 'empty client area (minimised?)'
    if method in ('pw2', 'pw0'):
        # PrintWindow draws the whole window; crop to the client area afterwards
        wr = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(wr))
        ww, wh = wr.right - wr.left, wr.bottom - wr.top
        hdc = user32.GetDC(hwnd)
        flag = PW_RENDERFULLCONTENT if method == 'pw2' else 0
        img, ok = _dib(hdc, ww, wh, lambda mem: user32.PrintWindow(hwnd, mem, flag))
        user32.ReleaseDC(hwnd, hdc)
        ox, oy = x - wr.left, y - wr.top
        img = img.crop((ox, oy, ox + w, oy + h))
        return img, 'PrintWindow(%d) returned %s' % (flag, ok)
    if method == 'wdc':
        hdc = user32.GetDC(hwnd)       # client DC
        img, ok = _dib(hdc, w, h, lambda mem: gdi32.BitBlt(mem, 0, 0, w, h, hdc, 0, 0, 0x00CC0020))
        user32.ReleaseDC(hwnd, hdc)
        return img, 'BitBlt(client DC) returned %s' % ok
    if method == 'scr':
        hdc = user32.GetDC(None)
        img, ok = _dib(hdc, w, h, lambda mem: gdi32.BitBlt(mem, 0, 0, w, h, hdc, x, y, 0x00CC0020 | 0x40000000))
        user32.ReleaseDC(None, hdc)
        return img, 'BitBlt(screen DC) returned %s' % ok
    raise ValueError(method)


WM_KEYDOWN, WM_KEYUP, VK_SNAPSHOT = 0x0100, 0x0101, 0x2C


def post_printscreen(hwnd):
    """Post a Print Screen key press to the game window only (no global input): the game then writes
    Civ4ScreenShot####.<ini format> into My Games\\Beyond the Sword\\ScreenShots - if its input layer reads window
    messages.  The caller must move the file out again."""
    scan = 0x37
    down = 1 | (scan << 16) | (1 << 24)
    up = down | (1 << 30) | (1 << 31)
    a = user32.PostMessageW(hwnd, WM_KEYDOWN, VK_SNAPSHOT, down)
    b = user32.PostMessageW(hwnd, WM_KEYUP, VK_SNAPSHOT, up)
    return bool(a and b)


def nudge_active(hwnd):
    """Tell the game window (only it) that it is the active window, without changing the real foreground window:
    a game that only draws while it believes it is active then draws again.  Messages are posted, not input."""
    WM_ACTIVATEAPP, WM_ACTIVATE, WM_NCACTIVATE, WM_SETFOCUS = 0x001C, 0x0006, 0x0086, 0x0007
    tid = user32.GetWindowThreadProcessId(hwnd, None)
    r = [user32.PostMessageW(hwnd, WM_ACTIVATEAPP, 1, tid),
         user32.PostMessageW(hwnd, WM_NCACTIVATE, 1, 0),
         user32.PostMessageW(hwnd, WM_ACTIVATE, 1, 0),
         user32.PostMessageW(hwnd, WM_SETFOCUS, 0, 0)]
    user32.InvalidateRect(hwnd, None, False)
    return all(r)


def check(img, prev=None):
    """(ok, text): a picture is rejected when it is nearly uniform (black, white, one colour) or, when prev is
    given, practically identical to the previous picture."""
    from PIL import ImageStat, ImageChops
    g = img.convert('L').resize((256, max(1, img.size[1] * 256 // max(1, img.size[0]))))
    st = ImageStat.Stat(g)
    mean, sd = st.mean[0], st.stddev[0]
    lo, hi = g.getextrema()
    txt = 'mean %.1f sd %.1f range %d-%d' % (mean, sd, lo, hi)
    if sd < 4 or hi - lo < 16:
        return False, txt + ' -> UNIFORM (%s)' % ('black' if mean < 8 else 'one colour')
    if prev is not None:
        p = prev.convert('L').resize(g.size)
        d = ImageStat.Stat(ImageChops.difference(g, p)).mean[0]
        txt += ' diff-to-previous %.2f' % d
        if d < 0.5:
            return False, txt + ' -> SAME AS PREVIOUS'
    return True, txt


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'list'
    if cmd == 'list':
        for w in windows(set(pids())):
            print(w)
    elif cmd == 'grab':
        out = sys.argv[2]
        meth = sys.argv[3] if len(sys.argv) > 3 else 'pw2'
        gw = game_window()
        if gw is None:
            raise SystemExit('no visible game window')
        print(gw)
        for m in (('pw2', 'pw0', 'wdc', 'scr') if meth == 'all' else (meth,)):
            img, note = grab(gw['hwnd'], m)
            if img is None:
                print(m, note)
                continue
            ok, txt = check(img)
            p = out if meth != 'all' else out.replace('.png', '_%s.png' % m)
            img.save(p)
            print(m, note, img.size, txt, '->', p)


if __name__ == '__main__':
    main()
