"""Build a live tech table: type, name, era, x, y, disabled, or, and, required_by.
Reads core CIV4TechInfos.xml + Horizons TX module (comment-stripped). Names from names_existing_r7 + r7 plan."""
import re, csv, sys, os
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
files = [MOD + "/Assets/XML/Technologies/CIV4TechInfos.xml",
         MOD + "/Assets/Modules/Horizons/Horizons_TX_CIV4TechInfos.xml"]
techs = {}
order = []
for f in files:
    s = open(f, encoding="utf-8", errors="replace").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for m in re.finditer(r"<TechInfo>(.*?)</TechInfo>", s, flags=re.S):
        b = m.group(1)
        t = re.search(r"<Type>(.*?)</Type>", b).group(1)
        def g(tag):
            mm = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b)
            return mm.group(1) if mm else ""
        def lst(tag):
            mm = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, flags=re.S)
            return re.findall(r"<PrereqTech>(.*?)</PrereqTech>", mm.group(1)) if mm else []
        d = dict(type=t, era=g("Era").replace("C2C_ERA_", ""), x=g("iGridX"), y=g("iGridY"), cost=g("iCost"),
                 disabled=g("bDisable") or "0", orp=lst("OrPreReqs"), andp=lst("AndPreReqs"),
                 src="core" if "Modules" not in f else "hz")
        if t in techs:
            print("dup", t, file=sys.stderr)
        techs[t] = d
        order.append(t)
names = {}
for row in csv.reader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"):
    if row and row[0] == "tech":
        names[row[1]] = row[2]
for row in csv.reader(open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    if row and row[1].startswith("TECH_HZ_"):
        names[row[1]] = row[2] + " [r7:" + row[0] + "]"
req = {t: [] for t in techs}
for t, d in techs.items():
    for p in d["orp"] + d["andp"]:
        if p in req:
            req[p].append(t)
out = open(os.path.dirname(os.path.abspath(__file__)) + "/techs_live.tsv", "w", encoding="utf-8")
out.write("type\tname\tera\tx\ty\tdis\tsrc\tor\tand\trequired_by\n")
for t in order:
    d = techs[t]
    n = lambda L: "; ".join(names.get(p, p) for p in L)
    out.write("\t".join([t, names.get(t, "?"), d["era"], d["x"], d["y"], d["disabled"], d["src"],
                         n(d["orp"]), n(d["andp"]), n(req[t])]) + "\n")
print(len(techs), "techs;", sum(1 for d in techs.values() if d["disabled"] == "1"), "disabled")
