# Python 3.  Lists every engine API the map script touches and where the DLL source binds it.
#   python api_report.py [script path]   ->  api_calls.txt
#
# For every "<receiver>.<method>(...)" call in the script the receiver expression is mapped to a class by
# the table below (the script uses a handful of fixed receiver names).  Each engine call is then looked
# up in apidata.py (generated from the public DLL source as of the installed build) for
#   * the binding ("file:line" of the .def and its doc string),
#   * the number of arguments the C++ function takes against the number the script passes,
# and in the INSTALLED CvGameCoreDLL.dll for the binding name as a NUL-delimited string.
# A call whose receiver cannot be classified, or that is not bound, makes the report FAIL.
import ast
import os
import sys

import host3

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import dll_api  # noqa: E402

RECEIVERS = {
    "map": "CyMap", "self.map": "CyMap", "CyMap()": "CyMap", "gc.getMap()": "CyMap",
    "gc": "CyGlobalContext", "self.GC": "CyGlobalContext", "CyGlobalContext()": "CyGlobalContext",
    "gc.getGame()": "CyGame",
    "rand": "CyRandom", "mapRand": "CyRandom", "self.mapRand": "CyRandom", "gc.getGame().getMapRand()": "CyRandom",
    "pPlot": "CyPlot", "map.sPlot(i % iW, i // iW)": "CyPlot", "map.sPlot(x + dx, y + dy)": "CyPlot",
    "gc.getPlayer(playerID)": "CyPlayer", "gc.getPlayer(0)": "CyPlayer",
    "info": "CvBonusInfo",
    "gc.getFeatureInfo(iFeature)": "CvFeatureInfo",
    "self.continentsFrac": "CyFractal", "self.hillsFrac": "CyFractal", "self.peaksFrac": "CyFractal",
    "MGU.FractalWorld": "MGU", "MGU.TerrainGenerator": "MGU", "MGU.FeatureGenerator": "MGU", "MGU": "MGU",
}
# receivers that are the script's own objects or plain Python values
OWN = {"self", "geo", "self.geo", "featuregen", "terraingen", "fractal_world", "g_geometry"}
PY_METHODS = {"append", "sort", "reverse", "extend", "keys", "get", "clear", "find"}
BASES = {"CvBonusInfo": ["CvInfoBase"], "CvFeatureInfo": ["CvInfoBase"]}
EXE_SIDE = {"CyFractal": "EXE-side class (CvFractal is exported by the DLL, the Python wrapper lives in the unchanged BtS EXE; used the same way by CvMapGeneratorUtil.py)"}
MGU_BASES = {"SolFractalWorld": "FractalWorld", "SolTerrainGenerator": "TerrainGenerator", "SolFeatureGenerator": "FeatureGenerator"}


def main():
    path = len(sys.argv) > 1 and sys.argv[1] or host3.SCRIPT_V2
    api = host3.literals(os.path.join(HERE, "apidata.py"))
    API, ENUMS = api["API"], api["ENUMS"]
    with open(path, "r") as f:
        src = f.read()
    tree = ast.parse(src, path)
    own_methods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            own_methods.add(node.name)

    calls = {}
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            recv = ast.unparse(node.func.value)
            meth = node.func.attr
            nargs = len(node.args) + len(node.keywords)
            cls = RECEIVERS.get(recv)
            if cls is None:
                if recv in OWN or meth in PY_METHODS or (recv.startswith(("geo.", "self.geo.", "l", "d", "s", "special", "order", "counts", "out", "ranked", "background", "variant")) and meth in PY_METHODS):
                    continue
                if meth in own_methods:
                    continue
                problems.append("line %d: cannot classify receiver %r of .%s()" % (node.lineno, recv, meth))
                continue
            calls.setdefault((cls, meth), []).append((node.lineno, nargs))

    out = ["Engine API used by %s" % os.path.basename(path), "",
           "binding = where the DLL source of the installed build (c2c_src/at_2024_09) exposes the method to Python;",
           "dll = how often the name occurs as a NUL-delimited string in the installed CvGameCoreDLL.dll (>= 1 expected).", ""]
    fmt = "%-16s %-26s %-9s %-9s %-4s %-36s %s"
    out.append(fmt % ("class", "method", "args used", "args C++", "dll", "binding", "lines / doc"))
    ok = True
    for (cls, meth) in sorted(calls):
        sites = calls[(cls, meth)]
        used = sorted(set(n for (_, n) in sites))
        lines = ",".join(str(l) for (l, _) in sorted(sites))
        if cls == "MGU":
            continue
        if cls in EXE_SIDE:
            out.append(fmt % (cls, meth, "/".join(map(str, used)), "-", "-", "(EXE)", "lines " + lines))
            continue
        entry = None
        owner = cls
        for c in [cls] + BASES.get(cls, []):
            if meth in API.get(c, {}):
                entry = API[c][meth]
                owner = c
                break
        if entry is None:
            ok = False
            problems.append("%s.%s is not bound in the DLL source (lines %s)" % (cls, meth, lines))
            continue
        want = entry[0]
        good = True
        for n in used:
            if isinstance(want, tuple):
                good = good and want[0] <= n <= want[1]
            elif want is not None:
                good = good and n == want
        if not good:
            ok = False
            problems.append("%s.%s: script passes %s argument(s), the C++ function takes %s (lines %s)" % (cls, meth, used, want, lines))
        n_dll = dll_api.has(meth)
        if n_dll < 1:
            ok = False
            problems.append("%s.%s: name not found in the installed DLL" % (cls, meth))
        wanttext = isinstance(want, tuple) and "%d-%d" % want or str(want)
        out.append(fmt % (owner, meth, "/".join(map(str, used)), wanttext, n_dll, entry[1], "lines %s | %s" % (lines, entry[2])))

    # enum members and other names from CvPythonExtensions
    out.append("")
    out.append("Enum members used (CyEnumsInterface.cpp of the same source; dll = NUL-delimited string count):")
    for node in ast.walk(tree):
        pass
    seen = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in ENUMS:
            seen.add((node.value.id, node.attr))
    for (e, m) in sorted(seen):
        present = m in ENUMS[e]
        n_dll = dll_api.has(m)
        if not present or n_dll < 1:
            ok = False
            problems.append("enum member %s.%s missing (source: %s, dll strings: %d)" % (e, m, present, n_dll))
        out.append("  %-24s %-28s in source: %-5s dll: %d" % (e, m, present, n_dll))
    out.append("")
    out.append("Other names from CvPythonExtensions: NiTextOut (EXE-side, unchanged BtS; also used by C2C_Donut.py and CvMapGeneratorUtil-based scripts), false (EXE-side constant, as in the original script)")

    # what the script relies on in CvMapGeneratorUtil.py
    out.append("")
    out.append("CvMapGeneratorUtil.py (installed copy) - members the script relies on:")
    with open(host3.MGU_COPY, "r", encoding="latin-1") as f:
        mgu_src = f.read()
    import re
    for cls, members in (("FractalWorld", ["__init__", "initFractal", "iNumPlotsX", "iNumPlotsY", "mapRand", "iFlags", "fracXExp", "fracYExp",
                                           "continentsFrac", "hillsFrac", "peaksFrac", "seaLevelChange", "hillGroupOneBase",
                                           "hillGroupOneRange", "hillGroupTwoBase", "hillGroupTwoRange", "peakPercent"]),
                         ("TerrainGenerator", ["__init__", "generateTerrainAtPlot", "getLatitudeAtPlot", "GC", "iWidth", "iHeight", "mapRand"]),
                         ("FeatureGenerator", ["__init__", "addFeatures", "addFeaturesAtPlot", "getLatitudeAtPlot", "GC", "map", "mapRand", "iGridW"])):
        m = re.search(r"^class %s\b.*?(?=^class |^def |\Z)" % cls, mgu_src, re.S | re.M)
        body = m.group(0)
        missing = []
        for name in members:
            if not (re.search(r"\bdef %s\(" % re.escape(name), body) or re.search(r"self\.%s\s*=" % re.escape(name), body)):
                missing.append(name)
        if missing:
            ok = False
            problems.append("CvMapGeneratorUtil.%s lacks %s" % (cls, ", ".join(missing)))
        out.append("  %-18s %s -> %s" % (cls, ", ".join(members), missing and "MISSING: " + ", ".join(missing) or "all present"))
    for fn in ("placeC2CBonuses",):
        present = re.search(r"^def %s\(" % fn, mgu_src, re.M) is not None
        if not present:
            ok = False
            problems.append("CvMapGeneratorUtil.%s missing" % fn)
        out.append("  %-18s %s" % (fn + "()", present and "present" or "MISSING"))

    # callbacks the DLL looks for by name
    out.append("")
    out.append("Functions of the script the DLL calls by name (Cy::call_override / call_optional in the DLL source):")
    hooks = ["getGridSize", "getTopLatitude", "getBottomLatitude", "getWrapX", "getWrapY", "generatePlotTypes",
             "generateTerrainTypes", "addLakes", "addFeatures", "afterGeneration", "findStartingPlot", "minStartingDistanceModifier"]
    src_dir = os.path.join(os.path.dirname(os.path.dirname(HERE)), "c2c_src", "at_2024_09")
    texts = {}
    for name in ("CvMap.cpp", "CvMapGenerator.cpp", "CvPlayer.cpp", "CvGame.cpp"):
        with open(os.path.join(src_dir, name), "r", encoding="utf-8", errors="replace") as f:
            texts[name] = f.read().split("\n")
    for hk in hooks:
        where = []
        for name, lines in texts.items():
            for i, line in enumerate(lines, 1):
                if '"%s"' % hk in line:
                    where.append("%s:%d" % (name, i))
        defined = hk in own_methods
        if not where or not defined:
            ok = False
            problems.append("hook %s: defined=%s, DLL call sites=%s" % (hk, defined, where))
        out.append("  %-28s %s" % (hk, ", ".join(where)))
    not_defined = [h for h in ("addRivers", "addBonuses", "addGoodies", "assignStartingPlots", "normalizeStartingPlotLocations",
                               "getRiverAltitude", "getRiverStartCardinalDirection", "canPlaceBonusAt", "isBonusIgnoreLatitude") if h in own_methods]
    out.append("  deliberately NOT defined (DLL default runs): addRivers, addBonuses, addGoodies, assignStartingPlots, normalize* -> %s"
               % (not_defined and "UNEXPECTEDLY DEFINED: " + ",".join(not_defined) or "confirmed absent"))

    out.append("")
    if problems:
        out.append("PROBLEMS:")
        out.extend("  " + p for p in problems)
    out.append(ok and not problems and "RESULT: every engine call is bound in the DLL source with a matching argument count and present in the installed DLL"
               or "RESULT: FAIL")
    with open(os.path.join(HERE, "api_calls.txt"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
