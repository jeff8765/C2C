# r17-bench T4/T5 analysis (Python 3, offline). Usage:
#   python -B t45_r17.py pace <runNoStage> <runStage>   -> compare stats.tsv at common turns (three leading AIs + all)
#   python -B t45_r17.py uptake <run>                    -> round-17 uptake by batch from built.tsv / could.tsv
import os
import sys
from collections import defaultdict

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "bench", "out")
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "r17_buildings.tsv")


def tsv(run, name):
    p = os.path.join(OUT, run, name)
    if not os.path.isfile(p):
        return []
    rows = open(p).read().replace("\r", "").split("\n")
    head = rows[0].split("\t")
    out = []
    for r in rows[1:]:
        if r.strip():
            out.append(dict(zip(head, r.split("\t"))))
    return out


def stats(run):
    d = {}
    for r in tsv(run, "stats.tsv"):
        d[(int(r["turn"]), int(r["player"]))] = r
    return d


def pace(a, b):
    A = stats(a)
    B = stats(b)
    ta = sorted(set(t for t, p in A))
    tb = sorted(set(t for t, p in B))
    common = sorted(set(ta) & set(tb))
    print("turns %s: %d scans, last %s; %s: %d scans, last %s; common %d, last common %s" % (a, len(ta), ta[-1] if ta else "-", b, len(tb),
        tb[-1] if tb else "-", len(common), common[-1] if common else "-"))
    if not common:
        return
    last = common[-1]
    pl = sorted(set(p for t, p in A if t == last))
    # leaders by score in the no-stage run at the last common turn
    lead = sorted(pl, key=lambda p: -int(A[(last, p)]["score"]))[:3]
    print("three leading AIs (score, %s, turn %d): %s" % (a, last, ", ".join("P%d %s" % (p, A[(last, p)]["civ"]) for p in lead)))
    keys = ("techs", "cities", "pop", "units", "score", "r17_built")
    print("\nturn  player  civ                         " + "  ".join("%-13s" % k for k in keys) + "   (no stage / stage)")
    step = max(1, len(common) // 8)
    pick = common[::step]
    if pick[-1] != last:
        pick.append(last)
    for t in pick:
        for p in lead + ["ALL"]:
            if p == "ALL":
                ra = [A[(t, q)] for q in pl if (t, q) in A]
                rb = [B[(t, q)] for q in pl if (t, q) in B]
                vals = []
                for k in keys:
                    sa = sum(int(r[k]) for r in ra)
                    sb = sum(int(r[k]) for r in rb)
                    vals.append("%6d/%-6d" % (sa, sb))
                print("%5d  all%-3d  %-26s  %s" % (t, len(ra), "(sum of every civilization)", "  ".join(vals)))
            else:
                if (t, p) not in A or (t, p) not in B:
                    continue
                vals = ["%6s/%-6s" % (A[(t, p)][k], B[(t, p)][k]) for k in keys]
                print("%5d  P%-5d  %-26s  %s" % (t, p, A[(t, p)]["civ"][:26], "  ".join(vals)))
    # per civilization at the last common turn: ahead / level / behind on techs, cities, pop
    print("\nlast common turn %d, every civilization (stage minus no stage):" % last)
    cnt = defaultdict(lambda: [0, 0, 0])
    for p in pl:
        if (last, p) not in B:
            continue
        ra = A[(last, p)]
        rb = B[(last, p)]
        ds = []
        for k in ("techs", "cities", "pop", "units", "score"):
            dv = int(rb[k]) - int(ra[k])
            ds.append("%s %+d" % (k, dv))
            if k in ("techs", "cities", "pop"):
                cnt[k][0 if dv > 0 else (1 if dv == 0 else 2)] += 1
        print("  P%-3d %-28s r17 built %3s  %s" % (p, ra["civ"][:28], rb["r17_built"], ", ".join(ds)))
    for k in ("techs", "cities", "pop"):
        print("  %-7s ahead %d, level %d, behind %d" % (k, cnt[k][0], cnt[k][1], cnt[k][2]))


def uptake(run):
    ref = {}
    rows = open(REF).read().replace("\r", "").split("\n")
    head = rows[0].split("\t")
    for r in rows[1:]:
        if r.strip():
            d = dict(zip(head, r.split("\t")))
            ref[d["type"]] = d
    built = tsv(run, "built.tsv")
    could = tsv(run, "could.tsv")
    st = tsv(run, "stats.tsv")
    last = max(int(r["turn"]) for r in st) if st else -1
    first = min(int(r["turn"]) for r in st) if st else -1
    bt = defaultdict(set)
    ct = defaultdict(set)
    npairs = defaultdict(int)
    bad = []
    for r in built:
        bt[r["type"]].add(r["player"])
        npairs[r["batch"]] += 1
        if r["mapcat"] and r["city_cat"] not in r["mapcat"]:
            bad.append(r)
    for r in could:
        ct[r["type"]].add(r["player"])
    print("run %s: scans from turn %d to %d; built pairs %d, buildable pairs %d" % (run, first, last, len(built), len(could)))
    print("\nbatch  kind  items  ever_buildable  built_by_any  pairs_built   never_built_though_buildable")
    batches = defaultdict(list)
    for t, d in ref.items():
        batches[(d["batch"], d["kind"])].append(t)
    for key in sorted(batches):
        ts = batches[key]
        eb = [t for t in ts if ct[t] or bt[t]]
        bb = [t for t in ts if bt[t]]
        pairs = sum(len(bt[t]) for t in ts)
        nb = [t for t in eb if not bt[t]]
        print("%-5s  %-4s  %5d  %14d  %12d  %11d   %s" % (key[0], key[1], len(ts), len(eb), len(bb), pairs,
            (", ".join(x.replace("BUILDING_", "") for x in sorted(nb)[:12]) + (" ..." if len(nb) > 12 else ""))))
    print("\nbuilt items (players):")
    for t in sorted([x for x in bt if bt[x]], key=lambda x: (-len(bt[x]), x)):
        print("  %-40s %-3s %-3s by %d civilizations" % (t, ref.get(t, {}).get("batch", "?"), ref.get(t, {}).get("kind", "?"), len(bt[t])))
    print("\nspace rule: %d built rows outside their map category %s" % (len(bad), [(r["type"], r["city"], r["city_cat"]) for r in bad[:8]]))


if __name__ == "__main__":
    if sys.argv[1] == "pace":
        pace(sys.argv[2], sys.argv[3])
    else:
        uptake(sys.argv[2])
