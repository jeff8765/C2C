"""Which <Div> uses in the live trait file are outside comments, and in which trait."""
import re, sys
p = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\XML\Civilizations\CIV4TraitInfos.xml"
t = open(p, encoding="utf-8", errors="replace").read()
blank = re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), t, flags=re.S)
for m in re.finditer(r"<Div>", blank):
    start = blank.rfind("<Type>", 0, m.start())
    typ = blank[start:blank.find("</Type>", start)]
    line = blank.count("\n", 0, m.start()) + 1
    seg = blank[m.start():blank.find("</Div>", m.start())]
    print(line, typ.replace("<Type>", ""), " ".join(seg.split())[:120])
print("total live Div:", len(re.findall(r"<Div>", blank)), "raw:", len(re.findall(r"<Div>", t)))
