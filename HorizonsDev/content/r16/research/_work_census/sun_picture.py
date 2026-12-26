"""PNG of the player's map (save copy) around the Sun and Mercury, plus the whole map small. Read only."""
import json
from PIL import Image, ImageDraw

W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research\_work_census"
OUT = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research"
g = json.load(open(W + r"\save_grid.json"))
grid = {tuple(map(int, k.split(','))): v for k, v in g.items()}
N = 1 + max(x for x, y in grid)
sun = [k for k, v in grid.items() if v[0] == 'TERRAIN_SUN']


def dsun(x, y):
    return min(max(abs(x - a), abs(y - b)) for a, b in sun)


COL = {
    'TERRAIN_SUN': (255, 200, 40), 'TERRAIN_INNER_SOLAR_SYSTEM': (20, 20, 45), 'TERRAIN_OUTER_SOLAR_SYSTEM': (10, 10, 28),
    'TERRAIN_CISLUNAR_SPACE': (35, 35, 70), 'TERRAIN_ORBIT': (60, 60, 100), 'TERRAIN_MERCURY': (150, 130, 120),
    'TERRAIN_ASTEROID_SURFACE': (140, 110, 80), 'TERRAIN_TRANSNEPTUNIAN_SPACE': (5, 5, 15),
}


def colour(v):
    t = v[0]
    if t in COL:
        return COL[t]
    if 'VENUS' in t:
        return (210, 170, 90)
    if 'MARTIAN' in t:
        return (190, 80, 50)
    if 'LUNAR' in t:
        return (170, 170, 170)
    if 'OCEAN' in t or 'SEA' in t or 'COAST' in t or 'LAKE' in t:
        return (30, 70, 160)
    if t in ('TERRAIN_JUPITER', 'TERRAIN_SATURN', 'TERRAIN_URANUS', 'TERRAIN_NEPTUNE'):
        return (180, 150, 110)
    return (60, 140, 60)


# 1. close-up: x 0..34, y 40..100, 16 px a plot
x0, x1, y0, y1, S = 0, 34, 40, 100, 16
img = Image.new('RGB', ((x1 - x0 + 1) * S, (y1 - y0 + 1) * S + 40), (0, 0, 0))
d = ImageDraw.Draw(img)
for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
        v = grid.get((x, y))
        if not v:
            continue
        # game y grows northwards; draw north up
        px, py = (x - x0) * S, (y1 - y) * S
        c = colour(v)
        dd = dsun(x, y) if v[0] != 'TERRAIN_SUN' else 0
        if v[0] == 'TERRAIN_INNER_SOLAR_SYSTEM' and dd == 1:
            c = (90, 40, 40)
        elif v[0] == 'TERRAIN_INNER_SOLAR_SYSTEM' and dd == 2:
            c = (70, 40, 60)
        d.rectangle([px, py, px + S - 2, py + S - 2], fill=c)
        if v[1] == 'FEATURE_ASTEROIDS':
            d.ellipse([px + 4, py + 4, px + S - 6, py + S - 6], fill=(200, 200, 200))
        if v[1] and v[1] != 'FEATURE_ASTEROIDS':
            d.rectangle([px + 5, py + 5, px + S - 7, py + S - 7], outline=(255, 0, 255))
        if v[2]:
            d.rectangle([px + 2, py + 2, px + 6, py + 6], fill=(0, 255, 0))
for y in range(y0, y1 + 1, 5):
    d.text((2, (y1 - y) * S + 2), str(y), fill=(255, 255, 255))
for x in range(x0, x1 + 1, 5):
    d.text(((x - x0) * S + 2, (y1 - y0 + 1) * S + 2), str(x), fill=(255, 255, 255))
d.text((2, (y1 - y0 + 1) * S + 18), 'yellow Sun; red ring d1; purple ring d2; grey dot asteroid; magenta box other feature; green bonus', fill=(255, 255, 255))
img.save(OUT + r"\census_sun_giant_save.png")

# 2. whole map, 4 px a plot
S2 = 4
im2 = Image.new('RGB', (N * S2, N * S2), (0, 0, 0))
d2 = ImageDraw.Draw(im2)
for (x, y), v in grid.items():
    px, py = x * S2, (N - 1 - y) * S2
    c = colour(v)
    if v[4] != -1:
        c = (min(255, c[0] + 80), c[1], c[2])
    d2.rectangle([px, py, px + S2 - 1, py + S2 - 1], fill=c)
d2.rectangle([x0 * S2, (N - 1 - y1) * S2, (x1 + 1) * S2, (N - y0) * S2], outline=(255, 255, 255))
im2.save(OUT + r"\census_whole_map_save.png")
print('ok', N)
