"""Compact dump of live buildings by PrereqReligion / HolyCity / FoundsCorporation / Type list.
usage: python relbld.py RELIGION_X [RELIGION_Y ...]   (or BUILDING_... types)"""
import glob, os, re, sys

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"

def blank(t):
    return re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), t, flags=re.S)

want = set(sys.argv[1:])
files = glob.glob(os.path.join(MOD, r"Assets\XML\Buildings\*_CIV4BuildingInfos.xml")) + \
        glob.glob(os.path.join(MOD, r"Assets\Modules\**\*_CIV4BuildingInfos.xml"), recursive=True)
SKIP = {"Description", "Civilopedia", "Strategy", "Help", "ArtDefineTag", "MovieDefineTag", "Advisor",
        "fVisibilityPriority", "ConstructSound", "iCostSizeModifier", "iCostCountModifier",
        "iCostMaterialsModifier", "iCostComplexityModifier", "DCMAirbombMission"}
for fp in files:
    t = blank(open(fp, encoding="utf-8", errors="replace").read())
    for m in re.finditer(r"<BuildingInfo>(.*?)</BuildingInfo>", t, re.S):
        b = m.group(1)
        typ = re.search(r"<Type>(.*?)</Type>", b).group(1)
        keys = set(re.findall(r"<(?:PrereqReligion|HolyCity|ReligionType|FoundsCorporation|PrereqCorporation)>(.*?)<", b))
        if not (want & keys or typ in want):
            continue
        out = []
        for tm in re.finditer(r"<(\w+)>([^<]*)</\1>", b):
            tag, val = tm.group(1), tm.group(2).strip()
            if tag in SKIP or tag == "Type":
                continue
            out.append("%s=%s" % (tag, val))
        print("%s [%s]" % (typ, os.path.basename(fp)))
        print("   " + " ".join(out)[:900])
