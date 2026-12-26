# -*- coding: utf-8 -*-
"""Print game-text entries in readable form (Civ4 markup turned into plain text).

    python tools/view_text.py <GameText xml> [key fragment ...]
"""
import io, re, sys

s = io.open(sys.argv[1], encoding='utf-8').read()
want = [a.upper() for a in sys.argv[2:]]
for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', s, flags=re.S):
    if want and not any(w in k for w in want):
        continue
    v = re.sub(r'\[LINK=[^\]]*\]', '', v).replace('[\\LINK]', '')
    v = v.replace('[PARAGRAPH:2]', '\n\n').replace('[NEWLINE]', '\n').replace('[ICON_BULLET]', '  * ')
    v = v.replace('[BOLD]', '== ').replace('[\\BOLD]', ' ==')
    v = re.sub(r'\[COLOR_[A-Z_]+\]', '', v)
    print('--- %s' % k)
    print(v)
    print()
