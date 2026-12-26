# Read-only: every live building that names a live improvement (prerequisite in radius, free specialists, yield changes)
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_index
from bonus_tables import files_for, parse, txt
watch = sys.argv[1:]
for p in files_for(r"CIV4BuildingInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    for b in root.iter("BuildingInfo"):
        t = txt(b, "Type")
        hits = []
        for el in b.iter():
            if el.text and el.text.strip().startswith("IMPROVEMENT_"):
                imp = el.text.strip()
                if not watch or imp in watch:
                    path = []
                    hits.append((el.tag, imp))
        if hits:
            # find parent tag names of each hit
            tags = set()
            for c in b:
                for el in c.iter():
                    if el.text and el.text.strip() in [h[1] for h in hits]:
                        tags.add(c.tag)
            print(t, os.path.basename(p), sorted(tags), sorted(set(h[1] for h in hits)))
