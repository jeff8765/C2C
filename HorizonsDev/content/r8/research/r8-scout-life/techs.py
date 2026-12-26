"""Dump every live technology (core + Horizons module) with name, era, grid, prereqs, disabled, and who requires it.
Usage: python techs.py  -> writes techs_live.tsv next to this script."""
import re, os, csv, sys
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
files = [MOD + "/Assets/XML/Technologies/CIV4TechInfos.xml",
         MOD + "/Assets/Modules/Horizons/Horizons_TX_CIV4TechInfos.xml"]
names = {}
with open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        if row["kind"] == "tech":
            names[row["type"]] = row["name"]
with open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        names[row["type"]] = row["name"]
techs = {}
for fn in files:
    txt = open(fn, encoding="utf-8", errors="replace").read()
    txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    for m in re.finditer(r"<TechInfo>(.*?)</TechInfo>", txt, flags=re.S):
        b = m.group(1)
        t = re.search(r"<Type>(.*?)</Type>", b).group(1).strip()
        def g(tag):
            mm = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, flags=re.S)
            return mm.group(1).strip() if mm else ""
        def lst(tag):
            mm = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, flags=re.S)
            return re.findall(r"<PrereqTech>(.*?)</PrereqTech>", mm.group(1)) if mm else []
        techs[t] = dict(type=t, name=names.get(t, "?"), era=g("Era").replace("C2C_ERA_", ""), x=g("iGridX"), y=g("iGridY"),
                        cost=g("iCost"), dis=g("bDisable") or "0", orq=lst("OrPreReqs"), andq=lst("AndPreReqs"),
                        src="hz" if "Horizons" in fn else "core")
req_by = {}
for t, d in techs.items():
    for p in d["orq"] + d["andq"]:
        req_by.setdefault(p, []).append(t)
out = os.path.join(HERE, "techs_live.tsv")
with open(out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["type", "name", "era", "x", "y", "cost", "dis", "src", "or", "and", "required_by"])
    for t, d in techs.items():
        w.writerow([t, d["name"], d["era"], d["x"], d["y"], d["cost"], d["dis"], d["src"], " ".join(d["orq"]), " ".join(d["andq"]),
                    " ".join(sorted(req_by.get(t, [])))])
print(len(techs), "techs;", sum(1 for d in techs.values() if d["dis"] == "1"), "disabled; ->", out)
