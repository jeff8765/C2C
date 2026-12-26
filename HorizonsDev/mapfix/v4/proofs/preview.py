# Preview sheet of the six Act I states (decision 10) on Giant seed 2, drawn from results\r_s6_seed2.json
# (written by prove_v4.py with DM_DUMP=1: the states there were rebuilt from the map's stored plot data alone).
# Earth disc only, 5 x 5 pixels per plot, north up. Output: results\preview_seed2_T0-T5.png
import json
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PX = 5
TC = {
	"TERRAIN_ICE": (245, 248, 252), "TERRAIN_PERMAFROST": (196, 200, 214), "TERRAIN_TUNDRA": (160, 150, 128),
	"TERRAIN_JAGGED": (120, 116, 112), "TERRAIN_TAIGA": (78, 118, 96), "TERRAIN_GRASSLAND": (112, 172, 72),
	"TERRAIN_LUSH": (60, 170, 60), "TERRAIN_PLAINS": (176, 178, 92), "TERRAIN_SCRUB": (196, 176, 112),
	"TERRAIN_DESERT": (226, 206, 140), "TERRAIN_DUNES": (240, 222, 160), "TERRAIN_SALT_FLATS": (236, 226, 220),
	"TERRAIN_BARREN": (170, 140, 104), "TERRAIN_ROCKY": (150, 128, 100), "TERRAIN_BADLAND": (176, 116, 80),
	"TERRAIN_MARSH": (96, 128, 88), "TERRAIN_MUDDY": (128, 132, 76), "TERRAIN_HZ_SHELF": (214, 196, 150),
}
SEA = (24, 52, 110)
COAST = (52, 96, 160)
LAKE = (70, 170, 210)
SEAICE = (176, 200, 226)
FOREST = (34, 92, 40)
JUNGLE = (16, 70, 30)
SHELF_EDGE = (230, 120, 30)
FORESTS = ("FEATURE_FOREST", "FEATURE_FOREST_ANCIENT", "FEATURE_FOREST_YOUNG", "FEATURE_FOREST_BURNT", "FEATURE_BAMBOO")
TITLES = {"T0": "T0 start (glacial maximum)", "T1": "T1 The First Warmth (col 6)", "T2": "T2 The Cold Returns (col 9)",
	"T3": "T3 Dawn of the Holocene (col 12)", "T4": "T4 The Great Drowning (col 15)", "T5": "T5 The Climatic Optimum (col 18)"}


def shade(c, k):
	return tuple(max(0, min(255, int(v * k))) for v in c)


def main():
	with open(os.path.join(HERE, "results", "r_s6_seed2.json")) as f:
		r = json.load(f)
	d = r["dump"]
	W = 164
	tn, fn = d["TERRAINS"], d["FEATURES"]
	disc = set(d["disc"])
	bpt, bter, bft = d["base"]
	shelf = set(d["shelf"])
	starts20 = set(d["starts"]["20"])
	xs = [i % W for i in disc]
	ys = [i // W for i in disc]
	x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
	pics = []
	for sid in ("T0", "T1", "T2", "T3", "T4", "T5"):
		st = dict((i, v) for i, v in d["states"][sid])
		pt = list(bpt)
		ter = list(bter)
		ft = list(bft)
		for i, (p, t, f) in st.items():
			pt[i], ter[i], ft[i] = p, t, f
		img = Image.new("RGB", ((x1 - x0 + 1) * PX, (y1 - y0 + 1) * PX + 16), (255, 255, 255))
		dr = ImageDraw.Draw(img)
		land = sum(1 for i in disc if pt[i] != 3)
		dr.text((4, 2), "%s - land %d, changed %d" % (TITLES[sid], land, len(st)), fill=(0, 0, 0))
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				i = y * W + x
				px, py = (x - x0) * PX, 16 + (y1 - y) * PX
				if i not in disc:
					continue
				nm = tn[ter[i]]
				fe = fn[ft[i]] if ft[i] >= 0 else ""
				if pt[i] == 3:
					if nm in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE"):
						c = LAKE
					elif fe == "FEATURE_ICE":
						c = SEAICE
					elif nm.startswith("TERRAIN_COAST"):
						c = COAST
					else:
						c = SEA
				else:
					c = TC.get(nm, (255, 0, 255))
					if pt[i] == 1:
						c = shade(c, 0.82)
					if pt[i] == 0:
						c = (60, 50, 50) if nm != "TERRAIN_ICE" else (200, 205, 215)
				dr.rectangle([px, py, px + PX - 1, py + PX - 1], fill=c)
				if pt[i] != 3:
					if fe in FORESTS:
						dr.rectangle([px + 1, py + 1, px + PX - 2, py + PX - 2], fill=FOREST)
					elif fe == "FEATURE_JUNGLE":
						dr.rectangle([px + 1, py + 1, px + PX - 2, py + PX - 2], fill=JUNGLE)
					if i in shelf:
						dr.rectangle([px, py, px + PX - 1, py + PX - 1], outline=SHELF_EDGE)
				if sid == "T0" and i in starts20:
					dr.rectangle([px - 1, py - 1, px + PX, py + PX], outline=(220, 0, 0))
		pics.append(img)
	items = [("sea", SEA), ("coast water", COAST), ("sea ice", SEAICE), ("lake", LAKE)] + \
		[(k.replace("TERRAIN_", "").replace("HZ_SHELF", "SHELF PLAIN").lower().replace("_", " "), v) for k, v in TC.items()] + \
		[("forest (centre)", FOREST), ("jungle (centre)", JUNGLE), ("peak", (60, 50, 50)), ("dry shelf (orange edge)", SHELF_EDGE),
		("capital, 20 civs (red, T0)", (220, 0, 0))]
	lg = Image.new("RGB", (200, 14 * len(items) + 8), (255, 255, 255))
	dl = ImageDraw.Draw(lg)
	for k, (name, c) in enumerate(items):
		yy = 4 + 14 * k
		dl.rectangle([4, yy, 14, yy + 10], fill=c, outline=(0, 0, 0))
		dl.text((20, yy), name, fill=(0, 0, 0))
	w, h = pics[0].size
	sheet = Image.new("RGB", (3 * w + lg.size[0], 2 * h), (255, 255, 255))
	for k, p in enumerate(pics):
		sheet.paste(p, ((k % 3) * w, (k // 3) * h))
	sheet.paste(lg, (3 * w, 0))
	out = os.path.join(HERE, "results", "preview_seed2_T0-T5.png")
	sheet.save(out)
	print(out, sheet.size)


if __name__ == "__main__":
	main()
