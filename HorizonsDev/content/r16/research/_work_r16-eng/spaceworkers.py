"""Live units that carry builds and may stand on TERRAIN_INNER_SOLAR_SYSTEM (map category SOLAR_SYSTEM).
Prints Type, file, prereq tech (and whether disabled), cost, work rate, #builds, can-move-impassable, prereq buildings."""
import re, glob, os
ROOT = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
def blank(s): return re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s, flags=re.S)
def entries(tag, pat):
    for f in glob.glob(os.path.join(ROOT, pat), recursive=True):
        if "Multimaps_Test" in f:
            continue
        s = open(f, encoding="utf-8", errors="replace").read()
        if "<%s>" % tag not in s:
            continue
        s = blank(s)
        for m in re.finditer(r"<%s>(.*?)</%s>" % (tag, tag), s, re.S):
            yield f, m.group(1)
def g(b, t):
    m = re.search(r"<%s>(.*?)</%s>" % (t, t), b, re.S); return m.group(1).strip() if m else ""
tech = {}
for f, b in entries("TechInfo", "**/*TechInfos.xml"):
    tech[g(b, "Type")] = (g(b, "bDisable") == "1")
builds = {}
for f, b in entries("BuildInfo", "**/*BuildInfos.xml"):
    builds[g(b, "Type")] = (g(b, "PrereqTech"), g(b, "ImprovementType"), g(b, "FeatureChange"), g(b, "TerrainChange"), g(b, "iTime"), g(b, "iCost"))
for f, b in entries("UnitInfo", "**/*UnitInfos.xml"):
    cats = re.findall(r"<MapCategoryType>(.*?)</MapCategoryType>", b)
    bl = re.findall(r"<BuildType>(BUILD_[A-Z0-9_]*)</BuildType>", b)
    if "MAPCATEGORY_SOLAR_SYSTEM" not in cats or not bl:
        continue
    t = g(b, "PrereqTech")
    print("%-40s %-50s tech %s%s cost %s rate %s builds %d impass %s prereqB %s" % (
        g(b, "Type"), os.path.relpath(f, ROOT)[-50:], t, " DISABLED" if tech.get(t) else ("" if t in tech or not t else " ?"),
        g(b, "iCost"), g(b, "iWorkRate"), len(bl), g(b, "bCanMoveImpassable") or "0",
        ",".join(re.findall(r"<BuildingType>(.*?)</BuildingType>", g(b, "PrereqOrBuildings") + g(b, "PrereqAndBuildings")))[:120]))
    space = [x for x in bl if x in builds and any(k in x for k in ("DYSON", "SOLAR", "SPACE", "ORBIT", "BASE", "MINE", "CISLUNAR", "MERCUR", "ASTER", "STELLAR"))]
    if space:
        print("      space-ish builds:", ", ".join(space)[:400])
