"""Check candidate display names and types against every existing name/type (exact, case-insensitive) and list near hits.
Usage: python namecheck.py "Name|TECH_HZ_TYPE" ..."""
import csv, sys, re
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
rows = list(csv.DictReader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"))
for r in csv.DictReader(open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    rows.append(dict(kind="tech", type=r["type"], name=r["name"]))
names = {}
types = set()
for r in rows:
    names.setdefault((r["name"] or "").strip().lower(), []).append("%s:%s" % (r["kind"], r["type"]))
    types.add(r["type"])
for a in sys.argv[1:]:
    nm, ty = a.split("|")
    ex = names.get(nm.lower())
    tex = ty in types
    words = [w for w in re.findall(r"[a-z]+", nm.lower()) if len(w) > 4]
    near = sorted(k for k in names if k != nm.lower() and words and all(w[:-1] in k for w in words))[:6]
    print("%-28s %-30s exact=%s type_exists=%s near=%s" % (nm, ty, ex, tex, near))
