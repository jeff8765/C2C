# Build content_prereqs.tsv: kind, type, name, prereq tech(s) for buildings, units, bonuses, projects, civics, improvements (live XML, comment-blanked)
import re, os, glob, csv
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
names = {}
for r in csv.DictReader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"):
    names.setdefault(r["type"], r["name"])
techs = {r["type"]: r["name"] for r in csv.DictReader(open(os.path.join(HERE, "techs_live.tsv"), encoding="utf-8"), delimiter="\t")}

def read(p):
    b = open(p, "rb").read()
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return b.decode(enc)
        except Exception:
            pass

specs = [("building", "*BuildingInfos*.xml", "BuildingInfo"), ("unit", "*UnitInfos*.xml", "UnitInfo"),
         ("bonus", "*BonusInfos*.xml", "BonusInfo"), ("project", "*ProjectInfo*.xml", "ProjectInfo"),
         ("civic", "*CivicInfos*.xml", "CivicInfo"), ("improvement", "*ImprovementInfos*.xml", "ImprovementInfo")]
out = []
for kind, pat, tag in specs:
    files = glob.glob(MOD + "/Assets/**/" + pat, recursive=True)
    for p in files:
        s = re.sub(r"<!--.*?-->", "", read(p), flags=re.S)
        for m in re.finditer(r"<%s>(.*?)</%s>" % (tag, tag), s, flags=re.S):
            b = m.group(1)
            t = re.search(r"<Type>(.*?)</Type>", b)
            if not t:
                continue
            t = t.group(1).strip()
            pre = re.findall(r"<(PrereqTech|TechPrereq|TechReveal|TechCityTrade|TechTypes)>\s*(TECH_[A-Z0-9_]+)", b)
            andt = re.search(r"<TechTypes>(.*?)</TechTypes>", b, flags=re.S)
            extra = re.findall(r"(TECH_[A-Z0-9_]+)", andt.group(1)) if andt else []
            obs = re.search(r"<ObsoleteTech>(TECH_[A-Z0-9_]+)", b)
            tl = [f"{k}:{techs.get(v, v)}" for k, v in pre] + [f"and:{techs.get(v, v)}" for v in extra]
            out.append((kind, t, names.get(t, "?"), "; ".join(tl), techs.get(obs.group(1), obs.group(1)) if obs else "",
                        os.path.relpath(p, MOD)))
with open(os.path.join(HERE, "content_prereqs.tsv"), "w", encoding="utf-8") as f:
    f.write("kind\ttype\tname\tprereqs\tobsolete\tfile\n")
    for r in out:
        f.write("\t".join(r) + "\n")
print(len(out))
