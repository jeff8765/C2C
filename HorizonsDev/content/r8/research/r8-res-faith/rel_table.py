# -*- coding: utf-8 -*-
"""Table of live religions: tech, era, grid, cost, disabled; free unit; shrine / temple / monastery / cathedral; missionary."""
import re, os
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets/"


def blank(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)


def entries(text, tag):
    return re.findall(r"<%s>(.*?)</%s>" % (tag, tag), text, flags=re.S)


def val(e, t):
    m = re.search(r"<%s>(.*?)</%s>" % (t, t), e, flags=re.S)
    return m.group(1).strip() if m else ""


def load_all(sub, fname_suffix, tag):
    out = {}
    for root, dirs, files in os.walk(MOD + sub):
        for fn in files:
            if fn.lower().endswith(fname_suffix.lower()):
                t = blank(open(os.path.join(root, fn), encoding="utf-8", errors="replace").read())
                for e in entries(t, tag):
                    out.setdefault(val(e, "Type"), []).append((os.path.relpath(os.path.join(root, fn), MOD), e))
    return out


techs = load_all("XML/Technologies", "CIV4TechInfos.xml", "TechInfo")
rels = entries(blank(open(MOD + "XML/GameInfo/CIV4ReligionInfo.xml", encoding="utf-8").read()), "ReligionInfo")
blds = {}
for d in ("XML/Buildings", "Modules"):
    for k, v in load_all(d, "CIV4BuildingInfos.xml", "BuildingInfo").items():
        blds.setdefault(k, []).extend(v)
units = {}
for d in ("XML/Units", "Modules"):
    for k, v in load_all(d, "CIV4UnitInfos.xml", "UnitInfo").items():
        units.setdefault(k, []).extend(v)

print("| TGA | Type | tech | era | X | iCost | disabled | FreeUnit x n | spread | buildings naming it (special type) | missionary |")
for e in sorted(rels, key=lambda e: int(val(e, "iTGAIndex"))):
    ty = val(e, "Type")
    tech = val(e, "TechPrereq")
    te = techs.get(tech, [("", "")])[0][1]
    bl = []
    for b, lst in blds.items():
        for f, be in lst:
            if re.search(r"<(PrereqReligion|ReligionType|HolyCity)>%s<" % ty, be):
                sp = val(be, "SpecialBuildingType").replace("SPECIALBUILDING_", "")
                bl.append("%s(%s%s)" % (b.replace("BUILDING_", ""), sp or ("shrine" if "<HolyCity>" in be else "-"), "" if "Modules" not in f else ",mod"))
    ms = [u for u, lst in units.items() for f, ue in lst if "<PrereqReligion>%s<" % ty in ue]
    print("| %s | %s | %s | %s | %s | %s | %s | %s x %s | %s | %s | %s |" % (
        val(e, "iTGAIndex"), ty.replace("RELIGION_", ""), tech.replace("TECH_", ""), val(te, "Era").replace("C2C_ERA_", ""), val(te, "iGridX"),
        val(te, "iCost"), val(te, "bDisable") or "0", val(e, "FreeUnit").replace("UNIT_", "") or "-", val(e, "iFreeUnits") or "0",
        val(e, "iSpreadFactor"), " ".join(sorted(bl)), " ".join(ms)))
