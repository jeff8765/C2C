# Census of a Civ4 WorldBuilder save: per-terrain plot counts, plot types, features, bonuses, improvements, rivers.
# Usage: python wb_census.py <path-to-.CivBeyondSwordWBSave> [--space-only]
import sys
import re
import io
from collections import Counter, defaultdict

path = sys.argv[1]
space_only = "--space-only" in sys.argv

EARTH = set("""TERRAIN_GRASSLAND TERRAIN_LUSH TERRAIN_PLAINS TERRAIN_BARREN TERRAIN_ROCKY TERRAIN_BADLAND TERRAIN_JAGGED
TERRAIN_DESERT TERRAIN_SCRUB TERRAIN_DUNES TERRAIN_SALT_FLATS TERRAIN_TAIGA TERRAIN_TUNDRA TERRAIN_PERMAFROST TERRAIN_ICE
TERRAIN_MARSH TERRAIN_MUDDY TERRAIN_COAST TERRAIN_COAST_POLAR TERRAIN_COAST_TROPICAL TERRAIN_OCEAN TERRAIN_OCEAN_POLAR
TERRAIN_OCEAN_TROPICAL TERRAIN_SEA TERRAIN_SEA_POLAR TERRAIN_SEA_TROPICAL TERRAIN_COAST_DEEP TERRAIN_COAST_DEEP_POLAR
TERRAIN_COAST_DEEP_TROPICAL TERRAIN_SEA_DEEP TERRAIN_SEA_DEEP_POLAR TERRAIN_SEA_DEEP_TROPICAL TERRAIN_TRENCH
TERRAIN_TRENCH_POLAR TERRAIN_TRENCH_TROPICAL TERRAIN_LAKE_SHORE TERRAIN_LAKE TERRAIN_PEAK TERRAIN_HILL""".split())

with io.open(path, 'r', encoding='latin-1') as f:
    text = f.read()

m = re.search(r'grid width=(\d+)\s+grid height=(\d+)', text)
W, H = int(m.group(1)), int(m.group(2))
wrap = re.search(r'wrap X=(\d)\s+wrap Y=(\d)', text)
print("FILE:", path)
print("grid %dx%d = %d plots; wrapX=%s wrapY=%s" % (W, H, W * H, wrap.group(1), wrap.group(2)))

plots = re.findall(r'BeginPlot(.*?)EndPlot', text, flags=re.S)
print("plots written:", len(plots))

terr_count = Counter()
terr_ptype = defaultdict(Counter)
terr_feat = defaultdict(Counter)
terr_bonus = defaultdict(Counter)
terr_impr = defaultdict(Counter)
terr_river = Counter()
terr_bbox = {}
terr_city = Counter()
for p in plots:
    xy = re.search(r'x=(\d+),\s*y=(\d+)', p)
    x, y = int(xy.group(1)), int(xy.group(2))
    t = re.search(r'TerrainType=(\w+)', p)
    terr = t.group(1) if t else "NONE"
    pt = re.search(r'PlotType=(\d+)', p)
    terr_count[terr] += 1
    terr_ptype[terr][pt.group(1) if pt else "?"] += 1
    f = re.search(r'FeatureType=(\w+)', p)
    if f:
        terr_feat[terr][f.group(1)] += 1
    b = re.search(r'BonusType=(\w+)', p)
    if b:
        terr_bonus[terr][b.group(1)] += 1
    i = re.search(r'ImprovementType=(\w+)', p)
    if i:
        terr_impr[terr][i.group(1)] += 1
    if 'isNOfRiver' in p or 'isWOfRiver' in p:
        terr_river[terr] += 1
    if 'BeginCity' in p:
        terr_city[terr] += 1
    bb = terr_bbox.get(terr)
    if bb is None:
        terr_bbox[terr] = [x, x, y, y]
    else:
        bb[0] = min(bb[0], x); bb[1] = max(bb[1], x); bb[2] = min(bb[2], y); bb[3] = max(bb[3], y)

print("\nPlotType legend: 0=PEAK 1=HILLS 2=LAND 3=OCEAN")
for terr, n in sorted(terr_count.items(), key=lambda kv: -kv[1]):
    if space_only and terr in EARTH:
        continue
    bb = terr_bbox[terr]
    print("\n%-30s %6d plots  ptypes=%s  bbox x[%d..%d] y[%d..%d]  riverPlots=%d cities=%d" % (
        terr, n, dict(terr_ptype[terr]), bb[0], bb[1], bb[2], bb[3], terr_river[terr], terr_city[terr]))
    if terr_feat[terr]:
        print("    features:", dict(terr_feat[terr].most_common()))
    if terr_bonus[terr]:
        print("    bonuses :", dict(terr_bonus[terr].most_common()))
    if terr_impr[terr]:
        print("    improvs :", dict(terr_impr[terr].most_common()))
