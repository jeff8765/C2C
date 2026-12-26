"""Checks CIVICS_PLAN_R8.tsv: columns, counts per batch/category, tech exists (live enabled or draft) with the
stated era, quotas (>=16 Transhuman+Stellar and >=5 Nanotech among VA+VB), one charter, Types/names unique and
not live, ASCII only. Prints problems and a summary; exit 1 on any problem."""
import csv, sys, collections
R8 = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r8"
plan = list(csv.DictReader(open(R8 + r"\CIVICS_PLAN_R8.tsv", encoding="utf-8"), delimiter="\t"))
live = {t["type"]: t for t in csv.DictReader(open(R8 + r"\tech_tree_r8.tsv", encoding="utf-8"), delimiter="\t")}
draft = {t["type"]: t for t in csv.DictReader(open(R8 + r"\TECH_DRAFT_R8.tsv", encoding="utf-8"), delimiter="\t")}
names = list(csv.DictReader(open(R8 + r"\names_existing_r8.tsv", encoding="utf-8"), delimiter="\t"))
types_live = {n["type"] for n in names}
names_live = collections.defaultdict(list)
for n in names:
    names_live[n["name"].strip().lower()].append(n["kind"] + ":" + n["type"])
prob = []
want = {"VP": 14, "VA": 14, "VB": 20}
cnt = collections.Counter(r["batch"] for r in plan)
for b, n in want.items():
    if cnt[b] != n:
        prob.append("batch %s has %d rows, want %d" % (b, cnt[b], n))
VA = ["CIVICOPTION_GOVERNMENT", "CIVICOPTION_RULE", "CIVICOPTION_POWER", "CIVICOPTION_MILITARY", "CIVICOPTION_RELIGION",
      "CIVICOPTION_SOCIETY", "CIVICOPTION_HZ_JUSTICE"]
VB = ["CIVICOPTION_ECONOMY", "CIVICOPTION_WELFARE", "CIVICOPTION_CURRENCY", "CIVICOPTION_WORKFORCE",
      "CIVICOPTION_EDUCATION", "CIVICOPTION_LANGUAGE", "CIVICOPTION_IMMIGRATION", "CIVICOPTION_AGRICULTURE",
      "CIVICOPTION_GARBAGE", "CIVICOPTION_HZ_FOREIGN"]
oc = collections.Counter((r["batch"], r["option"]) for r in plan)
for o in VA:
    if oc[("VA", o)] != 2: prob.append("VA %s: %d" % (o, oc[("VA", o)]))
for o in VB:
    if oc[("VB", o)] != 2: prob.append("VB %s: %d" % (o, oc[("VB", o)]))
seen_t, seen_n = set(), set()
eras = collections.Counter()
for i, r in enumerate(plan):
    t, n = r["type"], r["name"]
    for k, v in r.items():
        if v and any(ord(c) > 126 for c in v): prob.append("non-ASCII in %s %s" % (t, k))
    if not t.startswith("CIVIC_HZ_"): prob.append("bad type " + t)
    if t in seen_t: prob.append("dup type " + t)
    if n.lower() in seen_n: prob.append("dup name " + n)
    seen_t.add(t); seen_n.add(n.lower())
    if t in types_live: prob.append("type is live: " + t)
    key = n.strip().lower()
    if key in names_live: prob.append("name clash %s: %s" % (n, names_live[key]))
    if key.startswith("the ") and key[4:] in names_live: prob.append("name clash (the) %s: %s" % (n, names_live[key[4:]]))
    tech = r["tech"]
    if len(r) != 8 or None in r.values(): prob.append("column count in " + t)
    if tech.endswith(" (scouted)"):
        tech = tech.split()[0]
        sc = {s["type"]: s for s in csv.DictReader(open(R8 + r"\scout\candidates_r8-scout-stellar.tsv", encoding="utf-8"), delimiter="\t")}
        if tech not in sc or sc[tech]["rank"] != "A":
            prob.append("%s: scouted tech %s not a rank-A row" % (t, tech)); continue
        if sc[tech]["era"].capitalize() != r["era"]: prob.append("%s: era vs scouted tech" % t)
        if r["batch"] in ("VA", "VB"): eras[r["era"]] += 1
        continue
    if tech == "NONE":
        if not (r["batch"] == "VP" and i == 0): prob.append("tech NONE outside the VP default: " + t)
        continue
    if tech in live:
        L = live[tech]
        if L["enabled"] != "yes": prob.append("%s: tech %s disabled" % (t, tech))
        era = L["era"]
    elif tech in draft:
        era = draft[tech]["era"].capitalize()
    else:
        prob.append("%s: tech %s unknown" % (t, tech)); continue
    if era != r["era"]: prob.append("%s: era %s but tech %s is %s" % (t, r["era"], tech, era))
    if r["batch"] in ("VA", "VB"): eras[r["era"]] += 1
ts = eras["Transhuman"] + eras["Stellar"]
if ts < 16: prob.append("Transhuman+Stellar in VA+VB = %d < 16" % ts)
if eras["Nanotech"] < 5: prob.append("Nanotech in VA+VB = %d < 5" % eras["Nanotech"])
ch = [r for r in plan if r.get("charter") == "yes"]
if len(ch) != 1 or ch[0]["batch"] not in ("VA", "VB") or ch[0]["era"] != "Stellar":
    prob.append("charter rows: %s" % [(r["type"], r["era"]) for r in ch])
techuse = collections.Counter(r["tech"] for r in plan)
for p in prob: print("PROBLEM", p)
print("VA+VB per era:", dict(eras), "| T+S", ts, "| Nanotech", eras["Nanotech"])
print("techs used twice in the plan:", [k for k, v in techuse.items() if v > 1])
print("draft techs used:", sorted({r["tech"] for r in plan if r["tech"] in draft}))
print("OK" if not prob else "%d problems" % len(prob))
sys.exit(1 if prob else 0)
