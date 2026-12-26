"""Table of buildings / units / civics / projects / improvements with their tech prereqs (all files, comment-stripped).
Output content_live.tsv: kind type name prereq_tech(name) and_techs obsolete file"""
import re, csv, os, glob
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
here = os.path.dirname(os.path.abspath(__file__))
names = {}
for r in csv.reader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) >= 3:
        names.setdefault(r[1], r[2])
for r in csv.reader(open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    if r and r[1].startswith("TECH_HZ"):
        names[r[1]] = r[2]
dis = set()
for r in csv.reader(open(here + "/techs_live.tsv", encoding="utf-8"), delimiter="\t"):
    if r[5] == "1":
        dis.add(r[0])
specs = [("building", "BuildingInfo", "*BuildingInfos*.xml"), ("unit", "UnitInfo", "*UnitInfos*.xml"),
         ("civic", "CivicInfo", "*CivicInfos*.xml"), ("project", "ProjectInfo", "*ProjectInfo*.xml"),
         ("improvement", "ImprovementInfo", "*ImprovementInfos*.xml"), ("promotion", "PromotionInfo", "*PromotionInfos*.xml"),
         ("build", "BuildInfo", "*BuildInfos*.xml"), ("religion", "ReligionInfo", "*ReligionInfo*.xml"),
         ("specialist", "SpecialistInfo", "*SpecialistInfos*.xml")]
out = open(here + "/content_live.tsv", "w", encoding="utf-8")
out.write("kind\ttype\tname\ttech\tand_techs\tobsolete\tdead\tfile\n")
tn = lambda t: names.get(t, t)
for kind, tag, pat in specs:
    fl = glob.glob(MOD + "/Assets/**/" + pat, recursive=True)
    for f in fl:
        if not f.endswith(".xml"):
            continue
        s = open(f, encoding="utf-8", errors="replace").read()
        s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        for m in re.finditer(r"<%s>(.*?)</%s>" % (tag, tag), s, flags=re.S):
            b = m.group(1)
            tm = re.search(r"<Type>(.*?)</Type>", b)
            if not tm:
                continue
            t = tm.group(1)
            pre = re.findall(r"<(?:PrereqTech|TechPrereq|TechReveal)>(TECH_[A-Z0-9_]+)</", b)
            andt = []
            for tt in ("TechTypes", "PrereqAndTechs", "PrereqTechs"):
                mm = re.search(r"<%s>(.*?)</%s>" % (tt, tt), b, flags=re.S)
                if mm:
                    andt += re.findall(r"(TECH_[A-Z0-9_]+)", mm.group(1))
            ob = re.findall(r"<(?:ObsoleteTech|ObsoleteTechs|ObsoleteTechType)>(TECH_[A-Z0-9_]+)</", b)
            dead = "dead" if any(p in dis or p == "TECH_DUMMY" for p in pre + andt) else ""
            out.write("\t".join([kind, t, tn(t), ";".join(tn(p) for p in pre), ";".join(tn(p) for p in andt),
                                 ";".join(tn(p) for p in ob), dead, os.path.relpath(f, MOD + "/Assets")]) + "\n")
print("ok")
