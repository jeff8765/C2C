# Compare the Python 2.4.1 (embedded python24.dll) and Python 3 result files of py24_driver.py.
import io
import os
import re

here = os.path.dirname(os.path.abspath(__file__))
ok_all = True
for tag in ("patched", "original", "patchedplusinit"):
    for scale in (1, 4):
        if tag == "patchedplusinit" and scale == 4:
            continue
        fa = os.path.join(here, "out_py24_%s_x%d.txt" % (tag, scale))
        fb = os.path.join(here, "out_py3_%s_x%d.txt" % (tag, scale))
        if not (os.path.exists(fa) and os.path.exists(fb)):
            print("%-9s x%d: MISSING output" % (tag, scale))
            ok_all = False
            continue
        a = io.open(fa, "r", newline="").read().replace("\r\n", "\n").split("\n")
        b = io.open(fb, "r", newline="").read().replace("\r\n", "\n").split("\n")
        diff = [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]
        only_version = len(a) == len(b) and len(diff) == 1 and diff[0][1].startswith("interpreter 2.4") and diff[0][2].startswith("interpreter 3")
        done = any(l == "ALL DONE" for l in a)
        exc = [l for l in a if l.startswith("EXCEPTION")]
        maps = sum(1 for l in a if l.startswith("MAP"))
        chks = sum(1 for l in a if l.strip().startswith("terrain-checksum"))
        ver = [l for l in a if l.startswith("interpreter")]
        initc = sorted(set(re.search(r"initFractalCalled=(\d)", l).group(1) for l in a if l.startswith("MAP")))
        # ice-giant plot totals per map as seen by Python 2.4
        ice = {"TERRAIN_URANUS": [], "TERRAIN_UMBRIEL": [], "TERRAIN_NEPTUNE": [], "TERRAIN_TRITON": []}
        cur = None
        for l in a:
            if l.startswith("MAP"):
                cur = {}
                for k in ice:
                    ice[k].append(0)
            m = re.match(r"^  (TERRAIN_\w+) (\d+)$", l)
            if m and m.group(1) in ice:
                ice[m.group(1)][-1] = int(m.group(2))
        res = (only_version and done and not exc)
        ok_all = ok_all and res
        print("%-9s x%d: %s | %s | maps=%d checksums=%d | identical to py3 except version line: %s | exceptions: %s" % (
            tag, scale, ver and ver[0] or "?", done and "ALL DONE" or "INCOMPLETE", maps, chks, only_version, exc or "none"))
        print("            under 2.4, min plots over the %d maps: %s | initFractal() called before generatePlotTypes: %s" % (maps, ", ".join("%s=%d" % (k.replace("TERRAIN_", ""), min(v)) for (k, v) in ice.items()), initc))
        if not only_version:
            for i, x, y in diff[:6]:
                print("     line %d | py2.4: %s | py3: %s" % (i + 1, x[:90], y[:90]))
print("OVERALL:", ok_all and "Python 2.4.1 and Python 3 agree on every map" or "MISMATCH / FAILURE")
