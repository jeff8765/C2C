# Patch 13.1 g / h, before / after pictures of one glacial world (emulator, Giant 164 x 164, seed 1, SEALEVEL_VERY_LOW =
# the player's setup, state T0), from the dumps of mapfix\v4\proofs\results_render131\{before,after} (prove_v4.py with
# DM_DUMP=1; before = proofs\HzDeepTimeRules_pre131.py, after = staging\DM). python -B render_131.py
# -> content\r13\pictures\patch131_whole.png (both discs side by side), patch131_coast.png (a play-zoom crop of an ice
# coast, before above after). Sea ice light blue, land ice white, other water blue, open leads = blue between them.
import json
import os
import sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
PROOFS = os.path.join(HZ, "mapfix", "v4", "proofs")
OUT = os.path.join(HZ, "content", "r13", "pictures")
sys.path.insert(0, PROOFS)
import preview as PV  # noqa: E402  (colours of the proof previews)

W = 164


def load(which):
	d = json.load(open(os.path.join(PROOFS, "results_render131", which, "r_s6_seed1.json")))["dump"]
	pt, ter, ft = [list(v) for v in d["base"]]
	for i, (p, t, f) in d["states"]["T0"]:
		pt[i], ter[i], ft[i] = p, t, f
	return d, pt, ter, ft


def colour(d, pt, ter, ft, i):
	tn, fn = d["TERRAINS"], d["FEATURES"]
	nm = tn[ter[i]]
	fe = fn[ft[i]] if ft[i] >= 0 else ""
	if pt[i] == 3:
		if nm in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE"):
			return PV.LAKE
		if fe == "FEATURE_ICE":
			return PV.SEAICE
		if nm.startswith("TERRAIN_COAST"):
			return PV.COAST
		return PV.SEA
	c = PV.TC.get(nm, (255, 0, 255))
	if pt[i] == 1:
		c = PV.shade(c, 0.88)
	if pt[i] == 0:
		c = (60, 50, 50) if nm != "TERRAIN_ICE" else (222, 226, 234)
	return c


def straight(d, pt, ft):
	"longest run of neighbouring columns whose equatorward-most sea-ice plot is in the same row, per hemisphere"
	fi = d["FEATURES"].index("FEATURE_ICE")
	disc = set(d["disc"])
	best = []
	for hemi in (0, 1):
		edge = {}
		for i in disc:
			if pt[i] == 3 and ft[i] == fi:
				x, y = i % W, i // W
				if (y >= 82) != bool(hemi):
					continue
				if x not in edge or (abs(y - 81.5) < abs(edge[x] - 81.5)):
					edge[x] = y
		run = top = 0
		prev = None
		for x in range(W):
			if x in edge and prev is not None and edge.get(x - 1) == edge[x]:
				run += 1
			else:
				run = 1 if x in edge else 0
			top = max(top, run)
			prev = edge.get(x)
		best.append(top)
	return best


def disc_img(d, pt, ter, ft, title, px):
	disc = set(d["disc"])
	xs = [i % W for i in disc]
	ys = [i // W for i in disc]
	x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
	img = Image.new("RGB", ((x1 - x0 + 1) * px, (y1 - y0 + 1) * px + 18), (255, 255, 255))
	dr = ImageDraw.Draw(img)
	dr.text((4, 3), title, fill=(0, 0, 0))
	for i in disc:
		x, y = i % W, i // W
		X, Y = (x - x0) * px, 18 + (y1 - y) * px
		dr.rectangle([X, Y, X + px - 1, Y + px - 1], fill=colour(d, pt, ter, ft, i))
	return img


def crop_img(d, pt, ter, ft, box, title, px):
	x0, x1, y0, y1 = box
	disc = set(d["disc"])
	img = Image.new("RGB", ((x1 - x0 + 1) * px, (y1 - y0 + 1) * px + 18), (0, 0, 0))
	dr = ImageDraw.Draw(img)
	dr.rectangle([0, 0, img.size[0], 17], fill=(255, 255, 255))
	dr.text((4, 3), title, fill=(0, 0, 0))
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			i = y * W + x
			if i not in disc:
				continue
			X, Y = (x - x0) * px, 18 + (y1 - y) * px
			dr.rectangle([X, Y, X + px - 1, Y + px - 1], fill=colour(d, pt, ter, ft, i), outline=(90, 90, 90))
	return img


def main():
	B = load("before")
	A = load("after")
	fi = B[0]["FEATURES"].index("FEATURE_ICE")
	nB = sum(1 for i in B[0]["disc"] if B[1][i] == 3 and B[3][i] == fi)
	nA = sum(1 for i in A[0]["disc"] if A[1][i] == 3 and A[3][i] == fi)
	sB, sA = straight(B[0], B[1], B[3]), straight(A[0], A[1], A[3])
	ib = disc_img(B[0], B[1], B[2], B[3], "BEFORE patch 13.1: T0, sea ice %d plots; longest straight edge S/N %d / %d columns" % (nB, sB[0], sB[1]), 5)
	ia = disc_img(A[0], A[1], A[2], A[3], "AFTER: sea ice %d plots; longest straight edge S/N %d / %d columns" % (nA, sA[0], sA[1]), 5)
	whole = Image.new("RGB", (ib.size[0] + ia.size[0] + 10, max(ib.size[1], ia.size[1])), (255, 255, 255))
	whole.paste(ib, (0, 0))
	whole.paste(ia, (ib.size[0] + 10, 0))
	whole.save(os.path.join(OUT, "patch131_whole.png"))
	# the crop: the 36 x 18 window with the most before-ice beside land (an ice coast)
	disc = set(B[0]["disc"])
	tn = B[0]["TERRAINS"]

	def beside(i):
		for dy in (-1, 0, 1):
			for dx in (-1, 0, 1):
				k = i + dy * W + dx
				if (dx or dy) and k in disc and B[1][k] != 3:
					return 1
		return 0
	score = {}
	for i in disc:
		if B[1][i] == 3 and B[3][i] == fi and beside(i):
			score[i] = 1
	best = None
	for cy in range(0, W, 3):
		for cx in range(0, W, 3):
			s = sum(1 for i in score if abs(i % W - cx) <= 18 and abs(i // W - cy) <= 9)
			if best is None or s > best[0]:
				best = (s, cx, cy)
	_, cx, cy = best
	box = (cx - 18, cx + 17, cy - 9, cy + 8)
	cb = crop_img(B[0], B[1], B[2], B[3], box, "BEFORE: x %d-%d, y %d-%d (play zoom)" % box, 16)
	ca = crop_img(A[0], A[1], A[2], A[3], box, "AFTER: the same window - open leads along the coast, ragged edge", 16)
	coast = Image.new("RGB", (cb.size[0], cb.size[1] + ca.size[1] + 8), (255, 255, 255))
	coast.paste(cb, (0, 0))
	coast.paste(ca, (0, cb.size[1] + 8))
	coast.save(os.path.join(OUT, "patch131_coast.png"))
	print("sea ice before %d after %d; straight edge S/N before %s after %s; crop %s" % (nB, nA, sB, sA, box))


if __name__ == "__main__":
	main()
