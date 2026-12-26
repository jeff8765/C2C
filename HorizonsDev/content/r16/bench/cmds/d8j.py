cap = capital()
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
bi = GC.getBuildingInfo(iC)
out = []
for m in ("isActiveBuilding", "isDisabledBuilding", "isFreeBuilding", "getNumRealBuilding", "getNumActiveBuilding", "isBuildingActive"):
    if hasattr(cap, m):
        try:
            out.append((m, getattr(cap, m)(iC)))
        except:
            out.append((m, "err"))
req = []
for m in ("getPrereqAndTech", "getPrereqAndBonus", "getNumPrereqInCityBuildings", "getPrereqVicinityBonus", "getPrereqAnd", "getNumPrereqOrBonuses", "getPrereqPopulation", "getPrereqNumOfBuilding", "getSpecialBuildingType", "isRequiresActiveCivics", "getObsoleteTech"):
    if hasattr(bi, m):
        try:
            req.append((m, getattr(bi, m)()))
        except:
            req.append((m, "err"))
say("COORD: %s | req %s | city methods %s" % (out, req, [m for m in dir(cap) if m.find('Building') >= 0 and (m.startswith('is') or m.find('Disabled') >= 0)]))
