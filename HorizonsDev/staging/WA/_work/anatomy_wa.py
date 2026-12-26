# -*- coding: utf-8 -*-
"""Batch WA (round 8): what ONE live animal costs, across all live files; and family statistics of all animals.

Read-only. Usage:  python anatomy_wa.py [KEY ...]      (KEY = the part after UNIT_, default PANTHER)
Writes next to itself: anatomy_<key>.txt (every element in the live game that names one of the animal's Types),
                       animal_stats.tsv  (one row per wild animal: spawn rules, subdued, tamed, folklore building,
                                          heritage, families, actions, art define, NIF)
"""
import os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "content", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, ASSETS, live_module_dirs  # noqa

COMMENT = re.compile(r"<!--.*?-->", re.S)


def blank(s):
    return COMMENT.sub(lambda m: " " * len(m.group(0)), s)


def all_live_xml():
    out = []
    for dp, dn, fn in os.walk(os.path.join(ASSETS, "XML")):
        for f in sorted(fn):
            if f.lower().endswith(".xml"):
                out.append(os.path.join(dp, f))
    for d in live_module_dirs():
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if f.lower().endswith(".xml") and os.path.isfile(p):
                out.append(p)
    return out


def txt(e, tag):
    v = e.findtext(tag)
    return (v or "").strip()


# ---------------------------------------------------------------- collect units, spawns, buildings, heritage, art
units = collections.OrderedDict()
for p in files_for(r"CIV4UnitInfos\.xml$"):
    r = parse(p)
    if r is None:
        continue
    for e in r.iter("UnitInfo"):
        t = txt(e, "Type")
        units.setdefault(t, (p, e))
spawns = collections.defaultdict(list)
for p in files_for(r"CIV4SpawnInfos\.xml$"):
    r = parse(p)
    if r is None:
        continue
    for e in r.iter("SpawnInfo"):
        spawns[txt(e, "UnitType")].append(txt(e, "Type"))
heritage = {}
for p in files_for(r"HeritageInfos\.xml$"):
    r = parse(p)
    if r is None:
        continue
    for e in r.iter("HeritageInfo"):
        heritage[txt(e, "Type")] = e
uart = {}
for p in files_for(r"ArtDefines_Unit\.xml$"):
    r = parse(p)
    if r is None:
        continue
    for e in r.iter("UnitArtInfo"):
        uart.setdefault(txt(e, "Type"), (p, e))


def art_of(e):
    for m in e.iter("EarlyArtDefineTag"):
        return (m.text or "").strip()
    return ""


# tamed unit per wild unit: tamed units are reached from the subdued unit's Upgrade or by name
def key_of(t):
    return t[5:] if t.startswith("UNIT_") else t


OUTS = {}


def stats():
    rows = []
    fam_total = collections.Counter()
    for t, (p, e) in units.items():
        if txt(e, "Combat") not in ("UNITCOMBAT_ANIMAL", "UNITCOMBAT_SEA_ANIMAL"):
            continue
        subs = [s.text for s in e.iter("SubCombatType")]
        if "UNITCOMBAT_WILD" not in subs:
            continue
        sub = ""
        outs = []
        ko = e.find("KillOutcomes")
        for o in (ko if ko is not None else []):
            ot = txt(o, "OutcomeType").replace("OUTCOME_", "")
            outs.append(ot + ("(%s)" % txt(o, "iChance")) + ("->" + txt(o, "UnitType")[5:] if txt(o, "UnitType") else "")
                        + ("->" + txt(o, "BonusType") if txt(o, "BonusType") else ""))
            if ot.startswith("SUBDUE") and not sub:
                sub = txt(o, "UnitType")
        OUTS[t] = outs
        fams, folk, her, acts, upg = [], "", [], [], []
        if sub and sub in units:
            se = units[sub][1]
            b = se.find("Buildings")
            if b is not None:
                for c in b:
                    v = (c.text or "").strip()
                    if v.startswith("BUILDING_FOLKLORE_"):
                        folk = v
                    else:
                        fams.append(v[9:])
                        fam_total[re.sub(r"_[A-Z0-9_]+$", "", v[9:]) if v[9:].startswith(("CAMP_", "HERD_", "ENCLOSURE_", "REMAINS_", "ANIMAL_TRAINER_", "FLOCKS_OF_", "CARNIVAL_")) else v[9:]] += 1
            h = se.find("Heritage")
            if h is not None:
                her = [(c.text or "").strip() for c in h]
            for a in se.iter("MissionType"):
                acts.append((a.text or "").strip().replace("MISSION_", ""))
            u = se.find("UnitUpgrades")
            if u is not None:
                upg = [(c.text or "").strip() for c in u]
        art = art_of(e)
        nif = ""
        if art in uart:
            nif = txt(uart[art][1], "NIF")
        rows.append([t, txt(e, "Combat")[11:], txt(e, "iCombat"), ",".join(spawns.get(t, [])), sub, ",".join(upg), folk,
                     ",".join(her), ",".join(sorted(set(acts))), ",".join(fams), art, nif, ",".join(OUTS[t])])
    with open(os.path.join(HERE, "animal_stats.tsv"), "w", encoding="utf-8") as f:
        f.write("unit\tcombat\tiCombat\tspawns\tsubdued\tupgrades\tfolklore\theritage\tactions\tfamilies\tart\tnif\t"
                "kill_outcomes\n")
        for r in rows:
            f.write("\t".join(r) + "\n")
    n = len(rows)
    print("wild animals:", n)
    print("  with spawn rule:", sum(1 for r in rows if r[3]))
    print("  with subdued form:", sum(1 for r in rows if r[4]))
    print("  with upgrade (tamed):", sum(1 for r in rows if r[5]))
    print("  with folklore building:", sum(1 for r in rows if r[6]))
    print("  with folklore heritage:", sum(1 for r in rows if "HERITAGE_FOLKLORE" in r[7]))
    print("  with taxon heritage:", sum(1 for r in rows if "HERITAGE_TAXON" in r[7]))
    print("  with folklore building AND heritage:", sum(1 for r in rows if r[6] and "HERITAGE_FOLKLORE" in r[7]))
    print("  with neither:", sum(1 for r in rows if r[4] and not r[6] and "HERITAGE_FOLKLORE" not in r[7]))
    print("  with ANIMAL_COMBAT action:", sum(1 for r in rows if "ANIMAL_COMBAT" in r[8]))
    print("families (count of subdued units naming one):")
    print("  " + ", ".join("%s %d" % kv for kv in fam_total.most_common(60)))


def anatomy(key):
    """every live element that names any Type containing the animal's key"""
    wild = "UNIT_" + key
    p, e = units[wild]
    names = {wild}
    for o in e.iter("Outcome"):
        if txt(o, "UnitType"):
            names.add(txt(o, "UnitType"))
    sub = [n for n in names if n != wild]
    for s in sub:
        se = units[s][1]
        for tag in ("Heritage",):
            h = se.find(tag)
            if h is not None:
                for c in h:
                    names.add((c.text or "").strip())
        u = se.find("UnitUpgrades")
        if u is not None:
            for c in u:
                names.add((c.text or "").strip())
        b = se.find("Buildings")
        if b is not None:
            for c in b:
                names.add((c.text or "").strip())
    for n in list(names):
        if n in units:
            names.add(art_of(units[n][1]))
    names |= set(spawns.get(wild, []))
    names.discard("")
    shared = sorted(n for n in names if key not in n and not n.startswith("HERITAGE_FOLKLORE"))
    names -= set(shared)
    lines = ["ANATOMY of %s - every live XML element naming one of: %s" % (wild, ", ".join(sorted(names))),
             "shared Types it also names (not traced here): %s" % ", ".join(shared), ""]
    rx = re.compile(r"\b(%s|[A-Z0-9_]*%s[A-Z0-9_]*)\b" % (
        "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)), key))
    for path in all_live_xml():
        try:
            s = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        if key not in s:
            continue
        s = blank(s)
        rel = os.path.relpath(path, ASSETS)
        for m in rx.finditer(s):
            ln = s.count("\n", 0, m.start()) + 1
            # owning element Type: the last <Type> or <Tag> before the hit
            head = s[:m.start()]
            o = max(head.rfind("<Type>"), head.rfind("<Tag>"))
            owner = re.match(r"<(?:Type|Tag)>([^<]*)<", s[o:o + 200]) if o >= 0 else None
            tagm = re.search(r"<(\w+)>[^<]*$", head)
            lines.append("%s:%d\towner=%s\ttag=%s\tvalue=%s" % (rel, ln, owner.group(1) if owner else "?",
                                                               tagm.group(1) if tagm else "?", m.group(1)))
    for dp, dn, fn in os.walk(os.path.join(ASSETS, "Python")):
        for f in fn:
            if f.endswith(".py"):
                path = os.path.join(dp, f)
                s = open(path, encoding="latin-1").read()
                for m in re.finditer(key, s):
                    ln = s.count("\n", 0, m.start()) + 1
                    lines.append("%s:%d\tpython\t%s" % (os.path.relpath(path, ASSETS), ln,
                                                        s.splitlines()[ln - 1].strip()[:120]))
    out = os.path.join(HERE, "anatomy_%s.txt" % key.lower())
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", out, len(lines) - 2, "references")


if __name__ == "__main__":
    keys = sys.argv[1:] or ["PANTHER"]
    stats()
    for k in keys:
        anatomy(k)
