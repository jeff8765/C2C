# Families of improvements = connected components over ImprovementUpgrade / AlternativeImprovementUpgradeTypes /
# ImprovementPillage edges, computed from the census (research\improvements_live_2026-11-16.txt).  Read only.
# Shows how large the components get when ALL edges are used vs. upgrade edges only, to choose the DLL rule.
import os, re, ast, collections
HERE = os.path.dirname(os.path.abspath(__file__))
CENSUS = os.path.join(os.path.dirname(HERE), "improvements_live_2026-11-16.txt")
imps = {}
cur = None
for ln in open(CENSUS, encoding="latin-1"):
    m = re.match(r"^== (\S+)", ln)
    if m:
        cur = m.group(1); imps[cur] = {"up": "", "pil": "", "alt": []}
        continue
    m = re.match(r"^\s+upgrade (\S*)\s+time (\S*)\s+pillage (\S*)\s+alt (\[.*\])", ln)
    if m and cur:
        imps[cur]["up"] = m.group(1); imps[cur]["pil"] = m.group(3)
        try:
            imps[cur]["alt"] = list(ast.literal_eval(m.group(4)))
        except Exception:
            imps[cur]["alt"] = []

def comps(use_pillage):
    par = {k: k for k in imps}
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    def u(a, b):
        if a in par and b in par:
            par[f(a)] = f(b)
    for k, v in imps.items():
        if v["up"]: u(k, v["up"])
        for a in v["alt"]: u(k, a)
        if use_pillage and v["pil"]: u(k, v["pil"])
    g = collections.defaultdict(list)
    for k in imps: g[f(k)].append(k)
    return sorted(g.values(), key=len, reverse=True)

out = []
for lab, up in (("upgrade+alt+pillage", True), ("upgrade+alt only", False)):
    c = comps(up)
    out.append("%s: %d improvements, %d families; largest sizes %s" % (lab, len(imps), len(c), [len(x) for x in c[:8]]))
    for x in c[:3]:
        out.append("   e.g. %d: %s" % (len(x), " ".join(sorted(x)[:40])))
txt = "\n".join(out)
open(os.path.join(HERE, "families.txt"), "w").write(txt + "\n")
print(txt)
