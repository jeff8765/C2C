"""popfix.py <run> [tries]: close the event / story popup at the top right of the bench window (1920 x 1080 layout) by
real clicks: a check frame, a popup panel found by its light border, scroll to the end, click the line with the green
option bullet. Prints what it did. Python 3 + PIL; uses look/bench/send.py and bench/r11tools/click11.py."""
import os, subprocess, sys, time
from PIL import Image

R16 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HZ = os.path.dirname(os.path.dirname(R16))
RUN = sys.argv[1]
TRIES = int(sys.argv[2]) if len(sys.argv) > 2 else 4
SHOTS = os.path.join(HZ, "bench", "out", RUN, "shots")
CMD = os.path.join(R16, "bench", "cmds", "popchk.py")
CLICK = os.path.join(HZ, "bench", "r11tools", "click11.py")
n = [0]
WW = [1920, 1080]


def frame():
    n[0] += 1
    name = "popchk_%d_%d" % (os.getpid() % 1000, n[0])
    open(CMD, "w").write("shot(%r, False)\n" % name)
    subprocess.run([sys.executable, os.path.join(R16, "look", "bench", "send.py"), RUN, CMD, "30"], capture_output=True, cwd=R16)
    p = os.path.join(SHOTS, name + ".png")
    t0 = time.time()
    while time.time() - t0 < 40:
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            time.sleep(0.5)
            try:
                im = Image.open(p).convert("RGB")
                im.load()
                WW[0], WW[1] = im.size
                return im, p
            except Exception:
                pass
        time.sleep(0.5)
    return None, p


def panel(im):
    """The popup panel: its frame column near x 1505 is light blue-grey over a long run of rows."""
    hits = 0
    for y in range(100, 200, 2):
        for x in (WW[0] - 418, WW[0] - 417, WW[0] - 416):
            r, g, b = im.getpixel((x, y))
            if r > 150 and g > 130:
                hits += 1
                break
    return hits > 30


def bullet(im):
    for y in range(95, min(1000, WW[1] - 5)):
        for x in range(WW[0] - 392, WW[0] - 368):
            r, g, b = im.getpixel((x, y))
            if g > 150 and r < 110 and b < 110:
                return y
    return None


def click(fx, fy):
    return subprocess.run([sys.executable, CLICK, "lclick", "%.5f" % fx, "%.5f" % fy], capture_output=True, text=True).stdout.strip()


for t in range(TRIES):
    im, p = frame()
    if im is None:
        print("no frame")
        break
    if not panel(im):
        print("clean (try %d)" % t)
        break
    for k in range(10):
        click((WW[0] - 44.0) / WW[0], 527.0 / WW[1])
        time.sleep(0.3)
    time.sleep(1)
    im, p = frame()
    y = bullet(im) if im is not None else None
    if y is None:
        for k in range(25):
            click((WW[0] - 44.0) / WW[0], 527.0 / WW[1])
            time.sleep(0.2)
        time.sleep(1)
        im, p = frame()
        y = bullet(im) if im is not None else None
    if y is None:
        print("list popup without bullets (trait choice?) - first visible row clicked: %s %s" % (p, click((WW[0] - 270.0) / WW[0], 120.0 / WW[1])))
        time.sleep(2)
        continue
    print("popup answered at y %d: %s" % (y, click((WW[0] - 220.0) / WW[0], (y + 1.0) / WW[1])))
    time.sleep(2)
