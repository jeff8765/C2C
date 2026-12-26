# -*- coding: utf-8 -*-
"""Wonder rebalance (2026-11-18, user request): bring every world wonder of OUR content (Horizons + FutureBuildings)
up to the strength of the core C2C world wonders of the same era.  Costs stay as they are (they follow the house cost
rule); only the effects of wonders that are weaker than the core median for their era are raised.

    python tools/wonder_rebalance.py plan                 value model over the INSTALLED game -> content/balance/
                                                          wonder_values.tsv, era_targets.tsv, wonder_plan.tsv
    python tools/wonder_rebalance.py apply <root> ...     write the plan into the building files under each root
                                                          (staging/<B>/Modules/..., final/Assets/Modules/...,
                                                          Assets/Modules/FutureBuildings); idempotent
    python tools/wonder_rebalance.py check <root> ...     report wonders of the plan whose values differ from the plan

The model ("yield equivalents per turn", era-aware) is a screening tool, documented in content/balance/README.md.
Scaling keeps a wonder's character: its OWN effects are multiplied (proportionally, rounded), happiness / health /
trade routes are capped, and any remainder is filled with the wonder's main flat yield or commerce.
"""
import glob
import io
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
OUT = os.path.join(HZ, "content", "balance")
SCHEMA = os.path.join(MOD, "Assets", "XML", "Schema", "C2C_CIV4BuildingsSchema.xml")

ERAS = ["C2C_ERA_PREHISTORIC", "C2C_ERA_ANCIENT", "C2C_ERA_CLASSICAL", "C2C_ERA_MEDIEVAL", "C2C_ERA_RENAISSANCE",
        "C2C_ERA_INDUSTRIAL", "C2C_ERA_ATOMIC", "C2C_ERA_INFORMATION", "C2C_ERA_NANOTECH", "C2C_ERA_TRANSHUMAN",
        "C2C_ERA_GALACTIC", "C2C_ERA_COSMIC", "C2C_ERA_TRANSCENDENT"]
U = [2.0, 2.5, 3.0, 3.5, 4.5, 6, 8, 10, 13, 17, 22, 28, 35]          # value of one worked tile (all yields)
B = [4, 7, 12, 18, 28, 45, 70, 110, 170, 260, 400, 560, 750]          # base output per yield of a typical city
P = [3, 5, 7, 9, 12, 16, 20, 26, 32, 40, 50, 60, 70]                  # typical city population
CITIES = 10
W = [1.0, 1.1, 0.8]                   # food, production, commerce (yield)
CW = [0.8, 1.0, 0.6, 0.4]             # gold, research, culture, espionage
BAD_PROPS = ("CRIME", "DISEASE", "POLLUTION", "FLAMMAB")

# tags whose value the tool may raise, and how
ARRAY_Y = ("YieldChanges", "YieldModifiers", "GlobalYieldModifiers", "YieldPerPopChanges")
ARRAY_C = ("CommerceChanges", "CommerceModifiers", "GlobalCommerceModifiers", "CommercePerPopChanges")
SCALAR = ("iHappiness", "iHealth", "iGlobalHappiness", "iGlobalHealth", "iAreaHappiness", "iAreaHealth",
          "iGreatPeopleRateChange", "iGreatPeopleRateModifier", "iGlobalGreatPeopleRateModifier", "iTradeRoutes",
          "iTradeRouteModifier", "iWorkerSpeedModifier", "iFoodKept", "iExperience", "iMilitaryProductionModifier",
          "iGlobalTradeRoutes", "iForeignTradeRouteModifier")
PERCENT = ("YieldModifiers", "GlobalYieldModifiers", "CommerceModifiers", "GlobalCommerceModifiers",
           "iGreatPeopleRateModifier", "iGlobalGreatPeopleRateModifier", "iTradeRouteModifier", "iWorkerSpeedModifier",
           "iFoodKept", "iMilitaryProductionModifier", "iForeignTradeRouteModifier")
COARSE_CAP = {"iHappiness": 3, "iHealth": 3, "iGlobalHappiness": 1, "iGlobalHealth": 1, "iAreaHappiness": 2,
              "iAreaHealth": 2, "iTradeRoutes": 2, "iGlobalTradeRoutes": 1}      # most a value may rise by
HARD_CAP = {"iFoodKept": 50, "iWorkerSpeedModifier": 100}
SPACE_POP = 300                       # space cities are megacities (round 3: ~340 citizens late Stellar)
GLOBAL_PCT = ("GlobalYieldModifiers", "GlobalCommerceModifiers", "iGlobalGreatPeopleRateModifier")
NO_SCALE = ("YieldPerPopChanges", "CommercePerPopChanges")     # per-citizen: explosive in megacities, never raised
MAX_K = 6.0                           # largest proportional factor; beyond it the remainder goes to the fill yield


def era_index(e):
    return ERAS.index(e) if e in ERAS else -1


# ------------------------------------------------------------------------------------------------ reading
def local(tag):
    return tag.split("}")[-1]


def kids(b):
    d = {}
    for c in b:
        d[local(c.tag)] = c
    return d


def text(c):
    return (c.text or "").strip() if c is not None else ""


def ints_of(c):
    if c is None:
        return []
    return [int((x.text or "").strip()) for x in c if (x.text or "").strip().lstrip("-").isdigit()]


def num(k, name):
    try:
        return int(text(k.get(name)))
    except ValueError:
        return 0


def source_of(rel):
    return "ours" if ("Modules/Horizons/" in rel or "Modules/FutureBuildings/" in rel) else "core"


def building_files(root):
    out = []
    for p in glob.glob(os.path.join(root, "**", "*BuildingInfos*.xml"), recursive=True):
        rel = p.replace("\\", "/")
        if "/zWIP/" in rel or "Multimaps_Test" in rel or "/_work/" in rel or "/_spike" in rel:
            continue
        out.append(p)
    return sorted(out)


def load_game():
    """every BuildingInfo of the installed game (core + modules); techs -> era"""
    tech_era = {}
    for p in glob.glob(os.path.join(MOD, "Assets", "**", "*TechInfos*.xml"), recursive=True):
        if not p.endswith(".xml"):
            continue
        for t in ET.parse(p).getroot().iter():
            if local(t.tag) == "TechInfo":
                k = kids(t)
                if text(k.get("Type")):
                    tech_era[text(k.get("Type"))] = text(k.get("Era"))
    entries = {}          # Type -> list of (rel, kids), in load order: core XML first, then the modules
    files = building_files(os.path.join(MOD, "Assets"))
    files.sort(key=lambda p: (1 if "/Modules/" in p.replace("\\", "/") else 0, p))
    for p in files:
        rel = p.replace("\\", "/").split("/Assets/")[1]
        try:
            root = ET.parse(p).getroot()
        except ET.ParseError as e:
            print("PARSE ERROR", rel, e)
            continue
        for b in root.iter():
            if local(b.tag) != "BuildingInfo":
                continue
            k = kids(b)
            t = text(k.get("Type"))
            if t:
                entries.setdefault(t, []).append((rel, k))
    return tech_era, entries


def effective(entries_t):
    """the full (non-merge) entry and the effective PrereqTech (a later module merge entry may re-home it)"""
    full = None
    tech = ""
    for rel, k in entries_t:
        if full is None and k.get("iCost") is not None:
            full = (rel, k)
        if text(k.get("PrereqTech")):
            tech = text(k.get("PrereqTech"))
    if full is None:
        full = entries_t[0]
    return full, tech


# ------------------------------------------------------------------------------------------------ the model
def is_space(k):
    """a wonder that can only stand off Earth (orbital / space megacities of 300-450 citizens)"""
    c = k.get("MapCategoryTypes")
    cats = [text(x) for x in c] if c is not None else []
    return bool(cats) and "MAPCATEGORY_EARTH" not in cats


def value(k, e, bval=None):
    """yield equivalents per turn of one building (era index e)"""
    u, b, pop = U[e], B[e], P[e]
    if is_space(k):
        pop = SPACE_POP
    v = 0.0
    parts = {}

    def add(key, x):
        if x:
            parts[key] = parts.get(key, 0.0) + x

    for i, x in enumerate(ints_of(k.get("YieldChanges"))[:3]):
        add("YieldChanges", W[i] * x)
    for i, x in enumerate(ints_of(k.get("CommerceChanges"))[:4]):
        add("CommerceChanges", CW[i] * x)
    for i, x in enumerate(ints_of(k.get("YieldPerPopChanges"))[:3]):
        add("YieldPerPopChanges", W[i] * x / 100.0 * pop)
    for i, x in enumerate(ints_of(k.get("CommercePerPopChanges"))[:4]):
        add("CommercePerPopChanges", CW[i] * x / 100.0 * pop)
    for i, x in enumerate(ints_of(k.get("YieldModifiers"))[:3]):
        add("YieldModifiers", W[i] * x / 100.0 * b)
    for i, x in enumerate(ints_of(k.get("CommerceModifiers"))[:4]):
        add("CommerceModifiers", CW[i] * x / 100.0 * b * 0.7)
    for i, x in enumerate(ints_of(k.get("GlobalYieldModifiers"))[:3]):
        add("GlobalYieldModifiers", W[i] * x / 100.0 * b * CITIES * 0.7)
    for i, x in enumerate(ints_of(k.get("GlobalCommerceModifiers"))[:4]):
        add("GlobalCommerceModifiers", CW[i] * x / 100.0 * b * 0.7 * CITIES * 0.7)
    add("iHappiness", 0.7 * u * num(k, "iHappiness"))
    add("iHealth", 0.5 * u * num(k, "iHealth"))
    add("iGlobalHappiness", 0.7 * u * num(k, "iGlobalHappiness") * CITIES * 0.7)
    add("iGlobalHealth", 0.5 * u * num(k, "iGlobalHealth") * CITIES * 0.7)
    add("iAreaHappiness", 0.7 * u * num(k, "iAreaHappiness") * CITIES * 0.5)
    add("iAreaHealth", 0.5 * u * num(k, "iAreaHealth") * CITIES * 0.5)
    add("iHappinessPercentPerPopulation", 0.7 * u * num(k, "iHappinessPercentPerPopulation") / 100.0 * pop)
    add("iHealthPercentPerPopulation", 0.5 * u * num(k, "iHealthPercentPerPopulation") / 100.0 * pop)
    add("iGreatPeopleRateChange", 0.5 * u * num(k, "iGreatPeopleRateChange"))
    add("iGreatPeopleRateModifier", num(k, "iGreatPeopleRateModifier") / 100.0 * pop * 0.25 * u)
    add("iGlobalGreatPeopleRateModifier", num(k, "iGlobalGreatPeopleRateModifier") / 100.0 * pop * 0.25 * u * CITIES * 0.5)
    add("iTradeRoutes", 0.6 * u * num(k, "iTradeRoutes"))
    add("iGlobalTradeRoutes", 0.6 * u * num(k, "iGlobalTradeRoutes") * CITIES * 0.7)
    add("iCoastalTradeRoutes", 0.6 * u * num(k, "iCoastalTradeRoutes") * CITIES * 0.4)
    add("iTradeRouteModifier", num(k, "iTradeRouteModifier") / 100.0 * 2 * 0.6 * u)
    add("iForeignTradeRouteModifier", num(k, "iForeignTradeRouteModifier") / 100.0 * 1 * 0.6 * u)
    add("iWorkerSpeedModifier", num(k, "iWorkerSpeedModifier") / 100.0 * 0.5 * u * CITIES * 0.5)
    add("iFoodKept", num(k, "iFoodKept") / 100.0 * 0.3 * b)
    add("iExperience", 0.15 * u * num(k, "iExperience"))
    add("iGlobalExperience", 0.15 * u * num(k, "iGlobalExperience") * CITIES * 0.5)
    add("iMilitaryProductionModifier", num(k, "iMilitaryProductionModifier") / 100.0 * b * 0.3)
    add("iGlobalPopulationChange", 0.8 * u * num(k, "iGlobalPopulationChange") * CITIES)
    add("iFreeTechs", 20 * u * num(k, "iFreeTechs"))
    add("bGoldenAge", 10 * u * (1 if text(k.get("bGoldenAge")) == "1" else 0))
    add("iMaintenanceModifier", -num(k, "iMaintenanceModifier") / 100.0 * 0.15 * b)
    add("iGlobalMaintenanceModifier", -num(k, "iGlobalMaintenanceModifier") / 100.0 * 0.15 * b * CITIES)
    add("iDefense", num(k, "iDefense") / 100.0 * 2.0 * u)
    add("iBombardDefense", num(k, "iBombardDefense") / 100.0 * 1.0 * u)
    add("iAllCityDefense", num(k, "iAllCityDefense") / 100.0 * 2.0 * u * CITIES * 0.5)
    add("iWarWearinessModifier", -num(k, "iWarWearinessModifier") / 100.0 * 2.0 * u)
    add("iGlobalWarWearinessModifier", -num(k, "iGlobalWarWearinessModifier") / 100.0 * 2.0 * u * CITIES * 0.5)
    add("iEspionageDefense", num(k, "iEspionageDefense") / 100.0 * 1.0 * u)
    for tag, f in (("Properties", 1), ("PropertiesAllCities", CITIES * 0.7)):
        c = k.get(tag)
        if c is not None:
            for pr in c:
                pk = {local(x.tag): x for x in pr.iter()}
                pt = text(pk.get("PropertyType"))
                try:
                    pv = int(text(pk.get("iPropertyValue")))
                except ValueError:
                    continue
                sign = -1 if any(x in pt for x in BAD_PROPS) else 1
                add(tag, 0.02 * u * sign * pv * f)
    for c in (k.get("SpecialistCounts"),):
        if c is not None:
            add("SpecialistCounts", 0.25 * u * sum(int(x.text) for x in c.iter() if local(x.tag) == "iSpecialistCount"))
    c = k.get("FreeSpecialistCounts")
    if c is not None:
        add("FreeSpecialistCounts", 1.0 * u * sum(int(x.text) for x in c.iter() if local(x.tag) == "iFreeSpecialistCount"))
    c = k.get("GlobalBuildingExtraCommerces")
    if c is not None:
        for be in c:
            cc = [int(x.text) for x in be.iter() if local(x.tag) == "iCommerce"]
            add("GlobalBuildingExtraCommerces", sum(CW[i] * x for i, x in enumerate(cc[:4])) * CITIES * 0.6)
    c = k.get("BuildingHappinessChanges")
    if c is not None:
        for be in c:
            h = sum(int(x.text) for x in be.iter() if local(x.tag) == "iHappinessChange")
            add("BuildingHappinessChanges", 0.7 * u * h * CITIES * 0.5)
    c = k.get("ExtraFreeBonuses")
    if c is not None:
        add("ExtraFreeBonuses", 0.4 * u * CITIES * 0.5 * len(list(c)))
    if text(k.get("FreeBonus")):
        add("FreeBonus", 0.4 * u * CITIES * 0.5)
    fb = text(k.get("FreeBuilding"))
    if fb and bval is not None:
        add("FreeBuilding", min(max(bval.get(fb, 0.0), 0.0), 3.0 * u) * CITIES * 0.6)
    c = k.get("PropertyManipulators")
    if c is not None:
        for src in c.iter():
            if local(src.tag) not in ("PropertySource",):
                continue
            sk = {local(x.tag): x for x in src.iter()}
            pt = text(sk.get("PropertyType"))
            try:
                amt = int(text(sk.get("iAmountPerTurn")))
            except ValueError:
                continue
            sign = -1 if any(x in pt for x in BAD_PROPS) else 1
            add("PropertyManipulators", 0.04 * u * sign * amt)
    c = k.get("TechCommerceChanges")          # hundredths of commerce once a (usually later) tech is known
    if c is not None:
        for tc in c:
            cc = [int(x.text) for x in tc.iter() if local(x.tag) == "iCommercePercent"]
            add("TechCommerceChanges", 0.5 * sum(CW[i] * x / 100.0 for i, x in enumerate(cc[:4])))
    c = k.get("BonusCommercePercentChanges")  # hundredths of commerce per resource
    if c is not None:
        add("BonusCommercePercentChanges", 0.5 * sum(int(x.text) for x in c.iter() if local(x.tag).startswith("i") and (x.text or "").strip().lstrip("-").isdigit()) / 100.0)
    for tag, f in (("TerrainYieldChanges", 4), ("PlotYieldChanges", 4), ("SeaPlotYieldChanges", 4),
                   ("RiverPlotYieldChanges", 3)):
        c = k.get(tag)
        if c is not None:
            add(tag, 0.8 * f * sum(int(x.text) for x in c.iter() if (x.text or "").strip().lstrip("-").isdigit() and local(x.tag).startswith("i")))
    for tag in ("BonusYieldModifiers",):
        c = k.get(tag)
        if c is not None:
            add(tag, 0.5 * b / 100.0 * sum(int(x.text) for x in c.iter() if (x.text or "").strip().lstrip("-").isdigit() and local(x.tag).startswith("i")))
    v = sum(parts.values())
    return v, parts


# ------------------------------------------------------------------------------------------------ plan
def is_candidate(t, k):
    """our world wonders that are ordinary buildable wonders (not culture-unit buildings, event trophies, natural-wonder
    markers, destiny / victory buildings, unbuildable ones)"""
    if text(k.get("iMaxGlobalInstances")) != "1":
        return False
    if "_CULTURE_" in t or "WONDER_OF_NATURE" in t:
        return False
    if num(k, "iCost") <= 0:
        return False
    for tag in ("VictoryThresholds", "VictoryPrereq"):
        if k.get(tag) is not None:
            return False
    return True


def plan():
    tech_era, entries = load_game()
    # pass 1: values of every building at the era of its tech (regular buildings too: FreeBuilding uses them)
    bval = {}
    info = {}
    for t, L in entries.items():
        (rel, k), tech = effective(L)
        e = era_index(tech_era.get(tech, ""))
        if e < 0:
            continue
        info[t] = (rel, k, tech, e)
        bval[t] = value(k, e)[0]
    # pass 2: wonders with FreeBuilding
    rows = []
    for t, (rel, k, tech, e) in info.items():
        if text(k.get("iMaxGlobalInstances")) != "1" or "_CULTURE_" in t:
            continue
        cost = num(k, "iCost")
        if cost <= 0:
            continue
        v, parts = value(k, e, bval)
        rows.append(dict(type=t, src=source_of(rel), rel=rel, era=e, cost=cost, v=v, r=1000.0 * v / cost, parts=parts,
                         cand=is_candidate(t, k), tech=tech))
    # era targets: median value per 1000 hammers of the core wonders of the era
    targets = {}
    tl = ["era\tcore_n\tcore_median\tcore_q1\tcore_q3\tours_n\tours_median_before"]
    for e in range(len(ERAS)):
        c = sorted(r["r"] for r in rows if r["src"] == "core" and r["era"] == e)
        o = sorted(r["r"] for r in rows if r["src"] == "ours" and r["era"] == e and r["cand"])
        if len(c) < 5:
            continue
        targets[e] = c[len(c) // 2]
        tl.append("%s\t%d\t%.2f\t%.2f\t%.2f\t%d\t%s" % (ERAS[e], len(c), c[len(c) // 2], c[len(c) // 4], c[3 * len(c) // 4],
                                                     len(o), o and "%.2f" % o[len(o) // 2] or "-"))
    os.makedirs(OUT, exist_ok=True)
    io.open(os.path.join(OUT, "era_targets.tsv"), "w", encoding="utf-8").write("\n".join(tl) + "\n")
    vl = ["type\tsrc\tera\tcost\tvalue\tper1000\tcandidate\tparts"]
    for r in sorted(rows, key=lambda r: (r["era"], r["src"], r["r"])):
        vl.append("%s\t%s\t%s\t%d\t%.2f\t%.2f\t%d\t%s" % (r["type"], r["src"], ERAS[r["era"]], r["cost"], r["v"], r["r"], r["cand"],
                                                       "; ".join("%s %.1f" % kv for kv in sorted(r["parts"].items(), key=lambda kv: -abs(kv[1])))))
    io.open(os.path.join(OUT, "wonder_values.tsv"), "w", encoding="utf-8").write("\n".join(vl) + "\n")
    # the plan
    plans = []
    for r in rows:
        if r["src"] != "ours" or not r["cand"] or r["era"] not in targets:
            continue
        target = targets[r["era"]] * r["cost"] / 1000.0
        if r["v"] >= target * 0.97:
            continue
        rel, k, tech, e = info[r["type"]]
        edits, v_after, note = scale(k, e, r["v"], target, bval)
        if edits:
            plans.append(dict(type=r["type"], rel=rel, era=ERAS[e], cost=r["cost"], v_before=round(r["v"], 2),
                              target=round(target, 2), v_after=round(v_after, 2), note=note, edits=edits))
    json.dump(plans, io.open(os.path.join(OUT, "wonder_plan.json"), "w", encoding="utf-8"), indent=1)
    pl = ["type\tera\tcost\tvalue_before\ttarget\tvalue_after\tnote\tedits"]
    for p in sorted(plans, key=lambda p: (ERAS.index(p["era"]), p["type"])):
        pl.append("%s\t%s\t%d\t%.1f\t%.1f\t%.1f\t%s\t%s" % (p["type"], p["era"], p["cost"], p["v_before"], p["target"], p["v_after"],
                                                         p["note"], "; ".join("%s %s->%s" % (x["tag"], x["old"], x["new"]) for x in p["edits"])))
    io.open(os.path.join(OUT, "wonder_plan.tsv"), "w", encoding="utf-8").write("\n".join(pl) + "\n")
    ours = [r for r in rows if r["src"] == "ours" and r["cand"]]
    print("wonders: core %d, ours %d candidates; plan raises %d" % (len([r for r in rows if r["src"] == "core"]), len(ours), len(plans)))
    print("\n".join(tl))


def round_pct(x):
    return int(5 * round(x / 5.0)) if x >= 10 else int(round(x))


def scale(k, e, v0, target, bval, spread=False):
    """edits (tag, index or None, old, new) that lift value v0 to target"""
    state = {}
    space = is_space(k)
    for tag in ARRAY_Y + ARRAY_C:
        if k.get(tag) is not None and tag not in NO_SCALE:
            state[tag] = ints_of(k.get(tag))
    for tag in SCALAR:
        if num(k, tag):
            state[tag] = num(k, tag)

    def val_of(st):
        kk = dict(k)
        for tag, x in st.items():
            el = ET.Element(tag)
            if isinstance(x, list):
                sub = "iYield" if tag in ARRAY_Y else "iCommerce"
                for y in x:
                    ET.SubElement(el, sub).text = str(y)
            else:
                el.text = str(x)
            kk[tag] = el
        return value(kk, e, bval)[0]

    base_state = json.loads(json.dumps(state))
    lo, hi = 1.0, MAX_K
    best = None
    note = ""

    def build(f):
        st = {}
        for tag, x in base_state.items():
            if isinstance(x, list):
                y = []
                for v in x:
                    if v > 0:
                        nv = v * f
                        nv = round_pct(nv) if tag in PERCENT else int(round(nv))
                        nv = max(v, nv)
                        if tag in PERCENT:
                            nv = min(nv, max(3 * v, v + 10))
                        if space and tag in PERCENT:          # round-9 rule R9-E6: 15 in its city, 3 empire-wide
                            nv = min(nv, max(v, 3 if tag in GLOBAL_PCT else 15))
                        if space and tag == "YieldChanges" and len(y) == 0:
                            nv = v                            # no food in space (round-3 population ceilings)
                        y.append(nv)
                    else:
                        y.append(v)
                st[tag] = y
            else:
                if x > 0:
                    nv = x * f
                    nv = round_pct(nv) if tag in PERCENT else int(round(nv))
                    nv = max(x, nv)
                    if tag in COARSE_CAP:
                        nv = min(nv, x + COARSE_CAP[tag])
                    if tag in PERCENT:
                        nv = min(nv, max(3 * x, x + 10))
                    if tag in HARD_CAP:
                        nv = min(nv, max(x, HARD_CAP[tag]))
                    if space:
                        if tag in PERCENT:
                            nv = min(nv, max(x, 3 if tag in GLOBAL_PCT else 15))
                        if tag == "iTradeRoutes":
                            nv = min(nv, max(x, 1))
                        if tag in ("iGlobalTradeRoutes", "iFoodKept"):
                            nv = x
                    st[tag] = nv
                else:
                    st[tag] = x
        return st

    if base_state and any((v > 0) if not isinstance(v, list) else any(y > 0 for y in v) for v in base_state.values()):
        for _ in range(30):            # bisection on the proportional factor
            mid = (lo + hi) / 2.0
            if val_of(build(mid)) >= target:
                hi = mid
            else:
                lo = mid
        st = build(hi)
        if val_of(st) < target:
            note = "capped at x%.0f" % MAX_K
    else:
        st = {}
        note = "no scalable effect"
    # remainder: the wonder's main flat yield / commerce (by advisor), one point at a time
    adv = text(k.get("Advisor"))
    fill = {"ADVISOR_ECONOMY": ("YieldChanges", 1), "ADVISOR_GROWTH": ("YieldChanges", 0), "ADVISOR_MILITARY": ("YieldChanges", 1),
            "ADVISOR_CULTURE": ("CommerceChanges", 2), "ADVISOR_RELIGION": ("CommerceChanges", 2),
            "ADVISOR_SCIENCE": ("CommerceChanges", 1)}.get(adv, ("CommerceChanges", 0))
    if space and fill == ("YieldChanges", 0):
        fill = ("CommerceChanges", 0)          # no food in space
    cycle = [fill]
    if spread:              # capstones (2026-11-18): the remainder spread over the main yield, research, culture, gold
        for f in (("CommerceChanges", 1), ("CommerceChanges", 2), ("CommerceChanges", 0)):
            if f not in cycle:
                cycle.append(f)
    guard = 0
    while val_of(st) < target and guard < 400:
        tag, i = cycle[guard % len(cycle)]
        arr = list(st.get(tag, base_state.get(tag, ints_of(k.get(tag)))))
        while len(arr) <= i:
            arr.append(0)
        arr[i] += 1
        st[tag] = arr
        guard += 1
    if guard:
        note = (note + "; " if note else "") + ("filled +%d %s[%d]" % (guard, fill[0], fill[1]) if not spread else
                                                "filled +%d spread over %s" % (guard, "/".join("%s[%d]" % f for f in cycle)))
    edits = []
    for tag, x in st.items():
        old = base_state.get(tag, ints_of(k.get(tag)) if tag in ARRAY_Y + ARRAY_C else num(k, tag))
        if x != old:
            edits.append(dict(tag=tag, old=old, new=x))
    return edits, val_of(st), note


# ------------------------------------------------------------------------------------------------ writing
def schema_order():
    s = io.open(SCHEMA, encoding="utf-8", errors="replace").read()
    m = re.search(r'<ElementType name="BuildingInfo"[^>]*>(.*?)</ElementType>', s, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


TOK = re.compile(r"<!--.*?-->|<(/?)([A-Za-z_][\w.\-]*)([^>]*?)(/?)>", re.S)


def top_children(block, start, end):
    """(name, elem_start, elem_end, inner_start, inner_end) of the depth-1 children between start and end"""
    out = []
    depth = 0
    cur = None
    for m in TOK.finditer(block, start, end):
        if m.group(0).startswith("<!--"):
            continue
        close, name, _, selfc = m.group(1), m.group(2), m.group(3), m.group(4)
        if not close and not selfc:
            if depth == 0:
                cur = [name, m.start(), None, m.end(), None]
            depth += 1
        elif selfc and not close:
            if depth == 0:
                out.append((name, m.start(), m.end(), m.end(), m.end()))
        else:
            depth -= 1
            if depth == 0 and cur is not None:
                cur[2] = m.end()
                cur[4] = m.start()
                out.append(tuple(cur))
                cur = None
    return out


def render(tag, val, indent):
    if isinstance(val, list):
        sub = "iYield" if tag in ARRAY_Y else "iCommerce"
        inner = "".join("\n%s\t<%s>%d</%s>" % (indent, sub, x, sub) for x in val)
        return "<%s>%s\n%s</%s>" % (tag, inner, indent, tag)
    return "<%s>%d</%s>" % (tag, val, tag)


_SUPERSEDED = None


def superseded():
    """(type, tag) -> value of a LATER balance plan that overwrites this plan's value on purpose (building raise of
    2026-12-13, content/balance/raise/raise_plan.json): such a value is the expected state, not a mismatch"""
    global _SUPERSEDED
    if _SUPERSEDED is None:
        _SUPERSEDED = {}
        pj = os.path.join(OUT, "raise", "raise_plan.json")
        if os.path.isfile(pj):
            for p in json.load(io.open(pj, encoding="utf-8")):
                for ed in p.get("edits", []):
                    if "prop" not in ed:
                        _SUPERSEDED[(p["type"], ed["tag"])] = ed["new"]
    return _SUPERSEDED


def apply_file(path, plans_by_type, order, mode):
    s = io.open(path, encoding="utf-8", newline="").read()
    changed = 0
    problems = []
    pos = 0
    out = []                  # the file rebuilt from the ORIGINAL text: unchanged spans + edited blocks
    for m in re.finditer(r"<BuildingInfo>(.*?)</BuildingInfo>", s, re.S):
        blk_s, blk_e = m.start(1), m.end(1)
        tm = re.search(r"<Type>(.*?)</Type>", m.group(1))
        t = tm.group(1).strip() if tm else ""
        p = plans_by_type.get(t)
        if p is None or "<iCost>" not in m.group(1):
            continue
        block = s[blk_s:blk_e]
        for ed in p["edits"]:
            ch = top_children(block, 0, len(block))
            names = [c[0] for c in ch]
            tag = ed["tag"]
            ind = re.search(r"\n([ \t]*)<", block)
            indent = ind.group(1) if ind else "\t\t\t"
            if tag in names:
                c = ch[names.index(tag)]
                inner = block[c[3]:c[4]]
                cur = [int(x) for x in re.findall(r"-?\d+", inner)] if isinstance(ed["new"], list) else int(inner.strip() or 0)
                if cur == ed["new"]:
                    continue
                if superseded().get((t, tag), ed["new"]) == cur:
                    continue          # a later plan (building raise) set this value on purpose
                if cur != ed["old"]:
                    problems.append("%s %s: found %s, plan expects %s" % (t, tag, cur, ed["old"]))
                    continue
                if mode == "apply":
                    block = block[:c[1]] + render(tag, ed["new"], indent) + block[c[2]:]
                    changed += 1
                else:
                    problems.append("%s %s: %s (plan %s)" % (t, tag, cur, ed["new"]))
            else:
                if ed["old"] not in (0, [], None) and not (isinstance(ed["old"], list) and not any(ed["old"])):
                    problems.append("%s %s: missing, plan expects %s" % (t, tag, ed["old"]))
                    continue
                if mode != "apply":
                    problems.append("%s %s: missing (plan %s)" % (t, tag, ed["new"]))
                    continue
                # insert after the last present element that comes before it in the schema sequence
                if tag not in order:
                    problems.append("%s %s: not in the schema" % (t, tag))
                    continue
                before = set(order[:order.index(tag)])
                at = None
                for c in ch:
                    if c[0] in before:
                        at = c[2]
                if at is None:
                    problems.append("%s %s: no anchor" % (t, tag))
                    continue
                block = block[:at] + "\n" + indent + render(tag, ed["new"], indent) + block[at:]
                changed += 1
        out.append(s[pos:blk_s])
        out.append(block)
        pos = blk_e
    out.append(s[pos:])
    if mode == "apply" and changed:
        io.open(path, "w", encoding="utf-8", newline="").write("".join(out))
    return changed, problems


def run_apply(roots, mode):
    plans = json.load(io.open(os.path.join(OUT, "wonder_plan.json"), encoding="utf-8"))
    by = {p["type"]: p for p in plans}
    order = schema_order()
    total = 0
    probs = []
    seen = set()
    for root in roots:
        for f in building_files(root):
            s = io.open(f, encoding="utf-8", errors="replace").read()
            if not any(("<Type>%s</Type>" % t) in s for t in by):
                continue
            n, pr = apply_file(f, by, order, mode)
            total += n
            probs += ["%s: %s" % (os.path.relpath(f, root), x) for x in pr]
            for t in by:
                if ("<Type>%s</Type>" % t) in s:
                    seen.add(t)
    print("%s: %d values written; %d of %d planned wonders found under the roots" % (mode, total, len(seen), len(by)))
    for x in probs[:80]:
        print("  " + x)
    if len(probs) > 80:
        print("  ... %d more" % (len(probs) - 80))
    return 0 if not probs or mode == "apply" and not [x for x in probs if "plan expects" in x or "schema" in x or "anchor" in x] else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if cmd == "plan":
        # the plan is frozen once installed: re-planning against a game that already has the raised values would
        # compare the wrong "before" values (content/balance/README.md)
        if os.path.isfile(os.path.join(OUT, "wonder_plan.json")) and "--force" not in sys.argv:
            print("content/balance/wonder_plan.json exists (frozen plan); use 'plan --force' only against an un-rebalanced game")
            sys.exit(1)
        plan()
    elif cmd in ("apply", "check"):
        sys.exit(run_apply(sys.argv[2:], cmd))
    else:
        print(__doc__)
