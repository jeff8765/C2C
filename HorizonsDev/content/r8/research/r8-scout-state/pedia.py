"""pedia.py TECH_X ... : print English pedia text (first 600 chars) for tech types."""
import re, sys
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
s = open(MOD + "/Assets/XML/GameText/Tech_CIV4GameText.xml", encoding="utf-8", errors="replace").read()
n = int(sys.argv[1]) if sys.argv[1].isdigit() else 500
for t in sys.argv[1:]:
    if t.isdigit():
        continue
    m = re.search(r"<Tag>TXT_KEY_%s_PEDIA</Tag>\s*<English>(.*?)</English>" % t, s, flags=re.S)
    txt = re.sub(r"\s+", " ", m.group(1)) if m else "(none)"
    txt = re.sub(r"\[[^\]]*\]", "", txt)
    print("== %s: %s\n" % (t, txt[:n]))
