import re, sys
import xml.etree.ElementTree as ET
p = sys.argv[1]
t = open(p, encoding="utf-8", errors="replace").read()
t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
t = re.sub(r'xmlns="[^"]*"', '', t)
root = ET.fromstring(t.encode("utf-8"))
for pi in root.iter("PropertyInfo"):
    print("=" * 60)
    for ch in pi:
        if ch.tag == "PropertyManipulators":
            for m in ch:
                d = {c.tag: (c.text or "").strip() for c in m}
                extra = [c.tag for c in m if len(c)]
                print("  MANIP %s %s obj=%s tgt=%s rel=%s dist=%s pct=%s amt=%s %s" % (
                    m.tag, d.get("PropertySourceType", d.get("PropertyPropagatorType", d.get("PropertyInteractionType", ""))),
                    d.get("GameObjectType"), d.get("TargetObjectType"), d.get("TargetRelationType"),
                    d.get("iTargetDistance"), d.get("iPercent"), d.get("iAmountPerTurn"), extra))
        elif ch.tag == "PropertyBuildings":
            vals = [(b.findtext("BuildingType"), int(b.findtext("iMinValue")), int(b.findtext("iMaxValue"))) for b in ch]
            mins = sorted(v[1] for v in vals)
            print("  PropertyBuildings: %d, min values %s ; max values %s" % (len(vals), mins, sorted(set(v[2] for v in vals))))
        elif ch.tag == "PropertyPromotions":
            vals = [(b.findtext("PromotionType"), b.findtext("iMinValue"), b.findtext("iMaxValue")) for b in ch]
            print("  PropertyPromotions: %d %s" % (len(vals), vals[:6]))
        elif len(ch):
            print("  %s: [%d children] %s" % (ch.tag, len(ch), ET.tostring(ch, encoding="unicode")[:300].replace("\n", " ")))
        else:
            print("  %s = %s" % (ch.tag, (ch.text or "").strip()))
