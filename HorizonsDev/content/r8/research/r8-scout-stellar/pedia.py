"""pedia.py [--grep=word] [--min=118] : print English pedia text (first 600 chars) of enabled techs with iGridX >= min,
or with --grep, every tech pedia (any column, enabled only) containing the word."""
import csv, sys, re, glob
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
R8 = MOD + "/HorizonsDev/content/r8"
mn = 118
grep = None
n = 600
for a in sys.argv[1:]:
    if a.startswith("--min="): mn = int(a[6:])
    if a.startswith("--grep="): grep = a[7:].lower()
    if a.startswith("--n="): n = int(a[4:])
techs = {}
for r in csv.DictReader(open(R8 + "/tech_tree_r8.tsv", encoding="utf-8-sig"), delimiter="\t"):
    if r["enabled"] == "yes":
        techs[r["type"]] = (int(r["iGridX"]), int(r["iGridY"]), r["name"])
texts = {}
files = glob.glob(MOD + "/Assets/XML/GameText/**/*.xml", recursive=True)
pat = re.compile(r"<TEXT>\s*<Tag>(TXT_KEY_TECH_[A-Z0-9_]+?)_PEDIA</Tag>(.*?)</TEXT>", re.S)
for f in files:
    try:
        s = open(f, encoding="utf-8", errors="replace").read()
    except Exception:
        continue
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for m in pat.finditer(s):
        key = m.group(1).replace("TXT_KEY_", "")
        e = re.search(r"<English>(.*?)</English>", m.group(2), re.S)
        if e:
            texts[key] = re.sub(r"\s+", " ", e.group(1)).strip()
for t, (x, y, nm) in sorted(techs.items(), key=lambda kv: kv[1]):
    tx = texts.get(t, "")
    if grep:
        if grep in tx.lower():
            i = tx.lower().index(grep)
            print("%3d %2d %-30s ...%s..." % (x, y, nm, tx[max(0, i - 150):i + 200]))
    elif x >= mn:
        print("%3d %2d %-30s %s" % (x, y, nm, tx[:n]))
