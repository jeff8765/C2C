# -*- coding: utf-8 -*-
"""Full recursive feasibility of every linked building / unit prereq building (tech, in-city, or, amount, bonuses, terrain on Sol map, features)."""
import io, os, re, collections, sys
from rv_lib import *
sys.setrecursionlimit(10000)
out = io.open(os.path.join(HERE, 'o7.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(u' '.join(str(x) for x in a) + u'\n')


texts = guide_texts()
linked = collections.OrderedDict()
for tag, en in texts.items():
    for mm in LINK_RE.finditer(en or ''):
        linked.setdefault(mm.group(1), []).append(tag)
SOLMAP = set("""TERRAIN_CISLUNAR_SPACE TERRAIN_INNER_SOLAR_SYSTEM TERRAIN_OUTER_SOLAR_SYSTEM TERRAIN_TRANSNEPTUNIAN_SPACE TERRAIN_ASTEROID_SURFACE TERRAIN_KUIPER_BELT_OBJECT TERRAIN_SUN
TERRAIN_LUNAR_REGOLITH TERRAIN_LUNAR_MARE TERRAIN_LUNAR_HIGHLAND TERRAIN_LUNAR_RILLE TERRAIN_LUNAR_DOME TERRAIN_MARTIAN_BARREN TERRAIN_MARTIAN_PLAINS TERRAIN_MARTIAN_ROCKY TERRAIN_MARTIAN_DESERT TERRAIN_MARTIAN_DUNES
TERRAIN_MARTIAN_PERMAFROST TERRAIN_MARTIAN_ICE TERRAIN_VENUS TERRAIN_VENUS_LOWLANDS TERRAIN_VENUS_HIGHLANDS TERRAIN_MERCURY TERRAIN_JUPITER TERRAIN_IO TERRAIN_EUROPA TERRAIN_GANYMEDE TERRAIN_CALLISTO TERRAIN_SATURN TERRAIN_TITAN
TERRAIN_ENCELADUS""".split())


def terr_list(e, tag):
    el = e.el(tag)
    r = []
    if el is None:
        return r
    for c in M.kids(el):
        ks = list(M.kids(c))
        if ks:
            r.append(M.txt(ks[0]))
    return r


prov = collections.defaultdict(list)
for t, e in buildings.items():
    el = e.el("ExtraFreeBonuses")
    if el is not None:
        for c in M.kids(el):
            prov[M.kidtxt(c, "FreeBonus")].append(t)
    b = e.get("FreeBonus")
    if b and b != "NONE":
        prov[b].append(t)
freeby = collections.defaultdict(list)
for t, e in buildings.items():
    for tg in ("FreeBuilding", "FreeAreaBuilding"):
        fb = e.get(tg)
        if fb and fb != "NONE":
            freeby[fb].append(t)


def map_bonus(b):
    be = bonuses.get(b)
    if be is None:
        return False
    for tg in ("TerrainBooleans", "FeatureBooleans", "FeatureTerrainBooleans"):
        el = be.el(tg)
        if el is not None and len(list(M.kids(el))) > 0:
            return True
    return False


memo = {}
why = {}


def feas(t, stack=()):
    if t in memo:
        return memo[t]
    if t in stack:
        return True
    e = buildings.get(t)
    if e is None:
        memo[t] = False
        why[t] = "missing"
        return False
    st = stack + (t,)
    if not bld_live(e):
        memo[t] = False
        why[t] = "disabled tech %s" % e.get("PrereqTech")
        return False
    if e.get("iCost") in (None, "-1") and e.get("bAutoBuild") != "1":
        gr = [g for g in freeby.get(t, []) if feas(g, st)]
        if not gr:
            memo[t] = False
            why[t] = "no cost, not autobuild, no feasible granter (%s)" % freeby.get(t)
            return False
    ot = terr_list(e, "PrereqOrTerrain")
    if ot:
        core = [x for x in ot if x in terrains and not os.path.basename(terrains[x].defined_in).startswith("P2K")]
        if not core and not any(x in SOLMAP for x in ot):
            memo[t] = False
            why[t] = "needs terrain absent from Sol map: %s" % ot
            return False
    fl = terr_list(e, "PrereqOrFeature")
    cats_ = e.list("MapCategoryTypes")
    if fl and not ot and cats_ and "MAPCATEGORY_EARTH" not in cats_:
        memo[t] = False
        why[t] = "needs space feature (none generated): %s" % fl
        return False
    for x in e.list("PrereqInCityBuildings"):
        if not feas(x, st):
            memo[t] = False
            why[t] = "inCity %s <- %s" % (x, why.get(x))
            return False
    ors = e.list("PrereqOrBuildings")
    if ors and not any(feas(x, st) for x in ors):
        memo[t] = False
        why[t] = "no feasible OR building %s" % ors
        return False
    el = e.el("PrereqAmountBuildings")
    if el is not None:
        for c in M.kids(el):
            x = M.kidtxt(c, "BuildingType")
            if not feas(x, st):
                memo[t] = False
                why[t] = "amount %s <- %s" % (x, why.get(x))
                return False

    def bonus_ok(b):
        if map_bonus(b):
            return True
        return any(feas(p, st) for p in prov.get(b, []))

    b = e.get("Bonus")
    if b and b != "NONE" and not bonus_ok(b):
        memo[t] = False
        why[t] = "AND bonus %s unobtainable (providers %s)" % (b, prov.get(b))
        return False
    ob = e.list("PrereqBonuses")
    if ob and not any(bonus_ok(x) for x in ob):
        memo[t] = False
        why[t] = "OR bonuses %s unobtainable" % ob
        return False
    el = e.el("ConstructCondition")
    if el is not None:
        s = etree.tostring(el, encoding="unicode")
        if "<Or" not in s and "<Not" not in s:
            for c in el.iter():
                if M.ln(c) == "ID":
                    x = M.txt(c)
                    if x.startswith("BONUS_") and not bonus_ok(x):
                        memo[t] = False
                        why[t] = "COND bonus %s unobtainable (providers %s)" % (x, prov.get(x))
                        return False
                    if x.startswith("BUILDING_") and not feas(x, st):
                        memo[t] = False
                        why[t] = "COND building %s infeasible" % x
                        return False
    memo[t] = True
    return True


P("=== infeasible linked buildings (on the Sol map, by XML) ===")
n = 0
for t in linked:
    if t.startswith("BUILDING_"):
        n += 1
        if not feas(t):
            P("  INFEASIBLE %s \"%s\": %s" % (t, name_of(buildings[t]), why.get(t)))
P("checked %d linked buildings" % n)
P("\n=== linked units: prereq buildings feasibility ===")
for t in linked:
    if t.startswith("UNIT_"):
        e = units[t]
        a = e.list("PrereqAndBuildings")
        o = e.list("PrereqOrBuildings")
        bt = e.get("BonusType")
        P("  %s and=%s or=%s bonus=%s(%s)" % (t, [(x, feas(x)) for x in a], [(x, feas(x)) for x in o], bt, (map_bonus(bt) or any(feas(p) for p in prov.get(bt, []))) if bt else None))
P("\n=== feasibility of some named-but-unlinked buildings ===")
for t in ["BUILDING_SOLAR_ECONOMY", "BUILDING_STARPORT", "BUILDING_STRATOSPHERIC_TOWER", "BUILDING_DEEP_SPACE_FOCUSED_SUNLIGHT_PLANT", "BUILDING_VENUS_CITY", "BUILDING_LUNAR_PARCOLOGY", "BUILDING_LUNAR_MANUFACTURING_PLANT", "BUILDING_VENUS_ARCOLOGY",
          "BUILDING_VENUS_SKY_ARCOLOGY", "BUILDING_VENUS_CALCIUM_CARBONATE_STRUCTURES", "BUILDING_MARTIAN_SOLAR_ARRAY", "BUILDING_VENUS_SOLAR_ARRAY", "BUILDING_DEEP_SPACE_SOLAR_ARRAY_INNER_SOLAR_SYSTEM", "BUILDING_DEEP_SPACE_CONSCIOUS_STATION",
          "BUILDING_DEEP_SPACE_CLAYTRONIC_STATION", "BUILDING_DEEP_SPACE_MEGAFACTORY", "BUILDING_DEEP_SPACE_ECOSYSTEM", "BUILDING_DEEP_SPACE_FACTORY"]:
    P("  %s feasible=%s %s" % (t, feas(t), why.get(t, "")))
out.close()
print("ok")
