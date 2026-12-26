# -*- coding: utf-8 -*-
"""Batch WN: the batch's own rules (read-only). python verify_wn.py -> last line PROBLEMS n

 A  table and staged files agree (every Type / build / art define / text key / art row once; XML well-formed)
 B  art defines: each equals its donor's live entry tag for tag, in the same order, except Type and Button; a KFM
    exactly when the donor has one (round 10's KFM rule); the donor is a live PRIMARY improvement that the plot-art
    file does not draw (no Improvement attribute names it), so the copy is drawn by the same fallback path as the
    donor; no WN Type appears in round 10's layer tables (no plot-art production is generated for it)
 C  every improvement is primary (no bSecondaryLayer), changes no terrain / feature, removes no feature; marks are
    among the DLL's 16 LANDUSE_* names
 D  technologies: main technology at live column 25 or later (live: iGridX; plan / draft technologies are new, so
    after the cut-off by construction), not disabled; rung and obsolete technologies live and enabled; fallback live,
    enabled and at column 25 or later
 E  builds: iTime < 10000; each build sits on at least one worker; every unit merge entry restates the unit's own
    FormationType and the unit uses none of the other loss-prone tags
 F  yields: the worker-AI rule (rule_wn.py) -> RULE PROBLEMS 0
 G  texts: ASCII, no percent sign, no raw markup; pedia 90-160 words; art brief present
"""
import os, re, sys, io, json
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_wn as G
import live_wn
import rule_wn

D = live_wn.load()
STAGE = G.STAGE
HZ = G.HZ
MOD = os.path.dirname(HZ)
P = []
MARKS = ['CROPLAND', 'PASTURE', 'WOODLAND', 'PRESERVE', 'SOLAR', 'WIND', 'WIND_SEA', 'WATERWORKS', 'MINING',
         'INDUSTRY', 'SETTLEMENT', 'MILITARY', 'WATER_SURFACE', 'SEABED', 'AIRSPACE', 'SPACE_COLLECTOR']


def prob(s):
    P.append(s)


def parse(path):
    raw = open(path, "rb").read().decode("utf-8" if "ArtDefines" not in path else "latin-1")
    raw = re.sub(r'\s(?:xmlns(?::\w+)?|xsi:\w+)="[^"]*"', "", raw)
    raw = re.sub(r"^\s*<\?xml[^>]*\?>", "", raw)
    return ET.fromstring(raw)


def entries(fname, el):
    root = parse(os.path.join(G.MODDIR, fname))
    return {e.findtext("Type"): e for e in root.iter(el)}


IMPS = entries("Horizons_WN_CIV4ImprovementInfos.xml", "ImprovementInfo")
BLDS = entries("Horizons_WN_CIV4BuildInfos.xml", "BuildInfo")
ARTS = entries("Horizons_WN_CIV4ArtDefines_Improvement.xml", "ImprovementArtInfo")
UNITS = entries("zDepend_Horizons_WN_CIV4UnitInfos.xml", "UnitInfo")
troot = parse(os.path.join(G.TXTDIR, "Horizons_WN_CIV4GameText.xml"))
TEXT = {t.findtext("Tag"): t.findtext("English") for t in troot.iter("TEXT")}
ART_ROWS = [l.rstrip("\n").split("\t") for l in io.open(os.path.join(STAGE, "art_WN.tsv"), encoding="utf-8")][1:]

# ---------------------------------------------------------------------------------------------------- A
keys = [m["key"] for m in G.WN]
if len(set(keys)) != len(keys):
    prob("A duplicate keys in the table")
for k in keys:
    for d, t in ((IMPS, "IMPROVEMENT_HZ_"), (BLDS, "BUILD_HZ_"), (ARTS, "ART_DEF_IMPROVEMENT_HZ_")):
        if t + k not in d:
            prob("A %s%s missing from the staged files" % (t, k))
    for tk in ("TXT_KEY_IMPROVEMENT_HZ_%s" % k, "TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA" % k, "TXT_KEY_BUILD_HZ_%s" % k):
        if tk not in TEXT:
            prob("A text %s missing" % tk)
    if not any(r[0] == "hz_impr_" + k.lower() for r in ART_ROWS):
        prob("A art row hz_impr_%s missing" % k.lower())
for d, n in ((IMPS, "improvements"), (BLDS, "builds"), (ARTS, "art defines")):
    if len(d) != len(keys):
        prob("A %d %s staged, table has %d" % (len(d), n, len(keys)))

# ---------------------------------------------------------------------------------------------------- B
lsys = open(os.path.join(MOD, "Assets", "XML", "Buildings", "CIV4PlotLSystem.xml"), encoding="latin-1").read()
in_lsys = set(re.findall(r"IMPROVEMENT_[A-Z0-9_]+", lsys))
r10_tables = ""
for p in (os.path.join(HZ, "content", "r10", "LAYERS_R10.tsv"), os.path.join(HZ, "content", "r10", "CONTENT_R10.tsv"),
          os.path.join(HZ, "content", "r10", "engine", "gfx", "layer_models.tsv")):
    r10_tables += open(p, encoding="utf-8", errors="replace").read()
kfm_lines = []
for m in G.WN:
    k = m["key"]
    a = ARTS.get("ART_DEF_IMPROVEMENT_HZ_" + k)
    ds = D["imp"].get(m["donor"])
    if ds is None:
        prob("B donor %s is not a live improvement" % m["donor"])
        continue
    if ds.get("bSecondaryLayer") == "1":
        prob("B donor %s is complementary" % m["donor"])
    if m["donor"] in in_lsys:
        prob("B donor %s has its own productions in the plot-art file (a copy would not draw the same)" % m["donor"])
    dart = D["art"][ds["ArtDefineTag"]]["tags"]
    mine = [(c.tag, (c.text or "").strip()) for c in a]
    if [t for t, _ in mine] != [t for t, _ in dart]:
        prob("B %s: tag order differs from the donor %s" % (k, ds["ArtDefineTag"]))
    for (t1, v1), (t2, v2) in zip(mine, dart):
        if t1 in ("Type", "Button"):
            continue
        if v1 != v2:
            prob("B %s: <%s> %r differs from the donor's %r" % (k, t1, v1, v2))
    dk = bool(dict(dart).get("KFM"))
    mk = bool(dict(mine).get("KFM"))
    if dk != mk:
        prob("B %s: KFM %s but the donor %s" % (k, mk, dk))
    kfm_lines.append("%s = %s (%s): NIF %s, %s" % (k, m["donor"].replace("IMPROVEMENT_", ""), ds["ArtDefineTag"],
                                                  dict(mine).get("NIF"), "KFM " + dict(mine)["KFM"] if mk else "no KFM"))
    if ("HZ_" + k) in r10_tables:
        prob("B %s appears in a round-10 layer table" % k)
    if dict(mine).get("Button") != G.button(k):
        prob("B %s: button is not the pack picture" % k)

# ---------------------------------------------------------------------------------------------------- C
for k, e in IMPS.items():
    for tag in ("bSecondaryLayer", "bPlacesTerrain", "bPlacesFeature", "bPlacesBonus", "FeatureChangeTypes",
                "BonusChange", "bActsAsCity", "bGoody", "bMilitaryStructure", "bGraphicalOnly"):
        if e.find(tag) is not None:
            prob("C %s carries <%s>" % (k, tag))
    for x in e.iter("LandUseMark"):
        if (x.text or "").replace("LANDUSE_", "") not in MARKS:
            prob("C %s: unknown mark %s" % (k, x.text))
for k, e in BLDS.items():
    for tag in ("FeatureStructs", "TerrainChange", "FeatureChange", "RouteType"):
        if e.find(tag) is not None:
            prob("C %s carries <%s>" % (k, tag))

# ---------------------------------------------------------------------------------------------------- D
def live_ok(t, need_col=False):
    v = D["tech"].get(t)
    if not v or not v.get("gridx"):
        return False
    if v.get("disable"):
        return False
    return (not need_col) or v["gridx"] >= 25


for m in G.WN:
    t = m["rtech"]
    if m["state"] in ("live", "fallback") and not live_ok(t, True):
        prob("D %s: main technology %s not live / enabled / at column 25+" % (m["key"], t))
    if m["state"] in ("plan", "draft") and not t.startswith("TECH_HZ_"):
        prob("D %s: %s is a round-11 technology without the TECH_HZ_ prefix" % (m["key"], t))
    if not live_ok(m["fallback"], True):
        prob("D %s: fallback %s not live / enabled / at column 25+" % (m["key"], m["fallback"]))
    for rt, ys in m["rungs"]:
        if not live_ok(rt):
            prob("D %s: rung technology %s not live / enabled" % (m["key"], rt))
        if (D["tech"][rt]["x_new"] or 0) <= m["col"]:
            prob("D %s: rung %s (column %s) is not after the main technology (column %d)"
                 % (m["key"], rt, D["tech"][rt]["x_new"], m["col"]))
    if m["obsolete"] and not live_ok(m["obsolete"]):
        prob("D %s: obsolete technology %s not live" % (m["key"], m["obsolete"]))
    for t2 in m["terrains"]:
        if t2 not in D["terrain"]:
            prob("D %s: unknown terrain %s" % (m["key"], t2))

# ---------------------------------------------------------------------------------------------------- E
carried = {}
for u, e in UNITS.items():
    live = D["unit"].get(u)
    if live is None:
        prob("E merge entry for %s, which is not a live worker" % u)
        continue
    f = e.findtext("FormationType")
    if f != live["formation"]:
        prob("E %s: FormationType %s, live %s" % (u, f, live["formation"]))
    if live["loss"]:
        prob("E %s uses loss-prone tags %s" % (u, live["loss"]))
    tags = [c.tag for c in e]
    if tags != ["Type", "Builds", "FormationType"]:
        prob("E %s: merge entry carries %s" % (u, tags))
    for b in e.iter("BuildType"):
        carried.setdefault(b.text, []).append(u)
for k, e in BLDS.items():
    if int(e.findtext("iTime")) >= 10000:
        prob("E %s iTime >= 10000" % k)
    if not carried.get(k):
        prob("E %s sits on no worker" % k)

# ---------------------------------------------------------------------------------------------------- F
probs, lines = rule_wn.check(G.rule_rows())
for p in probs:
    prob("F " + p)

# ---------------------------------------------------------------------------------------------------- G
for tag, eng in TEXT.items():
    if any(ord(ch) > 126 for ch in eng):
        prob("G %s: non-ASCII" % tag)
    if "%" in eng or "<" in eng or ">" in eng or "&" in eng:
        prob("G %s: percent sign or markup" % tag)
    if tag.endswith("_PEDIA"):
        n = len(eng.split())
        if not 90 <= n <= 160:
            prob("G %s: %d words (90-160)" % (tag, n))
for r in ART_ROWS:
    if len(r) != 4 or len(r[3].split()) < 8:
        prob("G art row %s: brief missing or too short" % r[0])

# ---------------------------------------------------------------------------------------------------- report
print("== art defines (donor, model, KFM)")
for l in kfm_lines:
    print("  " + l)
print("== builds on workers")
for k in sorted(BLDS):
    print("  %-28s %2d units" % (k, len(carried.get(k, []))))
print("== worker-AI rule (smallest margins)")
for l in lines:
    print("  " + l)
print("== pedia words: " + ", ".join("%s %d" % (t.replace("TXT_KEY_IMPROVEMENT_HZ_", "").replace("_PEDIA", ""),
                                                 len(e.split())) for t, e in TEXT.items() if t.endswith("_PEDIA")))
for p in P:
    print("PROBLEM " + p)
print("RULE PROBLEMS %d" % len(probs))
print("PROBLEMS %d" % len(P))
