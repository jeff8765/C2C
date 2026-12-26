# -*- coding: utf-8 -*-
"""What a subdued animal unit gives: its Actions (outcome missions / buildings), building families named after animals,
and the culture buildings. Read-only."""
import os, sys, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, txt, ASSETS

blds = collections.OrderedDict()
for p in files_for(r"CIV4BuildingInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    rel = os.path.relpath(p, ASSETS)
    for e in root.iter("BuildingInfo"):
        t = txt(e, "Type")
        if t not in blds:
            blds[t] = (rel, e)
pref = collections.Counter()
for t in blds:
    m = re.match(r"BUILDING_([A-Z0-9]+)_", t)
    if m: pref[m.group(1)] += 1
print("building Type prefixes (top 60):")
print(", ".join("%s %d" % kv for kv in pref.most_common(60)))

# subdued units: actions / outcome build targets
units = collections.OrderedDict()
for p in files_for(r"CIV4UnitInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    rel = os.path.relpath(p, ASSETS)
    for e in root.iter("UnitInfo"):
        t = txt(e, "Type")
        if t not in units: units[t] = (rel, e)
fam = collections.Counter(); ex = {}
for t, (rel, e) in units.items():
    if txt(e, "Combat") != "UNITCOMBAT_SUBDUED": continue
    for tag in ("Buildings", "ForceBuildings"):
        o = e.find(tag)
        if o is not None:
            for c in o:
                v = (c.text or "").strip()
                m = re.match(r"BUILDING_([A-Z0-9]+)_", v)
                if m: fam[(tag, m.group(1))] += 1; ex[(tag, m.group(1))] = v
    acts = e.find("Actions")
    if acts is not None:
        for a in acts:
            mt = txt(a, "MissionType")
            fam[("Action", mt)] += 1; ex[("Action", mt)] = t
    # outcome missions
    for om in e.iter("OutcomeMission"):
        fam[("OutcomeMission", txt(om, "MissionType"))] += 1
print("\nsubdued units:", sum(1 for t,(r,e) in units.items() if txt(e, "Combat") == "UNITCOMBAT_SUBDUED"))
for k, v in fam.most_common(40): print("  ", k, v, ex.get(k, ""))

# tags used by subdued units
tags = collections.Counter()
for t, (rel, e) in units.items():
    if txt(e, "Combat") == "UNITCOMBAT_SUBDUED":
        for c in e: tags[c.tag] += 1
print("\ntags on subdued units:", ", ".join("%s %d" % kv for kv in tags.most_common(70)))
