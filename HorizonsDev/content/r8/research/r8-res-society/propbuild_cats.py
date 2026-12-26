"""For every property threshold building: file, map categories, prereq tech, obsolete tech, whether the tech is disabled.
Read-only. Prints a summary per property."""
import re, glob, os, collections
import xml.etree.ElementTree as ET
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
def load(p):
    t = open(p, encoding="utf-8", errors="replace").read()
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    t = re.sub(r'xmlns="[^"]*"', '', t)
    return ET.fromstring(t.encode("utf-8"))
props = load(MOD + "/Assets/XML/GameInfo/CIV4PropertyInfos.xml")
pb = collections.OrderedDict()
for pi in props.iter("PropertyInfo"):
    for b in pi.iter("PropertyBuilding"):
        pb[b.findtext("BuildingType")] = (pi.findtext("Type"), int(b.findtext("iMinValue")), int(b.findtext("iMaxValue")))
# buildings, core + loaded modules (last definition wins is not modelled; report every definition)
files = glob.glob(MOD + "/Assets/XML/Buildings/*CIV4BuildingInfos.xml")
for root, d, fs in os.walk(MOD + "/Assets/Modules"):
    low = root.lower().replace("\\", "/")
    if "/zwip" in low or "p2k_multimaps_test" in low or "/bad_karma/" in low + "/":
        continue
    for f in fs:
        if f.lower().endswith("_civ4buildinginfos.xml"):
            files.append(os.path.join(root, f))
defs = collections.defaultdict(list)
for f in files:
    r = load(f)
    for b in r.iter("BuildingInfo"):
        t = b.findtext("Type")
        if t in pb:
            cats = [c.text for c in b.iter("MapCategoryType")]
            defs[t].append((os.path.basename(f), cats, b.findtext("PrereqTech"), b.findtext("ObsoleteTech")))
techs = load(MOD + "/Assets/XML/Technologies/CIV4TechInfos.xml")
disabled = set(t.findtext("Type") for t in techs.iter("TechInfo") if (t.findtext("bDisable") or "0").strip() == "1")
summary = collections.defaultdict(collections.Counter)
for t, (p, mn, mx) in pb.items():
    for f, cats, pre, obs in defs.get(t, [("MISSING", [], None, None)]):
        key = "+".join(sorted(cats)) or "(none)"
        summary[p][key] += 1
        if pre in disabled:
            summary[p]["DEAD prereq " + pre] += 1
for p, c in summary.items():
    print(p, dict(c))
print("files:", collections.Counter(d[0][0] for d in defs.values()))
