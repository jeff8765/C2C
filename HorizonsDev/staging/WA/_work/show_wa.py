# -*- coding: utf-8 -*-
"""Batch WA helper (read-only): compact view of live unit / building / heritage / spawn / art entries.

    python show_wa.py UNIT_X [BUILDING_Y HERITAGE_Z SPAWN_W ART_DEF_UNIT_V ...]   compact summary
    python show_wa.py --raw TYPE                                                 the whole element as XML
"""
import os, sys
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "content", "r7", "bonus_probe"))
from bonus_tables import files_for, parse  # noqa

KINDS = [("UnitInfo", r"CIV4UnitInfos\.xml$"), ("BuildingInfo", r"CIV4BuildingInfos\.xml$"),
         ("HeritageInfo", r"HeritageInfos\.xml$"), ("SpawnInfo", r"CIV4SpawnInfos\.xml$"),
         ("UnitArtInfo", r"ArtDefines_Unit\.xml$"), ("BuildingArtInfo", r"ArtDefines_Building\.xml$")]
_cache = {}


def find(t):
    hits = []
    for tag, rx in KINDS:
        if tag not in _cache:
            d = {}
            for p in files_for(rx):
                r = parse(p)
                if r is None:
                    continue
                for e in r.iter(tag):
                    d.setdefault(e.findtext("Type", "").strip(), []).append((p, e))
            _cache[tag] = d
        hits += _cache[tag].get(t, [])
    return hits


def compact(e):
    out = []
    for c in e:
        if len(c):
            leaves = [x for x in c.iter() if not len(x) and (x.text or "").strip()]
            if c.tag in ("ActionOutcomes", "Actions"):
                out.append("%s: %s" % (c.tag, ",".join(sorted(set(x.text.strip() for x in c.iter("MissionType"))))))
            elif len(leaves) <= 40:
                out.append("%s: %s" % (c.tag, ", ".join("%s=%s" % (x.tag, x.text.strip()) for x in leaves)))
            else:
                out.append("%s: (%d values)" % (c.tag, len(leaves)))
        else:
            out.append("%s=%s" % (c.tag, (c.text or "").strip()))
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    raw = False
    if args and args[0] == "--raw":
        raw, args = True, args[1:]
    for t in args:
        hits = find(t)
        if not hits:
            print("== %s: NOT FOUND" % t)
        for p, e in hits:
            print("== %s  (%s)" % (t, os.path.relpath(p, os.path.join(HERE, "..", "..", "..", "..", "Assets"))))
            if raw:
                print(ET.tostring(e, encoding="unicode"))
            else:
                for line in compact(e):
                    print("   " + line[:400])
