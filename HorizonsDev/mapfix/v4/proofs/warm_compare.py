# The warm-ring capital rule (round 13, after decision 29): before = C2C_Sol_before_warm.py (the same script with
# MIN_WARM_RING and MIN_WARM_RING_LOW at 0, i.e. the rule off), after = ..\C2C_Sol.py.
# Sets: results_vlow / results_vlow_before (SEALEVEL_VERY_LOW, Giant, the player's setup) and results / results_before
# (SEALEVEL_MEDIUM). Prints markdown blocks; summarize.py puts them into results\SUMMARY.md.
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
COUNTS = ("8", "12", "16", "18", "20")
W = {6: 164, 3: 124}
NAME = {6: "Giant", 3: "Std"}


def load(d, size, seed):
	p = os.path.join(HERE, d, "r_s%d_seed%d.json" % (size, seed))
	if not os.path.exists(p):
		return None
	return json.load(open(p))


def row(c):
	return "| " + " | ".join(str(x) for x in c) + " |"


def median(v):
	v = sorted(v)
	n = len(v)
	if n % 2:
		return "%d" % v[n // 2]
	m = (v[n // 2 - 1] + v[n // 2]) / 2.0
	return ("%d" % m) if m == int(m) else ("%.1f" % m)


def worst(r, p, size):
	(i, c) = min(r["capitals"][p], key=lambda t: (t[1], t[0]))
	return "%d (%d,%d)" % (c, i % W[size], i // W[size])


def counts(r, p):
	return [c for (i, c) in r["capitals"][p]]


def table(dAfter, dBefore, sets, headline):
	out = []
	out.append(row(["map", "civs", "worst before", "worst after (plot)", "median before", "median after", "under 12 before / after",
		"under 8 before / after", "fallbacks before / after", "worst over 8-20 civs before / after", "fallbacks 8-20 civs after"]))
	out.append(row(["---"] * 11))
	for (size, seeds) in sets:
		for seed in seeds:
			a = load(dAfter, size, seed)
			b = load(dBefore, size, seed)
			if a is None or b is None:
				out.append(row(["%s %d" % (NAME[size], seed), "MISSING"] + [""] * 9))
				continue
			p = headline
			ca, cb = counts(a, p), counts(b, p)
			wa = min(c for q in COUNTS for c in counts(a, q))
			wb = min(c for q in COUNTS for c in counts(b, q))
			out.append(row(["%s %d" % (NAME[size], seed), p, min(cb), worst(a, p, size), median(cb), median(ca),
				"%d / %d" % (sum(1 for c in cb if c < 12), sum(1 for c in ca if c < 12)),
				"%d / %d" % (sum(1 for c in cb if c < 8), sum(1 for c in ca if c < 8)),
				"%d / %d" % (b["fallbacks"][p], a["fallbacks"][p]), "%d / %d" % (wb, wa),
				"/".join(str(a["fallbacks"][q]) for q in COUNTS)]))
	return out


def checks(d, sets):
	"every earlier check of the after run, one line per map"
	out = [row(["map", "Holocene = v3 (H1 H2 H3, starts)", "rebuild from strings", "bad capitals", "min Holocene area", "under 40",
		"min ring (Holocene land of 24)"]), row(["---"] * 7)]
	for (size, seeds) in sets:
		for seed in seeds:
			r = load(d, size, seed)
			if r is None:
				out.append(row(["%s %d" % (NAME[size], seed), "MISSING", "", "", "", "", ""]))
				continue
			rp = r["repro"]
			ok = rp["baseline_mismatch"] == 0 and rp["live_vs_T0_mismatch"] == 0 and rp["state_mismatch"] == 0 and \
				rp["margin_mismatch"] == 0 and rp["stored_extra_mismatch"] == 0 and rp["header"]
			hol = all(r[k]["same_as_v3"] and r[k]["starts_same"] for k in ("H1", "H2", "H3"))
			out.append(row(["%s %d" % (NAME[size], seed), hol, ok, len(r["starts"]["bad"]),
				min(r["d21"]["ice" + p]["minArea"] for p in COUNTS), sum(r["d21"]["ice" + p]["under40"] for p in COUNTS),
				min(r["d21"]["ice" + p]["minRing"] for p in COUNTS)]))
	return out


def headline():
	"section 0: the player's setup"
	G = ((6, range(1, 9)),)
	out = ["## 0. HEADLINE - the player's setup: SEALEVEL_VERY_LOW, Giant 164 x 164, 18 civilizations, Ice Age, shift10 180", ""]
	out.append("Warm ring = the capital's non-cold land among the 24 plots of rings 1-2 on the T0 map: not water, peak, ice,")
	out.append("permafrost, tundra, jagged, Shelf Plain or a dry shelf plot. Rule (after decision 29): at least 12, else at least")
	out.append("8, else the most available; each step down counts one fallback (with decision 21's own step, all in")
	out.append("g_dtStartFallbacks). Before = the same script with the rule off. Worst plot as (x,y).")
	out.append("")
	out.append("### 0a. Warm ring at 18 civilizations, before / after")
	out.append("")
	out += table("results_vlow", "results_vlow_before", G, "18")
	out.append("")
	out.append("### 0b. The map and the earlier checks (after)")
	out.append("")
	out.append(row(["map", "Holocene land", "T0 land", "ice % T0", "cold % T0", "dry shelf", "Shelf Plain"]))
	out.append(row(["---"] * 7))
	for seed in range(1, 9):
		r = load("results_vlow", 6, seed)
		if r is None:
			continue
		s = r["stats"]
		out.append(row(["Giant %d" % seed, s["holocene"][0], s["T0"][0], "%.1f" % (100.0 * s["T0"][1] / s["T0"][0]),
			"%.1f" % (100.0 * s["T0"][2] / s["T0"][0]), s["shelf_dry"], s["shelf_terrain"]]))
	out.append("")
	out += checks("results_vlow", G)
	out.append("")
	return "\n".join(out)


def medium():
	S = ((6, range(1, 9)), (3, range(1, 4)))
	out = ["## 8. The warm-ring rule on the medium-sea set (SEALEVEL_MEDIUM)", ""]
	out.append("As section 0a; Giant maps at 18 civilizations, Standard maps at 8 (a Standard world's own count).")
	out.append("")
	t = table("results", "results_before", ((6, range(1, 9)),), "18")
	out += t
	out += table("results", "results_before", ((3, range(1, 4)),), "8")[2:]
	out.append("")
	out += checks("results", S)
	out.append("")
	return "\n".join(out)


if __name__ == "__main__":
	print(headline())
	print(medium())
