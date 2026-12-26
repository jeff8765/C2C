# -*- coding: utf-8 -*-
"""Print the comment-blanked live entry of a Type:  python show.py <relative xml path under Assets> <Type> [<Type> ...]"""
import re, sys
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets/"
t = re.sub(r"<!--.*?-->", "", open(MOD + sys.argv[1], encoding="utf-8", errors="replace").read(), flags=re.S)
for ty in sys.argv[2:]:
    i = t.find("<Type>%s</Type>" % ty)
    if i < 0:
        print("NOT FOUND", ty)
        continue
    # find enclosing element start: last '<XxxInfo>' style opening before i at lower depth
    s = t.rfind("\n\t\t<", 0, i)
    tag = re.match(r"\n\t\t<(\w+)", t[s:]).group(1)
    e = t.find("</%s>" % tag, i)
    body = t[s:e + len(tag) + 3]
    body = re.sub(r"\n\s*\n", "\n", body)
    print(body)
    print("-----")
