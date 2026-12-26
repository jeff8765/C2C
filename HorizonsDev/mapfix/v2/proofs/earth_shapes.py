# Python 3.  What does Earth look like?  Runs only the plot-type stage for many seeds and reports how the
# land falls into continents, with thumbnails.   python earth_shapes.py [size] [seeds] [grain,grain,...]
import sys

import host3


class Stop(Exception):
    pass


def run(ns, script, size, option, seed, sealevel=2, climate=0):
    def hook(stage):
        if stage == "plots":
            raise Stop()
    try:
        ns["generate_map"](script, size, option, seed, climate, sealevel, 8, hook)
    except Stop:
        pass
    G = ns["G"]
    geo = script.getGeometry()
    return G, geo


def areas(G, geo):
    land = set(i for i in geo.earthPlots if G.plotType[i] != 3)
    seen = set()
    sizes = []
    for i in land:
        if i in seen:
            continue
        stack = [i]
        seen.add(i)
        n = 0
        while stack:
            j = stack.pop()
            n += 1
            for k in G.nb[j]:
                if k >= 0 and k in land and k not in seen:
                    seen.add(k)
                    stack.append(k)
        sizes.append(n)
    sizes.sort(reverse=True)
    return sizes


def thumb(G, geo, step):
    W = G.W
    r = int(geo.rEarth * geo.rx) + 1
    x0 = int(geo.cx) - r
    y0 = int(geo.cy) - r
    rows = []
    for ty in range((2 * r) // step, -1, -1):
        row = []
        for tx in range((2 * r) // step + 1):
            land = 0
            tot = 0
            for dx in range(step):
                for dy in range(step):
                    x = x0 + tx * step + dx
                    y = y0 + ty * step + dy
                    i = y * W + x
                    k = geo.kind[i]
                    if k > 1:
                        continue
                    tot += 1
                    if G.plotType[i] != 3:
                        land += 1
            if tot == 0:
                row.append(" ")
            elif land * 2 >= tot:
                row.append("#")
            elif land > 0:
                row.append("+")
            else:
                row.append(".")
        rows.append("".join(row))
    return rows


def main():
    size = len(sys.argv) > 1 and int(sys.argv[1]) or 3
    nseeds = len(sys.argv) > 2 and int(sys.argv[2]) or 12
    grains = len(sys.argv) > 3 and [int(v) for v in sys.argv[3].split(",")] or [3]
    ns = host3.namespace()
    ns["install_modules"](host3.load, host3.MGU_COPY)
    for grain in grains:
        print("=" * 60, "CONTINENT_GRAIN", grain, "size", size)
        thumbs = []
        big = []
        counts = []
        for seed in range(1, nseeds + 1):
            script = ns["load_script"](host3.load, host3.SCRIPT_V2)
            script.CONTINENT_GRAIN = grain
            G, geo = run(ns, script, size, 0, seed)
            a = areas(G, geo)
            tot = sum(a)
            major = [v for v in a if v * 20 >= tot]
            big.append(100.0 * a[0] / tot)
            counts.append(len(major))
            print("seed %2d: land %d in %d areas; biggest %s -> %d continents of >=5%% of the land, largest %.0f%%"
                  % (seed, tot, len(a), a[:5], len(major), 100.0 * a[0] / tot))
            thumbs.append(thumb(G, geo, 3))
        print("continents (>=5%% of land) per map: %s; largest continent share: min %.0f%% median %.0f%% max %.0f%%"
              % (sorted(counts), min(big), sorted(big)[len(big) // 2], max(big)))
        for k in range(0, len(thumbs), 4):
            group = thumbs[k:k + 4]
            for r in range(len(group[0])):
                print("   ".join(t[r] for t in group))
            print()


if __name__ == "__main__":
    main()
