# What G2L numbers would give on the REAL game's map: the bench's after-thaw save (turn 509, ~Holocene baseline)
# fed to HzDeepTimeRules with shift / lobe / peak varied. Offline only; changes nothing.
import sys, os
sys.dont_write_bytecode = True
import render_saves as RS
R = RS.R
pl, ci = RS.read(os.path.join(RS.HERE, "saves", "C23_end.CivBeyondSwordSave"))
W = max(x for x, y in pl) + 1
H = max(y for x, y in pl) + 1
RS.DISC[0] = (W - 1) / 2.0
RS.DISC[1] = 0.5903365853658536 * W / 2.0 + 0.5
import struct, c2csave
data = open(os.path.join(RS.HERE, "saves", "C23_end.CivBeyondSwordSave"), 'rb').read()
head = data[:c2csave._body_start(data)]
FEAT, TERR = RS.class_map(head, 18), RS.class_map(head, 21)
n = W * H
pt = [3] * n; ter = [0] * n; feat = [-1] * n; zone = [0] * n
for (x, y), p in pl.items():
	i = y * W + x
	pt[i] = p['m_ePlotType']; ter[i] = p['m_eTerrainType']; feat[i] = p['m_eFeatureType'] if p['m_eFeatureType'] is not None else -1
	if p['ter'] in RS.EARTH and RS.indisc(x, y):
		zone[i] = 2
grid = {"W": W, "H": H, "pt": pt, "ter": ter, "feat": feat, "zone": zone, "river": [0] * n}
base = dict(R.PARAMS)
def run(**kw):
	R.PARAMS.clear(); R.PARAMS.update(base); R.PARAMS.update(kw)
	ctx = R.prepare(grid, TERR, FEAT, oceanMin=26)
	S = R.state(ctx, 1000, 1000, 0)
	land = ice = cold = 0
	for i in range(n):
		if zone[i] != 2: continue
		p, t, f = R.target(ctx, S, i)
		if p != 3:
			land += 1; nm = TERR[t]
			ice += nm == "TERRAIN_ICE"; cold += nm in ("TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_TUNDRA", "TERRAIN_JAGGED")
	return land, ice, cold, ctx["lines"]
b0 = run()
print("lines (half rows: taiga tundra perma ice)", b0[3], "R2", R.hr.__doc__)
for kw in ({}, {"shift10": 180}, {"shift10": 220}, {"shift10": 180, "lobe10": 60}, {"shift10": 220, "lobe10": 60}, {"peak10": 250}, {"shift10": 180, "peak10": 250}):
	l, i, c, _ = run(**kw)
	print("%-36s land %d ice %.1f %% cold %.1f %%" % (kw or "G2L as installed", l, 100.0 * i / l, 100.0 * c / l))
