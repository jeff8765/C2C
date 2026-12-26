# Shelf (low sea level) rules and the census behind section B
import collections
from common import OCEAN, LAND

OCEAN_MIN = {3: 14, 6: 26}   # CvWorldInfo iOceanMinAreaSize (stubdata WORLDS): a water area below this is a lake


def components(m, pt, want_water, plots):
    """8-connected components (as CvMap::calculateAreas) of land (want_water False) or water inside `plots`"""
    comp = {}
    sizes = []
    for i in plots:
        if i in comp or (pt[i] == OCEAN) != want_water:
            continue
        cid = len(sizes)
        comp[i] = cid
        st = [i]
        n = 0
        while st:
            j = st.pop()
            n += 1
            for k in m.nb(j):
                if k in plots and k not in comp and (pt[k] == OCEAN) == want_water:
                    comp[k] = cid
                    st.append(k)
        sizes.append(n)
    return comp, sizes


def land_nb(m, pt, i):
    return sum(1 for k in m.nb(i) if pt[k] != OCEAN)


def area_gaps(m, pt, comp, maxd=4):
    """(area a, area b) -> smallest Chebyshev distance and the pair of land plots realising it"""
    best = {}
    land = [i for i in comp]
    W = m.W
    for i in land:
        x, y = i % W, i // W
        for dy in range(-maxd, maxd + 1):
            for dx in range(-maxd, maxd + 1):
                xx, yy = x + dx, y + dy
                if xx < 0 or yy < 0 or xx >= W or yy >= m.H:
                    continue
                j = yy * W + xx
                if j <= i or j not in comp or comp[j] == comp[i]:
                    continue
                a, b = sorted((comp[i], comp[j]))
                d = max(abs(dx), abs(dy))
                if (a, b) not in best or d < best[(a, b)][0]:
                    best[(a, b)] = (d, i, j)
    return best


def line(m, i, j):
    """plots strictly between i and j on a straight 8-connected line"""
    W = m.W
    x0, y0, x1, y1 = i % W, i // W, j % W, j // W
    n = max(abs(x1 - x0), abs(y1 - y0))
    out = []
    for s in range(1, n):
        x = int(round(x0 + (x1 - x0) * s / float(n)))
        y = int(round(y0 + (y1 - y0) * s / float(n)))
        out.append(y * W + x)
    return out


RULES = {
    # name: (min land neighbours for a sea plot to fall dry in pass 1, min in pass 2 on the result of pass 1 (0 = no pass 2),
    #        widest strait bridged, smallest land area that counts for a bridge)
    "S1 mild": (4, 0, 1, 8),
    "S2 medium": (3, 5, 2, 8),
    "S3 bold": (2, 5, 3, 8),
}


def shelf(m, rule, pt=None):
    """water plots of the land-capable zone that are dry land at the glacial maximum under `rule`.
    Returns dict plot -> order key (lower = drowns first)."""
    k, k2, gap, minsize = RULES[rule]
    pt = pt or m.pt
    out = {}
    for i in m.earth:
        if pt[i] != OCEAN or m.lake[i]:
            continue
        n = land_nb(m, pt, i)
        if n >= k:
            out[i] = 10 - n     # many land neighbours = sheltered bay, drowns late (keys 2..9)
    if k2:
        pt1 = apply(m, out, pt)
        for i in m.earth:
            if pt1[i] != OCEAN or m.lake[i]:
                continue
            if land_nb(m, pt1, i) >= k2:
                out[i] = 1      # second-pass plots lie farthest out: drown first
    comp, sizes = components(m, pt, False, m.earth)
    for (a, b), (d, i, j) in area_gaps(m, pt, comp, gap + 1).items():
        if d - 1 > gap or d < 2 or sizes[a] < minsize or sizes[b] < minsize:
            continue
        for p in line(m, i, j):
            if p in m.earth and pt[p] == OCEAN and not m.lake[p]:
                out[p] = 20 + (d - 1)   # land bridges drown last (keys 21..23)
    return out


def apply(m, plots, pt=None):
    pt = list(pt or m.pt)
    for i in plots:
        pt[i] = LAND
    return pt


def census_after(m, pt):
    comp, sizes = components(m, pt, False, m.earth)
    big = sorted(sizes, reverse=True)
    # water areas over the whole disc: the one touching the rim is the world ocean
    wcomp, wsizes = components(m, pt, True, m.disc)
    rim = set(m.d["rimPlots"])
    oceanic = set(wcomp[i] for i in rim if i in wcomp)
    lakes = [s for c, s in enumerate(wsizes) if c not in oceanic and s < OCEAN_MIN[m.d["size"]]]
    seas = [s for c, s in enumerate(wsizes) if c not in oceanic and s >= OCEAN_MIN[m.d["size"]]]
    return {"land": sum(sizes), "areas": len(sizes), "areas20": sum(1 for s in sizes if s >= 20),
            "big": big[:4], "lakes": len(lakes), "lakePlots": sum(lakes), "seas": len(seas), "seaPlots": sum(seas)}
