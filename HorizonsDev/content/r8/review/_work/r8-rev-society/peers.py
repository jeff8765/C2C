"""Live regular buildings on techs of grid columns LO..HI: cost, map categories, health / happiness, hurry modifier.
usage: python peers.py LO HI [space]"""
import csv, glob, os, re, sys

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
lo, hi = int(sys.argv[1]), int(sys.argv[2])
space_only = len(sys.argv) > 3
techs = {}
with open(os.path.join(MOD, r"HorizonsDev\content\r8\tech_tree_r8.tsv"), encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        try:
            x = int(row["iGridX"])
        except ValueError:
            continue
        if lo <= x <= hi:
            techs[row["type"]] = x

def blank(t):
    return re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), t, flags=re.S)

def g(b, tag):
    m = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, re.S)
    return m.group(1).strip() if m else ""

files = glob.glob(os.path.join(MOD, r"Assets\XML\Buildings\*_CIV4BuildingInfos.xml")) + \
        glob.glob(os.path.join(MOD, r"Assets\Modules\**\*_CIV4BuildingInfos.xml"), recursive=True)
rows = []
for fp in files:
    t = blank(open(fp, encoding="utf-8", errors="replace").read())
    for m in re.finditer(r"<BuildingInfo>(.*?)</BuildingInfo>", t, re.S):
        b = m.group(1)
        tech = g(b, "PrereqTech")
        if tech not in techs:
            continue
        if g(b, "MaxGlobalInstances") not in ("", "-1") or g(b, "MaxPlayerInstances") not in ("", "-1"):
            continue
        cats = re.findall(r"<MapCategoryType>(.*?)</MapCategoryType>", b)
        if space_only and (not cats or cats == ["MAPCATEGORY_EARTH"]):
            continue
        props = re.findall(r"<PropertyType>(.*?)</PropertyType>\s*<iAmountPerTurn>\s*(-?\d+)", b)
        rows.append((techs[tech], g(b, "Type"), g(b, "iCost"), g(b, "iHealth"), g(b, "iHappiness"),
                     g(b, "iHurryCostModifier"), ",".join(c.replace("MAPCATEGORY_", "") for c in cats),
                     " ".join("%s%s" % (p.replace("PROPERTY_", "")[:5], v) for p, v in props),
                     os.path.basename(fp)[:28]))
rows.sort()
for r in rows:
    print("%3d %-46s cost %-6s hlth %-3s hap %-3s hurry %-6s %-40s %-30s %s" % r)
print(len(rows), "buildings")
