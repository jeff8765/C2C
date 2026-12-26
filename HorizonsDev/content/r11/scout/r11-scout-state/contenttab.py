"""Live content table (buildings, units, civics, projects, improvements, promotions, religions, corporations,
specialists, bonuses) with tech prereqs, from the INSTALLED XML (comment-blanked), names from texts_live.tsv.
Output content_live.tsv: kind type name tech and_techs obsolete dead file"""
import re, os, glob, csv
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
here = os.path.dirname(os.path.abspath(__file__))
strip = lambda s: re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s, flags=re.S)
eng = dict(l.rstrip("\n").split("\t", 1) for l in open(here + "/texts_live.tsv", encoding="utf-8") if "\t" in l)
tname, dis = {}, set()
for r in csv.reader(open(here + "/techs_live.tsv", encoding="utf-8"), delimiter="\t"):
    tname[r[0]] = r[1] + "(x" + r[3] + ")"
    if r[5] == "1":
        dis.add(r[0])
specs = [("building", "BuildingInfo", "*BuildingInfos*.xml"), ("unit", "UnitInfo", "*UnitInfos*.xml"),
         ("civic", "CivicInfo", "*CivicInfos*.xml"), ("project", "ProjectInfo", "*ProjectInfo*.xml"),
         ("improvement", "ImprovementInfo", "*ImprovementInfos*.xml"), ("promotion", "PromotionInfo", "*PromotionInfos*.xml"),
         ("religion", "ReligionInfo", "*ReligionInfo*.xml"), ("corporation", "CorporationInfo", "*CorporationInfo*.xml"),
         ("specialist", "SpecialistInfo", "*SpecialistInfos*.xml"), ("bonus", "BonusInfo", "*BonusInfos*.xml"),
         ("route", "RouteInfo", "*RouteInfos*.xml")]
tn = lambda t: tname.get(t, t)
with open(here + "/content_live.tsv", "w", encoding="utf-8") as out:
    out.write("kind\ttype\tname\ttech\tand_techs\tobsolete\tdead\tfile\n")
    for kind, tag, pat in specs:
        for f in glob.glob(MOD + "/Assets/**/" + pat, recursive=True):
            if not f.endswith(".xml"):
                continue
            s = strip(open(f, encoding="utf-8", errors="replace").read())
            for m in re.finditer(r"<%s>(.*?)</%s>" % (tag, tag), s, flags=re.S):
                b = m.group(1)
                tm = re.search(r"<Type>(.*?)</Type>", b)
                if not tm:
                    continue
                t = tm.group(1)
                dm = re.search(r"<Description>(.*?)</Description>", b)
                name = eng.get(dm.group(1).strip(), dm.group(1)) if dm else ""
                pre = re.findall(r"<(?:PrereqTech|TechPrereq|TechReveal|TechRevealed)>(TECH_[A-Z0-9_]+)</", b)
                andt = []
                for tt in ("TechTypes", "PrereqAndTechs", "PrereqTechs"):
                    mm = re.search(r"<%s>(.*?)</%s>" % (tt, tt), b, flags=re.S)
                    if mm:
                        andt += re.findall(r"(TECH_[A-Z0-9_]+)", mm.group(1))
                ob = re.findall(r"<(?:ObsoleteTech|ObsoleteTechType)>(TECH_[A-Z0-9_]+)</", b)
                dead = "dead" if any(p in dis or p == "TECH_DUMMY" for p in pre + andt) else ""
                out.write("\t".join([kind, t, name, ";".join(tn(p) for p in pre), ";".join(tn(p) for p in andt),
                                     ";".join(tn(p) for p in ob), dead,
                                     os.path.relpath(f, MOD + "/Assets").replace("\\", "/")]) + "\n")
print("ok")
