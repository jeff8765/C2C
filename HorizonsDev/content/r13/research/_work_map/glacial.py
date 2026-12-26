# Draft glaciation rules: the glacial state is a pure function of (baseline plot, thaw fraction), so every
# stage can be recomputed from the stored Holocene baseline.
from common import OCEAN, LAND, HILLS, PEAK
import shelf as S

# MGU.TerrainGenerator thresholds for the temperate climate, in nominal degrees (script latitude x 90)
ICE, PERMA, TUNDRA, TAIGA = 63.0, 57.0, 54.0, 49.5

PARAMS = {
    # name: shift of the cold lines (deg), width of the cold-steppe belt below the new taiga line (deg),
    #       lowest latitude of ice on peaks (deg), shelf rule, pluvial lakes on/off, tropical jungle -> savanna share
    "G1 gentle": dict(shift=7.0, steppe=5.0, peak_ice=45.0, shelf="S2 medium", pluvial=True, dry_tropics=0.0),
    "G2 glacial": dict(shift=13.5, steppe=8.0, peak_ice=35.0, shelf="S3 bold", pluvial=True, dry_tropics=0.33),
    "G3 deep": dict(shift=18.0, steppe=10.0, peak_ice=30.0, shelf="S3 bold", pluvial=True, dry_tropics=0.5),
    # G2 with lobed cold lines: each column's lines move by an extra +/- 4 deg (about 2 rows at Giant) x f
    "G2L lobed": dict(shift=13.5, steppe=8.0, peak_ice=35.0, shelf="S3 bold", pluvial=True, dry_tropics=0.33, lobes=4.0),
}

COLD_KEEP_FOREST = ("TERRAIN_TAIGA",)
FORESTS = ("FEATURE_FOREST", "FEATURE_FOREST_ANCIENT", "FEATURE_FOREST_YOUNG", "FEATURE_FOREST_BURNT", "FEATURE_JUNGLE",
           "FEATURE_BAMBOO", "FEATURE_SAVANNA", "FEATURE_VERY_TALL_GRASS", "FEATURE_SWAMP", "FEATURE_FLOOD_PLAINS",
           "FEATURE_CACTUS", "FEATURE_OASIS", "FEATURE_PEAT_BOG")
WET = {"TERRAIN_LUSH": "TERRAIN_GRASSLAND", "TERRAIN_MUDDY": "TERRAIN_PLAINS", "TERRAIN_MARSH": "TERRAIN_PLAINS"}
GREEN = {"TERRAIN_DESERT": "TERRAIN_SCRUB", "TERRAIN_DUNES": "TERRAIN_DESERT", "TERRAIN_SCRUB": "TERRAIN_PLAINS",
         "TERRAIN_BARREN": "TERRAIN_SCRUB", "TERRAIN_SALT_FLATS": "TERRAIN_MARSH"}
ARID = ("TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_SALT_FLATS", "TERRAIN_SCRUB")


def h(i, salt=0):
    """deterministic 0..99 per plot (no RNG: every stage must give the same answer)"""
    v = (i * 2654435761 + salt * 40503) & 0xFFFFFFFF
    return (v >> 13) % 100


ARID_ALL = ("TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_SALT_FLATS", "TERRAIN_SCRUB", "TERRAIN_BARREN", "TERRAIN_BADLAND")
MAX_PLUVIAL = 4


def pluvial_plots(m):
    """land that is lake water at the glacial maximum (Great Basin type, 28-45 deg): the MAX_PLUVIAL largest
    8-connected clusters of inland flat / hilly arid plots with >= 3 plots; a cluster of more than 6 keeps only the
    plots with >= 2 cluster neighbours. A pluvial lake is inland: no plot next to the sea."""
    pts = set()
    for i in m.earth:
        if m.pt[i] == OCEAN or m.pt[i] == PEAK or m.ter[i] not in ARID_ALL:
            continue
        if not (28.0 <= m.deg(i) <= 45.0):
            continue
        if any(m.pt[k] == OCEAN and not m.lake[k] for k in m.nb(i)):
            continue
        pts.add(i)
    clusters = []
    seen = set()
    for i in sorted(pts):
        if i in seen:
            continue
        st, c = [i], []
        seen.add(i)
        while st:
            j = st.pop()
            c.append(j)
            for k in m.nb(j):
                if k in pts and k not in seen:
                    seen.add(k)
                    st.append(k)
        if len(c) >= 3:
            clusters.append(c)
    clusters.sort(key=lambda c: (-len(c), min(c)))
    out = set()
    for c in clusters[:MAX_PLUVIAL]:
        cs = set(c)
        if len(c) > 6:
            c = [i for i in c if sum(1 for k in m.nb(i) if k in cs) >= 2]
        out |= set(c)
    return out


class Glacier(object):
    def __init__(self, m, pname):
        self.m = m
        self.p = PARAMS[pname]
        self.shelf = S.shelf(m, self.p["shelf"])           # plot -> drowning key
        self.pluvial = pluvial_plots(m) if self.p["pluvial"] else set()

    def state(self, f):
        """f = 1.0 glacial maximum ... 0.0 Holocene baseline.  Returns plot -> (plotType, terrain, feature, class)
        for every plot that differs from the baseline."""
        m, p = self.m, self.p
        d0 = p["shift"] * f
        lobes = p.get("lobes", 0.0)
        out = {}
        # sea level: the shelf drowns in key order; key 1 first, bridges (21..23) last
        keys = sorted(set(self.shelf.values()))
        if f > 0:
            # fraction f of the shelf still dry: the plots with the highest keys
            ordered = sorted(self.shelf, key=lambda i: (self.shelf[i], h(i, 7)))
            n_dry = int(round(len(ordered) * f))
            dry = set(ordered[len(ordered) - n_dry:])
        else:
            dry = set()
        for i in m.earth:
            lat = m.deg(i)
            d = d0 + lobes * f * lobe(m, i % m.W)
            taiga = TAIGA - d
            steppe = taiga - p["steppe"] * f
            pt0 = m.pt[i]
            ter0 = m.ter[i]
            ft0 = m.feat[i]
            pt, ter, ft, cls = pt0, ter0, ft0, None
            if i in dry:
                pt, ter, ft, cls = LAND, "TERRAIN_GRASSLAND" if lat < taiga else "TERRAIN_TUNDRA", None, "shelf"
                pt0 = LAND          # a dry shelf plot is cooled like any land below
            if pt0 == OCEAN:
                continue
            if f > 0 and i in self.pluvial and cls is None and lat < taiga:
                # pluvial lakes fill at the maximum and shrink back to salt flats in the second half of the thaw
                if f >= 0.5 or (f >= 0.25 and sum(1 for k in m.nb(i) if k in self.pluvial) >= 3):
                    out[i] = (OCEAN, "TERRAIN_LAKE", None, "pluvial lake")
                    continue
            bn = band(lat, d)
            b0 = band(lat, 0.0)
            peak_ice = pt0 == PEAK and lat >= p["peak_ice"] + (ICE - p["peak_ice"]) * (1 - f)
            if peak_ice and ter != "TERRAIN_ICE":
                ter, cls = "TERRAIN_ICE", cls or "mountain ice"
            elif bn != b0 or cls == "shelf":
                if bn == "ice":
                    ter, cls = "TERRAIN_ICE", cls or "ice"
                elif bn == "perma":
                    ter, cls = "TERRAIN_PERMAFROST", cls or "permafrost"
                elif bn == "tundra":
                    ter, cls = ("TERRAIN_JAGGED" if pt0 == HILLS and h(i) < 24 else "TERRAIN_TUNDRA"), cls or "tundra"
                elif bn == "taiga":
                    ter, cls = ("TERRAIN_JAGGED" if pt0 == HILLS and h(i) < 24 else "TERRAIN_TAIGA"), cls or "taiga"
            if bn == "warm" and lat >= steppe and f > 0:
                if ter in WET:
                    ter, cls = WET[ter], cls or "steppe"
                if ft in FORESTS and h(i, 3) < 60:
                    ft, cls = None, cls or "steppe"
            elif bn == "warm" and 10.0 <= lat < 30.0 and 0.2 <= f <= 0.6 and ter in GREEN:
                # the African humid period (14,600 - 5,000 years ago): arid plots of the low latitudes turn green in
                # the middle of the thaw and dry again at the end (or in Act II's first epoch)
                if ter == "TERRAIN_SALT_FLATS" and not any(m.pt[k] == OCEAN and not m.lake[k] for k in m.nb(i)):
                    out[i] = (OCEAN, "TERRAIN_LAKE", None, "green lake")
                    continue
                ter, cls = GREEN[ter], "green"
            elif bn == "warm" and lat < 20.0 and ft == "FEATURE_JUNGLE" and h(i, 5) < 100 * p["dry_tropics"] * f:
                ft, cls = "FEATURE_SAVANNA", cls or "dry tropics"
            if ter != ter0 and ter in ("TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_TUNDRA") and ft in FORESTS:
                ft = None
            if ter != ter0 and ter in ("TERRAIN_TAIGA", "TERRAIN_JAGGED") and ft in FORESTS and ft not in ("FEATURE_FOREST", "FEATURE_FOREST_ANCIENT", "FEATURE_FOREST_YOUNG"):
                ft = None
            if (pt, ter, ft) != (m.pt[i], m.ter[i], m.feat[i]):
                out[i] = (pt, ter, ft, cls or "other")
        return out


def lobe(m, x):
    """smooth -1..1 offset per column, fixed per map (two sines with phases from the seed)"""
    import math
    s = m.d["seed"]
    return 0.6 * math.sin(2 * math.pi * x / 23.0 + s * 1.7) + 0.4 * math.sin(2 * math.pi * x / 9.0 + s * 0.9)


def band(lat, d):
    if lat >= ICE - d:
        return "ice"
    if lat >= PERMA - d:
        return "perma"
    if lat >= TUNDRA - d:
        return "tundra"
    if lat >= TAIGA - d:
        return "taiga"
    return "warm"
