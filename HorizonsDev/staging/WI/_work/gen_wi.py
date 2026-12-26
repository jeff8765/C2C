# -*- coding: utf-8 -*-
"""Batch WI (round 8 "Crescendo"): sixteen tile improvements and three routes.

Writes every staged file of HZ\\staging\\WI from the one table (wi_numbers.py = numbers, wi_texts.py = texts):
  Modules\\Horizons\\Horizons_WI_CIV4ImprovementInfos.xml      16 improvements
  Modules\\Horizons\\Horizons_WI_CIV4BuildInfos.xml            16 improvement builds + 3 route builds
  Modules\\Horizons\\Horizons_WI_CIV4RouteInfos.xml            3 routes
  Modules\\Horizons\\Horizons_WI_CIV4RouteModelInfos.xml       their map pieces (copied from live space routes)
  Modules\\Horizons\\Horizons_WI_CIV4ArtDefines_Improvement.xml 16 improvement art defines (live models)
  Modules\\Horizons\\zDepend_Horizons_WI_CIV4UnitInfos.xml     merge entries: the builds go onto live workers
  XML\\GameText\\Modules\\Horizons\\Horizons_WI_CIV4GameText.xml
  art_WI.tsv
Never hand-edit those files. Reads (read-only) the live P2K route model file and _work\\live_index.json.
Switch USE_NEW_MODELS: when True, an improvement whose model was requested (wi_numbers model=True) and whose model
file exists under staging\\WI\\Assets\\art\\Terrain\\Horizons\\hz_impr_<name>\\ uses it, at fScale 1.0 (the art3d models are
built in world units); otherwise the live stand-in named in wi_numbers is kept at its scale (the define must never
point at a missing file). The pack's model root is Art/Terrain/Horizons: integrate.py uninstall removes it whole
(2026-11-15, r8-gfx-improvements; the coordinator accepted the path).
"""
import os, re, sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wi_numbers as N
import wi_texts as T
import live_index

USE_NEW_MODELS = True

STAGE = os.path.abspath(os.path.join(HERE, ".."))
MOD = os.path.abspath(os.path.join(STAGE, "..", "..", ".."))
MODDIR = os.path.join(STAGE, "Modules", "Horizons")
TXTDIR = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons")
P2K_ROUTE_MODELS = os.path.join(MOD, "Assets", "Modules", "Pepper2000", "P2K_CIV4RouteModelInfos.xml")

D = live_index.load()


def low(k):
    return k.lower()


def button(k):
    return "Art/Interface/Buttons/Horizons/hz_impr_%s.dds" % low(k)


def new_model_path(k):
    return "Art/Terrain/Horizons/hz_impr_%s/hz_impr_%s.nif" % (low(k), low(k))


def write(path, text, encoding="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=encoding, newline="\n") as f:
        f.write(text)


def yields_block(tag, inner, ys, ind):
    out = [ind + "<%s>" % tag]
    for y in ys:
        out.append(ind + "\t<%s>%d</%s>" % (inner, y, inner))
    out.append(ind + "</%s>" % tag)
    return out


# ---------------------------------------------------------------------------------------------------- improvements
def improvements():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch WI (round 8 "Crescendo"): sixteen tile improvements where the mod had gaps -->',
         '<!-- (the sea from the Classical era on, tundra and ice, late Earth, Mars / Venus / Mercury / moons after the -->',
         '<!-- Transhuman era). Written by _work/gen_wi.py from _work/wi_numbers.py and wi_texts.py: never edit by hand. -->',
         '<!-- Rungs (TechYieldChanges) are added by the team once per technology; no improvement repeats a technology. -->',
         '<!-- The numbers are shaped against the worker AI (10 food + 8 production + 6 commerce): see notes_WI.md and -->',
         '<!-- _work/ai_wi_out.txt before changing one. -->',
         '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<ImprovementInfos>']
    for m in N.IMPS:
        k = m["key"]
        I = "\t\t\t"
        L.append("\t\t<ImprovementInfo>")
        L.append(I + "<Type>IMPROVEMENT_HZ_%s</Type>" % k)
        L.append(I + "<Description>TXT_KEY_IMPROVEMENT_HZ_%s</Description>" % k)
        L.append(I + "<Civilopedia>TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA</Civilopedia>" % k)
        L.append(I + "<ArtDefineTag>ART_DEF_IMPROVEMENT_HZ_%s</ArtDefineTag>" % k)
        if m["area"] == "space":
            L.append(I + "<bExtraterresial>1</bExtraterresial>")
        L += yields_block("YieldChanges", "iYieldChange", m["yields"], I)
        L.append(I + "<PrereqTech>%s</PrereqTech>" % m["tech"])
        if m["water"]:
            L.append(I + "<bWaterImprovement>1</bWaterImprovement>")
        if m.get("flat"):
            L.append(I + "<bRequiresFlatlands>1</bRequiresFlatlands>")
        L.append(I + "<iAdvancedStartCost>-1</iAdvancedStartCost>")
        if m["water"]:
            L.append(I + "<iAirBombDefense>5</iAirBombDefense>")
        if m.get("next"):
            L.append(I + "<iUpgradeTime>%d</iUpgradeTime>" % m["upgtime"])
        L.append(I + "<iPillageGold>%d</iPillageGold>" % m["pillagegold"])
        L.append(I + "<TerrainMakesValids>")
        for t in m["terrains"]:
            L.append(I + "\t<TerrainMakesValid>")
            L.append(I + "\t\t<TerrainType>%s</TerrainType>" % t)
            L.append(I + "\t\t<bMakesValid>1</bMakesValid>")
            L.append(I + "\t</TerrainMakesValid>")
        L.append(I + "</TerrainMakesValids>")
        if m.get("pillage"):
            L.append(I + "<ImprovementPillage>IMPROVEMENT_HZ_%s</ImprovementPillage>" % m["pillage"])
        if m.get("next"):
            L.append(I + "<ImprovementUpgrade>IMPROVEMENT_HZ_%s</ImprovementUpgrade>" % m["next"])
        if m["rungs"]:
            L.append(I + "<TechYieldChanges>")
            for tech, ys in m["rungs"]:
                L.append(I + "\t<TechYieldChange>")
                L.append(I + "\t\t<PrereqTech>%s</PrereqTech>" % tech)
                L += yields_block("TechYields", "iYield", ys, I + "\t\t")
                L.append(I + "\t</TechYieldChange>")
            L.append(I + "</TechYieldChanges>")
        if m.get("props"):
            prop, amount = m["props"]
            L += [I + "<PropertyManipulators>",
                  I + "\t<PropertySource>",
                  I + "\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>",
                  I + "\t\t<PropertyType>%s</PropertyType>" % prop,
                  I + "\t\t<GameObjectType>GAMEOBJECT_PLOT</GameObjectType>",
                  I + "\t\t<RelationType>RELATION_NEAR</RelationType>",
                  I + "\t\t<iDistance>1</iDistance>",
                  I + "\t\t<iAmountPerTurn>%d</iAmountPerTurn>" % amount,
                  I + "\t</PropertySource>",
                  I + "</PropertyManipulators>"]
        L.append("\t\t</ImprovementInfo>")
    L += ["\t</ImprovementInfos>", "</Civ4ImprovementInfos>", ""]
    write(os.path.join(MODDIR, "Horizons_WI_CIV4ImprovementInfos.xml"), "\n".join(L))


# ---------------------------------------------------------------------------------------------------------- builds
def builds():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch WI: one build per improvement (every stage of a chain has its own, as in all live -->',
         '<!-- chains: the AI only weighs improvements that have a build) and one per route. iTime stays below 10000 -->',
         '<!-- (CvWorkerService::GetFastestBuildForImprovementType starts its search at 10000). iCost is gold. -->',
         '<!-- The units that carry these builds are in zDepend_Horizons_WI_CIV4UnitInfos.xml. Generated: gen_wi.py. -->',
         '<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         '\t<BuildInfos>']
    I = "\t\t\t"
    for m in N.IMPS:
        k = m["key"]
        b = m["build"]
        L += ["\t\t<BuildInfo>",
              I + "<Type>BUILD_HZ_%s</Type>" % k,
              I + "<Description>TXT_KEY_BUILD_HZ_%s</Description>" % k,
              I + "<PrereqTech>%s</PrereqTech>" % m["tech"],
              I + "<iTime>%d</iTime>" % b["time"],
              I + "<iCost>%d</iCost>" % b["cost"],
              I + "<bKill>0</bKill>",
              I + "<ImprovementType>IMPROVEMENT_HZ_%s</ImprovementType>" % k,
              I + "<EntityEvent>ENTITY_EVENT_BUILD</EntityEvent>",
              I + "<HotKey>%s</HotKey>" % b["hotkey"],
              I + "<iHotKeyPriority>0</iHotKeyPriority>",
              I + "<Button>%s</Button>" % button(k),
              "\t\t</BuildInfo>"]
    for r in N.ROUTES:
        k = r["key"]
        b = r["build"]
        L += ["\t\t<BuildInfo>",
              I + "<Type>BUILD_HZ_%s</Type>" % k,
              I + "<Description>TXT_KEY_BUILD_HZ_%s</Description>" % k,
              I + "<Help>TXT_KEY_BUILD_HZ_%s_HELP</Help>" % k,
              I + "<PrereqTech>%s</PrereqTech>" % r["tech"],
              I + "<iTime>%d</iTime>" % b["time"],
              I + "<iCost>%d</iCost>" % b["cost"],
              I + "<bKill>0</bKill>",
              I + "<RouteType>ROUTE_HZ_%s</RouteType>" % k,
              I + "<EntityEvent>ENTITY_EVENT_SHOVEL</EntityEvent>",
              I + "<HotKey>%s</HotKey>" % b["hotkey"],
              I + "<iHotKeyPriority>0</iHotKeyPriority>",
              I + "<Button>%s</Button>" % button(k),
              "\t\t</BuildInfo>"]
    L += ["\t</BuildInfos>", "</Civ4BuildInfos>", ""]
    write(os.path.join(MODDIR, "Horizons_WI_CIV4BuildInfos.xml"), "\n".join(L))


# ---------------------------------------------------------------------------------------------------------- routes
def routes():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch WI: three space routes after the Transhuman era, shaped like the live P2K routes. -->',
         '<!-- iValue: the AI builds, per unit, the route of highest value it can (CvPlayer::getBestRouteInternal); each value -->',
         '<!-- is above the live routes buildable on the same bodies and below the Earth routes (notes_WI.md). Generated. -->',
         '<Civ4RouteInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4MiscSchema.xml">',
         '\t<RouteInfos>']
    I = "\t\t\t"
    for r in N.ROUTES:
        k = r["key"]
        L += ["\t\t<RouteInfo>",
              I + "<Type>ROUTE_HZ_%s</Type>" % k,
              I + "<Description>TXT_KEY_ROUTE_HZ_%s</Description>" % k,
              I + "<iValue>%d</iValue>" % r["value"],
              I + "<iAdvancedStartCost>%d</iAdvancedStartCost>" % r["advstart"],
              I + "<iMovement>%d</iMovement>" % r["move"],
              I + "<iFlatMovement>%d</iFlatMovement>" % r["flat"],
              I + "<BonusType>NONE</BonusType>",
              I + "<PrereqOrBonuses/>"]
        L += yields_block("Yields", "iYield", r["yields"], I)
        L += [I + "<TechMovementChanges/>",
              I + "<Button>%s</Button>" % button(k),
              "\t\t</RouteInfo>"]
    L += ["\t</RouteInfos>", "</Civ4RouteInfos>", ""]
    write(os.path.join(MODDIR, "Horizons_WI_CIV4RouteInfos.xml"), "\n".join(L))


def route_models():
    with open(P2K_ROUTE_MODELS, encoding="utf-8") as f:
        src = f.read()
    blank = re.sub(r"<!--.*?-->", lambda mm: " " * len(mm.group(0)), src, flags=re.S)
    blocks = [(mm.start(), mm.end()) for mm in re.finditer(r"<RouteModelInfo>.*?</RouteModelInfo>", blank, flags=re.S)]
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch WI: map pieces of the three new routes - copies of the live P2K pieces of the -->',
         '<!-- route named in each comment, with only RouteType changed (live models, no new art). Generated: gen_wi.py. -->',
         '<Civ4RouteModelInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         "\t<RouteModelInfos>"]
    counts = {}
    for r in N.ROUTES:
        L.append("\t\t<!-- ROUTE_HZ_%s: pieces of %s -->" % (r["key"], r["models_from"]))
        n = 0
        for a, b in blocks:
            text = src[a:b]
            if "<RouteType>%s</RouteType>" % r["models_from"] not in text:
                continue
            text = text.replace("<RouteType>%s</RouteType>" % r["models_from"], "<RouteType>ROUTE_HZ_%s</RouteType>" % r["key"])
            L.append("\t\t" + text)
            n += 1
        counts[r["key"]] = n
    L += ["\t</RouteModelInfos>", "</Civ4RouteModelInfos>", ""]
    write(os.path.join(MODDIR, "Horizons_WI_CIV4RouteModelInfos.xml"), "\n".join(L))
    return counts


# ------------------------------------------------------------------------------------------------------- art defines
def art_defines():
    L = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons module, batch WI: improvement art defines. Header and element order as in OT / P2K. Every model -->',
         '<!-- is one a live improvement art define already uses (stand-ins are named in notes_WI.md); only the buttons -->',
         '<!-- are new (painted from art_WI.tsv). Generated: gen_wi.py. -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         "\t<ImprovementArtInfos>"]
    I = "\t\t\t"
    for m in N.IMPS:
        k = m["key"]
        nif, kfm = N.LIVE_NIF[m["art"]["live"]]
        scale = m["art"]["scale"]
        if USE_NEW_MODELS and m["model"]:
            p = os.path.join(STAGE, "Assets", new_model_path(k).replace("/", os.sep))
            if os.path.isfile(p):
                nif, kfm, scale = new_model_path(k), "", 1.0
        L += ["\t\t<ImprovementArtInfo>",
              I + "<Type>ART_DEF_IMPROVEMENT_HZ_%s</Type>" % k,
              I + "<bExtraAnimations>0</bExtraAnimations>",
              I + "<fScale>%s</fScale>" % scale,
              I + "<fInterfaceScale>%s</fInterfaceScale>" % m["art"]["iscale"],
              I + "<NIF>%s</NIF>" % nif,
              (I + "<KFM>%s</KFM>" % kfm) if kfm else (I + "<KFM/>"),
              I + "<Button>%s</Button>" % button(k),
              "\t\t</ImprovementArtInfo>"]
    L += ["\t</ImprovementArtInfos>", "</Civ4ArtDefines>", ""]
    write(os.path.join(MODDIR, "Horizons_WI_CIV4ArtDefines_Improvement.xml"), "\n".join(L), encoding="iso-8859-1")


# ---------------------------------------------------------------------------------------------------- unit merges
def unit_builds():
    """unit -> [build Types] in table order"""
    out = {}
    for m in N.IMPS:
        for u in m["units"]:
            out.setdefault(u, []).append("BUILD_HZ_" + m["key"])
    for r in N.ROUTES:
        for u in r["units"]:
            out.setdefault(u, []).append("BUILD_HZ_" + r["key"])
    return out


def units():
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         "<!-- Horizons module, batch WI: gives the WI builds to live workers (sea: the four work boats and the culture -->",
         "<!-- work boat; land: every carrier of the Mine build plus the three late workers; space: the live carriers of -->",
         "<!-- the same body's builds). Each entry re-declares a live unit with Type, Builds and FormationType only; the -->",
         "<!-- modular loader merges it (CvXMLLoadUtilitySet SetGlobalClassInfo, copyNonDefaults) and CvUnitInfo unites -->",
         "<!-- the Builds lists. FormationType is restated with the live unit's own value: copyNonDefaults restores it -->",
         "<!-- only when it reads FORMATION_TYPE_DEFAULT (memory c2c-merge-entry-losses). None of these units uses the -->",
         "<!-- other tags a merge loses (CivilizationNames, ExtraHoverText, iAttack/iDefenseCombatModifier). Generated. -->",
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         "\t<UnitInfos>"]
    for u, bl in unit_builds().items():
        live = D["unit"][u]
        L.append("\t\t<UnitInfo>")
        L.append("\t\t\t<Type>%s</Type>" % u)
        L.append("\t\t\t<Builds>")
        for b in bl:
            L.append("\t\t\t\t<BuildType>%s</BuildType>" % b)
        L.append("\t\t\t</Builds>")
        L.append("\t\t\t<FormationType>%s</FormationType>" % live["formation"])
        L.append("\t\t</UnitInfo>")
    L += ["\t</UnitInfos>", "</Civ4UnitInfos>", ""]
    write(os.path.join(MODDIR, "zDepend_Horizons_WI_CIV4UnitInfos.xml"), "\n".join(L))


# -------------------------------------------------------------------------------------------------------- game text
def gametext():
    rows = []
    for m in N.IMPS:
        k = m["key"]
        rows.append(("TXT_KEY_IMPROVEMENT_HZ_%s" % k, T.NAMES[k]))
        rows.append(("TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA" % k, T.PEDIA[k]))
        rows.append(("TXT_KEY_BUILD_HZ_%s" % k, "Build [LINK=IMPROVEMENT_HZ_%s]%s[\\LINK]" % (k, T.NAMES[k])))
    for r in N.ROUTES:
        k = r["key"]
        rows.append(("TXT_KEY_ROUTE_HZ_%s" % k, T.NAMES[k]))
        rows.append(("TXT_KEY_BUILD_HZ_%s" % k, "Make [LINK=ROUTE_HZ_%s]%s[\\LINK]" % (k, T.NAMES[k])))
        rows.append(("TXT_KEY_BUILD_HZ_%s_HELP" % k, T.ROUTE_HELP[k]))
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for tag, eng in rows:
        L += ["\t<TEXT>", "\t\t<Tag>%s</Tag>" % tag, "\t\t<English>%s</English>" % escape(eng), "\t</TEXT>"]
    L += ["</Civ4GameText>", ""]
    write(os.path.join(TXTDIR, "Horizons_WI_CIV4GameText.xml"), "\n".join(L))
    return rows


# ------------------------------------------------------------------------------------------------------------- art
def art_tsv():
    L = ["id\tkind\tsubject\tbrief"]
    for m in N.IMPS:
        k = m["key"]
        L.append("hz_impr_%s\ticon\t%s (tile improvement; also the button of its build)\t%s"
                 % (low(k), T.NAMES[k], T.ICON[k]))
        if m["model"]:
            L.append("hz_impr_%s\tmodel\t%s (tile improvement, 3D model; until it exists the art define uses the live "
                     "%s)\t%s" % (low(k), T.NAMES[k], N.LIVE_NIF[m["art"]["live"]][0], T.MODEL[k]))
    for r in N.ROUTES:
        k = r["key"]
        L.append("hz_impr_%s\ticon\t%s (route; button of the route and of its build)\t%s"
                 % (low(k), T.NAMES[k], T.ICON[k]))
    write(os.path.join(STAGE, "art_WI.tsv"), "\n".join(L) + "\n")
    return len(L) - 1


if __name__ == "__main__":
    improvements()
    builds()
    routes()
    counts = route_models()
    art_defines()
    units()
    rows = gametext()
    n_art = art_tsv()
    print("WI generated: %d improvements, %d routes (route model pieces %s), %d builds, %d unit merge entries, "
          "%d text keys, %d art rows" % (len(N.IMPS), len(N.ROUTES), counts, len(N.IMPS) + len(N.ROUTES),
                                         len(unit_builds()), len(rows), n_art))
