"""Per-category era table of every live civic (core + Horizons modules), with display names.
Usage: python era_table.py [plan.tsv]  -> also adds the round-8 plan rows (marked *) if given.
Writes era_table.txt next to this script."""
import csv, os, re, sys
import xml.etree.ElementTree as ET

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R8 = MOD + r"\HorizonsDev\content\r8"
HERE = os.path.dirname(os.path.abspath(__file__))
ERAS = ["Prehistoric", "Ancient", "Classical", "Medieval", "Renaissance", "Industrial", "Atomic",
        "Information", "Nanotech", "Transhuman", "Stellar", "Cosmic", "Transcendent", "Future"]


def strip_ns(tag):
    return tag.split('}', 1)[-1]


def civics_of(path):
    tree = ET.parse(path)
    out = []
    for el in tree.iter():
        if strip_ns(el.tag) == "CivicInfo":
            d = {}
            for ch in el:
                d[strip_ns(ch.tag)] = (ch.text or "").strip()
            out.append(d)
    return out


techs = {}
for t in csv.DictReader(open(R8 + r"\tech_tree_r8.tsv", encoding="utf-8"), delimiter="\t"):
    techs[t["type"]] = t
draft = {}
for t in csv.DictReader(open(R8 + r"\TECH_DRAFT_R8.tsv", encoding="utf-8"), delimiter="\t"):
    draft[t["type"]] = t

names = {}
for row in csv.DictReader(open(R8 + r"\names_existing_r8.tsv", encoding="utf-8"), delimiter="\t"):
    if row["kind"] == "civic":
        names[row["type"]] = row["name"]

rows = []  # (option, era, x, type, name, tech, src)
files = [(MOD + r"\Assets\XML\Civilizations\CIV4CivicInfos.xml", "core")]
for f in ("Horizons_TV_CIV4CivicInfos.xml", "Horizons_TI_CIV4CivicInfos.xml"):
    files.append((MOD + "\\Assets\\Modules\\Horizons\\" + f, "r7"))
for path, src in files:
    for d in civics_of(path):
        tech = d.get("TechPrereq", "NONE") or "NONE"
        t = techs.get(tech)
        era = t["era"] if t else ("-" if tech == "NONE" else "?")
        x = int(t["iGridX"]) if t and t["iGridX"] else 0
        dis = "" if (not t or t["enabled"] == "yes") else " DISABLED"
        rows.append((d["CivicOptionType"], era, x, d["Type"], names.get(d["Type"], "?"), tech + dis, src))

if len(sys.argv) > 1:
    for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"):
        tech = r["tech"].split()[0] if r["tech"] else "NONE"
        t = techs.get(tech)
        if t:
            x = int(t["iGridX"])
        else:
            x = 999
        rows.append((r["option"], r["era"], x, r["type"], r["name"], r["tech"], "*R8"))

opts = []
for r in rows:
    if r[0] not in opts:
        opts.append(r[0])
out = open(os.path.join(HERE, "era_table.txt"), "w", encoding="utf-8")
summary = []
for o in opts:
    rs = [r for r in rows if r[0] == o]
    rs.sort(key=lambda r: (ERAS.index(r[1]) if r[1] in ERAS else -1, r[2]))
    out.write("\n== %s (%d)\n" % (o, len(rs)))
    for r in rs:
        out.write("  %-12s %4s  %-34s %-30s %-40s %s\n" % (r[1], r[2] or "", r[3], r[4], r[5], r[6]))
    cnt = []
    for e in ERAS[:11]:
        n = len([r for r in rs if r[1] == e and "DISABLED" not in r[5]])
        cnt.append(str(n) if n else ".")
    summary.append("%-28s %s" % (o.replace("CIVICOPTION_", ""), " ".join("%2s" % c for c in cnt)))
out.write("\n== counts per era (enabled only): Pre Anc Cla Med Ren Ind Ato Inf Nan Tra Ste\n")
out.write("%-28s %s\n" % ("", " ".join(e[:2] for e in ERAS[:11])))
for s in summary:
    out.write(s + "\n")
out.close()
print("rows", len(rows))

