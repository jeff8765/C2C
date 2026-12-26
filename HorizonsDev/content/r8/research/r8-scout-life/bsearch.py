"""Buildings / units with their prereq tech. Usage: python bsearch.py regex ... | python bsearch.py -t TECH_X (what a tech unlocks)"""
import os, re, sys, glob, pickle, csv
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "bld_cache.pkl")
names = {}
for r in csv.DictReader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"):
    names[r["type"]] = (r["name"], r["source"], r["state"])
if os.path.exists(CACHE):
    B = pickle.load(open(CACHE, "rb"))
else:
    B = []
    files = glob.glob(MOD + "/Assets/XML/**/*BuildingInfos*.xml", recursive=True) + glob.glob(MOD + "/Assets/Modules/**/*BuildingInfos*.xml", recursive=True) \
        + glob.glob(MOD + "/Assets/XML/**/*UnitInfos*.xml", recursive=True) + glob.glob(MOD + "/Assets/Modules/**/*UnitInfos*.xml", recursive=True)
    for fn in files:
        txt = open(fn, encoding="utf-8", errors="replace").read()
        txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
        for m in re.finditer(r"<(BuildingInfo|UnitInfo)>(.*?)</\1>", txt, flags=re.S):
            b = m.group(2)
            t = re.search(r"<Type>(.*?)</Type>", b)
            if not t:
                continue
            pt = re.search(r"<PrereqTech>(.*?)</PrereqTech>", b)
            tt = re.findall(r"<PrereqTech>(.*?)</PrereqTech>", b)
            ot = re.search(r"<ObsoleteTech>(.*?)</ObsoleteTech>", b)
            B.append((t.group(1).strip(), pt.group(1).strip() if pt else "", " ".join(tt[1:]), ot.group(1).strip() if ot else "", os.path.basename(fn)))
    pickle.dump(B, open(CACHE, "wb"))
args = sys.argv[1:]
if args and args[0] == "-t":
    for tech in args[1:]:
        print("== unlocked by", tech)
        for t, p, more, ob, fn in B:
            if p == tech or tech in more.split():
                print("  %-50s %-40s %s" % (t, names.get(t, ("?",))[0], fn))
else:
    for a in args:
        rx = re.compile(a, re.I)
        print("==", a)
        for t, p, more, ob, fn in B:
            nm = names.get(t, ("?", "", ""))
            if rx.search(t) or rx.search(nm[0]):
                if "NOT LOADED" in nm[1]:
                    continue
                print("  %-48s %-38s tech=%-30s %s %s" % (t, nm[0], p, more, nm[2]))
