# Decision 29 picture: the game's own map at T0 with shift10 180 (the installed rules module's number).
# Baseline = the bench's after-thaw save C23 (turn 509; Act I over, so close to the Holocene map), T0 laid on it by
# HzDeepTimeRules; capitals / cities from save C1 (turn 3). Same scale, palette and legend as render_saves.py.
#   python -B render_shift180.py  -> content\r13\pictures\game_T0_iceage_shift180.png
import os
import sys
sys.dont_write_bytecode = True
import render_saves as RS
import c2csave

R = RS.R
SAVE_B = os.path.join(RS.HERE, "saves", "C23_end.CivBeyondSwordSave")
pl, _ = RS.read(SAVE_B)
_, cities0 = RS.read(os.path.join(RS.HERE, "saves", "C1_ice.CivBeyondSwordSave"))
W = max(x for x, y in pl) + 1
H = max(y for x, y in pl) + 1
RS.DISC[0] = (W - 1) / 2.0
RS.DISC[1] = 0.5903365853658536 * W / 2.0 + 0.5
data = open(SAVE_B, 'rb').read()
head = data[:c2csave._body_start(data)]
FEAT, TERR = RS.class_map(head, 18), RS.class_map(head, 21)
n = W * H
pt = [3] * n
ter = [0] * n
feat = [-1] * n
zone = [0] * n
for (x, y), p in pl.items():
	i = y * W + x
	pt[i] = p['m_ePlotType']
	ter[i] = p['m_eTerrainType']
	feat[i] = p['m_eFeatureType'] if p['m_eFeatureType'] is not None else -1
	if p['ter'] in RS.EARTH and RS.indisc(x, y):
		zone[i] = 2
grid = {"W": W, "H": H, "pt": pt, "ter": ter, "feat": feat, "zone": zone, "river": [0] * n}
# feature / terrain validity as the map script passes it (CvFeatureInfo.isTerrain): from the emulator's table of the
# mod's CIV4FeatureInfos (mapfix\v4\proofs\stubdata_dt.py), mapped onto the save's ids by name
sd = {}
exec(open(os.path.join(RS.HZ, "mapfix", "v4", "proofs", "stubdata_dt.py")).read(), sd)
tid = dict((t, k) for k, t in enumerate(TERR))
featOk = {}
for row in sd["FEATURES"]:
	if row[0] in FEAT:
		featOk[FEAT.index(row[0])] = dict((tid[t], 1) for t in row[4] if t in tid)
ctx = R.prepare(grid, TERR, FEAT, featOk, None, 26)
S = R.state(ctx, 1000, 1000, 0)
for i, (p, t, f) in S.items():
	q = pl[(i % W, i // W)]
	q['m_ePlotType'], q['m_eTerrainType'], q['m_eFeatureType'] = p, t, f
	q['ter'] = TERR[t]
	q['feat'] = FEAT[f] if f >= 0 else ''
xs = [x for (x, y), p in pl.items() if p['ter'] in RS.EARTH and RS.indisc(x, y)]
ys = [y for (x, y), p in pl.items() if p['ter'] in RS.EARTH and RS.indisc(x, y)]
box = (min(xs), max(xs), min(ys), max(ys))
img, stat = RS.render(pl, cities0, "T0 with shift10 %d (game map; baseline = save C23, cities of C1)" % R.PARAMS["shift10"], box)
lg = RS.legend()
w, h = img.size
sheet = RS.Image.new("RGB", (w + lg.size[0], max(h, lg.size[1])), (255, 255, 255))
sheet.paste(img, (0, 0))
sheet.paste(lg, (w, 0))
out = os.path.join(RS.OUT, "game_T0_iceage_shift%d.png" % R.PARAMS["shift10"])
sheet.save(out)
print(out, stat, "changed", len(S))
