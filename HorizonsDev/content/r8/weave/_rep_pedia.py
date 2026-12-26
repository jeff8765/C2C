# -*- coding: utf-8 -*-
"""_rep_pedia.py - print the English pedia text (first N chars) of core techs, by Type suffix.
    python _rep_pedia.py N URBAN_CULTURE MERITOCRACY ...   (read only; Assets is never written)"""
import re
import sys
P = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\XML\GameText\Tech_CIV4GameText.xml"
s = open(P, encoding='utf-8', errors='replace').read()
s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
n = int(sys.argv[1])
for t in sys.argv[2:]:
    for key in ('TXT_KEY_TECH_%s_PEDIA' % t, 'TXT_KEY_TECH_%s_QUOTE' % t):
        m = re.search(r'<Tag>%s</Tag>\s*<English>(.*?)</English>' % re.escape(key), s, re.S)
        if m:
            txt = re.sub(r'\[[^\]]*\]', '', m.group(1))
            txt = re.sub(r'\s+', ' ', txt)
            print('%s: %s' % (key, txt[:n]))
            break
    else:
        print('%s: (no pedia)' % t)
