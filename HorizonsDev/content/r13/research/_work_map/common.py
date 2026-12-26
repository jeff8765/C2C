# shared helpers for the r13-map analysis scripts
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PEAK, HILLS, LAND, OCEAN = 0, 1, 2, 3


def maps(size, sea=2, climate=0):
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, "map_s%d_seed*_c%d_sea%d.json" % (size, climate, sea)))):
        with open(p) as f:
            out.append(json.load(f))
    return out


class M(object):
    """one dumped map with convenience accessors"""

    def __init__(self, d):
        self.d = d
        self.W = d["W"]
        self.H = d["H"]
        self.T = d["TERRAINS"]
        self.F = d["FEATURES"]
        self.disc = set(d["earthPlots"]) | set(d["rimPlots"])
        self.earth = set(d["earthPlots"])
        self.pt = list(d["plotType"])
        self.ter = [self.T[t] if t >= 0 else None for t in d["terrain"]]
        self.feat = [self.F[f] if f >= 0 else None for f in d["feature"]]
        self.lake = d["lake"]
        self.cy = d["cy"]
        self.rpl = d["rEarth"] * d["ry"]

    def latfrac(self, i):
        y = i // self.W
        f = abs(y - self.cy) / self.rpl
        return min(f, 1.0)

    def deg(self, i):
        return 90.0 * self.latfrac(i)

    def band(self, i):
        return min(8, int(self.deg(i) // 10))

    def nb(self, i, r=1):
        x, y = i % self.W, i // self.W
        out = []
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx == 0 and dy == 0:
                    continue
                xx, yy = x + dx, y + dy
                if 0 <= xx < self.W and 0 <= yy < self.H:
                    out.append(yy * self.W + xx)
        return out

    def is_land(self, i, pt=None):
        pt = pt or self.pt
        return pt[i] != OCEAN


def md_table(head, rows):
    s = ["| " + " | ".join(str(h) for h in head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        s.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(s)
