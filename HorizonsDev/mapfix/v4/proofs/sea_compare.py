# Patch 13.1 g / h (decision 38): the sea ice the rules place, before (proofs\HzDeepTimeRules_pre131.py, computed in the
# same run through DM_RULES_OLD) and after (staging\DM). Counts = water plots with FEATURE_ICE where the Holocene map
# has none. Prints markdown blocks; summarize.py puts them into results\SUMMARY.md.
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = {6: "Giant", 3: "Std"}


def load(d, size, seed):
	p = os.path.join(HERE, d, "r_s%d_seed%d.json" % (size, seed))
	if not os.path.exists(p):
		return None
	r = json.load(open(p))
	if "seaice" not in r or "old" not in r["seaice"]:
		return None
	return r


def row(c):
	return "| " + " | ".join(str(x) for x in c) + " |"


def table(d, sets):
	out = [row(["map", "T0 sea ice before -> after", "T0 beside land before -> after", "T2 before -> after",
		"beside land after, any state / margin", "Holocene margin rows +1 / +2 / +3 before -> after",
		"a running T0 game keeps: stray ice / stray polar water"]), row(["---"] * 7)]
	for (size, seeds) in sets:
		for seed in seeds:
			r = load(d, size, seed)
			if r is None:
				out.append(row(["%s %d" % (NAME[size], seed), "MISSING", "", "", "", "", ""]))
				continue
			si = r["seaice"]
			o = si["old"]
			m = "%s -> %s" % ("/".join(str(o["holo_rows+%d" % k]["n"]) for k in (1, 2, 3)),
				"/".join(str(si["holo_rows+%d" % k]["n"]) for k in (1, 2, 3)))
			out.append(row(["%s %d" % (NAME[size], seed), "%d -> %d" % (o["T0"]["n"], si["T0"]["n"]),
				"%d -> %d" % (o["T0"]["beside_land"], si["T0"]["beside_land"]), "%d -> %d" % (o["T2"]["n"], si["T2"]["n"]),
				sum(si[k]["beside_land"] for k in si if k != "old"), m, "%d / %d" % (o["stuck_ice"], o["stuck_water_terrain"])]))
	return out


NOTE = ["Rules (`HzDeepTimeRules.py`, `state` and `margins`): (g) no sea ice on water with an Earth land neighbour in",
	"that state (space plots are LAND typed and do not count); (h) the latitude threshold moves per plot by",
	"`iceNoise` = value noise along the columns (a node every 5 columns, up to the disc radius / 16 half rows) plus one",
	"half row of jitter - a pure function of the plot's coordinates and the map's frame, no random draw, no seed. The",
	"Holocene map's own sea ice is never touched (T5 = the Holocene map). Picture: `content\\r13\\pictures\\patch131_*.png`",
	"(Giant 1 here: the longest straight sea-ice edge, north / south, 45 / 6 columns before, 5 / 8 after).",
	"Last column: what DT never revisits in a game that began before the patch (old-rules ice on a plot no new state",
	"ices; old polar water whose terrain no new state changes) - see CHANGES.md, patch 13.1."]


def headline():
	out = ["### 0c. Patch 13.1 sea ice (decision 38 g, h) - the player's setup", ""] + NOTE + [""]
	out += table("results_vlow", ((6, range(1, 9)),))
	out.append("")
	return "\n".join(out)


def medium():
	out = ["## 9. Patch 13.1 sea ice on the medium-sea set", ""]
	out += table("results", ((6, range(1, 9)), (3, range(1, 4))))
	out.append("")
	return "\n".join(out)


if __name__ == "__main__":
	print(headline())
	print(medium())
