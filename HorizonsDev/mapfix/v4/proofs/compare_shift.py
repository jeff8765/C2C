# Decision 29: shift10 135 (results_135) against 180 (results), and 180 on the player's setup (results_vlow:
# SEALEVEL_VERY_LOW, 18 civs, Giant). Prints a markdown block; summarize.py appends it to results\SUMMARY.md.
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
COUNTS = ("8", "12", "16", "18", "20")


def load(d, size, seed):
	p = os.path.join(HERE, d, "r_s%d_seed%d.json" % (size, seed))
	if not os.path.exists(p):
		return None
	return json.load(open(p))


def row(c):
	return "| " + " | ".join(str(x) for x in c) + " |"


def block():
	out = ["## 6. Decision 29: shift10 135 -> 180 (medium sea; both WITHOUT the warm-ring rule: results_135, results_before)", ""]
	out.append("The 180 column was re-run on 2026-12-05 with the stricter 'good' count (also not jagged, not a dry shelf plot);")
	out.append("the 135 column keeps the count of its own run (ice / permafrost / tundra / Shelf Plain terrain only).")
	out.append("Capitals for 8 / 12 / 16 / 18 / 20 civs. moved = capitals not on a plot the 135 run used for the same count;")
	out.append("good = land in rings 1-2 that is not ice / permafrost / tundra / shelf at T0 (min / mean over the capitals).")
	out.append("The emulator's found value ignores terrain, so 'good' stands in for the lost found value.")
	out.append("")
	out.append(row(["map", "ice % T0 (135 -> 180)", "cold % T0", "bad capitals", "fallbacks 135 / 180", "moved", "good min 135 -> 180", "good mean 135 -> 180", "min Holocene area", "Holocene = v3"]))
	out.append(row(["---"] * 10))
	for size, seeds in ((6, range(1, 9)), (3, range(1, 4))):
		for seed in seeds:
			a = load("results_135", size, seed)
			b = load("results_before", size, seed)
			if a is None or b is None:
				continue
			out.append(line(a, b, size, seed))
	out.append("")
	return "\n".join(out)
	out.append("Player's setup (SEALEVEL_VERY_LOW, Giant 164 x 164, 18 civs; shift10 180):")
	out.append("")
	out.append(row(["map", "Holocene land", "T0 land", "ice % T0", "cold % T0", "dry shelf", "bad capitals", "fallbacks", "good min / mean", "min Holocene area", "min ring (Holocene land of 24)", "Holocene = v3", "rebuild from strings"]))
	out.append(row(["---"] * 13))
	for seed in range(1, 9):
		r = load("results_vlow", 6, seed)
		if r is None:
			continue
		s = r["stats"]
		g = [v for p in COUNTS for (i, v) in r["capitals"][p]]
		rp = r["repro"]
		ok = rp["baseline_mismatch"] == 0 and rp["live_vs_T0_mismatch"] == 0 and rp["state_mismatch"] == 0 and rp["margin_mismatch"] == 0 and rp["stored_extra_mismatch"] == 0
		out.append(row(["Giant %d" % seed, s["holocene"][0], s["T0"][0], "%.1f" % (100.0 * s["T0"][1] / s["T0"][0]), "%.1f" % (100.0 * s["T0"][2] / s["T0"][0]),
			s["shelf_dry"], len(r["starts"]["bad"]), sum(r["fallbacks"].values()), "%d / %.1f" % (min(g), float(sum(g)) / len(g)),
			min(r["d21"]["ice" + p]["minArea"] for p in COUNTS), min(r["d21"]["ice" + p]["minRing"] for p in COUNTS),
			all(r[k]["same_as_v3"] for k in ("H1", "H2", "H3")), ok]))
	out.append("")
	return "\n".join(out)


def line(a, b, size, seed):
	sa, sb = a["stats"]["T0"], b["stats"]["T0"]
	moved = 0
	ga = []
	gb = []
	for p in COUNTS:
		pa = set(i for (i, v) in a["capitals"][p])
		for (i, v) in b["capitals"][p]:
			moved += i not in pa
		ga += [v for (i, v) in a["capitals"][p]]
		gb += [v for (i, v) in b["capitals"][p]]
	return row(["%s %d" % ({6: "Giant", 3: "Std"}[size], seed), "%.1f -> %.1f" % (100.0 * sa[1] / sa[0], 100.0 * sb[1] / sb[0]),
		"%.1f -> %.1f" % (100.0 * sa[2] / sa[0], 100.0 * sb[2] / sb[0]), len(b["starts"]["bad"]),
		"%d / %d" % (sum(a["fallbacks"].values()), sum(b["fallbacks"].values())), "%d of %d" % (moved, len(gb)),
		"%d -> %d" % (min(ga), min(gb)), "%.1f -> %.1f" % (float(sum(ga)) / len(ga), float(sum(gb)) / len(gb)),
		min(b["d21"]["ice" + p]["minArea"] for p in COUNTS), all(b[k]["same_as_v3"] for k in ("H1", "H2", "H3"))])


if __name__ == "__main__":
	print(block())
