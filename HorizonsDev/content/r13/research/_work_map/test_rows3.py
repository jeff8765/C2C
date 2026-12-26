# Act II margins for cold rows -3..+3 (x dry -1..+2, on Holocene and on T5) on the 11 maps, with 40 natural wonders
# planted on plots rows +3 would change: every change inside Earth (zone != 0), none on a wonder or its neighbours,
# and diff(S, back-to-0) played over the changed map gives the baseline back exactly.
import sys
sys.dont_write_bytecode = True
from test_rules import load, R

def play(base, D):
	pt, ter, ft = list(base[0]), list(base[1]), list(base[2])
	for e in D:
		i = e[2]
		pt[i], ter[i], ft[i] = e[3], e[4], e[5]
	return pt, ter, ft

tot = 0
for size, seeds in ((6, range(1, 9)), (3, range(1, 4))):
	for seed in seeds:
		d, g, tn, fn = load(size, seed)
		om = {6: 26, 3: 14}[size]
		nw = [k for k, f in enumerate(fn) if f.startswith("FEATURE_PLATY_")][0]
		ctx0 = R.prepare(g, tn, fn, oceanMin=om)
		S3 = R.margins(ctx0, 3, 0)
		pick = sorted(S3)[::max(1, len(S3) // 40)][:40]
		g2 = dict(g)
		g2["feat"] = list(g["feat"])
		for i in pick:
			g2["feat"][i] = nw
		ctx = R.prepare(g2, tn, fn, oceanMin=om)
		base = (g2["pt"], g2["ter"], g2["feat"])
		locked = ctx["locked"]
		bad_zone = bad_lock = bad_back = 0
		counts = []
		for green, cold in ((0, 0), (1, 0)):
			ref = R.state(ctx, cold, 0, green)
			for rows in range(-3, 4):
				for dry in (-1, 0, 1, 2):
					S = R.world(ctx, cold, 0, green, rows, dry)
					for i in S:
						if not ctx["zone"][i]:
							bad_zone += 1
						if i in locked:
							bad_lock += 1
					cur = play(base, R.diff(ctx, {}, S))
					back = play(cur, R.diff(ctx, S, ref))
					want = play(base, R.diff(ctx, {}, ref))
					if back != want:
						bad_back += 1
					if green == 0 and dry == 0:
						counts.append(len(S))
		tot += bad_zone + bad_lock + bad_back
		print("s%d seed%d rows-3..+3 changes %s | outside Earth %d, on wonder locks %d (%d locked), return-to-0 wrong %d of 56"
			% (size, seed, counts, bad_zone, bad_lock, len(locked), bad_back))
print("TOTAL FAULTS", tot)
