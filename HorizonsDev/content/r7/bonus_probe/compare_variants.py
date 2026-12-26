# -*- coding: utf-8 -*-
"""Round 7 engine research: compare sim_bonus.py result files of several candidate variants.
    python compare_variants.py std12_base std12_A_late std12_B_early std12_C_own0 std12_C_own1
First tag = the run without candidates (baseline for the collateral effect on live resources)."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def load(tag):
    return list(csv.DictReader(open(os.path.join(HERE, "sim_%s.tsv" % tag), encoding="utf-8"), delimiter="\t"))

def main():
    tags = sys.argv[1:]
    base = load(tags[0])
    bmean = dict((r["bonus"], float(r["sim_mean"])) for r in base)
    bcls = dict((r["bonus"], r["class"]) for r in base)
    runs = [(t, load(t)) for t in tags[1:]]
    names = [r["bonus"] for r in runs[0][1] if r["new"] == "1"]
    print("NEW resources: simulated copies per map, min/median/max (wanted = what the DLL's count formula asked for)")
    print("%-18s" % "" + "".join("%-26s" % t.split("_", 1)[1] for t, _ in runs))
    for n in names:
        line = "%-18s" % n[9:]
        for t, rows in runs:
            r = [x for x in rows if x["bonus"] == n][0]
            line += "%-26s" % ("%s/%s/%s (wanted %s)" % (r["sim_min"], r["sim_median"], r["sim_max"], r["wanted_median"]))
        print(line)
    print()
    print("LIVE resources: mean copies per map, summed by class (baseline -> with candidates), and the live resources that lose most")
    for t, rows in runs:
        tot = {}
        btot = {}
        loss = []
        for r in rows:
            if r["new"] == "1":
                continue
            c = bcls[r["bonus"]]
            tot[c] = tot.get(c, 0) + float(r["sim_mean"])
            btot[c] = btot.get(c, 0) + bmean[r["bonus"]]
            loss.append((float(r["sim_mean"]) - bmean[r["bonus"]], r["bonus"][6:], bmean[r["bonus"]], float(r["sim_mean"])))
        newtot = sum(float(r["sim_mean"]) for r in rows if r["new"] == "1")
        print("  %-10s new copies %.0f | " % (t.split("_", 1)[1], newtot) + "  ".join("%s %.0f->%.0f" % (c[:5], btot[c], tot[c]) for c in sorted(tot)))
        loss.sort()
        print("             biggest losers: " + ", ".join("%s %.1f->%.1f" % (l[1], l[2], l[3]) for l in loss[:8]))

if __name__ == "__main__":
    main()
