# Lists the buildings whose PropertySpawnUnit spawns BARBARIAN units: the engine gives the unit to the barbarian
# player when the spawn property's AIWeight is negative (CvCity::doPropertyUnitSpawn, CvGameTextMgr "SPAWN_BARB").
# PropertySpawnUnit is not exposed to Python, so CityGovernor.py carries the list (BARB_SPAWNERS); this script
# prints it, and --check compares it with the list in CityGovernor.py (exit 1 if they differ).
#   python scan_barb_spawners.py [--check]
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", ".."))
ASSETS = os.path.join(MOD, "Assets")


def xml_files(suffix):
    out = []
    for root, dirs, files in os.walk(ASSETS):
        for f in files:
            if f.endswith(suffix):
                out.append(os.path.join(root, f))
    out.sort()
    return out


def read(p):
    return open(p, "rb").read().decode("utf-8", "replace")


def entries(text, tag):
    return re.findall(r"<%s>(.*?)</%s>" % (tag, tag), text, re.S)


def val(block, tag):
    m = re.search(r"<%s>\s*([^<]*?)\s*</%s>" % (tag, tag), block)
    return m.group(1) if m else None


def property_weights():
    w = {}
    for p in xml_files("PropertyInfos.xml"):
        for b in entries(read(p), "PropertyInfo"):
            t = val(b, "Type")
            a = val(b, "iAIWeight")
            if t and a is not None:
                w[t] = int(a)
    return w


def class_spawns():
    """BuildingClassInfos may carry the spawn too (CvBuildingInfo copies it when the building has none)."""
    c = {}
    for p in xml_files("BuildingClassInfos.xml"):
        for b in entries(read(p), "BuildingClassInfo"):
            t = val(b, "Type")
            if t and (val(b, "PropertySpawnUnit") or val(b, "PropertySpawnProperty")):
                c[t] = (val(b, "PropertySpawnUnit"), val(b, "PropertySpawnProperty"))
    return c


def scan():
    weights = property_weights()
    cls = class_spawns()
    found = {}   # building type -> [unit, property, file]
    for p in xml_files("BuildingInfos.xml"):
        for b in entries(read(p), "BuildingInfo"):
            t = val(b, "Type")
            if not t:
                continue
            rec = found.setdefault(t, [None, None, None])
            u = val(b, "PropertySpawnUnit")
            pr = val(b, "PropertySpawnProperty")
            if u:
                rec[0] = u
                rec[2] = os.path.relpath(p, MOD)
            if pr:
                rec[1] = pr
            bc = val(b, "BuildingClass")
            if bc in cls:
                rec[0] = rec[0] or cls[bc][0]
                rec[1] = rec[1] or cls[bc][1]
    out = []
    for t in sorted(found):
        u, pr, f = found[t]
        if u and u != "NONE" and pr and pr != "NONE" and weights.get(pr, 0) < 0:
            out.append((t, u, pr, f))
    return out, weights


def governor_list():
    src = read(os.path.join(HERE, "CityGovernor.py"))
    m = re.search(r"BARB_SPAWNERS = \((.*?)\)\n", src, re.S)
    return sorted(re.findall(r'"(BUILDING_[A-Z0-9_]+)"', m.group(1))) if m else []


if __name__ == "__main__":
    rows, weights = scan()
    if "--check" in sys.argv:
        want = sorted([r[0] for r in rows])
        have = governor_list()
        if want == have:
            print("BARB_SPAWNERS matches the XML (%d buildings)" % len(want))
            sys.exit(0)
        print("BARB_SPAWNERS differs from the XML: missing %s, extra %s"
              % (sorted(set(want) - set(have)), sorted(set(have) - set(want))))
        sys.exit(1)
    print("negative properties: %s" % sorted([k for k in weights if weights[k] < 0]))
    for t, u, pr, f in rows:
        print("%-45s %-28s %-20s %s" % (t, u, pr, f))
    print("%d buildings" % len(rows))
