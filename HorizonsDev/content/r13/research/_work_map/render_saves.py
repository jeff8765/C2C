# Pictures of the real game's Ice Age maps from two bench saves (copies in saves\; read only).
#   python -B render_saves.py   -> content\r13\pictures\game_T0_iceage.png, game_T5_after_thaw.png, game_T0_T5_sheet.png
# Reader: HZ\engine\savetools (c2csave.raw_body, save_rows.objects / elements), the same fields save_culture.py reads.
import os
import struct
import sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HZ, "engine", "savetools"))
sys.path.insert(0, os.path.join(HZ, "staging", "DM", "Python", "Contrib"))
import c2csave  # noqa: E402
import save_rows  # noqa: E402
import HzDeepTimeRules as R  # noqa: E402

OUT = os.path.join(HZ, "content", "r13", "pictures")
PX = 6
u = struct.unpack_from

TC = {
	"TERRAIN_ICE": (245, 248, 252), "TERRAIN_PERMAFROST": (196, 200, 214), "TERRAIN_TUNDRA": (160, 150, 128),
	"TERRAIN_JAGGED": (120, 116, 112), "TERRAIN_TAIGA": (78, 118, 96), "TERRAIN_GRASSLAND": (112, 172, 72),
	"TERRAIN_LUSH": (60, 170, 60), "TERRAIN_PLAINS": (176, 178, 92), "TERRAIN_SCRUB": (196, 176, 112),
	"TERRAIN_DESERT": (226, 206, 140), "TERRAIN_DUNES": (240, 222, 160), "TERRAIN_SALT_FLATS": (236, 226, 220),
	"TERRAIN_BARREN": (170, 140, 104), "TERRAIN_ROCKY": (150, 128, 100), "TERRAIN_BADLAND": (176, 116, 80),
	"TERRAIN_MARSH": (96, 128, 88), "TERRAIN_MUDDY": (128, 132, 76), "TERRAIN_HZ_SHELF": (236, 150, 60),
}
SEA = (24, 52, 110)
COAST = (52, 96, 160)
LAKE = (70, 170, 210)
SEAICE = (176, 200, 226)
FOREST = (34, 92, 40)
JUNGLE = (16, 70, 30)
RIVER = (40, 120, 230)
CITY = (200, 0, 0)
FORESTS = ("FEATURE_FOREST", "FEATURE_FOREST_ANCIENT", "FEATURE_FOREST_YOUNG", "FEATURE_FOREST_BURNT", "FEATURE_BAMBOO")
EARTH = set("TERRAIN_" + t for t in R.EARTH_TERRAINS)


def class_map(head, ct_want):
	pos = 0
	while True:
		at = head.find(b'\xfd\xff\xff\xff', pos)
		if at < 0:
			return []
		ct, cnt = u('<ii', head, at + 4)
		if ct == ct_want and 0 < cnt < 20000:
			out = []
			p = at + 12
			for _ in range(cnt):
				n = u('<i', head, p)[0]
				out.append(head[p + 4:p + 4 + n].decode('latin-1'))
				p += 4 + n
			return out
		pos = at + 4


def read(path):
	data = open(path, 'rb').read()
	head = data[:c2csave._body_start(data)]
	FEAT, TERR = class_map(head, 18), class_map(head, 21)
	raw = c2csave.raw_body(path)
	names = save_rows.all_names(path, raw)

	def val(t, off, n):
		if n == 1:
			return u('<b', raw, off)[0]
		if n == 2:
			return u('<h', raw, off)[0]
		if n == 4:
			return u('<i', raw, off)[0]
		if t == 32:
			return u('<i', raw, off + 4)[0]
		return None

	def objs(cls, keys):
		out = []
		for start, end in save_rows.objects(raw, cls):
			o = {}
			for name, t, off, n in save_rows.elements(raw, start, end, names):
				k = name.split('::')[-1]
				if k in keys and k not in o:
					o[k] = val(t, off, n)
			out.append(o)
		return out

	plots = {}
	for p in objs('CvPlot::write', ('m_iX', 'm_iY', 'm_ePlotType', 'm_bNOfRiver', 'm_bWOfRiver', 'm_eTerrainType', 'm_eFeatureType')):
		p['ter'] = TERR[p['m_eTerrainType']] if 0 <= p.get('m_eTerrainType', -1) < len(TERR) else '?'
		f = p.get('m_eFeatureType', -1)
		p['feat'] = FEAT[f] if f is not None and 0 <= f < len(FEAT) else ''
		plots[(p['m_iX'], p['m_iY'])] = p
	cities = objs('CvCity::write', ('m_iX', 'm_iY', 'm_eOwner', 'm_iID'))
	players = objs('CvPlayer::write', ('m_eID', 'm_iCapitalCityID'))
	caps = set()
	for k, pl in enumerate(players):
		owner = pl.get('m_eID', k)
		if pl.get('m_iCapitalCityID', -1) is not None and pl.get('m_iCapitalCityID', -1) >= 0:
			caps.add((owner, pl['m_iCapitalCityID']))
	for c in cities:
		c['capital'] = (c.get('m_eOwner'), c.get('m_iID')) in caps
	return plots, cities


DISC = [81.5, 49.0]


def indisc(x, y):
	return (x - DISC[0]) ** 2 + (y - DISC[0]) ** 2 <= DISC[1] ** 2


def render(plots, cities, title, box):
	x0, x1, y0, y1 = box
	img = Image.new("RGB", ((x1 - x0 + 1) * PX, (y1 - y0 + 1) * PX + 18), (255, 255, 255))
	d = ImageDraw.Draw(img)
	stat = {"land": 0, "ice": 0, "shelf": 0, "seaice": 0, "lake": 0}
	for (x, y), p in plots.items():
		if not (x0 <= x <= x1 and y0 <= y <= y1) or p['ter'] not in EARTH or not indisc(x, y):
			continue
		px, py = (x - x0) * PX, 18 + (y1 - y) * PX
		nm, fe, pt = p['ter'], p['feat'], p['m_ePlotType']
		if pt == 3:
			if nm in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE"):
				c = LAKE
				stat["lake"] += 1
			elif fe == "FEATURE_ICE":
				c = SEAICE
				stat["seaice"] += 1
			elif nm.startswith("TERRAIN_COAST"):
				c = COAST
			else:
				c = SEA
		else:
			stat["land"] += 1
			stat["ice"] += nm == "TERRAIN_ICE"
			stat["shelf"] += nm == "TERRAIN_HZ_SHELF"
			c = TC.get(nm, (255, 0, 255))
			if pt == 1:
				c = tuple(int(v * 0.82) for v in c)
			if pt == 0:
				c = (60, 50, 50) if nm != "TERRAIN_ICE" else (200, 205, 215)
		d.rectangle([px, py, px + PX - 1, py + PX - 1], fill=c)
		if pt != 3:
			if fe in FORESTS:
				d.rectangle([px + 2, py + 2, px + PX - 3, py + PX - 3], fill=FOREST)
			elif fe == "FEATURE_JUNGLE":
				d.rectangle([px + 2, py + 2, px + PX - 3, py + PX - 3], fill=JUNGLE)
			elif fe == "FEATURE_ICE":
				d.rectangle([px + 2, py + 2, px + PX - 3, py + PX - 3], fill=(250, 252, 255))
		# river edges: N of this plot = top edge of the plot below? (save flag: river on the plot's south edge / west edge)
		if p.get('m_bNOfRiver'):
			d.line([px, py + PX - 1, px + PX - 1, py + PX - 1], fill=RIVER)
		if p.get('m_bWOfRiver'):
			d.line([px + PX - 1, py, px + PX - 1, py + PX - 1], fill=RIVER)
	for c in cities:
		x, y = c.get('m_iX'), c.get('m_iY')
		if x is None or not (x0 <= x <= x1 and y0 <= y <= y1):
			continue
		cx, cy = (x - x0) * PX + PX // 2, 18 + (y1 - y) * PX + PX // 2
		d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=CITY)
		if c['capital']:
			d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=(0, 0, 0), width=2)
	ncity = sum(1 for c in cities if c.get('m_iX') is not None and x0 <= c['m_iX'] <= x1)
	d.text((4, 3), "%s - Earth land %d, ice %.1f %%, Shelf Plain %d, sea ice %d, lake %d, cities %d" % (
		title, stat["land"], 100.0 * stat["ice"] / max(1, stat["land"]), stat["shelf"], stat["seaice"], stat["lake"], ncity), fill=(0, 0, 0))
	return img, stat


def legend():
	items = [("sea", SEA), ("coast water", COAST), ("sea ice", SEAICE), ("lake", LAKE)] + \
		[(k.replace("TERRAIN_", "").replace("HZ_SHELF", "SHELF PLAIN").lower().replace("_", " "), v) for k, v in TC.items()] + \
		[("forest (centre)", FOREST), ("jungle (centre)", JUNGLE), ("peak", (60, 50, 50)), ("river edge", RIVER),
		("city (dot)", CITY), ("capital (black ring)", (0, 0, 0))]
	img = Image.new("RGB", (190, 14 * len(items) + 8), (255, 255, 255))
	d = ImageDraw.Draw(img)
	for k, (name, c) in enumerate(items):
		y = 4 + 14 * k
		d.rectangle([4, y, 14, y + 10], fill=c, outline=(0, 0, 0))
		d.text((20, y), name, fill=(0, 0, 0))
	return img


def main():
	os.makedirs(OUT, exist_ok=True)
	saves = (("C1_ice", "T0 Ice Age start (bench save C1, turn 3)", "game_T0_iceage.png"),
		("C23_end", "after T5 (bench save C23, turn 509)", "game_T5_after_thaw.png"))
	data = [read(os.path.join(HERE, "saves", s + ".CivBeyondSwordSave")) for s, _, _ in saves]
	G = max(x for x, y in data[0][0]) + 1
	DISC[0] = (G - 1) / 2.0
	DISC[1] = 0.5903365853658536 * G / 2.0 + 0.5	# C2C_Sol geometry: Earth disc radius rEarth x rx (48.4 at 164)
	xs = [x for pl, _ in data for (x, y), p in pl.items() if p['ter'] in EARTH and indisc(x, y)]
	ys = [y for pl, _ in data for (x, y), p in pl.items() if p['ter'] in EARTH and indisc(x, y)]
	box = (min(xs), max(xs), min(ys), max(ys))
	pics = []
	for (s, title, fn), (pl, ci) in zip(saves, data):
		img, stat = render(pl, ci, title, box)
		img.save(os.path.join(OUT, fn))
		pics.append(img)
		print(fn, box, stat, "cities", len(ci), "capitals", sum(1 for c in ci if c['capital']),
			"grid", max(x for x, y in pl) + 1, max(y for x, y in pl) + 1)
	lg = legend()
	w, h = pics[0].size
	sheet = Image.new("RGB", (2 * w + lg.size[0], max(h, lg.size[1])), (255, 255, 255))
	sheet.paste(pics[0], (0, 0))
	sheet.paste(pics[1], (w, 0))
	sheet.paste(lg, (2 * w, 0))
	sheet.save(os.path.join(OUT, "game_T0_T5_sheet.png"))
	print("sheet", sheet.size)


if __name__ == "__main__":
	main()
