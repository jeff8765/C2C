# -*- coding: utf-8 -*-
"""Round 7 engine research (map resources): dump every LIVE bonus + its art define to TSV.

Read-only. Usage:  python bonus_tables.py
Writes next to itself:  bonuses.tsv  (one row per bonus),  bonus_art.tsv  (one row per bonus art define)

"Live" = core Assets\\XML plus every module folder whose chain of MLF files says bLoad 1.
"""
import os, re, sys, glob
import xml.etree.ElementTree as ET

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ASSETS = os.path.join(MOD, "Assets")
HERE = os.path.dirname(os.path.abspath(__file__))


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def parse(path):
    with open(path, 'rb') as f:
        data = f.read()
    try:
        return strip_ns(ET.fromstring(data))
    except ET.ParseError as e:
        sys.stderr.write("PARSE ERROR %s: %s\n" % (path, e))
        return None


def live_module_dirs():
    """Walk Assets\\Modules following MLF files (bLoad 1 only). Returns list of directories."""
    out = []

    def walk(d):
        mlf = glob.glob(os.path.join(d, "MLF_CIV4ModularLoadingControls.xml"))
        if mlf:
            root = parse(mlf[0])
            if root is None:
                return
            # default configuration only
            default = root.findtext("DefaultConfiguration")
            for cfg in root.iter("ConfigurationInfo"):
                if cfg.findtext("Type") != default:
                    continue
                for m in cfg.iter("Module"):
                    sub = m.findtext("Directory")
                    if m.findtext("bLoad", "0").strip() == "1":
                        subdir = os.path.join(d, sub)
                        if os.path.isdir(subdir):
                            walk(subdir)
        else:
            # no MLF: the folder itself is a module; the engine also descends into sub folders
            out.append(d)
            for name in sorted(os.listdir(d)):
                p = os.path.join(d, name)
                if os.path.isdir(p):
                    walk(p)

    walk(os.path.join(ASSETS, "Modules"))
    return out


def files_for(suffix_regex):
    """core files first (Assets\\XML, any sub folder), then live module files."""
    rx = re.compile(suffix_regex, re.I)
    res = []
    for dp, dn, fn in os.walk(os.path.join(ASSETS, "XML")):
        for f in sorted(fn):
            if rx.search(f):
                res.append(os.path.join(dp, f))
    for d in live_module_dirs():
        for f in sorted(os.listdir(d)):
            if rx.search(f) and os.path.isfile(os.path.join(d, f)):
                res.append(os.path.join(d, f))
    return res


def txt(el, tag, default=""):
    v = el.findtext(tag)
    return default if v is None else v.strip()


def pairs(el, outer, inner, key, flag):
    res = []
    o = el.find(outer)
    if o is None:
        return res
    for it in o.findall(inner):
        if txt(it, flag, "0") == "1":
            res.append(txt(it, key))
    return res


def main():
    bonus_files = files_for(r"CIV4BonusInfos\.xml$")
    art_files = files_for(r"CIV4ArtDefines_Bonus\.xml$")

    art = {}
    art_rows = []
    for p in art_files:
        root = parse(p)
        if root is None:
            continue
        for a in root.iter("BonusArtInfo"):
            t = txt(a, "Type")
            row = dict(Type=t, file=os.path.relpath(p, ASSETS), fScale=txt(a, "fScale"),
                       fInterfaceScale=txt(a, "fInterfaceScale"), NIF=txt(a, "NIF"), KFM=txt(a, "KFM"),
                       SHADERNIF=txt(a, "SHADERNIF"), Button=txt(a, "Button"),
                       FontButtonIndex=txt(a, "FontButtonIndex"),
                       bShadowCastor=txt(a, "bShadowCastor"), bRefractionCaster=txt(a, "bRefractionCaster"),
                       tags=",".join(sorted(set(c.tag for c in a))))
            art[t] = row  # later file wins (art defines: full replacement)
            art_rows.append(row)

    rows = {}
    order = []
    for p in bonus_files:
        root = parse(p)
        if root is None:
            continue
        for b in root.iter("BonusInfo"):
            t = txt(b, "Type")
            rands = b.find("Rands")
            r = [txt(rands, "iRandApp%d" % i, "0") if rands is not None else "0" for i in (1, 2, 3, 4)]
            yc = b.find("YieldChanges")
            yields = [y.text.strip() for y in yc.findall("iYieldChange")] if yc is not None else []
            mc = b.find("MapCategoryTypes")
            mapcats = [m.text.strip() for m in mc] if mc is not None else []
            row = dict(
                Type=t, file=os.path.relpath(p, ASSETS),
                cls=txt(b, "BonusClassType"), art=txt(b, "ArtDefineTag"),
                TechReveal=txt(b, "TechReveal"), TechCityTrade=txt(b, "TechCityTrade"),
                TechObsolete=txt(b, "TechObsolete"),
                yields="/".join(yields), iHealth=txt(b, "iHealth", "0"), iHappiness=txt(b, "iHappiness", "0"),
                iAITradeModifier=txt(b, "iAITradeModifier", "0"), iAIObjective=txt(b, "iAIObjective", "0"),
                order=txt(b, "iPlacementOrder", "-1"), const=txt(b, "iConstAppearance", "0"),
                rands="/".join(r), iPlayer=txt(b, "iPlayer", "0"), iTilesPer=txt(b, "iTilesPer", "0"),
                iMinLandPercent=txt(b, "iMinLandPercent", "0"), iUniqueRange=txt(b, "iUniqueRange", "0"),
                iGroupRange=txt(b, "iGroupRange", "0"), iGroupRand=txt(b, "iGroupRand", "0"),
                iMinAreaSize=txt(b, "iMinAreaSize", "0"), iMinLatitude=txt(b, "iMinLatitude", "0"),
                iMaxLatitude=txt(b, "iMaxLatitude", "90"),
                bArea=txt(b, "bArea", "0"), bHills=txt(b, "bHills", "0"), bFlatlands=txt(b, "bFlatlands", "0"),
                bPeaks=txt(b, "bPeaks", "0"), bBonusCoastalOnly=txt(b, "bBonusCoastalOnly", "0"),
                bNoRiverSide=txt(b, "bNoRiverSide", "0"), bNormalize=txt(b, "bNormalize", "0"),
                terrains=",".join(pairs(b, "TerrainBooleans", "TerrainBoolean", "TerrainType", "bTerrain")),
                features=",".join(pairs(b, "FeatureBooleans", "FeatureBoolean", "FeatureType", "bFeature")),
                featterrains=",".join(pairs(b, "FeatureTerrainBooleans", "FeatureTerrainBoolean", "TerrainType", "bFeatureTerrain")),
                mapcats=",".join(mapcats),
                tags=",".join(sorted(set(c.tag for c in b))),
            )
            if t in rows:
                # module merge entry: emulate CvBonusInfo::copyNonDefaults (new non-default wins, lists are unions)
                prev = rows[t]
                DEFAULTS = dict(order="-1", iMaxLatitude="90", rands="0/0/0/0")
                for k in list(row.keys()):
                    if k in ("Type",):
                        continue
                    if k in ("terrains", "features", "featterrains", "mapcats"):
                        u = [x for x in prev[k].split(",") if x] + [x for x in row[k].split(",") if x]
                        seen = []
                        for x in u:
                            if x not in seen:
                                seen.append(x)
                        row[k] = ",".join(seen)
                    elif k == "file":
                        row[k] = prev[k] + " + " + row[k]
                    elif k == "tags":
                        row[k] = prev[k]
                    elif row[k] in ("", "0", DEFAULTS.get(k, "0")):
                        row[k] = prev[k]
            else:
                order.append(t)
            rows[t] = row

    cols = ["idx", "Type", "file", "cls", "order", "const", "rands", "iPlayer", "iTilesPer", "iMinLandPercent",
            "iUniqueRange", "iGroupRange", "iGroupRand", "iMinAreaSize", "iMinLatitude", "iMaxLatitude",
            "bArea", "bHills", "bFlatlands", "bPeaks", "bBonusCoastalOnly", "bNoRiverSide", "bNormalize",
            "terrains", "features", "featterrains", "mapcats", "TechReveal", "TechCityTrade", "TechObsolete",
            "yields", "iHealth", "iHappiness", "iAITradeModifier", "iAIObjective", "art",
            "NIF", "KFM", "fScale", "fInterfaceScale", "FontButtonIndex", "Button", "tags"]
    with open(os.path.join(HERE, "bonuses.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for i, t in enumerate(order):
            row = rows[t]
            a = art.get(row["art"], {})
            row.update(idx=str(i), NIF=a.get("NIF", "?"), KFM=a.get("KFM", "?"), fScale=a.get("fScale", "?"),
                       fInterfaceScale=a.get("fInterfaceScale", "?"), FontButtonIndex=a.get("FontButtonIndex", "?"),
                       Button=a.get("Button", "?"))
            f.write("\t".join(row.get(c, "") for c in cols) + "\n")
    acols = ["Type", "file", "fScale", "fInterfaceScale", "NIF", "KFM", "SHADERNIF", "FontButtonIndex",
             "bShadowCastor", "bRefractionCaster", "Button", "tags"]
    with open(os.path.join(HERE, "bonus_art.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(acols) + "\n")
        for row in art_rows:
            f.write("\t".join(row.get(c, "") for c in acols) + "\n")

    n_map = sum(1 for t in order if int(rows[t]["order"]) > -1)
    print("bonus files:", len(bonus_files))
    for p in bonus_files:
        print("   ", os.path.relpath(p, ASSETS))
    print("art files:", len(art_files))
    for p in art_files:
        print("   ", os.path.relpath(p, ASSETS))
    print("bonuses:", len(order), " map bonuses (iPlacementOrder > -1):", n_map)
    print("art defines:", len(art_rows), "unique:", len(art))
    missing = [t for t in order if rows[t]["art"] not in art]
    print("bonuses whose art define is missing:", len(missing), missing[:10])


if __name__ == "__main__":
    main()
