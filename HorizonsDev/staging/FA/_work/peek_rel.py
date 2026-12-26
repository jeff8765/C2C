# Read-only: summarise live buildings / units that belong to given religions.
import os, re, sys
import xml.etree.ElementTree as ET
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets"
rels = sys.argv[1:]
NS = re.compile(r"\{.*?\}")


def strip(e):
    for x in e.iter():
        x.tag = NS.sub("", x.tag)
    return e


def text(e, t):
    x = e.find(t)
    return x.text.strip() if x is not None and x.text else ""


def summarize(e):
    out = []
    for c in e:
        if len(c):
            inner = " ".join((x.tag + "=" + x.text.strip()) for x in c.iter() if x is not c and x.text and x.text.strip())
            out.append("%s{%s}" % (c.tag, inner[:200]))
        elif c.text and c.text.strip() and c.tag not in ("Description", "Civilopedia", "Strategy", "Help", "ArtDefineTag", "Advisor"):
            out.append("%s=%s" % (c.tag, c.text.strip()))
    return " | ".join(out)


for root, dirs, files in os.walk(MOD + "/XML"):
    for fn in files:
        if not fn.endswith(".xml") or ("BuildingInfos" not in fn and "UnitInfos" not in fn):
            continue
        p = os.path.join(root, fn)
        try:
            tree = strip(ET.parse(p).getroot())
        except Exception as ex:
            continue
        for e in tree.iter():
            if e.tag not in ("BuildingInfo", "UnitInfo"):
                continue
            rt = text(e, "ReligionType") or text(e, "PrereqReligion") or text(e, "HolyCity")
            if rt in rels:
                print("==", os.path.relpath(p, MOD), text(e, "Type"))
                print("   ", summarize(e)[:2500])
