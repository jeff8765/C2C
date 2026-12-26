# ASCII excerpt of a WorldBuilder save: terrain letter per plot, feature overlay in a second grid.
import io, re, sys
path = sys.argv[1]
y0, y1 = int(sys.argv[2]), int(sys.argv[3])
x0, x1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 123)
text = io.open(path, 'r', encoding='latin-1').read()
T = {}
F = {}
PT = {}
for p in re.findall(r'BeginPlot(.*?)EndPlot', text, flags=re.S):
    m = re.search(r'x=(\d+),\s*y=(\d+)', p)
    x, y = int(m.group(1)), int(m.group(2))
    if not (y0 <= y <= y1 and x0 <= x <= x1):
        continue
    t = re.search(r'TerrainType=(\w+)', p)
    T[(x, y)] = t.group(1) if t else "?"
    f = re.search(r'FeatureType=(\w+)', p)
    if f:
        F[(x, y)] = f.group(1)
    pt = re.search(r'PlotType=(\d+)', p)
    PT[(x, y)] = pt.group(1) if pt else "?"
letters = {
 "TERRAIN_OUTER_SOLAR_SYSTEM": ".", "TERRAIN_INNER_SOLAR_SYSTEM": ",", "TERRAIN_TRANSNEPTUNIAN_SPACE": ":", "TERRAIN_CISLUNAR_SPACE": "'", "TERRAIN_ORBIT": "=",
 "TERRAIN_JUPITER": "J", "TERRAIN_SATURN": "S", "TERRAIN_URANUS": "U", "TERRAIN_NEPTUNE": "N", "TERRAIN_TITAN": "T", "TERRAIN_METHANE_OCEAN": "m",
 "TERRAIN_IO": "i", "TERRAIN_EUROPA": "e", "TERRAIN_GANYMEDE": "g", "TERRAIN_CALLISTO": "c", "TERRAIN_ENCELADUS": "n", "TERRAIN_UMBRIEL": "u", "TERRAIN_TRITON": "t",
 "TERRAIN_KUIPER_BELT_OBJECT": "k", "TERRAIN_ASTEROID_SURFACE": "a", "TERRAIN_SUN": "O", "TERRAIN_MERCURY": "M", "TERRAIN_SUBSURFACE_OCEAN": "s", "TERRAIN_LAVA_OCEAN": "l",
 "TERRAIN_VENUS": "V", "TERRAIN_VENUS_LOWLANDS": "v", "TERRAIN_VENUS_HIGHLANDS": "W", "TERRAIN_TRANSTELLAR_SPACE": "~",
}
fl = {"FEATURE_ASTEROIDS": "*", "FEATURE_PLANETARY_RING": "o", "FEATURE_SMALL_MOON": "@", "FEATURE_OORT_CLOUD": "#", "FEATURE_SEDNOID": "$",
      "FEATURE_CRATER_SMALL": "1", "FEATURE_CRATER_MEDIUM": "2", "FEATURE_CRATER_LARGE": "3"}
for y in range(y1, y0 - 1, -1):
    row = ""
    for x in range(x0, x1 + 1):
        t = T.get((x, y), " ")
        ch = letters.get(t)
        if ch is None:
            if t.startswith("TERRAIN_LUNAR"): ch = "L"
            elif t.startswith("TERRAIN_MARTIAN"): ch = "R"
            else: ch = "E"
        f = F.get((x, y))
        if f:
            ch = fl.get(f, "?")
        row += ch
    print("%3d %s" % (y, row))
