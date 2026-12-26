# One pass over the GameText files of the round-8 batches: which batches mention each subject word (case-sensitive).
# usage: python subject_scan.py <own batch> word1 word2 ...
import glob
import io
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R8 = ('CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN DS DV DG DC DK DF DA VP VA VB ZD ZE ZF ZG MA MB MC MD '
      'MS MU NS NT NV FA FB FC YP YS YE WA WC WI WT JA XA').split()
own = sys.argv[1]
words = sys.argv[2:]
texts = {}
for b in R8:
    if b == own:
        continue
    for p in glob.glob(os.path.join(HZ, 'staging', b, 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
        texts.setdefault(b, []).append(io.open(p, encoding='utf-8', errors='replace').read())
for w in words:
    hits = []
    for b, ts in texts.items():
        for t in ts:
            i = t.find(w)
            if i >= 0:
                tag_i = t.rfind('<Tag>', 0, i)
                tag = t[tag_i + 5:t.find('</Tag>', tag_i)] if tag_i >= 0 else '?'
                hits.append('%s(%s)' % (b, tag))
                break
    if hits:
        print('%s: %s' % (w, ', '.join(hits)))
print('scanned %d batches' % len(texts))
