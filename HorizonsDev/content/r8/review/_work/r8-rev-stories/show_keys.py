"""Read-only: print given text keys of staged batches. Usage: python show_keys.py BATCH:KEY [BATCH:KEY ...]"""
import re, sys, os

S = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\staging"
for arg in sys.argv[1:]:
    b, k = arg.split(":")
    raw = open(os.path.join(S, b, "XML", "GameText", "Modules", "Horizons", "Horizons_%s_CIV4GameText.xml" % b),
               encoding="utf-8").read()
    m = re.search(r"<Tag>%s</Tag>\s*<English>(.*?)</English>" % re.escape(k), raw, re.S)
    print("== %s %s\n%s\n" % (b, k, m.group(1) if m else "MISSING"))
