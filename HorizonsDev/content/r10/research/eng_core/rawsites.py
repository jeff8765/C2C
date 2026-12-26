# Raw list of improvement call sites in the engine source (read only).
# Usage: python rawsites.py  -> writes rawsites.txt next to this script
import os, re, sys
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\c2c\Sources"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rawsites.txt")
PAT = re.compile(r"(getImprovementType|setImprovementType|m_eImprovementType|getRevealedImprovementType|setRevealedImprovementType|"
                 r"m_aeRevealedImprovementType|isImprovement|getImprovementInfo\(|ImprovementUpgrade|ImprovementPillage|"
                 r"getUpgradeProgress|changeUpgradeProgress|setUpgradeProgress|m_iUpgradeProgress|getUpgradeTimeLeft|"
                 r"ImprovementCount|getImprovementCount|changeImprovementCount|isBonusExtracted|canHaveImprovement|"
                 r"changeBuildProgress|getBuildProgress|isImprovementBonusTrade|isImprovementBonusMakesValid|"
                 r"calculateImprovementYieldChange|getImprovementYieldChange|ImprovementTypes\s+e|"
                 r"pillage|Pillage|isGoody|isActsAsCity|getImprovementFreeSpecialist|NO_IMPROVEMENT)")
FUNC = re.compile(r"^[A-Za-z_][\w:<>,\*&\s]*?\b([A-Za-z_]\w*::~?[A-Za-z_]\w*|[A-Za-z_]\w*)\s*\(")
rows = []
for fn in sorted(os.listdir(SRC)):
    if not fn.endswith((".cpp", ".h")):
        continue
    p = os.path.join(SRC, fn)
    with open(p, "r", encoding="latin-1") as f:
        lines = f.read().split("\n")
    cur = "?"
    for i, ln in enumerate(lines, 1):
        if ln and not ln[0].isspace() and not ln.startswith(("//", "#", "{", "}", "/*", "*")):
            m = FUNC.match(ln)
            if m and not ln.rstrip().endswith(";"):
                cur = m.group(1)
        s = ln.strip()
        if s.startswith("//"):
            continue
        if PAT.search(ln):
            rows.append("%s:%d\t%s\t%s" % (fn, i, cur, s[:200]))
with open(OUT, "w", encoding="ascii", errors="replace") as f:
    f.write("\n".join(rows) + "\n")
print(len(rows), "rows ->", OUT)
