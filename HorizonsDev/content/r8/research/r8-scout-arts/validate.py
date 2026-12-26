# validate.py <candidates.tsv> : weave sanity checks for scout candidates (read-only on the mod)
import csv, sys, os, re, glob
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
techs = list(csv.DictReader(open(os.path.join(HERE, "techs_live.tsv"), encoding="utf-8"), delimiter="\t"))
by = {t["type"]: t for t in techs}
byname = {}
for t in techs:
    if t["dis"] == "0":
        byname[t["name"].lower()] = t

@lru_cache(None)
def anc_any(t):  # every tech reachable backwards (OR or AND)
    r = set()
    for p in by[t]["or"].split() + by[t]["and"].split():
        r.add(p); r |= anc_any(p)
    return frozenset(r)

@lru_cache(None)
def nec(t):  # necessary ancestors
    r = set()
    for p in by[t]["and"].split():
        r.add(p); r |= nec(p)
    ors = by[t]["or"].split()
    if ors:
        inter = None
        for p in ors:
            s = {p} | nec(p)
            inter = s if inter is None else inter & s
        r |= inter
    return frozenset(r)

# existing names: names file, round-7 plan, live GameText English (exact, case-insensitive)
names = set()
for r in csv.DictReader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"):
    names.add(r["name"].strip().lower())
for r in csv.DictReader(open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    names.add(r["name"].strip().lower())
gtext = set()
for p in glob.glob(MOD + "/Assets/XML/GameText/**/*.xml", recursive=True):
    b = open(p, "rb").read()
    try:
        s = b.decode("utf-8")
    except Exception:
        s = b.decode("cp1252", "replace")
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for m in re.finditer(r"<English>(.*?)</English>", s, flags=re.S):
        v = m.group(1)
        v2 = re.search(r"<Text>(.*?)</Text>", v, flags=re.S)
        if v2:
            v = v2.group(1)
        v = v.strip().lower()
        if len(v) < 60:
            gtext.add(v)

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
mine = {r["name"].lower() for r in rows}
problems = 0
def res(n):
    t = byname.get(n.strip().lower())
    return t
for r in rows:
    out = []
    if r["type"] in by: out.append("TYPE EXISTS")
    nm = r["name"].strip().lower()
    if nm in names or nm in gtext: out.append("NAME TAKEN")
    f = res(r["from"])
    if not f: out.append("FROM? " + r["from"])
    also = [a for a in r["also"].split(";") if a.strip()]
    tos = [a for a in r["to"].split(";") if a.strip()]
    at = []
    for a in also:
        t = res(a)
        if not t: out.append("ALSO? " + a)
        else: at.append(t)
    tt = []
    for a in tos:
        t = res(a)
        if not t: out.append("TO? " + a)
        else: tt.append(t)
    if f:
        fx = int(f["x"])
        maxpre = max([fx] + [int(a["x"]) for a in at])
        for a in at:
            if a["type"] in nec(f["type"]): out.append(f"also {a['name']} implied by from")
        for t in tt:
            tx = int(t["x"])
            if tx <= maxpre: out.append(f"TO {t['name']} x{tx} not after prereqs x{maxpre}")
            elif tx == maxpre + 1: out.append(f"to {t['name']} x{tx} adjacent to prereq x{maxpre} (needs inserted column)")
            for p in [f] + at:
                if t["type"] in anc_any(p["type"]) or t["type"] == p["type"]:
                    out.append(f"CYCLE: {t['name']} is ancestor of {p['name']}")
            if f["type"] in nec(t["type"]) or f["type"] == t["type"]:
                pass
            else:
                out.append(f"note: {t['name']} does not yet need {f['name']} (new tech adds that link)")
            for t2 in tt:
                if t2 is not t and t2["type"] in nec(t["type"]):
                    out.append(f"to {t['name']} implied via {t2['name']}")
        info = f"from {f['name']}[{f['era'][:4]} x{f['x']}] -> " + ", ".join(f"{t['name']}[{t['era'][:4]} x{t['x']} y{t['y']} and:{len(t['and'].split())}]" for t in tt)
    else:
        info = ""
    flag = [o for o in out if not o.startswith("note")]
    problems += sum(1 for o in flag if o.isupper() or o.startswith(("TYPE", "NAME", "FROM", "ALSO", "TO ", "CYCLE")))
    print(f"{r['domain']:6} {r['era'][:5]:5} {r['rank']} {r['name']}: {info}")
    for o in out:
        print("     -", o)
    # unlock names
    for u in r["unlocks"].split(";"):
        u0 = re.sub(r"\s*\(.*?\)\s*$", "", u.strip()).strip().lower()
        if u0 and (u0 in names or u0 in gtext) and "existing" not in u:
            print("     - UNLOCK NAME EXISTS:", u0)
from collections import Counter
for d in sorted({r["domain"] for r in rows}):
    rs = [r for r in rows if r["domain"] == d]
    print(d, len(rs), "candidates; ranks", dict(Counter(r["rank"] for r in rs)), "; eras", dict(Counter(r["era"] for r in rs)))
print("hard problems:", problems)
