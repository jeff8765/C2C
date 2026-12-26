import re, os
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets/"
for root, d, fs in os.walk(MOD):
    for fn in fs:
        if fn.endswith("CIV4UnitInfos.xml"):
            t = re.sub(r"<!--.*?-->", "", open(os.path.join(root, fn), encoding="utf-8", errors="replace").read(), flags=re.S)
            for e in re.findall(r"<UnitInfo>(.*?)</UnitInfo>", t, flags=re.S):
                ty = re.search(r"<Type>(\w+)</Type>", e).group(1)
                hq = re.findall(r"<BuildingType>(BUILDING_HQ_\w+)</BuildingType>", e)
                cs = re.findall(r"<CorporationType>(\w+)</CorporationType>\s*<iCorporationSpread>(-?\d+)", e)
                pc = re.search(r"<PrereqCorporation>(\w+)<", e)
                pt = re.search(r"<PrereqTech>(\w+)<", e)
                if hq or cs:
                    print(os.path.relpath(os.path.join(root, fn), MOD), ty, "HQ:", " ".join(h.replace("BUILDING_HQ_", "") for h in hq), "| spreads:", cs, "| prereqCorp:", pc.group(1) if pc else "-", "| tech:", pt.group(1) if pt else "-")
