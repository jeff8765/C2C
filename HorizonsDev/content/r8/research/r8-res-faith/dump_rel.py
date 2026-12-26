"""Summarise live ReligionInfos and CorporationInfos (comment-blanked)."""
import re, sys
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"

def blank(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)

def entries(path, tag):
    t = blank(open(path, encoding="utf-8", errors="replace").read())
    return re.findall(r"<%s>(.*?)</%s>" % (tag, tag), t, flags=re.S)

def val(e, t):
    m = re.search(r"<%s>(.*?)</%s>" % (t, t), e, flags=re.S)
    return m.group(1).strip() if m else None

if sys.argv[1] == "rel":
    es = entries(MOD + "/Assets/XML/GameInfo/CIV4ReligionInfo.xml", "ReligionInfo")
    print(len(es))
    for e in es:
        print("|", " | ".join(str(val(e, t)) for t in ["Type", "iTGAIndex", "TechPrereq", "FreeUnit", "iFreeUnits", "iSpreadFactor", "iMissionaryCost" if False else "iHolyCityCommerce", "MovieFile", "MovieSound", "Sound", "Button", "GlobalReligionCommerces", "HolyCityCommerces", "StateReligionCommerces"]).replace("\n", " ").replace("\t", ""))
    print(re.sub(r"\s+", " ", es[0])[:6000])
else:
    es = entries(MOD + "/Assets/XML/GameInfo/CIV4CorporationInfo.xml", "CorporationInfo")
    print(len(es))
    for e in es:
        tags = re.findall(r"<(\w+)>", e)
        print("|", val(e, "Type"), "|", val(e, "iTGAIndex"), "|", val(e, "TechPrereq"), "|", val(e, "FreeUnit"), "|", val(e, "iSpreadCost"), "|", val(e, "iMaintenance"), "|", re.sub(r"\s+", " ", val(e, "PrereqBonuses") or "")[:200], "|", re.sub(r"\s+", " ", val(e, "BonusProduced") or ""))
    print(re.sub(r"\s+", " ", es[0])[:6000])
