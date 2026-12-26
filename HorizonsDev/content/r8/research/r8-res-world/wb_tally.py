# -*- coding: utf-8 -*-
"""Tally terrain / plot type / feature / bonus of a WorldBuilder save (read-only). Usage: python wb_tally.py <file.CivBeyondSwordWBSave> [out.tsv]"""
import sys, collections, re
path = sys.argv[1]
terr = collections.Counter(); feat = collections.Counter(); bon = collections.Counter(); ptype = collections.Counter()
tf = collections.Counter(); tb = collections.Counter()
w = h = None
cur = None
with open(path, "r", encoding="latin-1") as f:
    for line in f:
        s = line.strip()
        if s.startswith("grid width="): w = int(s.split("=")[1])
        elif s.startswith("grid height="): h = int(s.split("=")[1])
        elif s == "BeginPlot": cur = {}
        elif s == "EndPlot":
            t = cur.get("TerrainType", "?")
            terr[t] += 1
            ptype[(t, cur.get("PlotType", "?"))] += 1
            if "FeatureType" in cur:
                feat[cur["FeatureType"]] += 1
                tf[(t, cur["FeatureType"])] += 1
            if "BonusType" in cur:
                bon[cur["BonusType"]] += 1
                tb[(t, cur["BonusType"])] += 1
            cur = None
        elif cur is not None and "=" in s:
            for part in s.split(","):
                if "=" in part:
                    k, v = part.split("=", 1)
                    cur[k.strip()] = v.strip()
print("grid", w, h, "plots", sum(terr.values()))
out = sys.argv[2] if len(sys.argv) > 2 else None
lines = []
lines.append("kind\tkey\tcount")
for k, v in terr.most_common(): lines.append("terrain\t%s\t%d" % (k, v))
for k, v in sorted(ptype.items()): lines.append("terrain_plottype\t%s|%s\t%d" % (k[0], k[1], v))
for k, v in feat.most_common(): lines.append("feature\t%s\t%d" % (k, v))
for k, v in bon.most_common(): lines.append("bonus\t%s\t%d" % (k, v))
for k, v in sorted(tf.items()): lines.append("terrain_feature\t%s|%s\t%d" % (k[0], k[1], v))
for k, v in sorted(tb.items()): lines.append("terrain_bonus\t%s|%s\t%d" % (k[0], k[1], v))
txt = "\n".join(lines) + "\n"
if out:
    open(out, "w", encoding="utf-8").write(txt)
else:
    sys.stdout.write(txt)
