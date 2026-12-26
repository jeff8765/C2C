# Groups the core improvement accessor sites of rawsites.txt by file + function -> grouped.txt (read only).
import os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
PAT = re.compile(r"getImprovementType|setImprovementType|m_eImprovementType|RevealedImprovementType")
g = collections.OrderedDict()
for ln in open(os.path.join(HERE, "rawsites.txt"), encoding="ascii", errors="replace"):
    parts = ln.rstrip("\n").split("\t")
    if len(parts) < 3 or not PAT.search(parts[2]):
        continue
    f, l = parts[0].split(":")
    key = (f, parts[1])
    g.setdefault(key, []).append(l)
rows = ["%s\t%s\t%s" % (f, fn, ",".join(ls)) for (f, fn), ls in g.items()]
open(os.path.join(HERE, "grouped.txt"), "w").write("\n".join(rows) + "\n")
print(len(rows), "functions,", sum(len(v) for v in g.values()), "sites")
