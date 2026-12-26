"""Build and check scout\\candidates_r11-scout-state.tsv from rows_*.py (one file per domain, each defines ROWS).
Checks: Type unused, name free (texts + registry r9 + r8 plan), from/also/to exist and are enabled, from and also lie
before every `to` with at least one column between (room for the new tech), new tech's planned column `x` lies
after the cut-off, after from/also and before every to. Prints one line per row and a summary."""
import csv, os, glob, importlib.util, sys
here = os.path.dirname(os.path.abspath(__file__))
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
CUTOFF = int(os.environ.get("CUTOFF", "30"))
T = {r[0]: r for r in list(csv.reader(open(here + "/techs_live.tsv", encoding="utf-8"), delimiter="\t"))[1:]}
names = {}
for l in open(here + "/texts_live.tsv", encoding="utf-8"):
    if "\t" in l:
        k, v = l.rstrip("\n").split("\t", 1)
        names.setdefault(v.lower(), k)
for r in csv.reader(open(MOD + "/HorizonsDev/content/r9/names_existing_r9.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) > 2:
        names.setdefault(r[2].lower(), r[0] + ":" + r[1])
for r in csv.reader(open(MOD + "/HorizonsDev/content/r8/TECH_PLAN_R8.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) > 2:
        names.setdefault(r[2].lower(), "r8plan:" + r[1])
rows, errs = [], 0
seen_types, seen_names = set(), set()
for f in sorted(glob.glob(here + "/rows_*.py")):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rows += m.ROWS
def nm(t):
    return "%s (%s)" % (T[t][1], t)
out = []
for r in rows:
    e = []
    if r["type"] in T or r["type"] in seen_types:
        e.append("type exists")
    if r["name"].lower() in names or r["name"].lower() in seen_names:
        e.append("name collides " + str(names.get(r["name"].lower())))
    seen_types.add(r["type"]); seen_names.add(r["name"].lower())
    pre = [r["from"]] + r.get("also", [])
    for t in pre + r["to"]:
        if t not in T:
            e.append("unknown " + t)
        elif T[t][5] == "1":
            e.append("disabled " + t)
    if not e:
        x = r["x"]
        if x <= CUTOFF:
            e.append("x%d at/before cut-off %d" % (x, CUTOFF))
        for p in pre:
            if int(T[p][3]) >= x:
                e.append("pre %s x%s not before x%d" % (p, T[p][3], x))
        for t in r["to"]:
            if int(T[t][3]) <= x:
                e.append("to %s x%s not after x%d" % (t, T[t][3], x))
            if int(T[t][3]) - int(T[r["from"]][3]) < 2:
                e.append("no room from->%s" % t)
        for a in ["note", "dup", "unlocks"]:
            v = r[a]
            if any(ord(c) > 126 for c in v) or "\t" in v or "%" in v:
                e.append("non-ascii/tab/percent in " + a)
    errs += len(e)
    print("%-5s %-38s x%-4s %s" % (r["domain"], r["type"], r["x"], "; ".join(e) if e else "ok"))
    if not e:
        out.append([r["domain"], r["type"], r["name"], r["era"], nm(r["from"]),
                    "; ".join(nm(t) for t in r.get("also", [])), "; ".join(nm(t) for t in r["to"]),
                    r["note"], r["dup"], r["unlocks"], r["rank"]])
with open(MOD + "/HorizonsDev/content/r11/scout/candidates_r11-scout-state.tsv", "w", encoding="utf-8", newline="") as f:
    f.write("\t".join(["domain", "type", "name", "era", "from", "also", "to", "note", "dup_check", "unlocks", "rank"]) + "\n")
    for o in out:
        f.write("\t".join(o) + "\n")
print("rows %d written %d errors %d cutoff %d" % (len(rows), len(out), errs, CUTOFF))
