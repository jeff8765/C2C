# Robustness sweep of the PATCHED geometry over every square grid width from 16 to 400 plots (not just the
# 8 shipped sizes): are the Uranus / Neptune discs fully inside the grid, non-overlapping, and >= 2 plots?
import math, os
import sol_harness as H
from common import HERE
s = H.load_script(os.path.join(HERE, "C2C_Sol_patched.py"))
w = H.WORLD
w.script = s
w.option = 0
bad = []
stats = {}
for W in range(16, 401):
    w.W = W; w.H = W
    geo = s.SolGeometry()
    row = {}
    for name in ("URANUS", "NEPTUNE"):
        b = [x for x in geo.bodies if x[0] == name][0]
        a = b[1] * math.pi / 180.0
        bx = geo.cx + math.cos(a) * b[2] * geo.rx
        by = geo.cy + math.sin(a) * b[2] * geo.ry
        r = b[3] * geo.rx
        got = 0
        for x in range(max(0, int(bx - r) - 2), min(W, int(bx + r) + 3)):
            for y in range(max(0, int(by - r) - 2), min(W, int(by + r) + 3)):
                hit = geo.bodyAt(x, y)
                if hit is not None and hit[0] == name:
                    got += 1
                    if geo.zone(x, y) not in ("OUTER", "TNO"):
                        bad.append((W, name, "zone " + geo.zone(x, y)))
        full = H.lattice_count(bx, by, r)
        row[name] = (got, full, r)
        if got != full:
            bad.append((W, name, "clipped %d/%d" % (got, full)))
        if got < 2:
            bad.append((W, name, "only %d plot(s)" % got))
    stats[W] = row
print("grid widths checked: 16..400 ->", len(stats))
print("problems:", bad[:12], "... total", len(bad))
first_ok = min(W for W in stats if not any(b[0] >= W for b in bad)) if bad else 16
print("every width >= %d is clean" % first_ok)
for W in (16, 20, 24, 28, 32, 36, 56, 88, 144, 224, 352, 400):
    r = stats[W]
    print("  W=%3d  Uranus %3d plots (r=%.2f)   Neptune %3d plots (r=%.2f)" % (W, r["URANUS"][0], r["URANUS"][2], r["NEPTUNE"][0], r["NEPTUNE"][2]))
print("min plots over widths 36..400: Uranus %d, Neptune %d" % (min(stats[W]["URANUS"][0] for W in range(36, 401)), min(stats[W]["NEPTUNE"][0] for W in range(36, 401))))
print("min plots over shipped x4 widths (144..352): Uranus %d, Neptune %d" % (min(stats[W]["URANUS"][0] for W in (144,168,192,224,256,288,320,352)), min(stats[W]["NEPTUNE"][0] for W in (144,168,192,224,256,288,320,352))))
