# -*- coding: utf-8 -*-
"""Every live (comment-stripped) XML element that names a planetary terrain, grouped by file kind and parent tag.
Answers: which tags beyond PrereqOrTerrain would lose effect when a plot's terrain changes."""
import os, re, collections
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
import xml.etree.ElementTree as ET
TERR = re.compile(r"^TERRAIN_(MARTIAN_[A-Z]+|LUNAR_[A-Z]+|VENUS(_[A-Z]+)?|MERCURY|GREEN_MARS|GREEN_MOON|EUROPA|ENCELADUS|GANYMEDE|CALLISTO|IO|TITAN|TRITON|UMBRIEL|SUBSURFACE_OCEAN)$")
cnt = collections.Counter(); ex = {}
for dp, dn, fn in os.walk(MOD):
    if "GameText" in dp: continue
    for f in fn:
        if not f.lower().endswith(".xml"): continue
        p = os.path.join(dp, f)
        try:
            root = ET.parse(p).getroot()
        except Exception:
            continue
        for el in root.iter():
            if isinstance(el.tag, str) and '}' in el.tag: el.tag = el.tag.split('}', 1)[1]
        parent = {c: pa for pa in root.iter() for c in pa}
        for el in root.iter():
            t = (el.text or "").strip()
            if not TERR.match(t): continue
            # find the info entry (child of the list) and the path
            path = []
            x = el
            while x in parent:
                path.append(x.tag)
                x = parent[x]
                if x.tag.endswith("Infos"): break
            path.reverse()
            kind = path[0] if path else "?"
            key = (re.sub(r"^.*?CIV4", "", f).replace(".xml", ""), "/".join(path[1:-1]) if len(path) > 2 else path[-1])
            cnt[key] += 1
            if key not in ex:
                entry = x.find(path[0]) if path else None
                ex[key] = (os.path.relpath(p, MOD), t)
for k, v in sorted(cnt.items(), key=lambda kv: -kv[1]):
    print("%-28s %-70s %5d   e.g. %s %s" % (k[0], k[1][:70], v, ex[k][0][-60:], ex[k][1]))
