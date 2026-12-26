# r13-eng census: features (growth / spread / disappearance), terrains (climate, water), spawn infos (plot rules),
# event infos that change the map. Read only. Output: census_eng.txt beside this file.
import os, re, sys, glob
import xml.etree.ElementTree as ET

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "census_eng.txt")

def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root

def load(path):
    try:
        return strip_ns(ET.parse(path).getroot())
    except Exception as e:
        return None

def files(pattern):
    out = []
    for base in ("XML", "Modules"):
        for p in glob.glob(os.path.join(MOD, base, "**", pattern), recursive=True):
            if "zWIP" in p or "P2K_Multimaps_Test" in p or p.endswith(".bak"):
                continue
            out.append(p)
    return out

def txt(el, tag, default=""):
    x = el.find(tag)
    return x.text.strip() if x is not None and x.text else default

lines = []
def w(s=""):
    lines.append(s)

# ---------------- features
w("== FEATURES (iGrowth / iSpread / iDisappearance / iTurnDamage / bRequiresRiver / terrains)")
for f in files("*FeatureInfos*.xml"):
    r = load(f)
    if r is None:
        w("PARSE FAIL " + f); continue
    for fi in r.iter("FeatureInfo"):
        t = txt(fi, "Type")
        vals = {k: txt(fi, k, "0") for k in ("iGrowth", "iSpread", "iDisappearance", "iTurnDamage", "iWarmingDefense", "iHealthPercent")}
        flags = [k for k in ("bRequiresRiver", "bNoRiver", "bRequiresFlatlands", "bNoCoast", "bNoAdjacent", "bCanGrowAnywhere", "bRequiresFreshWater") if txt(fi, k) == "1"]
        terr = [txt(tb, "TerrainType") for tb in fi.iter("TerrainBoolean") if txt(tb, "bTerrain", "1") == "1"]
        props = []
        for pm in fi.iter("PropertySource"):
            props.append(txt(pm, "PropertyType") + ":" + txt(pm, "iAmountPerTurn"))
        if any(v not in ("0", "") for k, v in vals.items() if k in ("iGrowth", "iSpread", "iDisappearance", "iTurnDamage")) or True:
            w("%s | %s | %s | %s | terr=%s | props=%s" % (os.path.relpath(f, MOD), t, " ".join("%s=%s" % kv for kv in vals.items() if kv[1] not in ("0", "")), ",".join(flags), ",".join(terr), ",".join(props)))

# ---------------- terrains
w("")
w("== TERRAINS (water / fresh / climate / yields / found)")
for f in files("*TerrainInfos*.xml"):
    r = load(f)
    if r is None:
        w("PARSE FAIL " + f); continue
    for ti in r.iter("TerrainInfo"):
        t = txt(ti, "Type")
        y = [yy.text for yy in ti.iter("iYield")]
        tags = {}
        for k in ("bWaterTerrain", "bWater", "iDistanceToLand", "bFreshWaterTerrain", "Climate", "bFound", "bFoundCoast", "bFoundFreshWater", "iHealthPercent", "bImpassable", "iMovement", "iBuildModifier", "iWorldSoundscapeAudioScript"):
            v = txt(ti, k)
            if v:
                tags[k] = v
        cats = [m.text for m in ti.iter("MapCategoryType")]
        props = [txt(pm, "PropertyType") + ":" + txt(pm, "iAmountPerTurn") for pm in ti.iter("PropertySource")]
        w("%s | %s | y=%s | %s | cat=%s | props=%s" % (os.path.relpath(f, MOD), t, ",".join(y), " ".join("%s=%s" % kv for kv in tags.items()), ",".join(cats), ",".join(props)))

# ---------------- spawn infos
w("")
w("== SPAWN INFOS (unit | turns | lat | terrains | features | bonuses | other)")
for f in files("*SpawnInfos*.xml"):
    r = load(f)
    if r is None:
        w("PARSE FAIL " + f); continue
    for si in r.iter("SpawnInfo"):
        t = txt(si, "Type")
        unit = txt(si, "UnitType")
        terr = [x.text for x in si.iter("TerrainType")]
        feat = [x.text for x in si.iter("FeatureType")]
        bon = [x.text for x in si.iter("BonusType")]
        other = []
        for k in ("iTurns", "iMinLatitude", "iMaxLatitude", "bLatitudeAbs", "iMinLongitude", "iMaxLongitude", "iStartDate", "iEndDate", "bTreatAsBarbarian", "bNeutralOnly", "bNoSpeedNormalization", "rateOverrideDefineName", "PlayerType", "iGlobalTriggerPerTurn", "iMaxLocalDensity", "iMaxAreaTotalDensity", "iMaxAreaUnitDensity", "iMinAreaPlotsPerPlayerUnit", "iMinAreaPlotsPerUnitType"):
            v = txt(si, k)
            if v:
                other.append("%s=%s" % (k, v))
        expr = si.find("SpawnCondition")
        cond = ""
        if expr is not None:
            cond = "COND:" + re.sub(r"\s+", " ", ET.tostring(expr, encoding="unicode"))[:200]
        w("%s | %s | %s | %s | terr=%s | feat=%s | bon=%s | %s" % (os.path.basename(f), t, unit, " ".join(other), ",".join(terr), ",".join(feat), ",".join(bon), cond))

# ---------------- events that touch the map
w("")
w("== EVENT INFOS with map effects (Feature / FeatureChange / Improvement / Bonus / Route / PythonCallback)")
for f in files("*EventInfos*.xml"):
    r = load(f)
    if r is None:
        w("PARSE FAIL " + f); continue
    for ei in r.iter("EventInfo"):
        t = txt(ei, "Type")
        bits = []
        for k in ("FeatureType", "iFeatureChange", "ImprovementType", "iImprovementChange", "BonusType", "iBonusChange", "RouteType", "iRouteChange", "PythonCallback", "PythonCanDo", "PythonHelp"):
            v = txt(ei, k)
            if v and v not in ("NONE", "0"):
                bits.append("%s=%s" % (k, v))
        terr = [x.text for x in ei.iter("TerrainType")] if ei.find("TerrainType") is not None else []
        if any(b.startswith(("FeatureType", "iFeatureChange", "PythonCallback")) for b in bits):
            w("%s | %s | %s" % (os.path.basename(f), t, " ".join(bits)))

w("")
w("== EVENT TRIGGERS with plot rules (FeaturesRequired / TerrainsRequired / PythonCanDo / bPickPlot)")
for f in files("*EventTriggerInfos*.xml"):
    r = load(f)
    if r is None:
        w("PARSE FAIL " + f); continue
    for ti in r.iter("EventTriggerInfo"):
        t = txt(ti, "Type")
        feats = [x.text for x in ti.iter("FeatureType")]
        terrs = [x.text for x in ti.iter("TerrainType")]
        bits = []
        for k in ("iPercentGamesActive", "iWeight", "bPickPlot", "PythonCanDo", "PythonCanDoCity", "PythonCanDoUnit", "PythonCallback", "bRecurring", "bGlobal"):
            v = txt(ti, k)
            if v and v not in ("NONE", "0"):
                bits.append("%s=%s" % (k, v))
        name = t.upper()
        if feats or terrs or any(s in name for s in ("VOLCAN", "FLOOD", "DROUGHT", "STORM", "FIRE", "QUAKE", "TSUNAMI", "HURRICANE", "BLIZZARD", "WINTER", "CLIMATE", "WARM", "ICE", "GLACIER", "SEA_LEVEL", "DESERT", "MONSOON", "TORNADO")):
            w("%s | %s | %s | feat=%s | terr=%s" % (os.path.basename(f), t, " ".join(bits), ",".join(feats), ",".join(terrs)))

open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("wrote", OUT, len(lines))
