# Section D: preview pictures of one Giant seed - Earth disc only, one 6x6 square per plot, north up.
# Usage: python render.py <seed> [set name]
import sys
from PIL import Image, ImageDraw
from common import maps, M, OCEAN, PEAK, HILLS
import glacial as GL
import analyze_c as AC

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 2
PNAME = sys.argv[2] if len(sys.argv) > 2 else "G2 glacial"
PX = 6
STAGES = ((1.0, "glacial maximum (f 1.0)"), (0.6, "thaw stage 2 (f 0.6)"), (0.4, "thaw stage 3 (f 0.4)"), (0.0, "Holocene baseline (f 0)"))

TC = {
    "TERRAIN_ICE": (245, 248, 252), "TERRAIN_PERMAFROST": (196, 200, 214), "TERRAIN_TUNDRA": (160, 150, 128),
    "TERRAIN_JAGGED": (120, 116, 112), "TERRAIN_TAIGA": (78, 118, 96), "TERRAIN_GRASSLAND": (112, 172, 72),
    "TERRAIN_LUSH": (60, 170, 60), "TERRAIN_PLAINS": (176, 178, 92), "TERRAIN_SCRUB": (196, 176, 112),
    "TERRAIN_DESERT": (226, 206, 140), "TERRAIN_DUNES": (240, 222, 160), "TERRAIN_SALT_FLATS": (236, 226, 220),
    "TERRAIN_BARREN": (170, 140, 104), "TERRAIN_ROCKY": (150, 128, 100), "TERRAIN_BADLAND": (176, 116, 80),
    "TERRAIN_MARSH": (96, 128, 88), "TERRAIN_MUDDY": (128, 132, 76),
}
SEA = (24, 52, 110)
COAST = (52, 96, 160)
LAKE = (70, 170, 210)
SPACE = (0, 0, 0)
FOREST = (34, 92, 40)
JUNGLE = (16, 70, 30)
SHELF_EDGE = (230, 120, 30)
FORESTS = ("FEATURE_FOREST", "FEATURE_FOREST_ANCIENT", "FEATURE_FOREST_YOUNG", "FEATURE_FOREST_BURNT", "FEATURE_BAMBOO")


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def render(m, st, title, shelf_now):
    pt, ter, ft = AC.view(m, st)
    ys = [i // m.W for i in m.disc]
    xs = [i % m.W for i in m.disc]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w = (x1 - x0 + 1) * PX
    h = (y1 - y0 + 1) * PX
    img = Image.new("RGB", (w, h + 18), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((4, 3), "%s - %s, seed %d" % (title, PNAME, m.d["seed"]), fill=(0, 0, 0))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            i = y * m.W + x
            px, py = (x - x0) * PX, 18 + (y1 - y) * PX      # north (high y) up
            if i not in m.disc:
                c = SPACE
            elif pt[i] == OCEAN:
                if ter[i] in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE") or (m.lake[i] and i not in st):
                    c = LAKE
                elif any(pt[k] != OCEAN and k in m.disc for k in m.nb(i)):
                    c = COAST
                else:
                    c = SEA
            else:
                c = TC.get(ter[i], (255, 0, 255))
                if pt[i] == HILLS:
                    c = shade(c, 0.82)
                if pt[i] == PEAK:
                    c = (60, 50, 50) if ter[i] != "TERRAIN_ICE" else (200, 205, 215)
            d.rectangle([px, py, px + PX - 1, py + PX - 1], fill=c)
            if i in m.disc and pt[i] != OCEAN:
                if ft[i] in FORESTS:
                    d.rectangle([px + 1, py + 1, px + PX - 2, py + PX - 2], fill=FOREST)
                elif ft[i] == "FEATURE_JUNGLE":
                    d.rectangle([px + 1, py + 1, px + PX - 2, py + PX - 2], fill=JUNGLE)
                elif pt[i] == PEAK:
                    d.polygon([(px, py + PX - 1), (px + PX // 2, py), (px + PX - 1, py + PX - 1)], fill=shade(c, 0.6))
                if i in shelf_now:
                    d.rectangle([px, py, px + PX - 1, py + PX - 1], outline=SHELF_EDGE)
            if m.d["nOf"][i] or m.d["wOf"][i]:
                if i in m.disc and pt[i] != OCEAN:
                    d.point((px + PX // 2, py + PX // 2), fill=(40, 120, 230))
    return img


def legend():
    items = [("sea", SEA), ("coast water", COAST), ("lake", LAKE)] + [(k.replace("TERRAIN_", "").lower().replace("_", " "), v) for k, v in TC.items()] + \
            [("forest (centre)", FOREST), ("jungle (centre)", JUNGLE), ("peak", (60, 50, 50)), ("hills = darker", shade(TC["TERRAIN_GRASSLAND"], 0.82)),
             ("dry shelf (orange edge)", SHELF_EDGE), ("river (blue dot)", (40, 120, 230))]
    img = Image.new("RGB", (190, 14 * len(items) + 8), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for k, (name, c) in enumerate(items):
        y = 4 + 14 * k
        d.rectangle([4, y, 14, y + 10], fill=c, outline=(0, 0, 0))
        d.text((20, y), name, fill=(0, 0, 0))
    return img


def main():
    m = [M(d) for d in maps(6) if d["seed"] == SEED][0]
    g = GL.Glacier(m, PNAME)
    pics = []
    for f, title in STAGES:
        st = g.state(f)
        shelf_now = set(i for i, v in st.items() if v[3] == "shelf")
        img = render(m, st, title, shelf_now)
        name = "preview_seed%d_%s_f%02d.png" % (SEED, PNAME.split()[0], int(f * 10))
        img.save(name)
        pics.append(img)
        print(name, len(st))
    lg = legend()
    lg.save("preview_legend.png")
    W = sum(p.size[0] for p in pics[:2]) + lg.size[0]
    H = max(p.size[1] for p in pics) * 2
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    sheet.paste(pics[0], (0, 0))
    sheet.paste(pics[1], (pics[0].size[0], 0))
    sheet.paste(pics[2], (0, pics[0].size[1]))
    sheet.paste(pics[3], (pics[0].size[0], pics[0].size[1]))
    sheet.paste(lg, (pics[0].size[0] * 2, 0))
    sheet.save("preview_seed%d_%s_sheet.png" % (SEED, PNAME.split()[0]))


if __name__ == "__main__":
    main()
