# Round 7 helper (read-only): census of the live civics for ENGINE_FACTS_R7_CIVIC.md.
#   python civic_census.py [out.txt]
# Reads Assets\XML\Civilizations\CIV4CivicInfos.xml (+ module *_CIV4CivicInfos.xml merge entries are listed, not merged),
# the DLL's CvCivicInfo::read (tag names it reads) and content\r7\tech_graph.tsv (tech -> era).
import os, re, sys, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CIVICS = os.path.join(MOD, "Assets", "XML", "Civilizations", "CIV4CivicInfos.xml")
SRC = os.path.join(MOD, "HorizonsDev", "engine", "c2c", "Sources", "CvInfos.cpp")
TECHS = os.path.join(HERE, "tech_graph.tsv")
ERAS = ["PREHISTORIC", "ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC",
        "INFORMATION", "NANOTECH", "TRANSHUMAN", "GALACTIC", "COSMIC", "TRANSCENDENT", "FUTURE"]


def strip_ns(tag):
    return tag.split("}", 1)[1] if "}" in tag else tag


def load_techs():
    d = {}
    with open(TECHS, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            p = line.rstrip("\n").split("\t")
            row = dict(zip(head, p))
            d[row["type"]] = row
    return d


def dll_tags():
    """Top-level tag names CvCivicInfo::read asks for (L"..." literals between read() and readPass3())."""
    lines = open(SRC, encoding="latin-1").read().splitlines()
    a = next(i for i, l in enumerate(lines) if l.startswith("bool CvCivicInfo::read("))
    b = next(i for i, l in enumerate(lines) if l.startswith("bool CvCivicInfo::readPass3("))
    tags = collections.OrderedDict()
    for n in range(a, b):
        for m in re.finditer(r'L"([A-Za-z0-9_]+)"', lines[n]):
            tags.setdefault(m.group(1), n + 1)
        if "m_PropertyManipulators.read" in lines[n]:
            tags.setdefault("PropertyManipulators", n + 1)   # read through its own class, no L"" literal here
    return tags


def summarize(el):
    """Short text for a civic child element."""
    kids = list(el)
    if not kids:
        return (el.text or "").strip()
    name = strip_ns(el.tag)
    if name in ("YieldModifiers", "CapitalYieldModifiers", "TradeYieldModifiers", "LandmarkYieldChanges",
                "CommerceModifiers", "CapitalCommerceModifiers", "SpecialistExtraCommerces"):
        return "/".join((k.text or "0").strip() for k in kids)
    out = []
    for k in kids:
        vals = []
        for g in k.iter():
            if g is k:
                continue
            if list(g):
                continue
            t = (g.text or "").strip()
            if t:
                vals.append(t)
        out.append(" ".join(vals))
    return "; ".join(out)


def main():
    techs = load_techs()
    root = ET.parse(CIVICS).getroot()
    civics = []
    for ci in root.iter():
        if strip_ns(ci.tag) != "CivicInfo":
            continue
        d = collections.OrderedDict()
        for ch in ci:
            d[strip_ns(ch.tag)] = ch
        civics.append(d)
    out = []
    w = out.append
    w("civics in core file: %d" % len(civics))
    dll = dll_tags()
    base = {"Type", "Description", "Civilopedia", "Strategy", "Help", "Button", "bForceOverwrite", "bForceDelete",
            "iForceInsertLocation", "AndDependencyTypes", "OrDependencyTypes"}
    used = collections.Counter()
    values = collections.defaultdict(list)
    per_opt = collections.OrderedDict()
    for idx, d in enumerate(civics):
        typ = d["Type"].text.strip()
        opt = d["CivicOptionType"].text.strip() if "CivicOptionType" in d else "?"
        tech = d["TechPrereq"].text.strip() if "TechPrereq" in d and d["TechPrereq"].text else "NONE"
        t = techs.get(tech)
        era = t["era"] if t else ("-" if tech == "NONE" else "?")
        per_opt.setdefault(opt, []).append((idx, typ, tech, era, t["x"] if t else "", t["disabled"] if t else ""))
        for k, el in d.items():
            s = summarize(el)
            if k in base or k in ("CivicOptionType", "TechPrereq"):
                continue
            if s in ("", "0", "NONE", "0/0/0", "0/0/0/0", "0.0", "0.00"):
                continue
            used[k] += 1
            values[k].append((era, typ, s))
    w("")
    w("== per category (index order = screen order): idx type tech era gridX [disabled tech]")
    for opt, lst in per_opt.items():
        w("%s (%d civics)" % (opt, len(lst)))
        for idx, typ, tech, era, x, dis in lst:
            w("   %3d %-34s %-34s %-12s %4s %s" % (idx, typ, tech, era, x, "TECH-DISABLED" if dis == "1" else ""))
    w("")
    w("== tags used with a non-default value: count, numeric min..max, by era")
    for k, c in sorted(used.items(), key=lambda kv: -kv[1]):
        nums = []
        for era, typ, s in values[k]:
            for m in re.finditer(r"-?\d+(?:\.\d+)?", s):
                nums.append(float(m.group(0)))
        rng = ("%g..%g" % (min(nums), max(nums))) if nums else ""
        mark = "" if k in dll else "   <-- NOT READ BY THE DLL"
        w("%-44s %4d  %-14s%s" % (k, c, rng, mark))
    w("")
    w("== tags the DLL reads that no live civic uses")
    for k, n in dll.items():
        if k not in used and k not in base and k not in ("CivicOptionType", "TechPrereq"):
            w("   %-44s CvInfos.cpp:%d" % (k, n))
    w("")
    w("== scalar tags by era: tag | era: values")
    for k in sorted(used):
        by = collections.defaultdict(list)
        for era, typ, s in values[k]:
            by[era].append(s if len(s) < 40 else s[:37] + "...")
        w(k)
        for era in ["-"] + ERAS + ["?"]:
            if era in by:
                w("   %-12s %s" % (era, " | ".join(by[era][:14]) + (" ..." if len(by[era]) > 14 else "")))
    w("")
    w("== full dump per civic")
    for idx, d in enumerate(civics):
        typ = d["Type"].text.strip()
        opt = d["CivicOptionType"].text.strip() if "CivicOptionType" in d else "?"
        tech = d["TechPrereq"].text.strip() if "TechPrereq" in d and d["TechPrereq"].text else "NONE"
        t = techs.get(tech)
        w("%d %s [%s] tech %s (%s)" % (idx, typ, opt, tech, t["era"] if t else "-"))
        for k, el in d.items():
            if k in base or k in ("CivicOptionType", "TechPrereq"):
                continue
            s = summarize(el)
            if s in ("", "0", "NONE", "0/0/0", "0/0/0/0"):
                continue
            w("      %-40s %s" % (k, s[:200]))
    text = "\n".join(out)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w", encoding="utf-8").write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
