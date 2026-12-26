"""List enabled techs that are NOT mandatory ancestors of Kardashev Ascension (OR lists with >1 entry count as non-binding),
plus per-column counts of enabled techs (full columns = 10)."""
import re, os
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
here = os.path.dirname(os.path.abspath(__file__))
import csv
rows = list(csv.reader(open(here + "/techs_live.tsv", encoding="utf-8"), delimiter="\t"))[1:]
name = {r[0]: r[1] for r in rows}
techs = {}
for f in [MOD + "/Assets/XML/Technologies/CIV4TechInfos.xml", MOD + "/Assets/Modules/Horizons/Horizons_TX_CIV4TechInfos.xml"]:
    s = re.sub(r"<!--.*?-->", "", open(f, encoding="utf-8").read(), flags=re.S)
    for m in re.finditer(r"<TechInfo>(.*?)</TechInfo>", s, flags=re.S):
        b = m.group(1)
        t = re.search(r"<Type>(.*?)</Type>", b).group(1)
        def lst(tag):
            mm = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, flags=re.S)
            return re.findall(r"<PrereqTech>(.*?)</PrereqTech>", mm.group(1)) if mm else []
        o, a = lst("OrPreReqs"), lst("AndPreReqs")
        techs[t] = (o if len(o) == 1 else []) + a
mand = set()
stack = ["TECH_KARDASHEV_ASCENSION"]
while stack:
    t = stack.pop()
    if t in mand:
        continue
    mand.add(t)
    stack += techs.get(t, [])
opt = [r for r in rows if r[5] == "0" and r[0] not in mand]
print(len(opt), "optional enabled techs:")
print("; ".join("%s(x%s)" % (r[1], r[3]) for r in opt))
from collections import Counter
c = Counter(int(r[3]) for r in rows if r[5] == "0")
print("full columns (>=10):", sorted(x for x, n in c.items() if n >= 10))
print("columns with 9:", sorted(x for x, n in c.items() if n == 9))
