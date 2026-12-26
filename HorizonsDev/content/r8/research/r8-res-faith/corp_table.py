import re
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets/XML/"
b = lambda p: re.sub(r"<!--.*?-->", "", open(MOD + p, encoding="utf-8", errors="replace").read(), flags=re.S)
techs = {re.search(r"<Type>(\w+)</Type>", e).group(1): e for e in re.findall(r"<TechInfo>(.*?)</TechInfo>", b("Technologies/CIV4TechInfos.xml"), flags=re.S)}
bl = {}
for f in ("Buildings/SpecialBuildings_CIV4BuildingInfos.xml", "Buildings/Regular_CIV4BuildingInfos.xml"):
    for e in re.findall(r"<BuildingInfo>(.*?)</BuildingInfo>", b(f), flags=re.S):
        bl[re.search(r"<Type>(\w+)</Type>", e).group(1)] = e
g = lambda e, t: (re.search(r"<%s>(.*?)</%s>" % (t, t), e, flags=re.S) or [None, "-"])[1]
print("| TGA | corporation | HQ building | HQ tech | era | franchise building(s) | prereq bonuses | bonus produced |")
for e in re.findall(r"<CorporationInfo>(.*?)</CorporationInfo>", b("GameInfo/CIV4CorporationInfo.xml"), flags=re.S):
    ty = g(e, "Type")
    hq = [k for k, v in bl.items() if "<FoundsCorporation>%s<" % ty in v]
    fr = [k for k, v in bl.items() if "<PrereqCorporation>%s<" % ty in v]
    t = g(bl[hq[0]], "PrereqTech") if hq else "-"
    era = g(techs.get(t, ""), "Era").replace("C2C_ERA_", "") if t in techs else "-"
    pb = " ".join(x.replace("BONUS_", "").lower() for x in re.findall(r"<BonusType>(\w+)</BonusType>", g(e, "PrereqBonuses")))
    print("| %s | %s | %s | %s | %s | %s | %s | %s |" % (g(e, "iTGAIndex"), ty.replace("CORPORATION_", ""), " ".join(h.replace("BUILDING_", "") for h in hq), t.replace("TECH_", ""), era, " ".join(x.replace("BUILDING_", "") for x in fr), pb, g(e, "BonusProduced").replace("BONUS_", "")))
