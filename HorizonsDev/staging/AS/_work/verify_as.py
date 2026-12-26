# -*- coding: utf-8 -*-
"""Checker for batch AS (round 6, Wonders of the Solar System). Run: python verify_as.py
Independent of gen_as.py: the expected Types, bodies and terrains below are copied from ROUND6_GUIDE.md (AS table)."""
import os, re, sys, io
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BATCH))
MOD = os.path.dirname(HZ)

FEAT = os.path.join(BATCH, "Modules", "Horizons", "Horizons_AS_CIV4FeatureInfos.xml")
TEXT = os.path.join(BATCH, "XML", "GameText", "Modules", "Horizons", "Horizons_AS_CIV4GameText.xml")
ART = os.path.join(BATCH, "art_AS.tsv")
P2K_TERRAIN = os.path.join(MOD, "Assets", "Modules", "Pepper2000", "P2K_CIV4TerrainInfos.xml")
SOL = os.path.join(MOD, "PrivateMaps", "C2C_Sol.py")
AUDIO = os.path.join(MOD, "Assets", "XML", "Audio", "AudioSoundscapeScripts.xml")
NAMES = os.path.join(HZ, "content", "r6", "names_existing_r6.tsv")

# guide table: NAME -> (display name, body, terrains)
GUIDE = {
    "TYCHO": ("Tycho Crater", "MOON", {"LUNAR_HIGHLAND"}),
    "SHACKLETON": ("Shackleton Crater", "MOON", {"LUNAR_HIGHLAND", "LUNAR_REGOLITH"}),
    "CALORIS": ("Caloris Basin", "MERCURY", {"MERCURY"}),
    "MAXWELL_MONTES": ("Maxwell Montes", "VENUS", {"VENUS_HIGHLANDS"}),
    "OLYMPUS_MONS": ("Olympus Mons", "MARS", {"MARTIAN_ROCKY", "MARTIAN_PLAINS", "MARTIAN_BARREN"}),
    "VALLES_MARINERIS": ("Valles Marineris", "MARS", {"MARTIAN_ROCKY", "MARTIAN_BARREN", "MARTIAN_DESERT"}),
    "GREAT_RED_SPOT": ("Great Red Spot", "JUPITER", {"JUPITER"}),
    "LOKI_PATERA": ("Loki Patera", "IO", {"IO"}),
    "CONAMARA_CHAOS": ("Conamara Chaos", "EUROPA", {"EUROPA"}),
    "VALHALLA": ("Valhalla Basin", "CALLISTO", {"CALLISTO"}),
    "SATURN_HEXAGON": ("Saturn's Hexagon", "SATURN", {"SATURN"}),
    "SHANGRI_LA": ("Shangri-La Dune Sea", "TITAN", {"TITAN"}),
    "TIGER_STRIPES": ("Tiger Stripes of Enceladus", "ENCELADUS", {"ENCELADUS"}),
    "WUNDA": ("Wunda Crater", "UMBRIEL", {"UMBRIEL"}),
    "GREAT_DARK_SPOT": ("Great Dark Spot", "NEPTUNE", {"NEPTUNE"}),
    "TRITON_GEYSERS": ("Geysers of Triton", "TRITON", {"TRITON"}),
    "HALLEY": ("Halley's Comet", "BEYOND_NEPTUNE", {"OUTER_SOLAR_SYSTEM", "TRANSNEPTUNIAN_SPACE"}),
    "ARROKOTH": ("Arrokoth", "KUIPER_BELT", {"TRANSNEPTUNIAN_SPACE", "KUIPER_BELT_OBJECT"}),
}
# what C2C_Sol.py puts on each body (MOON_MIX / VENUS_MIX / MARS_MIX + MARTIAN_ICE caps, SINGLE_TERRAIN, BACKGROUND, KBO)
BODY = {
    "MOON": {"LUNAR_REGOLITH", "LUNAR_MARE", "LUNAR_HIGHLAND", "LUNAR_RILLE", "LUNAR_DOME"},
    "MERCURY": {"MERCURY"}, "VENUS": {"VENUS", "VENUS_LOWLANDS", "VENUS_HIGHLANDS"},
    "MARS": {"MARTIAN_PLAINS", "MARTIAN_BARREN", "MARTIAN_ROCKY", "MARTIAN_PERMAFROST", "MARTIAN_DESERT", "MARTIAN_DUNES", "MARTIAN_ICE"},
    "JUPITER": {"JUPITER"}, "IO": {"IO"}, "EUROPA": {"EUROPA"}, "CALLISTO": {"CALLISTO"}, "SATURN": {"SATURN"},
    "TITAN": {"TITAN"}, "ENCELADUS": {"ENCELADUS"}, "UMBRIEL": {"UMBRIEL"}, "NEPTUNE": {"NEPTUNE"}, "TRITON": {"TRITON"},
    "KUIPER_BELT": {"TRANSNEPTUNIAN_SPACE", "KUIPER_BELT_OBJECT"},
    "BEYOND_NEPTUNE": {"OUTER_SOLAR_SYSTEM", "TRANSNEPTUNIAN_SPACE"},
}
# plots per body on a Standard Sol map (from C2C_Sol's geometry; for the placement-order check)
STD_PLOTS = {"IO": 9, "EUROPA": 9, "ENCELADUS": 9, "CALLISTO": 21, "UMBRIEL": 21, "TRITON": 21, "TITAN": 37,
             "MOON": 69, "MERCURY": 25, "VENUS": 57, "MARS": 89, "JUPITER": 101, "SATURN": 81, "NEPTUNE": 57}
JOVIAN_MOONS = {"JUPITER": {"IO", "EUROPA", "CALLISTO"}, "SATURN": {"TITAN", "ENCELADUS"}, "NEPTUNE": {"TRITON"}}

ALLOWED = ["Type", "Description", "Civilopedia", "ArtDefineTag", "YieldChanges", "iMovement", "iSeeThrough", "iDefense",
           "bRequiresFlatlands", "bNoCoast", "bCoastalOnly", "bNoRiver", "bAddsFreshWater", "iHealthPercent",
           "bCountsAsPeak", "iTurnDamage", "iAppearance", "PropertyManipulators", "bNoCity", "bNoImprovement", "bNoBonus",
           "bNukeImmune", "bIgnoreTerrainCulture", "TerrainBooleans", "WorldSoundscapeAudioScript"]
REQUIRED_ONE = ["iSeeThrough", "bNoCity", "bNoImprovement", "bNoBonus", "bNukeImmune", "bIgnoreTerrainCulture"]
FORBIDDEN = ["iDisappearance", "iGrowth", "iSpread", "bImpassable"]

fails = []
warns = []
def fail(m): fails.append(m)
def warn(m): warns.append(m)

def strip_ns(tag): return tag.split("}")[-1]

# ---------------------------------------------------------------- live data
live_terrains = set(re.findall(r"<Type>TERRAIN_(\w+)</Type>", io.open(P2K_TERRAIN, encoding="utf-8", errors="replace").read()))
sol = io.open(SOL, encoding="latin-1").read()
sol_terrains = set(re.findall(r'"TERRAIN_(\w+)"', sol))
audio = io.open(AUDIO, encoding="utf-8", errors="replace").read()
existing = {}
for line in io.open(NAMES, encoding="utf-8", errors="replace"):
    c = line.rstrip("\n").split("\t")
    if len(c) > 2:
        existing.setdefault(c[2].strip().lower(), []).append(c[1])

# ---------------------------------------------------------------- features
raw = io.open(FEAT, "rb").read()
try:
    raw.decode("ascii")
except UnicodeDecodeError:
    fail("feature file is not ASCII")
root = ET.fromstring(raw)
infos = [e for e in root.iter() if strip_ns(e.tag) == "FeatureInfo"]
seen = []
order_bodies = []
for fi in infos:
    kids = [strip_ns(k.tag) for k in fi]
    vals = {strip_ns(k.tag): k for k in fi}
    typ = vals["Type"].text if "Type" in vals else "?"
    seen.append(typ)
    m = re.match(r"^FEATURE_PLATY_HZ_NW_([A-Z_]+)$", typ)
    if not m or m.group(1) not in GUIDE:
        fail("%s: Type not in the guide's AS table" % typ); continue
    n = m.group(1)
    disp, body, gterr = GUIDE[n]
    order_bodies.append((n, body))
    if len(set(kids)) != len(kids): fail("%s: duplicate tag" % typ)
    for k in kids:
        if k in FORBIDDEN: fail("%s: forbidden tag %s" % (typ, k))
        elif k not in ALLOWED: fail("%s: tag %s not on the allowed list" % (typ, k))
    order = [ALLOWED.index(k) for k in kids if k in ALLOWED]
    if "iAppearance" not in vals or vals["iAppearance"].text != "-1":
        fail("%s: <iAppearance>-1</iAppearance> is required (default 0 lets normalizeAddExtras plant it round a start)" % typ)
    for k in REQUIRED_ONE:
        if k not in vals or vals[k].text != "1": fail("%s: %s must be 1" % (typ, k))
    for k, v in (("Description", "TXT_KEY_FEATURE_HZ_NW_" + n), ("Civilopedia", "TXT_KEY_FEATURE_HZ_NW_%s_PEDIA" % n),
                 ("ArtDefineTag", "ART_DEF_FEATURE_HZ_NW_" + n)):
        if k not in vals or vals[k].text != v: fail("%s: %s should be %s" % (typ, k, v))
    mv = int(vals["iMovement"].text) if "iMovement" in vals else 0
    if mv not in (1, 2): fail("%s: iMovement %d not 1 or 2" % (typ, mv))
    if "iDefense" in vals and not 0 < int(vals["iDefense"].text) <= 25: fail("%s: iDefense out of 1..25" % typ)
    if "WorldSoundscapeAudioScript" not in vals: fail("%s: no soundscape" % typ)
    elif ("<ScriptID>%s</ScriptID>" % vals["WorldSoundscapeAudioScript"].text) not in audio:
        fail("%s: soundscape %s not in AudioSoundscapeScripts.xml" % (typ, vals["WorldSoundscapeAudioScript"].text))
    # yields
    ys = [int(y.text) for y in vals["YieldChanges"]] if "YieldChanges" in vals else []
    if len(ys) != 3 or min(ys) < 0: fail("%s: YieldChanges must be three non-negative iYield" % typ)
    else:
        if not 3 <= sum(ys) <= 6: fail("%s: yield total %d not in 3..6" % (typ, sum(ys)))
        base_c = 1 if body in ("KUIPER_BELT", "BEYOND_NEPTUNE") else 2   # free space 0/0/1 (KBO plots 0/0/2)
        if ys[2] + base_c < ys[0] + ys[1]: fail("%s: plot is not mostly commerce" % typ)
        if ys[2] < 2: fail("%s: commerce below 2" % typ)
        if ys[0] + ys[1] < 1: fail("%s: needs at least 1 food or production (normalizeRemoveBadFeatures, CvGame.cpp:1585, deletes it round a start otherwise)" % typ)
    # terrains
    terr = set()
    for tb in fi.iter():
        if strip_ns(tb.tag) == "TerrainType":
            terr.add(tb.text.replace("TERRAIN_", "", 1))
    for t in terr:
        if t in ("SUN", "ORBIT"): fail("%s: lists TERRAIN_%s (would open an impassable plot)" % (typ, t))
        if t not in live_terrains: fail("%s: TERRAIN_%s not in P2K_CIV4TerrainInfos.xml" % (typ, t))
        if t not in sol_terrains: fail("%s: TERRAIN_%s never generated by C2C_Sol.py" % (typ, t))
        if t not in BODY[body]: fail("%s: TERRAIN_%s does not belong to body %s" % (typ, t, body))
    for tb in fi.iter():
        if strip_ns(tb.tag) == "bTerrain" and tb.text != "1": fail("%s: bTerrain not 1" % typ)
    if terr != gterr: fail("%s: terrains %s differ from the guide %s" % (typ, sorted(terr), sorted(gterr)))
    others = [b for (nn, b) in [(k, GUIDE[k][1]) for k in GUIDE] if b == body]
    if len(others) > 2: fail("%s: more than two wonders on %s" % (typ, body))
    if body in STD_PLOTS and STD_PLOTS[body] < 30 and len(others) > 1: fail("%s: two wonders on a small body" % typ)

expected = set("FEATURE_PLATY_HZ_NW_" + n for n in GUIDE)
if set(seen) != expected or len(seen) != 18:
    fail("Types: %d found; missing %s; extra %s" % (len(seen), sorted(expected - set(seen)), sorted(set(seen) - expected)))

# placement order: every moon before its planet; free space last; Arrokoth before Halley
pos = dict((n, i) for i, (n, b) in enumerate(order_bodies))
for planet, moons in JOVIAN_MOONS.items():
    pw = [n for n, b in order_bodies if b == planet]
    mw = [n for n, b in order_bodies if b in moons]
    for p in pw:
        for mm in mw:
            if pos[mm] > pos[p]: fail("order: %s (moon) placed after %s (its planet)" % (mm, p))
if order_bodies and [b for n, b in order_bodies[-2:]] != ["KUIPER_BELT", "BEYOND_NEPTUNE"]:
    fail("order: Arrokoth then Halley must be the last two features")
small_first = [STD_PLOTS.get(b, 999) for n, b in order_bodies if b in ("IO", "EUROPA", "ENCELADUS")]
if any(pos[n] > 2 for n, b in order_bodies if b in ("IO", "EUROPA", "ENCELADUS")):
    fail("order: the three 9-plot moons must come first")

# ---------------------------------------------------------------- text
traw = io.open(TEXT, "rb").read()
try:
    traw.decode("ascii")
except UnicodeDecodeError:
    fail("text file is not ASCII")
troot = ET.fromstring(traw)
texts = {}
for t in troot:
    tag = eng = None
    for k in t:
        if strip_ns(k.tag) == "Tag": tag = k.text
        if strip_ns(k.tag) == "English": eng = k.text
    if tag in texts: fail("text key %s twice" % tag)
    texts[tag] = eng or ""
for n, (disp, body, gterr) in GUIDE.items():
    k = "TXT_KEY_FEATURE_HZ_NW_" + n
    if texts.get(k) != disp: fail("%s: display name %r, guide says %r" % (k, texts.get(k), disp))
    p = texts.get(k + "_PEDIA")
    if not p: fail("%s_PEDIA missing" % k); continue
    # the stricter of a plain split and hz_validate's _words (which splits 1,550 / 3.8 / km/h into pieces)
    wc = max(len(p.split()), len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", p)))
    if not 70 <= wc <= 120: fail("%s_PEDIA: %d words (70-120)" % (k, wc))
    for ch in "%<>&":
        if ch in p: fail("%s_PEDIA contains %r" % (k, ch))
    if re.search(r"[^\x20-\x7e]", p): fail("%s_PEDIA: non-printable or non-ASCII character" % k)
    hits = existing.get(disp.lower())
    if hits: fail("%s: display name %r already used by %s" % (k, disp, hits))
extra = set(texts) - set("TXT_KEY_FEATURE_HZ_NW_" + n + s for n in GUIDE for s in ("", "_PEDIA"))
if extra: fail("unexpected text keys %s" % sorted(extra))

# ---------------------------------------------------------------- art
lines = io.open(ART, encoding="ascii").read().split("\n")
if lines and lines[-1] == "": lines = lines[:-1]
if not lines or lines[0] != "id\tkind\tsubject\tbrief": fail("art: header must be id/kind/subject/brief")
rows = [l.split("\t") for l in lines[1:]]
if len(rows) != 54: fail("art: %d rows, expected 54" % len(rows))
want = set(("hz_nw_" + n.lower(), k) for n in GUIDE for k in ("model", "icon", "splash"))
got = set()
for r in rows:
    if len(r) != 4: fail("art: row with %d columns: %s" % (len(r), r[:2])); continue
    if (r[0], r[1]) in got: fail("art: duplicate %s %s" % (r[0], r[1]))
    got.add((r[0], r[1]))
    if len(r[2].split()) > 6: warn("art: subject of %s %s has %d words" % (r[0], r[1], len(r[2].split())))
    minw = 60 if r[1] == "model" else 15
    if len(r[3].split()) < minw: fail("art: brief of %s %s too short" % (r[0], r[1]))
    if r[1] == "model" and not re.search(r"\(\d+,\s*\d+,\s*\d+\)", r[3]): fail("art: model brief of %s has no RGB" % r[0])
if got != want: fail("art: missing %s extra %s" % (sorted(want - got), sorted(got - want)))

for w in warns: print("WARN ", w)
for f in fails: print("FAIL ", f)
print("verify_as: %d features, %d text keys, %d art rows - FAILURES: %d, WARNINGS: %d" % (len(infos), len(texts), len(rows), len(fails), len(warns)))
sys.exit(1 if fails else 0)
