# pedia.py TECH_A TECH_B ... -> first 600 chars of each tech's English pedia text
import re, glob, sys
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
want = {("TXT_KEY_" + t + "_PEDIA") for t in sys.argv[1:]}
n = int(__import__("os").environ.get("PEDIA_N", "600"))
found = {}
for p in glob.glob(MOD + "/Assets/XML/GameText/**/*.xml", recursive=True):
    b = open(p, "rb").read()
    try:
        s = b.decode("utf-8")
    except Exception:
        s = b.decode("cp1252", "replace")
    if "_PEDIA" not in s:
        continue
    for m in re.finditer(r"<Tag>(TXT_KEY_TECH_[A-Z0-9_]+_PEDIA)</Tag>(.*?)</TEXT>", s, flags=re.S):
        if m.group(1) in want and m.group(1) not in found:
            e = re.search(r"<English>(.*?)</English>", m.group(2), flags=re.S)
            if e:
                found[m.group(1)] = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", e.group(1)))[:n]
for k in sorted(want):
    print("##", k[8:-6], ":", found.get(k, "(none)"))
