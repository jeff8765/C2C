# Batch TI helper (read-only): the LIVE types a civic may name, read from Assets (core XML + MLF-enabled modules).
# Used by verify_ti.py (import) and runnable by itself:  python live_types.py [out.tsv]
# Kinds: building, unit, unitcombat, specialist, improvement, hurry, upkeep, flavor, property, civic, civicoption,
#        tech (with era, x, enabled), feature, specialbuilding.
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
        # extra core files of the same kind next to the main one (e.g. Subdue_Animals_CIV4UnitCombatInfos.xml)
        d = os.path.dirname(out[0])
        for p in M.files_matching(d, suffix, recursive=False):
            if p not in out:
                out.append(p)
        return out
    d = os.path.join(M.XML, CORE_DIRS[kind])
    out = M.files_matching(d, suffix, recursive=False)
    plain = os.path.join(d, suffix[1:])                 # CIV4UnitInfos.xml, CIV4UnitCombatInfos.xml
    if os.path.isfile(plain) and plain not in out:
        out.insert(0, plain)
    return out


def load(kind, leaves):
    """Merged live entries of one kind: Type -> c2c_model.Entry (core first, then enabled module leaves)."""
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
    """The round's NEW technologies: Type -> dict(era, x, name, source).
    TECH_PLAN_R7_draft.tsv with the renames of TECH_RENAMES_R7.tsv applied gives the full list of 141 and their eras;
    rows of the final TECH_PLAN_R7.tsv (it is still being written) take precedence and add the grid column."""
    r7 = os.path.join(HZ, "content", "r7")
    ren, rename_name = {}, {}
    p = os.path.join(r7, "TECH_RENAMES_R7.tsv")
    if os.path.isfile(p):
        for l in open(p, encoding="utf-8").read().splitlines()[1:]:
            q = l.split("\t")
            if len(q) >= 4 and q[0].startswith("TECH_HZ_"):
                ren[q[0]] = q[2]
                rename_name[q[2]] = q[3]
    out = collections.OrderedDict()
    p = os.path.join(r7, "TECH_PLAN_R7_draft.tsv")
    if os.path.isfile(p):
        for l in open(p, encoding="utf-8").read().splitlines()[1:]:
            q = l.split("\t")
            if len(q) > 3 and q[1].startswith("TECH_HZ_"):
                t = ren.get(q[1], q[1])
                out[t] = {"era": q[3], "x": None, "name": rename_name.get(t, q[2]), "source": "draft"}
    p = os.path.join(r7, "TECH_PLAN_R7.tsv")
    if os.path.isfile(p):
        rows = open(p, encoding="utf-8").read().splitlines()
        head = rows[0].split("\t")
        for l in rows[1:]:
            d = dict(zip(head, l.split("\t")))
            t = d.get("type", "")
            if t.startswith("TECH_HZ_"):
                x = d.get("x_new", "")
                out[t] = {"era": d.get("era", ""), "x": int(x) if x.isdigit() else None, "name": d.get("name", ""), "source": "final"}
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
            rows.append("\t".join([kind, t, name, extra]))
    out = "\n".join(rows)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w", encoding="utf-8").write(out)
    else:
        sys.stdout.write(out)
    sys.stderr.write("; ".join("%s %d" % (k, len(v)) for k, v in live.items()) + "\n")


if __name__ == "__main__":
    main()
