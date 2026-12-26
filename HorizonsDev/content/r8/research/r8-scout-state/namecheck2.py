"""namecheck2.py names... : exact match of display names against every <English> string in all GameText files
(core + modules, incl. Horizons) and the r7 civic plan. Prints the TXT_KEY tags that match exactly."""
import re, sys, glob, csv
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
eng = {}
for f in glob.glob(MOD + "/Assets/**/*.xml", recursive=True):
    if "GameText" not in f and "Text" not in f.split("/")[-1]:
        continue
    try:
        s = open(f, encoding="utf-8", errors="replace").read()
    except Exception:
        continue
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for m in re.finditer(r"<Tag>(.*?)</Tag>\s*<English>(.*?)</English>", s, flags=re.S):
        v = m.group(2).strip().lower()
        if len(v) < 60:
            eng.setdefault(v, []).append(m.group(1))
for r in csv.reader(open(MOD + "/HorizonsDev/content/r7/CIVICS_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) > 3:
        eng.setdefault(r[3].strip().lower(), []).append("r7civic:" + r[2])
for q in sys.argv[1:]:
    print("%-32s %s" % (q, eng.get(q.lower(), "-")))
