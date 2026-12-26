"""python -I greptext.py <regex>  -- search ALL English game texts (tag or text), print tag + 110 chars around the hit.
Caches the text map in texts_all.tsv (tab, newlines flattened)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'texts_all.tsv')
if not os.path.exists(CACHE):
    HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
    sys.path.insert(0, os.path.join(HZ, 'survey'))
    import c2c_model as cm
    T = cm.load_gametext()[0]
    with open(CACHE, 'w', encoding='utf-8', newline='\n') as f:
        for k, v in T.items():
            if v:
                f.write(k + '\t' + re.sub(r'\s+', ' ', v) + '\n')
pat = re.compile(sys.argv[1], re.I)
only = sys.argv[2] if len(sys.argv) > 2 else ''
n = 0
for l in open(CACHE, encoding='utf-8'):
    k, _, v = l.rstrip('\n').partition('\t')
    if only and only not in k:
        continue
    m = pat.search(v) or pat.search(k)
    if m:
        s = max(0, m.start() - 40) if pat.search(v) else 0
        print('%-58s %s' % (k.replace('TXT_KEY_', '')[:58], v[s:s + 110]))
        n += 1
        if n > 400:
            break
