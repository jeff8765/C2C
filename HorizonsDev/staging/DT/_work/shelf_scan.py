# What is valid on TERRAIN_HZ_SHELF (flat land, no feature, no bonus) as written - read-only scan of the live XML.
# Rules from c2cbuild15: CvPlot::canHaveImprovement 3672-3860, CvPlot::canBuild 4031-4290, CvPlayer::canBuild 7633,
# CvPlot::canHaveFeature 6215, CvPlot::canHaveBonus 3570, enumSpawnPlots (CvGame.cpp 5999-6165).
import os, glob, re
import xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
SKIP = ("zWIP", "P2K_Multimaps_Test")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shelf_scan.txt")

def strip(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root

def files(pattern):
    res = []
    for base in ("XML", "Modules"):
        for p in glob.glob(os.path.join(MOD, base, "**", pattern), recursive=True):
            if any(s in p for s in SKIP) or not p.endswith(".xml"):
                continue
            res.append(p)
    return sorted(res)

def entries(pattern, tag):
    for p in files(pattern):
        try:
            root = strip(ET.parse(p).getroot())
        except Exception as e:
            print("PARSE", p, e); continue
        for el in root.iter(tag):
            yield os.path.basename(p), el

def t(el, name, d=""):
    x = el.find(name)
    return x.text.strip() if x is not None and x.text else d

out = []
w = out.append

# improvements: on flat featureless bonusless shelf only these validators can pass
w("== improvements valid on shelf (no TerrainMakesValid can list it) ==")
imps = {}
for fn, el in entries("*ImprovementInfos.xml", "ImprovementInfo"):
    typ = t(el, "Type")
    if not typ or t(el, "bWaterImprovement") == "1" or t(el, "bPeakImprovement") == "1":
        continue
    why = []
    if t(el, "bFreshWaterMakesValid") == "1": why.append("fresh water")
    if t(el, "bRiverSideMakesValid") == "1": why.append("river side")
    if t(el, "bHillsMakesValid") == "1": why.append("hills only")
    if t(el, "bRequiresFeature") == "1": why = []
    if t(el, "bRequiresRiverSide") == "1" and "river side" not in why and why: why.append("needs river")
    if t(el, "bNoFreshWater") == "1" and "fresh water" in why: why.remove("fresh water")
    tv = [x.text for x in el.iter("TerrainType") if x.text and "SHELF" in x.text]
    if why or tv:
        imps[typ] = (fn, t(el, "PrereqTech"), why + tv)
for k, v in sorted(imps.items()):
    w("%s | %s | %s | %s" % (k, v[0], v[1], ", ".join(v[2])))

w("")
w("== builds with TerrainChange / FeatureChange / PlotTypeChange / Route (DLL checks no terrain for these) ==")
for fn, el in entries("*BuildInfos.xml", "BuildInfo"):
    typ = t(el, "Type")
    tc, fc, pc, rt, imp = t(el, "TerrainChange"), t(el, "FeatureChange"), t(el, "PlotTypeChange"), t(el, "RouteType"), t(el, "ImprovementType")
    if int(t(el, "iTime", "0") or 0) < 0:
        continue
    if tc or fc or pc or rt:
        w("%s | %s | tech %s | terrain->%s feature->%s plot->%s route %s | improvement %s%s" % (
            typ, fn, t(el, "PrereqTech"), tc or "-", fc or "-", pc or "-", rt or "-", imp or "-",
            " | VALID-ON-SHELF?" if (imp == "" or imp in imps) and not pc else ""))

w("")
w("== features listing the shelf / bonuses listing it ==")
for fn, el in entries("*FeatureInfos.xml", "FeatureInfo"):
    if any("SHELF" in (x.text or "") for x in el.iter("TerrainType")):
        w("feature " + t(el, "Type"))
for fn, el in entries("*BonusInfos.xml", "BonusInfo"):
    if any("SHELF" in (x.text or "") for x in el.iter("TerrainType")) or any("SHELF" in (x.text or "") for x in el.iter("FeatureTerrain")):
        w("bonus " + t(el, "Type"))

w("")
w("== spawn rules with no terrain / feature / bonus list and not peaks-only (can land on a featureless shelf if flatlands allowed) ==")
n = 0
for fn, el in entries("*SpawnInfos.xml", "SpawnInfo"):
    terr = [x.text for x in el.iter("TerrainType") if x.text]
    feat = [x.text for x in el.iter("FeatureType") if x.text]
    bon = [x.text for x in el.iter("BonusType") if x.text]
    if terr or feat or bon or t(el, "bPeaks") == "1":
        if any("SHELF" in x for x in terr): w("LISTS SHELF: " + t(el, "Type"))
        continue
    if t(el, "bFlatlands", "1") == "0":
        continue
    n += 1
    w("%s | %s | %s | prereq %s obsolete %s rate %s lat %s..%s" % (t(el, "Type"), fn, t(el, "UnitType"), t(el, "PrereqTech", "-"), t(el, "ObsoleteTech", "-"),
                                     t(el, "rateOverrideDefineName", "-"), t(el, "iMinLatitude", "-"), t(el, "iMaxLatitude", "-")))
w("count %d" % n)

open(OUT, "w").write("\n".join(out) + "\n")
print("wrote", OUT, len(out), "lines")
