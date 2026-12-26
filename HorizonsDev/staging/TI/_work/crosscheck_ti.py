# -*- coding: ascii -*-
"""Batch TI helper (read-only): do the names, Types or text keys of batch TI collide with what OTHER staged batches hold?

    python crosscheck_ti.py

Reads every *.xml under staging\\<other batch>\\ (never writes). Reports: text keys defined twice, display names of batch TI
that another staged batch also uses as a display name, and civic / option Types defined elsewhere.
"""
import os, re, sys, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.abspath(os.path.join(HERE, "..", ".."))


def ns(t):
    return t.split("}", 1)[1] if "}" in t else t


def norm(s):
    s = re.sub(r"\[[^\]]*\]", "", s or "").strip().lower()
    s = re.sub(r"^(the|le|la) ", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def texts(path):
    out = {}
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return out
    for t in root:
        d = dict((ns(x.tag), (x.text or "")) for x in t)
        if d.get("Tag"):
            out[d["Tag"]] = d.get("English", "")
    return out


def types(path):
    out = set()
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return out
    for e in root.iter():
        if ns(e.tag) == "Type" and e.text:
            out.add(e.text.strip())
    return out


def main():
    mine_t, mine_y, other_t, other_y = {}, set(), collections.defaultdict(dict), collections.defaultdict(set)
    nbatches = 0
    for b in sorted(os.listdir(STAGING)):
        d = os.path.join(STAGING, b)
        if not os.path.isdir(d) or b.startswith("_") or b == "review_parts":
            continue
        nbatches += 1
        for base, dirs, files in os.walk(d):
            if os.sep + "_work" in base or os.sep + "_selftest" in base:
                continue
            for f in files:
                if not f.lower().endswith(".xml"):
                    continue
                p = os.path.join(base, f)
                if "gametext" in base.lower():
                    (mine_t if b == "TI" else other_t[b]).update(texts(p))
                else:
                    (mine_y if b == "TI" else other_y[b]).update(types(p))
    bad = 0
    names = dict((norm(v), k) for k, v in mine_t.items() if not k.endswith(("_PEDIA", "_STRATEGY")) and "ATTITUDE" not in k and len(v) < 60)
    for b, tx in other_t.items():
        for k, v in tx.items():
            if k in mine_t:
                print("TEXT KEY also in batch %s: %s" % (b, k))
                bad += 1
            if len(v) < 60 and not k.endswith(("_PEDIA", "_STRATEGY", "_HELP", "_QUOTE")) and norm(v) in names:
                print("NAME %r (%s) is also the text of %s in batch %s" % (v, names[norm(v)], k, b))
                bad += 1
    for b, ty in other_y.items():
        for t in sorted(ty & mine_y):
            if t.startswith(("CIVIC_", "CIVICOPTION_")):
                print("TYPE also defined in batch %s: %s" % (b, t))
                bad += 1
    print("crosscheck_ti: %d other staged batches read, %d text keys and %d Types of batch TI, %d collisions" % (
        nbatches - 1, len(mine_t), len([t for t in mine_y if t.startswith(("CIVIC_HZ_", "CIVICOPTION_HZ_"))]), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
