# Batch VB helper (read-only): the LIVE types a civic may name, read from Assets (core XML + MLF-enabled modules,
# rounds 1-7 of the pack included). Adapted from staging\TI\_work\live_types.py (round 7); plan_techs() reads the
# round-8 plan. Used by verify_vb.py / compare_vb.py (import) and runnable by itself:  python live_types.py [out.tsv]
import os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HZ, "survey"))
import c2c_model as M   # read-only model helpers of the pack (comments are removed by its parser)

# kind -> (info element, [core files relative to Assets\XML], module file suffix)
KINDS = collections.OrderedDict([
    ("building", ("BuildingInfo", None, "_CIV4BuildingInfos.xml")),
    ("unit", ("UnitInfo", None, "_CIV4UnitInfos.xml")),
    ("unitcombat", ("UnitCombatInfo", None, "_CIV4UnitCombatInfos.xml")),
    ("specialist", ("SpecialistInfo", [r"GameInfo\CIV4SpecialistInfos.xml"], "_CIV4SpecialistInfos.xml")),
    ("improvement", ("ImprovementInfo", [r"Terrain\CIV4ImprovementInfos.xml"], "_CIV4ImprovementInfos.xml")),
    ("feature", ("FeatureInfo", [r"Terrain\CIV4FeatureInfos.xml"], "_CIV4FeatureInfos.xml")),
    ("hurry", ("HurryInfo", [r"GameInfo\CIV4HurryInfo.xml"], "_CIV4HurryInfo.xml")),
    ("upkeep", ("UpkeepInfo", [r"GameInfo\CIV4UpKeepInfo.xml"], "_CIV4UpKeepInfo.xml")),
    ("property", ("PropertyInfo", [r"GameInfo\CIV4PropertyInfos.xml"], "_CIV4PropertyInfos.xml")),
    ("civic", ("CivicInfo", [r"Civilizations\CIV4CivicInfos.xml"], "_CIV4CivicInfos.xml")),
    ("civicoption", ("CivicOptionInfo", [r"Civilizations\CIV4CivicOptionInfos.xml"], "_CIV4CivicOptionInfos.xml")),
    ("specialbuilding", ("SpecialBuildingInfo", [r"Buildings\CIV4SpecialBuildingInfos.xml"], "_CIV4SpecialBuildingInfos.xml")),
    ("tech", ("TechInfo", [r"Technologies\CIV4TechInfos.xml"], "_CIV4TechInfos.xml")),
])
CORE_DIRS = {"building": "Buildings", "unit": "Units", "unitcombat": "Units"}


def _core_files(kind):
    el, files, suffix = KINDS[kind]
    if files is not None:
        out = [os.path.join(M.XML, f) for f in files]
        d = os.path.dirname(out[0])
        for p in M.files_matching(d, suffix, recursive=False):
            if p not in out:
                out.append(p)
        return out
    d = os.path.join(M.XML, CORE_DIRS[kind])
    out = M.files_matching(d, suffix, recursive=False)
    plain = os.path.join(d, suffix[1:])
    if os.path.isfile(plain) and plain not in out:
        out.insert(0, plain)
    return out


def load(kind, leaves):
    el, files, suffix = KINDS[kind]
    flist = _core_files(kind)
    for d in leaves:
        flist += M.files_matching(d, suffix)
    merged, log = M.load_infos(flist, el)
    return merged, flist


def flavors():
    root = M.parse_xml(os.path.join(M.XML, "GlobalTypes.xml"))
    out = []
    for e in M.descend(root, "FlavorTypes"):
        out += [M.txt(c) for c in M.kids(e)]
    return out


def tech_table(techs):
    """Type -> dict(era, x, enabled) for every live technology."""
    out = {}
    for t, e in techs.items():
        out[t] = {"era": (e.get("Era") or "").replace("C2C_ERA_", ""), "x": int(e.get("iGridX") or 0),
                  "enabled": e.get("bDisable") != "1" and t != "TECH_DUMMY"}
    return out


def plan_techs():
    """Round 8's NEW technologies: Type -> dict(era, x, name, source).
    content\\r8\\TECH_DRAFT_R8.tsv (the coordinator's picks: Types and names final, cells not) gives the list; rows of
    round 8 in TECH_PLAN_R8.tsv (the architect's, authoritative once written) take precedence and add the column."""
    r8 = os.path.join(HZ, "content", "r8")
    out = collections.OrderedDict()
    p = os.path.join(r8, "TECH_DRAFT_R8.tsv")
    if os.path.isfile(p):
        rows = open(p, encoding="utf-8").read().splitlines()
        head = rows[0].split("\t")
        for l in rows[1:]:
            d = dict(zip(head, l.split("\t")))
            t = d.get("type", "")
            if t.startswith("TECH_HZ_"):
                out[t] = {"era": d.get("era", ""), "x": None, "name": d.get("name", ""), "source": "draft"}
    p = os.path.join(r8, "TECH_PLAN_R8.tsv")
    if os.path.isfile(p):
        rows = open(p, encoding="utf-8").read().splitlines()
        head = rows[0].split("\t")
        for l in rows[1:]:
            d = dict(zip(head, l.split("\t")))
            t = d.get("type", "")
            if t.startswith("TECH_HZ_") and d.get("round", "").strip() == "8":
                x = d.get("x_new", "")
                out[t] = {"era": d.get("era", ""), "x": int(x) if x.isdigit() else None, "name": d.get("name", ""), "source": "plan"}
    return out


def load_all():
    leaves, disabled = M.module_leaf_dirs("listed")
    live = {}
    files = {}
    for kind in KINDS:
        live[kind], files[kind] = load(kind, leaves)
    live["flavor"] = collections.OrderedDict((f, None) for f in flavors())
    return live, files


def main():
    live, files = load_all()
    text, src, conflicts, tfiles, n = M.load_gametext()
    rows = ["kind\ttype\tname\textra"]
    for kind, d in live.items():
        for t, e in d.items():
            name = extra = ""
            if e is not None:
                name = M.clean_name(text.get(e.get("Description") or "", "") or "") or ""
                if kind == "tech":
                    extra = "%s x=%s%s" % (e.get("Era"), e.get("iGridX"), " DISABLED" if e.get("bDisable") == "1" else "")
                elif kind == "building":
                    cls = "W" if (e.get("iMaxGlobalInstances") or "-1") not in ("-1", "0", "") else (
                        "N" if (e.get("iMaxPlayerInstances") or "-1") not in ("-1", "0", "") else "-")
                    extra = "%s %s %s cost=%s" % (cls, e.get("PrereqTech") or "", e.get("ObsoleteTech") or "",
                                                  e.get("iCost") or "")
                elif kind == "unit":
                    extra = "%s %s" % (e.get("Combat") or "", e.get("PrereqTech") or "")
                elif kind == "civic":
                    extra = "%s %s" % (e.get("CivicOptionType") or "", e.get("TechPrereq") or "")
                elif kind == "improvement":
                    extra = "%s" % (e.get("PrereqTech") or "")
            rows.append("\t".join([kind, t, name, extra]))
    out = "\n".join(rows)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w", encoding="utf-8").write(out)
    else:
        sys.stdout.write(out)
    sys.stderr.write("; ".join("%s %d" % (k, len(v)) for k, v in live.items()) + "\n")


if __name__ == "__main__":
    main()
