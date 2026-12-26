# -*- coding: utf-8 -*-
"""Batch WA checker: the rules of the animal batch that the general validator cannot know.  Read-only.

    python verify_wa.py

Reads the staged files of HZ/staging/WA, the generator's table (gen_wa.ANIMALS / TEXTS), the live game (Assets XML,
read-only, through content/r7/bonus_probe/bonus_tables.py) and content/r8/names_existing_r8.tsv, content/r8/
tech_tree_r8.tsv.  Prints FAIL / WARN lines and a last line "verify_wa: N checks, F failures, W warnings".
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BATCH))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, "content", "r7", "bonus_probe"))
import gen_wa as G                                   # noqa: E402
from bonus_tables import files_for, parse            # noqa: E402

MOD = os.path.join(BATCH, "Modules", "Horizons")
TXT = os.path.join(BATCH, "XML", "GameText", "Modules", "Horizons", "Horizons_WA_CIV4GameText.xml")
N = {"checks": 0, "fail": 0, "warn": 0}


def check(ok, msg):
    N["checks"] += 1
    if not ok:
        N["fail"] += 1
        print("FAIL", msg)
    return ok


def warn(msg):
    N["warn"] += 1
    print("WARN", msg)


def load(name):
    r = G.strip_ns(ET.parse(os.path.join(MOD, name)).getroot())
    return r


def kids(e, tag, child):
    c = e.find(tag)
    return [(x.text or "").strip() for x in c.findall(child)] if c is not None else []


# ---------------------------------------------------------------------------------------------------- the live game
def live_types():
    out = {"UnitInfo": set(), "BuildingInfo": set(), "HeritageInfo": {}, "UnitArtInfo": set()}
    rx = {"UnitInfo": r"CIV4UnitInfos\.xml$", "BuildingInfo": r"CIV4BuildingInfos\.xml$",
          "HeritageInfo": r"HeritageInfos\.xml$", "UnitArtInfo": r"ArtDefines_Unit\.xml$"}
    for tag, r in rx.items():
        for p in files_for(r):
            root = parse(p)
            if root is None:
                continue
            for e in root.iter(tag):
                t = e.findtext("Type", "").strip()
                if tag == "HeritageInfo":
                    if t not in out[tag]:
                        out[tag][t] = e
                else:
                    out[tag].add(t)
    return out


def names_table():
    rows = []
    with open(os.path.join(HZ, "content", "r8", "names_existing_r8.tsv"), encoding="utf-8") as f:
        next(f)
        for line in f:
            c = line.rstrip("\n").split("\t")
            rows.append(c)
    return rows


def techs():
    t = {}
    with open(os.path.join(HZ, "content", "r8", "tech_tree_r8.tsv"), encoding="utf-8") as f:
        next(f)
        for line in f:
            c = line.rstrip("\n").split("\t")
            t[c[0]] = c[8] == "yes"
    return t


def main():
    L = live_types()
    NT = names_table()
    TECH = techs()
    kinds = {}
    for c in NT:
        kinds.setdefault(c[0], set()).add(c[1])
    live_names = {}
    for c in NT:
        if len(c) > 2 and c[2]:
            live_names.setdefault(re.sub(r"[^a-z0-9]", "", c[2].lower()), []).append(c[1])

    units = {e.findtext("Type"): e for e in load("Horizons_WA_CIV4UnitInfos.xml").iter("UnitInfo")}
    spawns = list(load("Horizons_WA_CIV4SpawnInfos.xml").iter("SpawnInfo"))
    blds = {e.findtext("Type"): e for e in load("Horizons_WA_CIV4BuildingInfos.xml").iter("BuildingInfo")}
    # one file, named exactly HeritageInfos.xml (MLFEnumerateFiles name rule; review r8-rev-world): new tales + merges
    _her_all = list(load("HeritageInfos.xml").iter("HeritageInfo"))
    hers = {e.findtext("Type"): e for e in _her_all if e.findtext("Type").startswith("HERITAGE_HZ_")}
    merges = [e for e in _her_all if not e.findtext("Type").startswith("HERITAGE_HZ_")]
    check(sorted(os.listdir(MOD)) == sorted(set(os.listdir(MOD)) - {"Horizons_WA_HeritageInfos.xml",
                                                                    "zDepend_Horizons_WA_HeritageInfos.xml"}),
          "no heritage file under a name the game never loads")
    arts = {e.findtext("Type"): e for e in load("Horizons_WA_CIV4ArtDefines_Unit.xml").iter("UnitArtInfo")}
    troot = ET.parse(TXT).getroot()
    texts = {}
    for t in troot:
        tag = t.find("{http://www.firaxis.com}Tag")
        eng = t.find("{http://www.firaxis.com}English")
        texts[tag.text] = eng.text or ""

    all_units = L["UnitInfo"] | set(units)
    all_blds = L["BuildingInfo"] | set(blds)
    all_hers = set(L["HeritageInfo"]) | set(hers)

    # ---- 1. the table ------------------------------------------------------------------------------------------
    check(len(G.ANIMALS) == 16, "sixteen animals (have %d)" % len(G.ANIMALS))
    keys = [a["key"] for a in G.ANIMALS]
    check(len(set(keys)) == len(keys), "keys unique")
    # where each animal lives (design check: all continents and seas); kept here, not in the generator
    REGION = {"LEOPARD": "Africa Asia", "PUMA": "NorthAmerica SouthAmerica", "COYOTE": "NorthAmerica",
              "WILD_YAK": "Asia", "IRISH_ELK": "Europe Asia", "WOOLLY_RHINOCEROS": "Europe Asia",
              "DIPROTODON": "Australia", "ELEPHANT_SEAL": "Sea Antarctic NorthAmerica", "SPERM_WHALE": "Sea",
              "COMMON_OCTOPUS": "Sea", "ANDEAN_CONDOR": "SouthAmerica", "GREEN_ANACONDA": "SouthAmerica",
              "RESPLENDENT_QUETZAL": "NorthAmerica", "DODO": "Africa", "WHITE_STORK": "Europe Africa",
              "PANGOLIN": "Africa Asia"}
    cover = set(" ".join(REGION.get(k, "") for k in keys).split())
    for need in ("Africa", "Asia", "Europe", "NorthAmerica", "SouthAmerica", "Australia", "Antarctic", "Sea"):
        check(need in cover, "region %s covered" % need)
    check(set(REGION) == set(keys), "every animal has a region entry")

    # ---- 2. names: nothing collides with a live display name or Type --------------------------------------------
    for a in G.ANIMALS:
        n = a["name"]
        derived = [n, "Subdued " + n, "Folklore - " + n, "Tale, " + n] + \
                  (["Remains - " + n] if a["remains"] else []) + (["Tales of " + n] if a["kind"] == "sea" else [])
        for d in derived:
            hit = live_names.get(re.sub(r"[^a-z0-9]", "", d.lower()))
            check(not hit, "display name %r is free (live: %s)" % (d, hit))
        for t in (G.T("wild", a["key"]), G.T("sub", a["key"]), G.T("folk", a["key"]), G.T("her", a["key"])):
            check(t not in all_units - set(units) and t not in L["BuildingInfo"] and t not in L["HeritageInfo"],
                  "%s is not a live Type" % t)

    # ---- 3. wild units -----------------------------------------------------------------------------------------
    for a in G.ANIMALS:
        k = a["key"]
        w = units.get(G.T("wild", k))
        if not check(w is not None, "%s wild unit staged" % k):
            continue
        subs = kids(w, "SubCombatTypes", "SubCombatType")
        check(w.findtext("Combat") in ("UNITCOMBAT_ANIMAL", "UNITCOMBAT_SEA_ANIMAL"), "%s combat animal" % k)
        check("UNITCOMBAT_WILD" in subs, "%s is a wild animal (UNITCOMBAT_WILD)" % k)
        check(sum(1 for s in subs if s.startswith("UNITCOMBAT_SIZE_")) == 1, "%s exactly one size class" % k)
        check(sum(1 for s in subs if s.startswith("UNITCOMBAT_QUALITY_")) == 1, "%s exactly one quality" % k)
        check(len(subs) == len(set(subs)), "%s no duplicate sub-combats" % k)
        check(kids(w, "MapCategoryTypes", "MapCategoryType") == ["MAPCATEGORY_EARTH"], "%s Earth only" % k)
        check(w.findtext("DefaultUnitAI") == "UNITAI_ANIMAL", "%s UNITAI_ANIMAL" % k)
        check(w.findtext("iCost") == "-1", "%s cannot be trained" % k)
        check(w.findtext("Description") == "TXT_KEY_UNIT_HZ_%s" % k, "%s description key" % k)
        check(w.findtext("Civilopedia") in texts, "%s pedia text exists" % k)
        for m in w.iter("EarlyArtDefineTag"):
            check(m.text == G.T("art", k), "%s wild art define is its own" % k)
        outs = [(o.findtext("OutcomeType"), o.findtext("UnitType"), int(o.findtext("iChance"))) for o in
                w.find("KillOutcomes")]
        sub_o = [o for o in outs if o[0].startswith("OUTCOME_SUBDUE")]
        check(len(sub_o) == 1 and sub_o[0][1] == G.T("sub", k) and sub_o[0][2] > 0,
              "%s kill outcome subdues into its own subdued unit" % k)
        if a["kind"] == "sea":
            tal = [o for o in outs if o[0] == "OUTCOME_TALES_SEA"]
            check(len(tal) == 1 and tal[0][1] == G.T("tales", k), "%s sea kill gives its own tales" % k)
        hunt = [o for o in outs if o[0] == "OUTCOME_HUNTING_KILL"]
        check(len(hunt) == 1, "%s has a hunting outcome" % k)
        for o in w.iter("Outcome"):
            b = o.findtext("BonusType")
            if b:
                check(b in kinds.get("bonus", ()), "%s bonus outcome %s is a live resource" % (k, b))

    # ---- 4. subdued and tales units ----------------------------------------------------------------------------
    for a in G.ANIMALS:
        k = a["key"]
        for kind in ("sub",) + (("tales",) if a["kind"] == "sea" else ()):
            s = units.get(G.T(kind, k))
            if not check(s is not None, "%s %s unit staged" % (k, kind)):
                continue
            check(s.findtext("Capture") == s.findtext("Type"), "%s %s captures as itself" % (k, kind))
            if kind == "sub":
                # the live Python's readers: Biodome list (find "UNIT_SUBDUED", CvEventManager.py 334) and the
                # storyteller figure (prefix "UNIT_SUBDUED_", CvEventManager.py 1940)
                tt = s.findtext("Type")
                check(tt.startswith("UNIT_SUBDUED_") and tt.find("UNIT_SUBDUED") > -1,
                      "%s subdued Type %s is found by the live Python" % (k, tt))
            check(s.findtext("DefaultUnitAI") == "UNITAI_SUBDUED_ANIMAL", "%s %s UNITAI_SUBDUED_ANIMAL" % (k, kind))
            check(kids(s, "MapCategoryTypes", "MapCategoryType") == ["MAPCATEGORY_EARTH"], "%s %s Earth" % (k, kind))
            check(s.findtext("iCost") == "-1", "%s %s cannot be trained" % (k, kind))
            check(s.findtext("Description") in texts, "%s %s name text" % (k, kind))
            check(s.findtext("Civilopedia") in texts or s.findtext("Civilopedia", "").startswith("TXT_KEY_CONCEPT_"),
                  "%s %s pedia key resolves" % (k, kind))
            bl = kids(s, "Buildings", "BuildingType")
            check(len(bl) == len(set(bl)), "%s %s no duplicate buildings" % (k, kind))
            check(G.T("folk", k) in bl, "%s %s can build its own folklore" % (k, kind))
            for b in bl:
                check(b in all_blds, "%s %s building %s exists" % (k, kind, b))
                if b.startswith("BUILDING_FOLKLORE_") and not G.SHARED_FOLKLORE.match(b):
                    check(False, "%s %s still names a donor's own folklore %s" % (k, kind, b))
                if b.startswith(("BUILDING_CAMP_", "BUILDING_HERD_", "BUILDING_REMAINS_")) and "_HZ_" not in b:
                    # a live species building (camp of the same animal) must be one the table adds on purpose,
                    # never a leftover of the donor's own species
                    check(any(b == "BUILDING_" + x for x in a["sub_add"]),
                          "%s %s: live species building %s is added on purpose" % (k, kind, b))
            if kind == "sub":
                check((G.T("remains", k) in bl) == a["remains"], "%s remains building iff extinct" % k)
                hl = kids(s, "Heritage", "Type")
                for h in hl:
                    check(h in all_hers, "%s heritage %s exists" % (k, h))
                check((G.T("her", k) in hl) == a["heritage"], "%s own tale listed iff heritage" % k)
                acts = s.find("Actions")
                check((acts is not None) == a["combat_act"], "%s arena action as the table says" % k)
            for m in s.iter("EarlyArtDefineTag"):
                if m.text.startswith("ART_DEF_UNIT_HZ_"):
                    check(m.text in arts, "%s %s art define %s staged" % (k, kind, m.text))

    # ---- 5. spawn rules ----------------------------------------------------------------------------------------
    by_unit = {}
    for s in spawns:
        u = s.findtext("UnitType")
        by_unit.setdefault(u, []).append(s)
        t = s.findtext("Type")
        check(t.startswith("SPAWN_HZ_"), "%s spawn Type prefix" % t)
        check(u in units, "%s spawns a staged unit" % t)
        check(s.findtext("PlayerType") in ("PREY_PLAYER", "PREDATOR_PLAYER", "BEAST_PLAYER"), "%s NPC player" % t)
        check(s.findtext("rateOverrideDefineName") == "ANIMAL_SPAWN_MODIFIER", "%s uses ANIMAL_SPAWN_MODIFIER" % t)
        check(s.find("bNeutralOnly") is None, "%s keeps bNeutralOnly default (unowned land only)" % t)
        lists = kids(s, "TerrainTypes", "TerrainType") + kids(s, "FeatureTypes", "FeatureType") + \
            kids(s, "BonusTypes", "BonusType")
        check(lists, "%s has a terrain, feature or resource filter" % t)
        for v in kids(s, "TerrainTypes", "TerrainType"):
            check(v in kinds.get("terrain", ()), "%s terrain %s is live" % (t, v))
        for v in kids(s, "FeatureTypes", "FeatureType"):
            check(v in kinds.get("feature", ()), "%s feature %s is live" % (t, v))
        for v in kids(s, "BonusTypes", "BonusType"):
            check(v in kinds.get("bonus", ()), "%s resource %s is live" % (t, v))
        for tag in ("PrereqTech", "ObsoleteTech"):
            v = s.findtext(tag)
            if v:
                check(TECH.get(v) is True, "%s %s %s is a live, enabled technology" % (t, tag, v))
        for lo_, hi_, lim in (("iMinLatitude", "iMaxLatitude", 90), ("iMinLongitude", "iMaxLongitude", 180)):
            a_, b_ = s.findtext(lo_), s.findtext(hi_)
            for v in (a_, b_):
                if v is not None:
                    check(-lim <= int(v) <= lim, "%s %s range in degrees" % (t, lo_))
            if a_ is not None and b_ is not None and lo_ == "iMinLatitude":
                check(int(a_) < int(b_), "%s latitude band not empty" % t)
        if s.findtext("ObsoleteTech"):
            check(s.find("iStartDate") is None, "%s extinct animal: tech-gated, no start date" % t)
    for a in G.ANIMALS:
        check(G.T("wild", a["key"]) in by_unit, "%s has a spawn rule" % a["key"])
        extinct = any(s.get("obsolete") for s in a["spawns"])
        check(extinct == a["remains"], "%s remains building iff the spawn rule goes obsolete" % a["key"])

    # ---- 6. buildings ------------------------------------------------------------------------------------------
    for a in G.ANIMALS:
        k = a["key"]
        f = blds.get(G.T("folk", k))
        if check(f is not None, "%s folklore building staged" % k):
            check(f.findtext("FreeBuilding") == G.T("folk", k), "%s folklore spreads to all cities" % k)
            check(kids(f, "PrereqInCityBuildings", "BuildingType") == ["BUILDING_FOLKLORE_REQUIREMENT"],
                  "%s folklore needs BUILDING_FOLKLORE_REQUIREMENT" % k)
            check(f.findtext("iCost") == "-1", "%s folklore only built by the animal" % k)
            check(f.findtext("ArtDefineTag") == "ART_DEF_" + G.T("folk", k), "%s folklore art define name" % k)
            check(f.findtext("Civilopedia") in texts, "%s folklore pedia text" % k)
        if a["remains"]:
            r = blds.get(G.T("remains", k))
            if check(r is not None, "%s remains building staged" % k):
                check(r.findtext("PrereqAmountBuildings/PrereqBuilding/BuildingType") == G.T("folk", k),
                      "%s remains needs its folklore" % k)
                check(r.findtext("iCost") == "-1", "%s remains only built by the animal" % k)
    check(len(blds) == 16 + sum(1 for a in G.ANIMALS if a["remains"]), "building count")

    # ---- 7. heritage -------------------------------------------------------------------------------------------
    for t, e in hers.items():
        check(t.startswith("HERITAGE_HZ_FOLKLORE_"), "%s heritage Type prefix" % t)
        check(e.findtext("Description") in texts, "%s name text" % t)
        check(e.findtext("Civilopedia") in texts, "%s pedia text" % t)
        check(e.findtext("bNeedLanguage") == "1", "%s needs language like every live animal tale" % t)
        check(e.findtext("Button", "").startswith("Art/Interface/Buttons/Horizons/hz_"), "%s button" % t)
        check(any(t in kids(u, "Heritage", "Type") for u in units.values()), "%s is offered by a unit" % t)
    for m in merges:
        t = m.findtext("Type")
        live = L["HeritageInfo"].get(t)
        if not check(live is not None, "merge target %s is a live heritage" % t):
            continue
        check(t.startswith("HERITAGE_TAXON_"), "merge target %s is a taxon heritage" % t)
        check([c.tag for c in m] == ["Type", "PrereqOrHeritage"], "merge %s holds only Type + PrereqOrHeritage" % t)
        # CvHeritageInfo::copyNonDefaults keeps every tag of the live entry except bNeedLanguage
        check(live.findtext("bNeedLanguage", "0").strip() != "1", "merge %s loses nothing (live has no "
                                                                   "bNeedLanguage)" % t)
        for h in kids(m, "PrereqOrHeritage", "Type"):
            check(h in hers, "merge %s adds our staged tale %s" % (t, h))
            check(h not in kids(live, "PrereqOrHeritage", "Type"), "merge %s: %s not already there" % (t, h))

    # ---- 8. art defines and art requests ------------------------------------------------------------------------
    S = G.load_snapshot()
    for t, e in arts.items():
        check(t.startswith("ART_DEF_UNIT_HZ_"), "%s art Type prefix" % t)
        key = t[len("ART_DEF_UNIT_HZ_"):]
        key = key[len("TALESOF_"):] if key.startswith("TALESOF_") else key
        check(e.findtext("Button") == G.BTN % ("hz_" + key.lower()), "%s button is hz_%s" % (t, key.lower()))
        if key not in G.RESKIN_READY:
            nif = e.findtext("NIF")
            check(any(nif == d.findtext("NIF") for d in S.values() if d.tag == "UnitArtInfo"),
                  "%s shows a live donor model (%s)" % (t, nif))
    rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(BATCH, "art_WA.tsv"), encoding="utf-8")]
    check(rows[0] == ["id", "kind", "subject", "brief"], "art_WA.tsv header")
    ids = {(r[0], r[1]) for r in rows[1:]}
    for a in G.ANIMALS:
        x = "hz_" + a["key"].lower()
        check((x, "icon") in ids and (x, "reskin") in ids, "%s has an icon and a reskin request" % x)
    for r in rows[1:]:
        check(len(r) == 4 and all(r), "art row complete: %s" % r[:2])
        if r[1] == "reskin":
            check(r[2] in L["UnitArtInfo"], "reskin %s names a live art define %s" % (r[0], r[2]))
        if r[2].startswith("="):
            check((r[2][1:].strip(), "icon") in ids, "alias %s points at a requested icon" % r[0])

    # ---- 9. texts ----------------------------------------------------------------------------------------------
    raw = open(TXT, encoding="utf-8").read()
    check(all(ord(c) < 128 for c in raw), "GameText is ASCII only")
    for tag, eng in texts.items():
        check("%" not in eng and "--" not in eng, "%s: no percent sign or long dash" % tag)
        if tag.endswith("_PEDIA"):
            check(250 <= len(eng) <= 800, "%s pedia length %d in 250..800" % (tag, len(eng)))
    for a in G.ANIMALS:
        t = G.TEXTS[a["key"]]
        for f in ("icon", "coat") + (("tale_card",) if a["kind"] == "sea" else ()):
            check(t.get(f) and "TODO" not in t[f] and all(ord(c) < 128 for c in t[f]), "%s %s brief" % (a["key"], f))
    used = set()
    for root_e in list(units.values()) + list(blds.values()) + list(hers.values()):
        for c in root_e.iter():
            if (c.text or "").strip().startswith("TXT_KEY_"):
                used.add(c.text.strip())
    for u in used:
        if "_HZ_" in u:
            check(u in texts, "text key %s is written" % u)
    for t in texts:
        check(t in used, "text key %s is used" % t)

    # ---- 10. the snapshot still matches the live donors (warning only) -------------------------------------------
    from bonus_tables import files_for as ff
    live_now = {}
    for tag, r in (("UnitInfo", r"CIV4UnitInfos\.xml$"), ("UnitArtInfo", r"ArtDefines_Unit\.xml$"),
                   ("BuildingInfo", r"CIV4BuildingInfos\.xml$"), ("HeritageInfo", r"HeritageInfos\.xml$")):
        for p in ff(r):
            if os.path.basename(p).lower().startswith("zdepend"):
                continue
            root = parse(p)
            if root is None:
                continue
            for e in root.iter(tag):
                tt = e.findtext("Type", "").strip()
                if tt in S and tt not in live_now:
                    live_now[tt] = e
    for tt, e in S.items():
        if tt in live_now and G.ser(live_now[tt], "") != G.ser(e, ""):
            warn("live donor %s changed since the snapshot (gen_wa.py --refresh)" % tt)

    print("verify_wa: %d checks, %d failures, %d warnings" % (N["checks"], N["fail"], N["warn"]))
    return 1 if N["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
