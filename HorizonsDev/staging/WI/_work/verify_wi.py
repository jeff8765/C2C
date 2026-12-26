# -*- coding: utf-8 -*-
"""Batch WI checker (read-only): the rules of this batch, checked against the staged files, the table and the live
game data (_work/live_index.json, rebuilt by live_index.py). Prints PROBLEMS n; exit 1 if any.

  python verify_wi.py           all checks, including the worker-AI sweep (ai_wi.py, column order)
  python verify_wi.py --jitter  also 100 random research orders
"""
import os, re, sys, csv
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wi_numbers as N
import wi_texts as T
import live_index
import competitors as C

STAGE = os.path.abspath(os.path.join(HERE, ".."))
HZ = os.path.abspath(os.path.join(STAGE, "..", ".."))
MODDIR = os.path.join(STAGE, "Modules", "Horizons")
TXT = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons", "Horizons_WI_CIV4GameText.xml")
D = live_index.load()

problems = []


def bad(msg):
    problems.append(msg)
    print("PROBLEM", msg)


def parse(name):
    p = os.path.join(MODDIR, name)
    return etree.parse(p).getroot()


def strip(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def txt(e, tag, d=""):
    v = e.findtext(tag)
    return d if v is None else v.strip()


def x(tech):
    v = D["tech"].get(tech)
    return v["x"] if v and v["enabled"] == "yes" else None


def aquatic(t):
    return "MAPCATEGORY_AQUATIC" in D["terrain"][t]["mapcats"]


def yield_at(m, col, terrain):
    y = C.add(D["terrain"][terrain]["yields"], m["yields"])
    for t, ry in m["rungs"]:
        if x(t) <= col:
            y = C.add(y, ry)
    return y


# ------------------------------------------------------------------------------------------------ table rules
keys = [m["key"] for m in N.IMPS] + [r["key"] for r in N.ROUTES]
if len(N.IMPS) != 16:
    bad("the brief asks for sixteen improvements, the table has %d" % len(N.IMPS))
if len(N.ROUTES) != 3:
    bad("the brief asks for three routes, the table has %d" % len(N.ROUTES))
if len(set(keys)) != len(keys):
    bad("duplicate keys in the table")
for k in keys:
    for prefix in ("IMPROVEMENT_", "BUILD_", "ROUTE_", "ART_DEF_IMPROVEMENT_"):
        if (prefix + k) in D["imp"] or (prefix + "HZ_" + k) in D["imp"] or (prefix + "HZ_" + k) in D["build"] \
                or (prefix + "HZ_" + k) in D["route"]:
            bad("Type of %s already exists live" % k)

eras_sea = []
for m in N.IMPS:
    k = m["key"]
    if x(m["tech"]) is None:
        bad("%s: technology %s is not a live enabled technology" % (k, m["tech"]))
        continue
    seen = set()
    for t, ys in m["rungs"]:
        if x(t) is None:
            bad("%s: rung technology %s is not live and enabled" % (k, t))
        if t in seen:
            bad("%s: rung technology %s repeated (the loader would keep only the last)" % (k, t))
        seen.add(t)
        if t == m["tech"]:
            bad("%s: a rung on its own technology" % k)
        if x(t) is not None and x(t) < x(m["tech"]):
            bad("%s: rung %s comes before the improvement's own technology" % (k, t))
        if len(ys) != 3:
            bad("%s: rung %s needs three yields" % (k, t))
    for t in m["terrains"]:
        if t not in D["terrain"]:
            bad("%s: unknown terrain %s" % (k, t))
            continue
        if aquatic(t) != m["water"]:
            bad("%s: terrain %s does not match bWaterImprovement %s" % (k, t, m["water"]))
        if t in ("TERRAIN_GREEN_MARS", "TERRAIN_GREEN_MOON"):
            bad("%s: green terrain belongs to batch WT" % k)
    if m["build"]["time"] >= 10000:
        bad("%s: build iTime %d >= 10000 (the worker AI would never choose it)" % (k, m["build"]["time"]))
    if m.get("next"):
        n = N.imp(m["next"])
        if x(n["tech"]) <= x(m["tech"]):
            bad("%s: next stage %s does not come later" % (k, n["key"]))
        missing = [t for t in m["terrains"] if t not in n["terrains"]]
        if missing:
            bad("%s: grows into %s, which is not valid on %s" % (k, n["key"], missing))
        for t in m["terrains"]:
            for col in range(x(n["tech"]), 151):
                a, b = yield_at(m, col, t), yield_at(n, col, t)
                if any(b[i] < a[i] for i in range(3)):
                    bad("%s -> %s loses yield on %s at column %d: %s -> %s" % (k, n["key"], t, col, a, b))
                    break
        if m["key"] not in T.PEDIA or T.NAMES[n["key"]] not in T.PEDIA[k] \
                or D["tech"][n["tech"]]["name"] not in T.PEDIA[k] or "a city works" not in T.PEDIA[k]:
            bad("%s: the pedia of a growing stage must name the next stage, its technology and the working city" % k)
    if m.get("pillage"):
        p = N.imp(m["pillage"])
        if [t for t in m["terrains"] if t not in p["terrains"]]:
            bad("%s: pillages to %s, which is not valid on all its terrains" % (k, p["key"]))
    if m["area"] == "sea":
        eras_sea.append(D["tech"][m["tech"]]["era"])
    if m["art"]["live"] not in N.LIVE_NIF:
        bad("%s: unknown stand-in model %s" % (k, m["art"]["live"]))
    else:
        nif = N.LIVE_NIF[m["art"]["live"]][0]
        if not any(a["nif"] == nif for a in D["impart"].values()):
            bad("%s: stand-in model %s is not used by any live improvement art define" % (k, nif))
for era in ("Classical", "Medieval", "Renaissance", "Industrial"):
    if era not in eras_sea:
        bad("no sea improvement in the %s era (the gap the brief names)" % era)

# property types used must be live (Forest Preserve / Offshore Platform use these two)
live_props = set()
for p in live_index.files_for(r"CIV4ImprovementInfos\.xml$"):
    with open(p, encoding="utf-8", errors="replace") as f:
        live_props.update(re.findall(r"<PropertyType>(PROPERTY_[A-Z_]+)</PropertyType>", f.read()))
for m in N.IMPS:
    if m.get("props") and m["props"][0] not in live_props:
        bad("%s: property %s is used by no live improvement" % (m["key"], m["props"][0]))

# ------------------------------------------------------------------------------------------------ units
unit_builds = {}
for m in N.IMPS:
    for u in m["units"]:
        unit_builds.setdefault(u, []).append(("I", m))
for r in N.ROUTES:
    for u in r["units"]:
        unit_builds.setdefault(u, []).append(("R", r))
for u, lst in unit_builds.items():
    live = D["unit"].get(u)
    if live is None:
        bad("unit %s is not a live unit with builds" % u)
        continue
    if live["civnames"] or live["hover"] or live["att"] or live["dfn"]:
        bad("unit %s uses a tag a merge entry loses; restate it" % u)
    if live["tech"] and x(live["tech"]) is None:
        bad("unit %s sits on a disabled technology" % u)
    for kind, m in lst:
        if kind == "I":
            if m["water"] != (live["domain"] == "DOMAIN_SEA"):
                bad("%s: unit %s of %s cannot work its plots" % (m["key"], u, live["domain"]))
            cats = set(live["mapcats"])
            if cats and not any(set(D["terrain"][t]["mapcats"]) & cats for t in m["terrains"]):
                bad("%s: unit %s (%s) can enter none of its terrains" % (m["key"], u, sorted(cats)))

# routes: value above every live route the same builders can make, unique among them, below the Earth routes
earth_max = max(int(v["value"]) for k, v in D["route"].items() if v["file"].startswith("XML") and
                any(b["route"] == k and x(b["tech"]) is not None for b in D["build"].values()))
for r in N.ROUTES:
    if x(r["tech"]) is None:
        bad("route %s: technology %s not live" % (r["key"], r["tech"]))
    if D["tech"][r["tech"]]["era"] not in ("Stellar",):
        bad("route %s: the brief asks for routes after the Transhuman era" % r["key"])
    live_vals = set()
    for u in r["units"]:
        for b in D["unit"][u]["builds"]:
            rt = D["build"].get(b, {}).get("route")
            if rt and rt in D["route"] and x(D["build"][b]["tech"]) is not None:
                live_vals.add(int(D["route"][rt]["value"]))
    print("route %s: value %d, live routes of its builders %s, Earth maximum %d" % (r["key"], r["value"],
                                                                                    sorted(live_vals), earth_max))
    if not live_vals:
        bad("route %s: its builders carry no live route (cannot compare)" % r["key"])
    if r["value"] in live_vals or (live_vals and r["value"] <= max(live_vals)):
        bad("route %s: value %d not above the live routes of its builders %s" % (r["key"], r["value"], live_vals))
    if r["value"] >= earth_max:
        bad("route %s: value %d would displace the Earth route in the per-player cache (max %d)"
            % (r["key"], r["value"], earth_max))
    if r["build"]["time"] >= 10000:
        bad("route %s: build time >= 10000" % r["key"])
# two new routes on one plot for one builder would tie: builders must be disjoint
for i, a in enumerate(N.ROUTES):
    for b in N.ROUTES[i + 1:]:
        if set(a["units"]) & set(b["units"]):
            bad("routes %s and %s share a builder" % (a["key"], b["key"]))

# ------------------------------------------------------------------------------------------------ staged files
root = strip(parse("Horizons_WI_CIV4ImprovementInfos.xml"))
imps = dict((txt(e, "Type"), e) for e in root.iter("ImprovementInfo"))
for m in N.IMPS:
    e = imps.get("IMPROVEMENT_HZ_" + m["key"])
    if e is None:
        bad("improvement %s not staged" % m["key"])
        continue
    ys = [int(c.text) for c in e.find("YieldChanges")]
    if ys != m["yields"]:
        bad("%s: staged yields %s differ from the table" % (m["key"], ys))
    ter = [txt(c, "TerrainType") for c in e.find("TerrainMakesValids")]
    if ter != m["terrains"]:
        bad("%s: staged terrains differ from the table" % m["key"])
    if (txt(e, "bWaterImprovement") == "1") != m["water"]:
        bad("%s: staged bWaterImprovement wrong" % m["key"])
if len(imps) != len(N.IMPS):
    bad("staged improvement count %d" % len(imps))

root = strip(parse("Horizons_WI_CIV4BuildInfos.xml"))
blds = dict((txt(e, "Type"), e) for e in root.iter("BuildInfo"))
for m in N.IMPS:
    e = blds.get("BUILD_HZ_" + m["key"])
    if e is None or txt(e, "ImprovementType") != "IMPROVEMENT_HZ_" + m["key"] or txt(e, "PrereqTech") != m["tech"]:
        bad("build of %s missing or wrong" % m["key"])
for r in N.ROUTES:
    e = blds.get("BUILD_HZ_" + r["key"])
    if e is None or txt(e, "RouteType") != "ROUTE_HZ_" + r["key"] or txt(e, "PrereqTech") != r["tech"]:
        bad("build of route %s missing or wrong" % r["key"])

root = strip(parse("Horizons_WI_CIV4RouteInfos.xml"))
rts = dict((txt(e, "Type"), e) for e in root.iter("RouteInfo"))
for r in N.ROUTES:
    e = rts.get("ROUTE_HZ_" + r["key"])
    if e is None or int(txt(e, "iValue")) != r["value"]:
        bad("route %s missing or value wrong" % r["key"])
    # every tag a live P2K route uses
    want = set(D["route"]["ROUTE_SOLAR_TRAJECTORY"]["tags"])
    have = set(c.tag for c in e) if e is not None else set()
    if want != have:
        bad("route %s tags %s differ from the live space routes %s" % (r["key"], sorted(have), sorted(want)))

root = strip(parse("Horizons_WI_CIV4RouteModelInfos.xml"))
cnt = {}
for e in root.iter("RouteModelInfo"):
    cnt[txt(e, "RouteType")] = cnt.get(txt(e, "RouteType"), 0) + 1
for r in N.ROUTES:
    live_n = sum(1 for a in D["routemodel"] if a["route"] == r["models_from"])
    if cnt.get("ROUTE_HZ_" + r["key"], 0) != live_n or live_n == 0:
        bad("route %s: %s map pieces, the live %s has %d" % (r["key"], cnt.get("ROUTE_HZ_" + r["key"]),
                                                             r["models_from"], live_n))

root = strip(parse("Horizons_WI_CIV4ArtDefines_Improvement.xml"))
arts = dict((txt(e, "Type"), e) for e in root.iter("ImprovementArtInfo"))
for m in N.IMPS:
    e = arts.get("ART_DEF_IMPROVEMENT_HZ_" + m["key"])
    if e is None:
        bad("art define of %s missing" % m["key"])
        continue
    nif = txt(e, "NIF")
    if not any(a["nif"] == nif for a in D["impart"].values()) and "/Horizons/" not in nif:
        bad("%s: art define NIF %s is neither live nor the pack's" % (m["key"], nif))
    if [c.tag for c in e] != ["Type", "bExtraAnimations", "fScale", "fInterfaceScale", "NIF", "KFM", "Button"]:
        bad("%s: art define element order differs from the XSD order OT uses" % m["key"])

root = strip(parse("zDepend_Horizons_WI_CIV4UnitInfos.xml"))
for e in root.iter("UnitInfo"):
    u = txt(e, "Type")
    tags = [c.tag for c in e]
    if tags != ["Type", "Builds", "FormationType"]:
        bad("unit merge %s holds %s (only Type, Builds, FormationType)" % (u, tags))
    if txt(e, "FormationType") != D["unit"][u]["formation"]:
        bad("unit merge %s: FormationType differs from the live unit" % u)
    want = sorted("BUILD_HZ_" + m["key"] for kind, m in unit_builds[u])
    have = sorted(c.text for c in e.find("Builds"))
    if want != have:
        bad("unit merge %s: builds %s, table %s" % (u, have, want))

# ------------------------------------------------------------------------------------------------ texts
troot = strip(etree.parse(TXT).getroot())
texts = dict((txt(e, "Tag"), txt(e, "English")) for e in troot.iter("TEXT"))
need = []
for m in N.IMPS:
    need += ["TXT_KEY_IMPROVEMENT_HZ_%s" % m["key"], "TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA" % m["key"],
             "TXT_KEY_BUILD_HZ_%s" % m["key"]]
for r in N.ROUTES:
    need += ["TXT_KEY_ROUTE_HZ_%s" % r["key"], "TXT_KEY_BUILD_HZ_%s" % r["key"], "TXT_KEY_BUILD_HZ_%s_HELP" % r["key"]]
for k in need:
    if k not in texts:
        bad("text key %s missing" % k)
for k, v in texts.items():
    if any(ord(ch) > 126 for ch in v):
        bad("%s: non-ASCII character" % k)
    if re.search(r"[%<>]|&(?!amp;)|--", v):
        bad("%s: forbidden character" % k)
for k, v in T.PEDIA.items():
    n = len(v.split())
    if n < 80 or n > 140:
        bad("%s: pedia of %d words" % (k, n))

# display names: unique against every existing name of every kind and against the other staged batches
names_live = {}
with open(os.path.join(HZ, "content", "r8", "names_existing_r8.tsv"), encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        names_live.setdefault(row["name"].strip().lower(), row["type"])
for k, n in T.NAMES.items():
    if n.lower() in names_live:
        bad("display name %s already used by %s" % (n, names_live[n.lower()]))
staged = os.path.join(HZ, "staging")
for b in sorted(os.listdir(staged)):
    if b == "WI" or not os.path.isdir(os.path.join(staged, b)):
        continue
    tdir = os.path.join(staged, b, "XML", "GameText", "Modules", "Horizons")
    if not os.path.isdir(tdir):
        continue
    for fn in os.listdir(tdir):
        if not fn.endswith(".xml"):
            continue
        with open(os.path.join(tdir, fn), encoding="utf-8", errors="replace") as f:
            s = f.read()
        for k, n in T.NAMES.items():
            if re.search(r"<English>%s</English>" % re.escape(n), s):
                bad("display name %s also used in staged batch %s" % (n, b))

# art rows
with open(os.path.join(STAGE, "art_WI.tsv"), encoding="utf-8") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
icons = set(r["id"] for r in rows if r["kind"] == "icon")
for k in keys:
    if "hz_impr_%s" % k.lower() not in icons:
        bad("art_WI.tsv: no icon for %s" % k)
for m in N.IMPS:
    if m["model"] and not any(r["id"] == "hz_impr_%s" % m["key"].lower() and r["kind"] == "model" for r in rows):
        bad("art_WI.tsv: model requested for %s but no model row" % m["key"])

# ------------------------------------------------------------------------------------------------ the rule
import rule_wi
rprobs, rrep = rule_wi.check()
for p in rprobs:
    bad("rule: " + p)
for line in rrep:
    print(line)
for m in N.IMPS:
    e = imps.get("IMPROVEMENT_HZ_" + m["key"])
    if e is not None and (txt(e, "bRequiresFlatlands") == "1") != bool(m.get("flat")):
        bad("%s: staged bRequiresFlatlands differs from the table" % m["key"])

# ------------------------------------------------------------------------------------------------ worker AI
import ai_wi
sys.argv = [sys.argv[0]] + (["--jitter", "100"] if "--jitter" in sys.argv else [])
if ai_wi.main():
    bad("worker-AI sweep reports problems (see ai_wi_out.txt)")

print("\nverify_wi: %d improvements, %d routes, %d unit merge entries, %d text keys checked" %
      (len(N.IMPS), len(N.ROUTES), len(unit_builds), len(texts)))
print("PROBLEMS %d" % len(problems))
sys.exit(1 if problems else 0)
